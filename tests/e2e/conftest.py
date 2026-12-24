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


# CN (subtraction): the overseas platform plugins are cut, so there is no telegram /
# discord / slack adapter to import and no SDK to mock. The e2e lane drives the
# platform-agnostic surfaces (the delivery suite uses its own fake platform).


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
    """Create a platform adapter wired to *runner*, with send methods mocked.

    CN (subtraction): the overseas platform plugins are cut, so there is no real
    telegram/discord/slack adapter to build — and building one would import a
    plugin that does not exist. The generic stub carries the same base-adapter
    contract (the gateway wires it the same way), which is what these
    command-dispatch cases actually exercise.
    """
    from tests.gateway.adapter_stub import StubMessagingAdapter

    if runner is None:
        runner = make_runner(platform)

    adapter = StubMessagingAdapter(platform)
    adapter.send = AsyncMock(return_value=SendResult(success=True, message_id="e2e-resp-1"))
    adapter.send_typing = AsyncMock()

    adapter.set_message_handler(runner._handle_message)
    runner.adapters[platform] = adapter

    return adapter


async def send_and_capture(adapter, text: str, platform: Platform, **event_kwargs) -> AsyncMock:
    """Send a message through the full e2e flow and return the send mock.

    Polls for the send rather than waiting a fixed delay: handler DB work now
    hops to worker threads (AsyncSessionDB), so completion latency varies.
    """
    event = make_event(platform, text, **event_kwargs)
    adapter.send.reset_mock()
    await adapter.handle_message(event)
    # Returns as soon as the send lands; the budget only matters on a starved e2e runner,
    # where the first parametrization pays cold imports and worker-thread DB hops (2 s
    # timed out on main twice in a day: runs 35994487653, 35996302026).
    deadline = asyncio.get_running_loop().time() + 15.0
    while not adapter.send.called and asyncio.get_running_loop().time() < deadline:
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



def get_response_text(adapter) -> str | None:
    """Extract the response text from adapter.send() call args, or None if not called."""
    if not adapter.send.called:
        return None
    return adapter.send.call_args[1].get("content") or adapter.send.call_args[0][1]


