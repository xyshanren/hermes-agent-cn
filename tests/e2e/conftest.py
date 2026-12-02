"""Shared fixtures for gateway e2e tests (Telegram, Discord).

These tests exercise the full async message flow:
    adapter.handle_message(event)
        → background task
        → GatewayRunner._handle_message (command dispatch)
        → adapter.send() (captured by mock)

No LLM, no real platform connections.
"""

import asyncio
import importlib.util
import os
import sys
import uuid
from datetime import datetime, timezone, UTC
from types import ModuleType, SimpleNamespace
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from gateway.config import GatewayConfig, Platform, PlatformConfig
from gateway.platforms.base import SendResult
from gateway.platforms.event import MessageEvent
from gateway.run import GatewayRunner
from gateway.session import SessionEntry, SessionSource, build_session_key
from hermes_cli.version_info import _reset_version_info_cache

# POSIX-only harnesses: these reach for ``pwd``/``fcntl``/``termios`` at import time,
# so a Windows host cannot even collect them (upstream runs the e2e lane on Linux).
collect_ignore = [
    "core/providers/test_native_acp_agent.py",
    "core/providers/test_native_acp_agent_errors.py",
    "core/providers/test_native_acp_agent_streaming.py",
    "core/providers/test_native_codex_app_server_tui.py",
    "core/security/test_approval_boundary.py",
    "core/security/test_attach_handshake.py",
    "core/security/test_secret_redaction.py",
    "core/security/test_secret_redaction_gateway.py",
    "core/security/test_store_traversal.py",
    "core/security/test_workspace_escape.py",
    "core/tenancy/test_routing_truth_table.py",
    "core/terminal/test_terminal_transcript_pty.py",
    "core/tui_pty/test_modals_resize.py",
    "core/tui_pty/test_resize_ledger.py",
    "core/tui_pty/test_resume_compress.py",
    "core/tui_pty/test_wide_chars_interrupt.py",
    "core/upgrade/git/test_foreign_state.py",
    "core/upgrade/git/test_hostile_commit.py",
    "core/upgrade/git/test_hostile_lock.py",
    "core/upgrade/git/test_hostile_pause.py",
    "core/upgrade/git/test_hostile_post.py",
    "core/upgrade/git/test_killed_fetch_ref_lock.py",
    "core/upgrade/git/test_local_modifications.py",
    "core/upgrade/git/test_partial_clone.py",
    "core/upgrade/git/test_shallow_install.py",
    "core/upgrade/git/test_truthful_outcome.py",
    "core/upgrade/handoff/test_handoff_from_head.py",
    "core/upgrade/handoff/test_handoff_from_n1.py",
    "core/upgrade/handoff/test_restart_pending_verdict.py",
    "core/upgrade/handoff/test_update_network_failure.py",
    "core/upgrade/hosts/test_hostile_pause_record.py",
    "core/upgrade/hosts/test_libc_musl.py",
    "core/upgrade/hosts/test_path_shapes.py",
    "core/upgrade/hosts/test_paths.py",
    "core/upgrade/hosts/test_paths_symlinked.py",
    "core/upgrade/hosts/test_permissions.py",
    "core/upgrade/network/test_git_server.py",
    "core/upgrade/network/test_mirrors.py",
    "core/upgrade/network/test_offline_and_flaky.py",
    "core/upgrade/network/test_proxy_only_egress.py",
    "core/upgrade/network/test_release_channel_records.py",
    "core/upgrade/network/test_stable_update_from_release.py",
    "core/upgrade/pm/test_configured_features.py",
    "core/upgrade/pm/test_gateway_install_force.py",
    "core/upgrade/pm/test_generation_gc.py",
    "core/upgrade/pm/test_interpreter_hygiene.py",
    "core/upgrade/pm/test_interrupted_update.py",
    "core/upgrade/pm/test_restart_generations.py",
    "core/upgrade/pm/test_stamps_and_doctor.py",
    "core/upgrade/test_config_roundtrip_properties.py",
    "core/upgrade/test_fresh_process_entrypoints.py",
    "core/upgrade/test_install_fresh.py",
    "core/upgrade/test_profile_update_cron.py",
    "core/upgrade/test_update_userstate_import.py",
    "core/upgrade/test_update_userstate_realistic.py",
    "core/upgrade/test_upgrade_path.py",
    "core/upgrade/test_upgrade_start_versions.py",
    "core/security/test_profile_secret_scope.py",
    "core/tenancy/test_file_leak_scanner.py",
    "core/tenancy/test_two_tenant_desktop_backend.py",
    "core/tenancy/test_two_tenant_gateway.py",
] if os.name != "posix" else []

