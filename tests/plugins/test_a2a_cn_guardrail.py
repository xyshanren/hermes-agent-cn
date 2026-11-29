"""CN 防再裁护栏：A2A 平台插件必须存在（9ad817e7a6 连带误裁修正，K-72）.

a2a 是 agent-to-agent 本地 JSON-RPC 协议（HTTP，纯 stdlib，零海外 SaaS 依赖），
**不是消息载具**——不在"只留 CN 六个载具"减法规则对象内；9ad817e7a6 把它和 22 个
海外载具同一批 `git rm -r` 是连带误裁（豁免注记见 docs/cn-divergences.md 平台清单段）。

规则：下次 base bump 若目录再丢 → 本测试红 → 显式决策（恢复 or 正式裁掉），
不许静默丢失。恢复后 peer.py 5 工具 lazy-import 路径自动复活
（agent/peer.py register_peer_tools guard），无需额外接线。
"""

from __future__ import annotations

from pathlib import Path

import pytest

_A2A_DIR = Path(__file__).resolve().parents[2] / "plugins" / "platforms" / "a2a"


def test_a2a_plugin_directory_present():
    """A2A 插件目录存在（防 base bump 连带再裁）."""
    assert _A2A_DIR.is_dir(), (
        "plugins/platforms/a2a/ 缺失：base bump 的目录级裁剪可能又把它连带裁掉。"
        "a2a 是本地 agent-to-agent 协议非消息载具（豁免注记 docs/cn-divergences.md），"
        "请显式决策恢复或正式裁掉。"
    )
    assert all((_A2A_DIR / name).is_file() for name in
               ("__init__.py", "adapter.py", "protocol.py", "security.py", "tools.py"))


def test_a2a_plugin_registers():
    """A2A 插件可 import 且暴露 register 入口（恢复即自愈 peer guard 的充分条件）."""
    import plugins.platforms.a2a as a2a

    assert callable(getattr(a2a, "register", None))
    assert a2a.check_requirements() is True