"""CN (S12) usage extras on the OpenAI-compatible chat-completions surface.

hermes-tray reads ``usage.routing_decision`` / ``usage.elapsed_ms`` off the final chunk; the
per-turn routing decision only lives on ``agent._last_turn_usage`` and every HTTP surface rebuilds
``usage`` from session counters, so the values are stamped back on in ``_finish_turn_result``
(legacy path) / ``run_turn_runner`` (session-authority path) and passed through by
``_chat_usage_payload``. Behaviour contract, not a source reader.
"""

import time

import pytest

from gateway.platforms.api_server import _chat_usage_payload
from tests.gateway.test_api_server_reasoning_stream import (
    _fake_writer_env, _frames, _stub_create_agent_runtime, adapter,
)

_ROUTING = {"rule_id": "fallback_chain", "provider": "aimc", "model": "tier:strong"}


def test_chat_usage_payload_passes_s12_extras_through():
    """The OpenAI usage block keeps exactly its three token keys when nothing was stamped, and
    carries ``routing_decision`` / ``elapsed_ms`` when the caller stamped them."""
    bare = _chat_usage_payload({"input_tokens": 5, "output_tokens": 3, "total_tokens": 8})
    assert bare == {"prompt_tokens": 5, "completion_tokens": 3, "total_tokens": 8}
    assert "routing_decision" not in bare and "elapsed_ms" not in bare

    stamped = _chat_usage_payload({
        "input_tokens": 5, "output_tokens": 3, "total_tokens": 8,
        "routing_decision": _ROUTING, "elapsed_ms": 1234})
    assert stamped["routing_decision"] == _ROUTING
    assert stamped["elapsed_ms"] == 1234
    assert stamped["prompt_tokens"] == 5


def test_s12_usage_extras_reads_agent_state():
    from agent.turn_usage import s12_usage_extras

    class _Agent:
        _last_turn_usage = {"routing_decision": _ROUTING}
        _inflight_turn_started = time.time() - 0.5

    extras = s12_usage_extras(_Agent())
    assert extras["routing_decision"] == _ROUTING
    assert 400 <= extras["elapsed_ms"] <= 5000

    class _Bare:
        pass

    assert s12_usage_extras(_Bare()) == {}


@pytest.mark.asyncio
async def test_chat_completions_stream_finish_chunk_carries_s12_extras(adapter, monkeypatch):
    """Production wiring: ``_spawn_stream_agent`` -> ``_run_agent`` -> ``_finish_turn_result``
    stamps the agent's routing decision + wall-clock, and the SSE finish chunk's ``usage`` carries
    them next to the token counts."""
    import gateway.platforms.api_server as api_mod

    class FakeAgent:
        def __init__(self, **kwargs):
            self._stream_delta_callback = kwargs.get("stream_delta_callback")
            self.session_id = kwargs.get("session_id")
            self.session_prompt_tokens = 5
            self.session_completion_tokens = 3
            self.session_total_tokens = 8
            self._last_turn_usage = {"routing_decision": _ROUTING}
            self._inflight_turn_started = time.time() - 0.25

        def run_conversation(self, **kwargs):
            self._stream_delta_callback("answer")
            return {"final_response": "answer", "completed": True}

    _stub_create_agent_runtime(monkeypatch, FakeAgent)
    monkeypatch.setattr(adapter, "_ensure_session_db", lambda: None)
    request, written, fake_response = _fake_writer_env()
    from gateway.platforms.api_server import ThreadSafeAsyncQueue
    stream_q = ThreadSafeAsyncQueue()
    agent_task, agent_ref = adapter._spawn_stream_agent(
        stream_q, user_message="q", conversation_history=[], session_id="api-session")
    from unittest.mock import patch
    with patch.object(api_mod.web, "StreamResponse", return_value=fake_response):
        await adapter._write_sse_chat_completion(
            request, "chatcmpl-x", "hermes-agent", int(time.time()), stream_q, agent_task, agent_ref)
    finish = next(d for e, d in _frames(written)
                  if e is None and d.get("choices") and d["choices"][0].get("finish_reason"))
    assert finish["usage"]["routing_decision"] == _ROUTING
    assert isinstance(finish["usage"]["elapsed_ms"], int) and finish["usage"]["elapsed_ms"] >= 0
    assert finish["usage"]["completion_tokens"] == 3
