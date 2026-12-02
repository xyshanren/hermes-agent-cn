"""A platform-agnostic messaging adapter: the carrier for CN gateway behaviour tests.

CN cut the overseas platform plugins (K-75) but kept the gateway's own
platform-aware core, so a test that needs "some adapter" can no longer import
one — every ``plugins.platforms.<cut>/adapter`` import is a runtime failure in
CN, not a collection error, which is why it hides so well.

This stub is that carrier. It implements the base adapter's contract: the
inbound path is the base class's generic handler (the gateway wires it, the
adapter only has to exist), and the outbound path records what was sent so a
test can assert on it. The behaviour under test — session authority, FIFO
ordering, drain, handoff, progress topics — is platform-agnostic core, so the
platform label stays whatever the test already used and no plugin is needed.

Use it instead of importing a platform plugin's adapter::

    from tests.gateway.adapter_stub import StubMessagingAdapter

    adapter = StubMessagingAdapter(Platform.FEISHU)
"""

from __future__ import annotations

from typing import Any, Optional

from gateway.config import Platform, PlatformConfig
from gateway.platforms.base import BasePlatformAdapter, SendResult


class StubMessagingAdapter(BasePlatformAdapter):
    """Records the gateway's outbound messages; handles inbound ones generically.

    ``sent`` collects one dict per outbound message (``chat_id``, ``content``,
    ``reply_to``, ``metadata``), ``edits`` one per edited message — the shape
    the gateway tests assert on.
    """

    def __init__(
        self,
        platform: Platform = Platform.FEISHU,
        token: str = "fixture-token",
        **config: Any,
    ) -> None:
        super().__init__(
            PlatformConfig(enabled=True, token=token, typing_indicator=False, **config),
            platform,
        )
        self.sent: list[dict[str, Any]] = []
        self.edits: list[dict[str, Any]] = []

    async def connect(self, *, is_reconnect: bool = False) -> bool:
        return True

    async def disconnect(self) -> None:
        return None

    async def send(
        self,
        chat_id: str,
        content: str,
        reply_to: Optional[str] = None,
        metadata: Optional[dict] = None,
    ) -> SendResult:
        self.sent.append({
            "chat_id": chat_id,
            "content": content,
            "reply_to": reply_to,
            "metadata": metadata,
        })
        return SendResult(success=True, message_id=f"s{len(self.sent)}")

    async def edit_message(self, chat_id: str, message_id: str, content: str) -> SendResult:
        self.edits.append({
            "chat_id": chat_id,
            "message_id": message_id,
            "content": content,
        })
        return SendResult(success=True, message_id=message_id)

    async def get_chat_info(self, chat_id: str) -> dict[str, Any]:
        """The base class declares it abstract; no behaviour test asserts on it."""
        return {"id": str(chat_id), "name": None, "type": "dm"}
