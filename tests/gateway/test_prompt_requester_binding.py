"""A slash-command confirmation or a clarify question in a shared chat answers to its requester.

With ``approvals.approvers`` narrowed (the same opt-in as exec approvals), another member's tap on
the prompt gets "Only <requester> can answer this approval." and the prompt stays pending; the
requester's own tap resolves it.
"""

from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock

import pytest

from gateway.config import Platform, PlatformConfig
from gateway.platforms.event import MessageEvent, MessageType
from gateway.session import SessionSource
from tests.gateway.test_approval_requester_binding import write_approvers

SESSION = "agent:main:telegram:group:-100:9"


def _raise_as_alice(kind):
    """Register the prompt inside Alice's turn, as the gateway does; returns a 'was it answered' probe."""
    from gateway.session_context import clear_session_vars, set_session_vars
    from approval import clarify_gateway, slash_confirm

    ran = []

    async def handler(choice):
        ran.append(choice)
        return "done"

    tokens = set_session_vars(platform="telegram", user_id="alice", user_name="Alice", chat_type="group",
                              session_key=SESSION)
    try:
        if kind == "slash_confirm":
            slash_confirm.register(SESSION, "cf1", "reload-mcp", handler)
            return lambda: bool(ran)
        entry = clarify_gateway.register("cl1", SESSION, "Which one?", ["red", "blue"])
        return lambda: entry.event.is_set() or entry.awaiting_text
    finally:
        clear_session_vars(tokens)


@pytest.fixture(autouse=True)
def _clean():
    from approval import clarify_gateway, slash_confirm

    write_approvers([])
    yield
    slash_confirm.clear(SESSION)
    clarify_gateway.clear_session(SESSION)


@pytest.mark.asyncio
async def test_voice_reply_settles_only_the_clarify_it_was_checked_against():
    """Alice's question expires while her voice note transcribes and Bob's turn asks its own: her
    transcript is her own message, never the answer to Bob's question."""
    from gateway.config import GatewayConfig
    from gateway.run import GatewayRunner
    from gateway.session_context import clear_session_vars, set_session_vars
    from approval import clarify_gateway

    _raise_as_alice("clarify")
    asked = []

    async def transcribe(_event):
        clarify_gateway.clear_session(SESSION)  # Alice's question timed out
        tokens = set_session_vars(platform="telegram", user_id="bob", user_name="Bob", chat_type="group",
                                  session_key=SESSION)
        try:
            asked.append(clarify_gateway.register("cl2", SESSION, "Bob's question?", None))
        finally:
            clear_session_vars(tokens)
        return "alice says yes"

    runner = object.__new__(GatewayRunner)
    runner.config = GatewayConfig(platforms={Platform.TELEGRAM: PlatformConfig(enabled=True)})
    runner._delivery_adapter_for = lambda _source: None
    runner._pending_event_audio_paths = lambda _event: ["voice.ogg"]
    runner._prepare_clarify_reply_text = transcribe
    source = SessionSource(platform=Platform.TELEGRAM, chat_id="-100", chat_type="group", user_id="alice")

    assert await runner._hm_clarify_reply(MessageEvent(text="", source=source), source, SESSION) is None
    assert not asked[0].event.is_set() and clarify_gateway.get_pending("cl2") is asked[0]
