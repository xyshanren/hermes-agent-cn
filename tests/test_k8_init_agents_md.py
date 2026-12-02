"""Tests for K-8 (Phase 4 v0.20.0 borrow): /init slash command + AGENTS.md template.

跟 Phase 4 K-8 sprint plan §6 1:1 配对:
- acp_adapter/init_command.py (3 functions: scan_cwd / render_agents_md / init_agents_md)
- /init 在 ACP 命令注册表里 (advertise + dispatch), handler 在 acp_adapter/commands.py
- 现有 AGENTS.md 不覆盖 (force=False default, 跟 plan K-8 "additive 0 改" 1:1 配对)

上游 v0.23.5 把 ACP slash 面收进 acp_adapter/commands.py 的 _COMMANDS 单表
(dispatch = getattr(self, f"_cmd_{cmd}")), 于是 "注册表有 /init" 与 "handler 在位" 成了两件
必须同时成立的事: CN 的 /init 曾只剩 handler, 注册面被吞 —— 命令 advertise 不到也 dispatch
不到 (落回 LLM 当普通消息). 本文件改为行为契约 (注册表 ↔ handler 一致性 + 真跑 dispatch),
不再读源码断言 (tests/AGENTS.md 禁 source-reading test).
"""

import re
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent


# ---------- K-8 main change: 行为契约 ----------


def _acp_host():
    """A minimal ACP slash-command host: the mixin needs only its own dispatch surface."""
    from acp_adapter.commands import SlashCommandsMixin

    class _Host(SlashCommandsMixin):
        def __init__(self):
            self._conn = None

    return _Host()


def _acp_state(cwd):
    """A minimal SessionState-like object (0 AIAgent, 0 SessionManager)."""
    import threading
    from types import SimpleNamespace

    return SimpleNamespace(
        session_id="test-session-id-12345678",
        cwd=str(cwd),
        agent=None,
        history=[],
        focus="",
        queued_prompts=[],
        is_running=False,
        runtime_lock=threading.Lock(),
        command_op=None,
        current_prompt_text="",
        interrupted_prompt_text="",
    )


def test_init_command_module_exists():
    """K-8 main file: acp_adapter/init_command.py 存在, 3 函数在位."""
    from acp_adapter import init_command

    for fn in ("scan_cwd", "render_agents_md", "init_agents_md"):
        assert callable(getattr(init_command, fn, None)), (
            f"function {fn} missing in init_command.py"
        )


def test_init_is_advertised_and_every_command_has_a_handler():
    """K-8 advertised: /init 在 ACP 命令注册表里, 且注册表每条命令都有 handler.

    这条契约盯住 "注册面与 handler 同时在位": 上游 v0.23.5 收编 slash 面后, CN 的 /init
    只剩 handler, 命令 advertise 不到也 dispatch 不到 (落回 LLM 当普通消息) —— 静态读源码
    的老断言盯不住这类分裂, 行为契约才盯得住.
    """
    from acp_adapter.commands import SlashCommandsMixin

    advertised = {cmd.name for cmd in SlashCommandsMixin._available_commands()}
    assert "init" in advertised, (
        f"/init 未 advertise (advertised={sorted(advertised)}) —— 注册面被吞"
    )
    for cmd in SlashCommandsMixin._COMMANDS:
        assert callable(getattr(SlashCommandsMixin, f"_cmd_{cmd}", None)), (
            f"/{cmd} 在注册表里却没有 _cmd_{cmd} handler (注册面与 handler 分裂)"
        )


def test_init_dispatch_creates_agents_md(tmp_path):
    """Live: 经 ACP dispatch 真跑 /init, 在 cwd 生成 AGENTS.md.

    走完整 dispatch 路径 (注册表 → handler → init_command); SessionState.cwd 是 str 这一
    现实约束也在这里被覆盖: handler 必须自己转 Path.
    """
    (tmp_path / "README.md").write_text("# Dispatch Project\n", encoding="utf-8")
    host = _acp_host()
    state = _acp_state(tmp_path)

    out = host._handle_slash_command("/init", state)

    assert "created" in out.lower(), f"/init 应返创建确认, got: {out!r}"
    assert (tmp_path / "AGENTS.md").exists(), "/init dispatch 后 cwd 应有 AGENTS.md"


