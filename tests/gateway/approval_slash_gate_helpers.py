"""Shared fixtures for slash-gated approval-answer tests.

Derived from upstream ``tests/gateway/test_approval_answer_slash_gate.py``, whose platform
samples (telegram/slack/whatsapp) are cut from the CN fork; the generic helper half is kept so
other gateway tests can build a gated runner and an approval event without importing that file.
"""

import asyncio
from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from gateway.config import Platform, PlatformConfig
from gateway.platforms.event import MessageEvent, MessageType
from gateway.session import SessionSource

ADMIN, MEMBER = "111", "222"


def _gate(admins):
    return {"allow_admin_from": admins} if admins else {}


def _raise_approval(session_key, platform, requester=ADMIN):
    """Enqueue an approval the way the agent thread does, inside the requester's DM turn."""
    from gateway.session_context import clear_session_vars, set_session_vars
    from approval import gate as approval
    from approval.gateway_wait import _ApprovalEntry

    tokens = set_session_vars(platform=platform, chat_type="dm", user_id=requester, user_name="Req",
                              session_key=session_key)
    try:
        entry = _ApprovalEntry({"command": "rm -rf /srv/data"})
    finally:
        clear_session_vars(tokens)
    entry.card_deny_only = False  # its card showed the whole command
    approval._gateway_queues.setdefault(session_key, []).append(entry)
    return entry


def _event(uid, text, chat_id="c1"):
    return MessageEvent(text=text, message_type=MessageType.TEXT, message_id="m1",
                        source=SessionSource(platform=Platform.TELEGRAM, chat_id=chat_id, chat_type="dm",
                                             user_id=uid, user_name=f"u{uid}"))


def _runner(extra):
    from tests.gateway.test_plaintext_approval_routing import _make_runner

    runner, _adapter = _make_runner()
    runner.config.platforms[Platform.TELEGRAM].extra.update(extra)
    return runner
