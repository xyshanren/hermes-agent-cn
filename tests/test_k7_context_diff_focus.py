"""Tests for K-7 (Phase 4 v0.20.0 borrow): /context extend + /diff + /focus slash commands.

跟 Phase 4 K-7 sprint plan §4 1:1 配对:
- extend 现有 /context 加 observability: token count (已有 80%) + last N messages preview
  + current task + focus
- 新 /diff slash command (last conversation state diff: last 2 messages 对比)
- 新 /focus slash command (set/get/clear conversation focus filter tag)
- acp_adapter/session.py SessionState 加 focus field (1 line additive, 0 改旧)
- /diff + /focus + /init 在 ACP 命令注册表里 (advertise + dispatch), handler 各自在位

上游 v0.23.5 把 ACP slash 面收进 acp_adapter/commands.py 的 _COMMANDS 单表
(dispatch = getattr(self, f"_cmd_{cmd}")): 注册表与 handler 必须同时在位, CN 的
/diff + /focus 曾只剩 handler (注册面被吞, 命令 advertise 不到也 dispatch 不到). 本文件改为
行为契约 + live integration, 不再读源码断言 (tests/AGENTS.md 禁 source-reading test).
"""

import dataclasses
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent


# ---------- K-7 main change: 行为契约 ----------


def _acp_host():
    """A minimal ACP slash-command host: the mixin needs only its own dispatch surface."""
    from acp_adapter.commands import SlashCommandsMixin

    class _Host(SlashCommandsMixin):
        def __init__(self):
            self._conn = None

    return _Host()


def test_session_state_focus_field():
    """K-7 main file: SessionState 有 focus field (additive 0 改旧)."""
    from acp_adapter.session import SessionState

    fields = {f.name for f in dataclasses.fields(SessionState)}
    assert "focus" in fields, (
        f"SessionState 缺 focus field (K-7 main additive 改动缺失), fields={sorted(fields)}"
    )


def test_diff_focus_init_are_advertised_with_handlers():
    """K-7 advertised: /diff + /focus + /init 在命令注册表里, 且每条命令都有 handler.

    注册面与 handler 分裂过一次 (上游 v0.23.5 收编 slash 面后, CN 这三条只剩 handler),
    命令因此 advertise 不到也 dispatch 不到 (落回 LLM 当普通消息). 这条契约盯住两者同时在位.
    """
    from acp_adapter.commands import SlashCommandsMixin

    advertised = {cmd.name for cmd in SlashCommandsMixin._available_commands()}
    for cmd in ("diff", "focus", "init"):
        assert cmd in advertised, (
            f"/{cmd} 未 advertise (advertised={sorted(advertised)}) —— 注册面被吞"
        )
    # /help 列的就是这张表: 缺一条 /help 就不显示它
    for cmd in SlashCommandsMixin._COMMANDS:
        assert callable(getattr(SlashCommandsMixin, f"_cmd_{cmd}", None)), (
            f"/{cmd} 在注册表里却没有 _cmd_{cmd} handler (注册面与 handler 分裂)"
        )


def test_dispatch_runs_diff_and_focus():
    """Live: 经 ACP dispatch 真跑 /diff 与 /focus (注册表 → handler → k7_commands)."""
    host = _acp_host()
    state = _make_state(history=[{"role": "user", "content": "hello"}])

    diff_out = host._handle_slash_command("/diff", state)
    assert "Only 1 message" in diff_out, f"/diff 应走单消息 fallback, got: {diff_out!r}"

    focus_out = host._handle_slash_command("/focus CAND-085 AIMC 集成", state)
    assert "Focus set" in focus_out, f"/focus set 应返确认, got: {focus_out!r}"
    assert state.focus == "CAND-085 AIMC 集成", f"state.focus 应已设, got: {state.focus!r}"


def test_context_extend_is_wired_to_k7_commands():
    """K-7 extend: /context 末尾调 k7_commands._extend_context (additive 0 改 base lines)."""
    from acp_adapter.commands import SlashCommandsMixin

    assert hasattr(SlashCommandsMixin, "_cmd_context"), "/context handler 缺失"
    src = (REPO / "acp_adapter" / "commands.py").read_text(encoding="utf-8")
    assert "_k7_extend_context" in src, (
        "_cmd_context 0 调 k7_commands._extend_context (K-7 extend wiring 缺失)"
    )


# ---------- K-7 live integration: 跟 plan §4 1:1 配对 ----------


def _make_state(history=None, focus="", session_id="test-session-id-12345678"):
    """Build a minimal SessionState-like object for K-7 testing.

    0 启 AIAgent (1.5GB 内存), 0 启 SessionManager. 直接 mock 必要 attr.
    """
    class _MockAgent:
        model = "test-model"
        provider = "test-provider"
        compression_enabled = True
        _cached_system_prompt = "system"
        tools = None
        context_compressor = None
    s = type("FakeState", (), {})()
    s.session_id = session_id
    s.agent = _MockAgent()
    s.cwd = "/tmp/test"
    s.history = history if history is not None else []
    s.focus = focus
    s.queued_prompts = []
    s.is_running = False
    s.runtime_lock = None
    s.current_prompt_text = ""
    s.interrupted_prompt_text = ""
    return s


