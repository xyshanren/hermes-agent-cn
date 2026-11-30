"""CN 防再裁护栏：五大 CN 平台插件 + Platform 枚举 + pyproject extras 必须存在（K-74）.

上游 v0.23.3+ 把 feishu/qqbot/weixin/wecom/dingtalk 整目录移出 core 到 Hermes Labs
插件，并删除 `gateway/config.py` 的 DINGTALK/FEISHU/WECOM/WECOM_CALLBACK/WEIXIN/QQBOT
枚举成员（left-core 外移）——与 K-72 a2a 连带误裁同机制：merge 默认执行上游删除，
CN 主载具必须显式保护面（拍板 K-74「五平台保 CN 版 + cherry-pick 上游删除前改进」，
docs/upstream-decisions.md 2026-11-30 拍板段；执行计划 archive/2026-11-30/merge-plan-v8）。

规则：下次 base bump 若目录 / 枚举 / extras 再丢 → 本测试红 → 显式决策
（恢复 or 正式裁掉），不许静默丢失。

traits 护栏（thread_reply_anchor / opus_voice / binds_port_fn / listen_port）依赖上游
platform_registry traits 机制先行移植（共享面适配，阶段 0.5；CN 当前 base.py 尚无该
机制），随适配一并补入本文件的 register 断言。
"""

from __future__ import annotations

import tomllib
from pathlib import Path

_CN_PLATFORM_DIRS = ("weixin", "wecom", "feishu", "dingtalk", "qqbot")
_CN_ENUM_MEMBERS = ("DINGTALK", "FEISHU", "WECOM", "WECOM_CALLBACK", "WEIXIN", "QQBOT")
_CN_EXTRAS = ("wecom", "dingtalk", "feishu")  # 上游已删 wecom/dingtalk extra，CN 续命
_ROOT = Path(__file__).resolve().parents[2]


def test_cn_platform_directories_present():
    """五平台目录存在（防 left-core 外移的目录级删除连带裁掉 CN 主载具）."""
    missing = []
    for name in _CN_PLATFORM_DIRS:
        plat_dir = _ROOT / "plugins" / "platforms" / name
        if not (plat_dir.is_dir() and (plat_dir / "__init__.py").is_file()):
            missing.append(name)
    assert not missing, (
        "plugins/platforms/ 缺失：{}。base bump 的目录级裁剪可能又把它连带裁掉（K-40 "
        "yuanbao / K-72 a2a 同机制）。请按 K-74 显式决策恢复或正式裁掉，不许静默丢失。"
    ).format(", ".join(missing))


def test_cn_platform_register_entries():
    """五平台可 import 且暴露 register 入口（恢复即自愈 adapter 接线的充分条件）."""
    import importlib

    for name in _CN_PLATFORM_DIRS:
        module = importlib.import_module(f"plugins.platforms.{name}")
        assert callable(getattr(module, "register", None)), (
            f"plugins/platforms/{name}/ 的 register 入口缺失或不可调用。"
        )


def test_platform_enum_members_present():
    """Platform 枚举六成员存在（上游 gateway/config.py 已清零，merge 后补回）."""
    from gateway.config import Platform

    missing = [m for m in _CN_ENUM_MEMBERS if not hasattr(Platform, m)]
    assert not missing, (
        "Platform 枚举缺失：{}。上游 left-core 外移已删除这些成员，merge 默认会执行"
        "删除——请按 K-74 补回。"
    ).format(", ".join(missing))


def test_platform_extras_retained():
    """pyproject optional-dependencies 保留五平台 extras（上游已删 wecom/dingtalk）."""
    pyproject = tomllib.loads((_ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    extras = pyproject.get("project", {}).get("optional-dependencies", {})
    missing = [e for e in _CN_EXTRAS if e not in extras]
    assert not missing, (
        "pyproject optional-dependencies 缺失 extras：{}。上游已删 wecom/dingtalk extra"
        "（feishu 同风险），CN 续命——merge 后必须仍在（清华重锁时一并核销）。"
    ).format(", ".join(missing))