# E2E tests compare against real hermes processes, which resolve the checkout's real
# identity; drop the root conftest's seeded version so in-process lookups agree.
_reset_version_info_cache()

E2E_MESSAGE_SETTLE_DELAY = 0.3

# Platform library mocks

def _real_module_available(name: str) -> bool:
    """True when ``name`` is a real importable module, imported yet or not: this conftest runs
    before any adapter import, so absence from ``sys.modules`` does not mean "not installed"."""
    if name in sys.modules:
        return isinstance(sys.modules[name], ModuleType)
    try:
        return importlib.util.find_spec(name) is not None
    except (ImportError, ValueError):
        return False


def _ensure_telegram_mock():
    """Install mock telegram modules so TelegramAdapter can be imported."""
    if _real_module_available("telegram"):
        return  # Real library installed — never shadow it with a mock

    telegram_mod = MagicMock()
    telegram_mod.Update = MagicMock()
    telegram_mod.Update.ALL_TYPES = []
    telegram_mod.Bot = MagicMock
    telegram_mod.constants.ParseMode.MARKDOWN_V2 = "MarkdownV2"
    telegram_mod.ext.Application = MagicMock()
    telegram_mod.ext.Application.builder = MagicMock
    telegram_mod.ext.ContextTypes.DEFAULT_TYPE = type(None)
    telegram_mod.ext.MessageHandler = MagicMock
    telegram_mod.ext.CommandHandler = MagicMock
    telegram_mod.ext.filters = MagicMock()
    telegram_mod.request.HTTPXRequest = MagicMock

    for name in (
        "telegram",
        "telegram.constants",
        "telegram.ext",
        "telegram.ext.filters",
        "telegram.request",
    ):
        sys.modules.setdefault(name, telegram_mod)


# Ensure discord module is available (mock it if not installed)
def _ensure_discord_mock():
    """Install mock discord modules so DiscordAdapter can be imported."""
    if _real_module_available("discord"):
        return  # Real library installed — never shadow it with a mock

    discord_mod = MagicMock()
    discord_mod.Intents.default.return_value = MagicMock()
    discord_mod.DMChannel = type("DMChannel", (), {})
    discord_mod.Thread = type("Thread", (), {})
    discord_mod.ForumChannel = type("ForumChannel", (), {})
    discord_mod.Forbidden = type("Forbidden", (Exception,), {})
    discord_mod.MessageType = SimpleNamespace(default=0, reply=19)
    discord_mod.Object = lambda *, id: SimpleNamespace(id=id)
    discord_mod.Interaction = object
    discord_mod.app_commands = SimpleNamespace(
        describe=lambda **kwargs: (lambda fn: fn),
        choices=lambda **kwargs: (lambda fn: fn),
        Choice=lambda **kwargs: SimpleNamespace(**kwargs),
    )
    discord_mod.opus.is_loaded.return_value = True

    ext_mod = MagicMock()
    commands_mod = MagicMock()
    commands_mod.Bot = MagicMock
    ext_mod.commands = commands_mod

    sys.modules.setdefault("discord", discord_mod)
    sys.modules.setdefault("discord.ext", ext_mod)
    sys.modules.setdefault("discord.ext.commands", commands_mod)
    sys.modules.setdefault("discord.opus", discord_mod.opus)