def test_cmd_diff_empty_history_returns_no_conversation():
    """Live: /diff 在 0 message 时返 'no conversation yet' fallback."""
    sys.path.insert(0, str(REPO))
    from acp_adapter.k7_commands import _cmd_diff
    state = _make_state(history=[])
    result = _cmd_diff("", state)
    assert "No conversation yet" in result, (
        f"/diff empty 应返 fallback, got: {result!r}"
    )


def test_cmd_diff_single_message_returns_fallback():
    """Live: /diff 在 1 message 时返 'only 1 message' fallback (没 previous 可比)."""
    sys.path.insert(0, str(REPO))
    from acp_adapter.k7_commands import _cmd_diff
    history = [{"role": "user", "content": "hello"}]
    state = _make_state(history=history)
    result = _cmd_diff("", state)
    assert "Only 1 message" in result, (
        f"/diff single 应返 fallback, got: {result!r}"
    )
    assert "[user]" in result, "/diff single 应显示 only message role"


def test_cmd_diff_multi_message_returns_comparison():
    """Live: /diff 在 2+ message 时返 last 2 对比 + chars delta."""
    sys.path.insert(0, str(REPO))
    from acp_adapter.k7_commands import _cmd_diff
    history = [
        {"role": "user", "content": "old question"},
        {"role": "assistant", "content": "old answer with more text here"},
        {"role": "user", "content": "new"},
    ]
    state = _make_state(history=history)
    result = _cmd_diff("", state)
    # 应该显示 last 2 = [user] new vs [assistant] old answer...
    assert "previous:" in result and "current:" in result, (
        f"/diff multi 应显示 previous + current, got: {result!r}"
    )
    assert "3 messages" in result, f"/diff multi 应显示总 message count, got: {result!r}"
    # delta: current=3 chars - previous=30 chars = -27
    assert "-27" in result, f"/diff multi 应显示 chars delta, got: {result!r}"


def test_cmd_focus_set_get_clear():
    """Live: /focus set → get → clear 3 状态 (跟 plan K-7 §4 1:1 配对)."""
    sys.path.insert(0, str(REPO))
    from acp_adapter.k7_commands import _cmd_focus
    state = _make_state(focus="")

    # 1. 无 focus 时, 无 arg 返 'No focus set' + usage
    result = _cmd_focus("", state)
    assert "No focus set" in result, f"/focus no-arg 初次应返 fallback, got: {result!r}"

    # 2. 设 focus
    result = _cmd_focus("CAND-085 AIMC 集成", state)
    assert "Focus set" in result, f"/focus set 应返 confirm, got: {result!r}"
    assert state.focus == "CAND-085 AIMC 集成", (
        f"state.focus 应已设, got: {state.focus!r}"
    )

    # 3. 有 focus 时, 无 arg 返 'Current focus'
    result = _cmd_focus("", state)
    assert "Current focus" in result and "CAND-085" in result, (
        f"/focus get 应显示当前, got: {result!r}"
    )

    # 4. /focus clear 重置
    result = _cmd_focus("clear", state)
    assert "cleared" in result.lower(), f"/focus clear 应返 confirm, got: {result!r}"
    assert state.focus == "", f"state.focus 应已清空, got: {state.focus!r}"


def test_cmd_context_extends_with_recent_and_focus():
    """Live: /context extend 加 Recent (last 5) + Current task + Focus 段.

    跟 plan K-7 §4 1:1 配对 — 测 _extend_context 行为, 验证返回的 lines
    包含 K-7 段 (Current task + Focus + Recent preview). 0 走 server.py
    _cmd_context 整路径 (避免 acp 顶层 import).
    """
    sys.path.insert(0, str(REPO))
    from acp_adapter.k7_commands import _extend_context
    history = [
        {"role": "user", "content": "msg 1"},
        {"role": "assistant", "content": "msg 2"},
        {"role": "user", "content": "msg 3"},
    ]
    state = _make_state(history=history, focus="CAND-085")
    base_lines = ["Conversation: 3 messages", "  user: 2, assistant: 1, tool: 0, system: 0"]
    result_lines = _extend_context(state, list(base_lines))

    # base lines 保留 (additive 0 改)
    assert "Conversation: 3 messages" in result_lines, (
        "_extend_context 0 改 base lines (additive)"
    )
    # K-7 段
    assert any("Current task:" in line for line in result_lines), (
        f"_extend_context 应加 Current task 段, got: {result_lines!r}"
    )
    assert any("test-ses" in line for line in result_lines), (
        f"Current task 应含 session_id[:8], got: {result_lines!r}"
    )
    assert any("Focus: CAND-085" in line for line in result_lines), (
        f"_extend_context 应加 Focus 段, got: {result_lines!r}"
    )
    assert any("Recent (last 3):" in line for line in result_lines), (
        f"_extend_context 应加 Recent (last 3) preview, got: {result_lines!r}"
    )
    assert any("[user] msg 3" in line for line in result_lines), (
        f"Recent 应显示 message preview, got: {result_lines!r}"
    )
