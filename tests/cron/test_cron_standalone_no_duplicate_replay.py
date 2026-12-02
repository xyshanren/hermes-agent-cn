"""A cron report the standalone lane may already have put in the chat is never queued for replay.

The live lane rejects with a retryable "Not connected" (the bot client is rebuilding), then the REAL
registered standalone sender runs. Cron queues the payload for a post-reconnect replay only when
that sender positively reports nothing was sent (``retryable`` on its result dict). A lost answer
(the request left, no reply came back) or a partial multi-chunk send must not queue: the redelivery
sweep would post the report a second time (#153474 review).
"""
import asyncio
import sys
import threading
import time

import httpx
import pytest

import cron.scheduler_delivery as sd
from gateway import delivery_ledger as dl
from gateway.config import GatewayConfig, Platform
from gateway.delivery import DeliveryRouter, DeliverySendError, DeliveryTarget
from gateway.platforms.base import SendResult
from persistence_assembly import profile_scope


@pytest.fixture(autouse=True)
def _fresh_ledger(tmp_path, monkeypatch):
    home = tmp_path / "hermes"
    home.mkdir()
    monkeypatch.setattr(dl, "_scope", lambda: profile_scope(home=home))
    monkeypatch.setattr(dl, "ledger_enabled", lambda config=None: True)
    monkeypatch.setattr(sd, "_maybe_mirror_cron_delivery", lambda *a, **k: None)


@pytest.fixture
def loop():
    lp = asyncio.new_event_loop()
    threading.Thread(target=lp.run_forever, daemon=True).start()
    yield lp
    lp.call_soon_threadsafe(lp.stop)


def _target(lp, platform=Platform.TELEGRAM, name="telegram", extra=None, token="tok"):
    class Transport:
        adapter = type("Adapter", (), {"_owner_profile": "primary"})()
        is_relay = False

        async def send(self, platform, chat_id, content, metadata=None):
            return SendResult(success=False, error="Not connected", retryable=True)

    fields = {n: None for n in sd._TargetDelivery.__dataclass_fields__}
    fields.update(job={"id": "job-1"}, platform=platform, platform_name=name, chat_id="-100", thread_id=None,
                  transport=Transport(), config=GatewayConfig(), loop=lp, target_adapters={}, mirror_text="",
                  origin={}, pconfig=type("P", (), {"token": token, "extra": extra or {}})())
    return sd._TargetDelivery(**fields)


def _queued_rows(t, content):
    te, de = [], []
    assert not sd._deliver_via_live_adapter(t, content, [], target_errors=te, delivery_errors=de, unverified_targets=[])
    sd._deliver_standalone(t, content, [], te, de)
    return dl.sweep_failed_for_runtime(t.platform_name, now=time.time() + 600, profile="primary")


def test_qqbot_post_may_follow_a_landed_chunk(monkeypatch, loop):
    """Chunk 1 lands, chunk 2 fails before leaving: replaying the whole report repeats chunk 1."""
    posted = []

    async def fake_post(self, url, *a, **kw):
        req = httpx.Request("POST", url)
        if "getAppAccessToken" in str(url):
            return httpx.Response(200, json={"access_token": "x"}, request=req)
        posted.append(url)
        if len(posted) > 1:
            raise httpx.ConnectError("connection refused", request=req)
        return httpx.Response(200, json={"message_id": "1"}, request=req)

    monkeypatch.setattr(httpx.AsyncClient, "post", fake_post)
    t = _target(loop, platform=Platform("qqbot"), name="qqbot", extra={"app_id": "1"}, token="s")
    assert _queued_rows(t, ("word " * 1200).strip()) == []
    assert len(posted) >= 1


def _qqbot_post(monkeypatch, message_error):
    posted = []

    async def fake_post(self, url, *a, **kw):
        if "getAppAccessToken" in str(url):
            return httpx.Response(200, json={"access_token": "x"}, request=httpx.Request("POST", url))
        posted.append(url)
        raise message_error(httpx.Request("POST", url))

    monkeypatch.setattr(httpx.AsyncClient, "post", fake_post)
    return posted


def test_qqbot_read_timeout_after_the_post_is_not_queued(monkeypatch, loop):
    posted = _qqbot_post(monkeypatch, lambda req: httpx.ReadTimeout("read timed out", request=req))
    t = _target(loop, platform=Platform("qqbot"), name="qqbot", extra={"app_id": "1"}, token="s")
    assert _queued_rows(t, "the report") == []
    assert len(posted) == 1