def _ensure_slack_mock():
    """Install mock slack modules so SlackAdapter can be imported."""
    if _real_module_available("slack_bolt") and _real_module_available("slack_sdk"):
        return  # Real libraries installed — never shadow them with mocks

    slack_bolt = MagicMock()
    slack_bolt.async_app.AsyncApp = MagicMock
    slack_bolt.adapter.socket_mode.async_handler.AsyncSocketModeHandler = MagicMock

    slack_sdk = MagicMock()
    slack_sdk.web.async_client.AsyncWebClient = MagicMock

    for name, mod in [
        ("slack_bolt", slack_bolt),
        ("slack_bolt.async_app", slack_bolt.async_app),
        ("slack_bolt.adapter", slack_bolt.adapter),
        ("slack_bolt.adapter.socket_mode", slack_bolt.adapter.socket_mode),
        ("slack_bolt.adapter.socket_mode.async_handler", slack_bolt.adapter.socket_mode.async_handler),
        ("slack_sdk", slack_sdk),
        ("slack_sdk.web", slack_sdk.web),
        ("slack_sdk.web.async_client", slack_sdk.web.async_client),
    ]:
        sys.modules.setdefault(name, mod)


_ensure_telegram_mock()
_ensure_discord_mock()
_ensure_slack_mock()

# CN (subtraction): the overseas platform plugins are cut, so the adapter imports
# degrade to None — the platform-generic factories below stay importable, and
# make_adapter/make_*_adapter raise a clear error only if a test actually
# instantiates a cut platform's adapter.
try:
    from plugins.platforms.telegram.adapter import TelegramAdapter
except ImportError:  # CN subtraction
    TelegramAdapter = None
try:
    from plugins.platforms.discord.adapter import DiscordAdapter
except ImportError:  # CN subtraction
    DiscordAdapter = None
try:
    import plugins.platforms.slack.adapter as _slack_mod
    _slack_mod.SLACK_AVAILABLE = True
    from plugins.platforms.slack.adapter import SlackAdapter
except ImportError:  # CN subtraction
    SlackAdapter = None


# Platform-generic factories

def make_source(platform: Platform, chat_id: str = "e2e-chat-1", user_id: str = "e2e-user-1", chat_type: str = "dm") -> SessionSource:
    return SessionSource(
        platform=platform,
        chat_id=chat_id,
        user_id=user_id,
        user_name="e2e_tester",
        chat_type=chat_type,
    )


def make_session_entry(platform: Platform, source: SessionSource = None) -> SessionEntry:
    source = source or make_source(platform)
    return SessionEntry(
        session_key=build_session_key(source),
        session_id=f"sess-{uuid.uuid4().hex[:8]}",
        created_at=datetime.now(),
        updated_at=datetime.now(),
        platform=platform,
        chat_type="dm",
    )


def make_event(
    platform: Platform,
    text: str = "/help",
    chat_id: str = "e2e-chat-1",
    user_id: str = "e2e-user-1",
    chat_type: str = "dm",
) -> MessageEvent:
    return MessageEvent(
        text=text,
        source=make_source(platform, chat_id, user_id, chat_type),
        message_id=f"msg-{uuid.uuid4().hex[:8]}",
    )