def test_init_dispatch_refuses_to_overwrite_without_force(tmp_path):
    """Live: /init 遇现有 AGENTS.md 默认不覆盖 (跟 plan K-8 'additive 0 改' 1:1 配对)."""
    existing = tmp_path / "AGENTS.md"
    existing.write_text("# EXISTING", encoding="utf-8")
    host = _acp_host()
    state = _acp_state(tmp_path)

    out = host._handle_slash_command("/init", state)

    assert "already exists" in out.lower(), f"/init 应提示已存在, got: {out!r}"
    assert existing.read_text(encoding="utf-8") == "# EXISTING", "/init 0 覆盖现有 AGENTS.md"


# ---------- K-8 live integration: 跟 plan §6 1:1 配对 ----------


def test_scan_cwd_extracts_readme_and_pyproject(tmp_path):
    """Live: scan_cwd 读 README.md + pyproject.toml + ls top-level (跟 plan K-8 §6 1:1 配对)."""
    from acp_adapter.init_command import scan_cwd

    # setup fixture
    (tmp_path / "README.md").write_text("# My Project\n\nA test project.\n", encoding="utf-8")
    (tmp_path / "pyproject.toml").write_text('[project]\nname = "test"\n', encoding="utf-8")
    (tmp_path / "src").mkdir()
    (tmp_path / "tests").mkdir()

    info = scan_cwd(tmp_path)

    assert info["project_name"] == tmp_path.name
    assert "My Project" in info["readme_excerpt"]
    assert 'pyproject.toml' in info["pyproject_excerpt"]
    # 最多 10 entries, 0 hidden (.pytest_cache 之类)
    assert all(not s.startswith(".") for s in info["structure"])


def test_init_agents_md_creates_new_file(tmp_path):
    """Live: init_agents_md 在空 cwd 生成新 AGENTS.md (跟 plan K-8 §6 1:1 配对)."""
    from acp_adapter.init_command import init_agents_md

    (tmp_path / "README.md").write_text("# Test", encoding="utf-8")

    agents_path, created = init_agents_md(tmp_path)

    assert created is True, "init_agents_md should create new file"
    assert agents_path.exists(), f"{agents_path} should exist after init"
    content = agents_path.read_text(encoding="utf-8")
    assert "Test" in content, "AGENTS.md should include README excerpt"
    assert tmp_path.name in content, "AGENTS.md should include project name"


def test_init_agents_md_does_not_overwrite_existing(tmp_path):
    """Live: init_agents_md 默认 0 覆盖现有 AGENTS.md (跟 plan K-8 'additive 0 改' 1:1 配对)."""
    from acp_adapter.init_command import init_agents_md

    existing = tmp_path / "AGENTS.md"
    existing.write_text("# EXISTING CONTENT, do not overwrite", encoding="utf-8")

    _agents_path, created = init_agents_md(tmp_path)

    assert created is False, "init_agents_md should NOT overwrite by default"
    assert existing.read_text(encoding="utf-8") == "# EXISTING CONTENT, do not overwrite", (
        "K-8 错: 现有 AGENTS.md 被覆盖 (跟 plan K-8 'additive 0 改' 1:1 配对 should preserve)"
    )


def test_init_agents_md_force_overwrites_existing(tmp_path):
    """Live: init_agents_md force=True 覆盖现有 AGENTS.md (跟 K-8 _cmd_init --force 1:1 配对)."""
    from acp_adapter.init_command import init_agents_md

    existing = tmp_path / "AGENTS.md"
    existing.write_text("# OLD CONTENT", encoding="utf-8")
    (tmp_path / "README.md").write_text("# New Project", encoding="utf-8")

    agents_path, created = init_agents_md(tmp_path, force=True)

    assert created is True, "init_agents_md with force=True should overwrite"
    content = agents_path.read_text(encoding="utf-8")
    assert "New Project" in content, "AGENTS.md should include new README"
    assert "OLD CONTENT" not in content, "AGENTS.md should NOT contain old content"