def test_qqbot_connect_refused_is_queued(monkeypatch, loop):
    _qqbot_post(monkeypatch, lambda req: httpx.ConnectError("connection refused", request=req))
    t = _target(loop, platform=Platform("qqbot"), name="qqbot", extra={"app_id": "1"}, token="s")
    assert [r["content"] for r in _queued_rows(t, "the report")] == ["the report"]


@pytest.mark.parametrize("result", [
    {"success": False, "error": "Not connected", "retryable": True},
    SendResult(success=False, error="Not connected", retryable=True),
], ids=["dict", "SendResult"])
def test_router_keeps_the_retryable_verdict_of_dict_and_object_results(loop, result):
    """Adapters return a SendResult or a plain dict; the router's raise carries ``retryable`` from both."""
    class Transport:
        adapter = None
        is_relay = False

        async def send(self, platform, chat_id, content, metadata=None):
            return result

    router = DeliveryRouter(GatewayConfig(), {})
    target = DeliveryTarget(platform=Platform.TELEGRAM, chat_id="-100", is_explicit=True)
    coro = router._deliver_to_platform(target, "hi", {}, transport=Transport())
    with pytest.raises(DeliverySendError) as excinfo:
        asyncio.run_coroutine_threadsafe(coro, loop).result(timeout=10)
    assert excinfo.value.send_retryable is True



def test_chunked_send_drops_nothing_sent_once_a_chunk_landed():
    """The shared chunk loop: a sender's ``retryable`` (nothing sent) holds for chunk 1 only; after a
    landed chunk the payload is partly on screen, so the failure must not read as replayable."""
    from gateway.outbound.send import _send_chunks

    def run(fail_at):
        async def send_one(chunk, is_last):
            if chunk == fail_at:
                return {"error": "connect refused", "retryable": True}
            return {"success": True}
        return asyncio.run(_send_chunks(["one", "two"], send_one))

    assert run("one") == {"error": "connect refused", "retryable": True}
    assert run("two") == {"error": "connect refused", "delivery": "partial"}


def test_retryable_live_failure_after_a_post_is_not_queued(monkeypatch, loop):
    """QQBot's live ``_send_chunk`` marks ANY non-permanent error retryable, a reset after the message
    POST included: "can try again" is not "nothing sent". Even when standalone then provably sends
    nothing (its token request fails), the live copy may be on screen, so no replay."""
    async def token_refused(self, url, *a, **kw):
        return httpx.Response(503, request=httpx.Request("POST", url))

    monkeypatch.setattr(httpx.AsyncClient, "post", token_refused)
    t = _target(loop, platform=Platform("qqbot"), name="qqbot", extra={"app_id": "1"}, token="s")

    class ResetAfterPost:
        adapter = type("Adapter", (), {"_owner_profile": "primary"})()
        is_relay = False

        async def send(self, platform, chat_id, content, metadata=None):
            return SendResult(success=False, error="Server disconnected without sending a response.", retryable=True)

    t.transport = ResetAfterPost()
    assert _queued_rows(t, "the report") == []


def test_a_maybe_delivered_attempt_is_never_erased_by_a_later_connect_failure(monkeypatch, loop):
    """One logical send: an attempt answered with a 5xx (the server may have committed the message)
    is retried, and the retry cannot connect. The final error proves only that the LAST request
    never left; the payload may be on screen from the first, so nothing is queued for a replay."""
    attempts = []

    async def fake_post(self, url, *a, **kw):
        req = httpx.Request("POST", url)
        if "getAppAccessToken" in str(url):
            return httpx.Response(200, json={"access_token": "x"}, request=req)
        attempts.append(url)
        if len(attempts) == 1:
            return httpx.Response(500, json={"message": "failed after accepting"}, request=req)
        raise httpx.ConnectError("connection refused", request=req)

    monkeypatch.setattr(httpx.AsyncClient, "post", fake_post)
    t = _target(loop, platform=Platform("qqbot"), name="qqbot", extra={"app_id": "1"}, token="s")
    assert _queued_rows(t, "the report") == []
    assert len(attempts) >= 2  # the 5xx attempt went out, then the connect failure
    assert t.standalone_in_flight is True
