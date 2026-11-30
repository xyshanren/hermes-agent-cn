"""CN 防再裁护栏：五大 CN 平台插件 + Platform 枚举 + pyproject extras 必须存在（K-74）.

上游 v0.23.3+ 把 feishu/qqbot/weixin/wecom/dingtalk 整目录移出 core 到 Hermes Labs
插件，并删除 `gateway/config.py` 的 DINGTALK/FEISHU/WECOM/WECOM_CALLBACK/WEIXIN/QQBOT
枚举成员（left-core 外移）——与 K-72 a2a 连带误裁同机制：merge 默认执行上游删除，
CN 主载具必须显式保护面（拍板 K-74「五平台保 CN 版 + cherry-pick 上游删除前改进」，
docs/upstream-decisions.md 2026-11-30 拍板段；执行计划 archive/2026-11-30/merge-plan-v8）。

规则：下次 base bump 若目录 / 枚举 / extras 再丢 → 本测试红 → 显式决策
（恢复 or 正式裁掉），不许静默丢失。
"""

from __future__ import annotations

import tomllib
from pathlib import Path
from typing import Any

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


class _RecordingCtx:
    """Captures ``ctx.register_platform(**kwargs)`` so registrations are asserted behaviorally."""

    def __init__(self) -> None:
        self.platforms: dict[str, dict[str, Any]] = {}

    def register_platform(self, **kwargs: Any) -> None:
        self.platforms[kwargs["name"]] = kwargs


def test_cn_platform_transport_traits_declared():
    """五平台注册声明 transport traits（K-74 共享面适配，阶段 0.5）.

    上游 v0.23.2+ 把 reply-anchor / opus-voice / port-binding 改为读
    ``platform_registry.registered_trait``，并把 feishu 从 OPUS_VOICE_PLATFORMS /
    PORT_BINDING_PLATFORM_VALUES 核心集剔除（wecom_callback 同）——插件不声明即
    静默失效（回复锚点丢失 / 语音气泡变 MP3 / 端口绑定不被识别）。CN 声明值来自
    CN 当前实现事实（base.py 锚点硬编码、tts OPUS 集、config 端口表）：
    feishu 锚定回复 + Ogg/Opus + 仅 webhook 模式绑端口；wecom_callback 恒绑
    8645（WECOM_CALLBACK_PORT）；weixin/dingtalk/qqbot 用默认（不锚、MP3、
    不绑端口）。每份 kwargs 再过一遍 ``PlatformEntry`` 构造，trait 名拼错即
    TypeError（注册链会以同样方式拒绝）。
    """
    import importlib

    from gateway.platform_registry import PlatformEntry

    ctx = _RecordingCtx()
    for name in _CN_PLATFORM_DIRS:
        importlib.import_module(f"plugins.platforms.{name}").register(ctx)

    for name in _CN_PLATFORM_DIRS:
        PlatformEntry(**ctx.platforms[name])  # unknown trait key would raise TypeError

    feishu = ctx.platforms["feishu"]
    assert feishu["thread_reply_anchor"] is True, "feishu 锚定回复（base.py 硬编码事实）"
    assert feishu["opus_voice"] is True, "feishu 语音气泡需 Ogg/Opus（上游已剔核心集）"
    binds = feishu["binds_port_fn"]
    assert callable(binds) and binds({}) is False and binds({"connection_mode": "webhook"}) is True, (
        "feishu 仅 webhook 模式绑端口（PORT_BINDING_CONDITIONAL_MODES 事实）"
    )

    assert ctx.platforms["wecom_callback"]["listen_port"] == ("port", 8645), (
        "wecom_callback 恒绑端口（WECOM_CALLBACK_PORT 默认 8645）"
    )

    for name in ("weixin", "dingtalk", "qqbot"):
        entry = ctx.platforms[name]
        # Defaults（未声明的键不在 kwargs 里）：不锚、MP3、不绑端口。
        assert entry.get("thread_reply_anchor", False) is False and entry.get("opus_voice", False) is False, name
        assert entry.get("binds_port_fn") is None and not entry.get("listen_port", ()), name