def make_runner(platform: Platform, session_entry: SessionEntry = None) -> GatewayRunner:
    """Create a GatewayRunner with mocked internals for e2e testing.

    Skips __init__ to avoid filesystem/network side effects.
    """
    if session_entry is None:
        session_entry = make_session_entry(platform)

    runner = object.__new__(GatewayRunner)
    runner.config = GatewayConfig(
        platforms={platform: PlatformConfig(enabled=True, token="e2e-test-token")}
    )
    runner.adapters = {}
    runner._voice_mode = {}
    runner.hooks = SimpleNamespace(emit=AsyncMock(), loaded_hooks=False)

    runner.session_store = MagicMock()
    runner.session_store.get_or_create_session.return_value = session_entry
    runner.session_store.load_transcript.return_value = []
    runner.session_store.has_any_sessions.return_value = True
    runner.session_store.append_to_transcript = MagicMock()
    runner.session_store.rewrite_transcript = MagicMock()
    runner.session_store.update_session = MagicMock()
    runner.session_store.reset_session = MagicMock()

    runner._running_agents = {}
    runner._pending_messages = {}
    runner._shutdown_event = asyncio.Event()
    runner._exit_reason = None
    runner._exit_code = None
    runner._background_tasks = set()
    runner._draining = False
    runner._restart_requested = False
    runner._restart_task_started = False
    runner._restart_detached = False
    runner._restart_via_service = False
    from gateway.restart import DEFAULT_GATEWAY_RESTART_DRAIN_TIMEOUT
    runner._restart_drain_timeout = DEFAULT_GATEWAY_RESTART_DRAIN_TIMEOUT
    runner._stop_task = None
    runner._busy_input_mode = "interrupt"
    runner._pending_model_notes = {}
    runner._voice_mode = {}
    runner._session_db = None
    runner._reasoning_config = None
    runner._provider_routing = {}
    runner._fallback_model = None
    runner._show_reasoning = False

    runner._is_user_authorized = lambda _source: True
    runner._set_session_env = lambda _context: None
    runner._handle_message_with_agent = AsyncMock(return_value="agent-handled-default")
    runner._should_send_voice_reply = lambda *_a, **_kw: False
    runner._send_voice_reply = AsyncMock()
    runner._emit_gateway_run_progress = AsyncMock()

    # Disable destructive slash confirm gate so /new executes immediately
    runner._read_user_config = lambda: {"approvals": {"destructive_slash_confirm": False}}

    # Keep /new hermetic: the real _reset_notice_session_info resolves provider
    # credentials and may probe model context length over the network. CI has no
    # credentials, so resolution walks the whole fallback chain and can exceed
    # send_and_capture's poll window on slow runners (flaked in run 28856659216,
    # telegram param only — first parametrization pays the cold-resolution cost).
    runner._reset_notice_session_info = lambda source: ""

    # Keep the agent-turn path hermetic: _run_post_turn_hooks runs the /goal
    # continuation, whose SessionDB warm-up constructs a REAL SessionDB on an
    # executor thread at the turn boundary. On a cold/loaded CI runner that
    # state.db init can exceed send_and_capture's 2s poll window, so the send
    # lands after the assertion — the "Expected 'mock' to have been called
    # once. Called 0 times." flake on
    # test_plaintext_restart_gateway_in_group_stays_plain_text[telegram]
    # (issue #92130; e.g. runs 32802504263 / 32799192528 / 32796821900).
    # e2e tests exercise gateway command dispatch, not post-turn goal hooks.
    runner._run_post_turn_hooks = AsyncMock()

    runner.pairing_store = MagicMock()
    runner.pairing_store._is_rate_limited = MagicMock(return_value=False)
    runner.pairing_store.generate_code = MagicMock(return_value="ABC123")

    return runner


def make_adapter(platform: Platform, runner=None):
    """Create a platform adapter wired to *runner*, with send methods mocked."""
    if runner is None:
        runner = make_runner(platform)

    config = PlatformConfig(enabled=True, token="e2e-test-token")

    if platform == Platform.DISCORD:
        from gateway.platforms.helpers import ThreadParticipationTracker
        with patch.object(ThreadParticipationTracker, "_load", return_value=set()):
            adapter = DiscordAdapter(config)
        platform_key = Platform.DISCORD
    elif platform == Platform.SLACK:
        adapter = SlackAdapter(config)
        platform_key = Platform.SLACK
    else:
        adapter = TelegramAdapter(config)
        platform_key = Platform.TELEGRAM

    adapter.send = AsyncMock(return_value=SendResult(success=True, message_id="e2e-resp-1"))
    adapter.send_typing = AsyncMock()

    adapter.set_message_handler(runner._handle_message)
    runner.adapters[platform_key] = adapter

    return adapter


async def send_and_capture(adapter, text: str, platform: Platform, **event_kwargs) -> AsyncMock:
    """Send a message through the full e2e flow and return the send mock.

    Polls for the send rather than waiting a fixed delay: handler DB work now
    hops to worker threads (AsyncSessionDB), so completion latency varies.
    """
    event = make_event(platform, text, **event_kwargs)
    adapter.send.reset_mock()
    await adapter.handle_message(event)
    for _ in range(40):  # up to ~2s; returns as soon as the send lands
        if adapter.send.called:
            break
        await asyncio.sleep(0.05)
    return adapter.send


# Parametrized fixtures for platform-generic tests
@pytest.fixture(params=[Platform.TELEGRAM, Platform.DISCORD, Platform.SLACK], ids=["telegram", "discord", "slack"])
def platform(request):
    return request.param


@pytest.fixture()
def source(platform):
    return make_source(platform)


@pytest.fixture()
def session_entry(platform, source):
    return make_session_entry(platform, source)


@pytest.fixture()
def runner(platform, session_entry):
    return make_runner(platform, session_entry)


