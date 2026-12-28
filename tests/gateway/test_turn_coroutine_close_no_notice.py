"""Closing an abandoned turn coroutine (what GC does, on any thread) is not a turn failure.

GeneratorExit used to reach the turn-error notice, whose display policy resolves deferred
platform loaders; run from a finalizer inside a registry lock it deadlocked plugin loading.
"""

import asyncio
from unittest.mock import AsyncMock

import pytest

from gateway.config import Platform, PlatformConfig
from gateway.platforms.base import BasePlatformAdapter
from gateway.platforms.event import MessageEvent, MessageType
from gateway.session import SessionSource, build_session_key


class _Adapter(BasePlatformAdapter):
    async def connect(self, *, is_reconnect: bool = False):
        pass

    async def disconnect(self):
        pass

    async def send(self, chat_id, text, **kwargs):
        return None

    async def get_chat_info(self, chat_id):
        return {}


@pytest.mark.asyncio
async def test_inner_generator_failure_is_reported_to_the_live_turn():
    def stream():
        try:
            yield
        finally:
            raise RuntimeError("inner cleanup failed")

    async def handle(event):
        iterator = stream()
        next(iterator)
        iterator.close()

    adapter = _Adapter(PlatformConfig(enabled=True), Platform.TELEGRAM)
    adapter._message_handler = handle
    adapter._notify_turn_error = AsyncMock()
    source = SessionSource(platform=Platform.TELEGRAM, chat_id="42", chat_type="dm")
    event = MessageEvent(text="hi", message_type=MessageType.TEXT, source=source)
    await adapter._process_message_in_task(event, build_session_key(source))
    adapter._notify_turn_error.assert_awaited_once()
    call = adapter._notify_turn_error.await_args
    assert call is not None and str(call.args[1]) == "inner cleanup failed"


def test_closing_suspended_turn_sends_no_error_notice():
    adapter = _Adapter(PlatformConfig(enabled=True, token="t"), Platform.TELEGRAM)
    notices = []

    async def _notice(event, exc):
        notices.append(type(exc).__name__)

    adapter._notify_turn_error = _notice
    entered = asyncio.Event()
    gate = asyncio.Event()

    async def _handler(event):
        entered.set()
        await gate.wait()

    adapter._message_handler = _handler
    source = SessionSource(platform=Platform.TELEGRAM, chat_id="42", chat_type="dm")
    event = MessageEvent(text="hi", message_type=MessageType.TEXT, source=source)
    coro = adapter._process_message_in_task(event, build_session_key(source))

    async def suspend_turn():
        # Drive to the handler without leaving a pending Task owning the closed coroutine.
        coro.send(None)
        assert entered.is_set()

    with asyncio.Runner() as runner:
        runner.run(suspend_turn())
        coro.close()
    assert notices == []