@pytest.fixture()
def adapter(platform, runner):
    return make_adapter(platform, runner)


# ═══════════════════════════════════════════════════════════════════════════
# Discord helpers and fixtures
# ═══════════════════════════════════════════════════════════════════════════

BOT_USER_ID = 99999
BOT_USER_NAME = "HermesBot"
CHANNEL_ID = 22222
GUILD_ID = 44444
THREAD_ID = 33333
MESSAGE_ID_COUNTER = 0


def _next_message_id() -> int:
    global MESSAGE_ID_COUNTER
    MESSAGE_ID_COUNTER += 1
    return 70000 + MESSAGE_ID_COUNTER


def make_fake_bot_user():
    return SimpleNamespace(
        id=BOT_USER_ID, name=BOT_USER_NAME,
        display_name=BOT_USER_NAME, bot=True,
    )


def make_fake_guild(guild_id: int = GUILD_ID, name: str = "Test Server"):
    return SimpleNamespace(id=guild_id, name=name)


def make_fake_text_channel(channel_id: int = CHANNEL_ID, name: str = "general", guild=None):
    return SimpleNamespace(
        id=channel_id, name=name,
        guild=guild or make_fake_guild(),
        topic=None, type=0,
    )


def make_fake_dm_channel(channel_id: int = 55555):
    ch = MagicMock(spec=[])
    ch.id = channel_id
    ch.name = "DM"
    ch.topic = None
    ch.__class__ = discord.DMChannel
    return ch


def make_fake_thread(thread_id: int = THREAD_ID, name: str = "test-thread", parent=None):
    th = MagicMock(spec=[])
    th.id = thread_id
    th.name = name
    th.parent = parent or make_fake_text_channel()
    th.parent_id = th.parent.id
    th.guild = th.parent.guild
    th.topic = None
    th.type = 11
    th.__class__ = discord.Thread
    return th


def make_discord_message(
    *, content: str = "hello", author=None, channel=None, mentions=None,
    attachments=None, message_id: int | None = None,
):
    if message_id is None:
        message_id = _next_message_id()
    if author is None:
        author = SimpleNamespace(
            id=11111, name="testuser", display_name="testuser", bot=False,
        )
    if channel is None:
        channel = make_fake_text_channel()
    if mentions is None:
        mentions = []
    if attachments is None:
        attachments = []

    return SimpleNamespace(
        id=message_id, content=content, author=author, channel=channel,
        guild=getattr(channel, "guild", None),
        mentions=mentions, attachments=attachments,
        type=getattr(discord, "MessageType", SimpleNamespace()).default,
        reference=None, created_at=datetime.now(UTC),
        create_thread=AsyncMock(),
    )


def get_response_text(adapter) -> str | None:
    """Extract the response text from adapter.send() call args, or None if not called."""
    if not adapter.send.called:
        return None
    return adapter.send.call_args[1].get("content") or adapter.send.call_args[0][1]


def _make_discord_adapter_wired(runner=None):
    """Create a DiscordAdapter wired to a GatewayRunner for e2e tests."""
    if runner is None:
        runner = make_runner(Platform.DISCORD)

    config = PlatformConfig(enabled=True, token="e2e-test-token")
    from gateway.platforms.helpers import ThreadParticipationTracker
    with patch.object(ThreadParticipationTracker, "_load", return_value=set()):
        adapter = DiscordAdapter(config)

    bot_user = make_fake_bot_user()
    adapter._client = SimpleNamespace(
        user=bot_user,
        get_channel=lambda _id: None,
        fetch_channel=AsyncMock(),
    )

    adapter.send = AsyncMock(return_value=SendResult(success=True, message_id="e2e-resp-1"))
    adapter.send_typing = AsyncMock()
    adapter.set_message_handler(runner._handle_message)
    runner.adapters[Platform.DISCORD] = adapter

    return adapter, runner


@pytest.fixture()
def discord_setup():
    return _make_discord_adapter_wired()


@pytest.fixture()
def discord_adapter(discord_setup):
    return discord_setup[0]


@pytest.fixture()
def discord_runner(discord_setup):
    return discord_setup[1]


@pytest.fixture()
def bot_user():
    return make_fake_bot_user()
