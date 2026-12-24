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


# ---- 2026-12-21 v1.1.0 bump 阶段 0.1 扩面（K-84 / D-03 / D-13）--------------------
# 上游 v0.23.6 的 left-core 外移对五平台是**静默删除**：hermes_cli/dingtalk_auth.py 与
# 40 个 CN 平台测试文件上游删且 CN 未改（无冲突）——merge 会直接删掉，护栏必须钉住。
# left_core_migration 拆包后上游又新增五平台迁移行（会自动给存量 home 装 catalog 版）。
# CN 的 yuanbao 行**刻意保留**（CN 现有 tests/hermes_cli/test_left_core_yuanbao.py 为其
# 契约，K-40），故不在禁用集里。

_CN_FORBIDDEN_LEFT_CORE_PLATFORMS = frozenset({"weixin", "wecom", "feishu", "dingtalk", "qqbot", "onebot"})


def test_dingtalk_auth_module_present():
    """hermes_cli/dingtalk_auth.py 在位且可 import（CN dingtalk adapter:791 的 import 点）."""
    path = _ROOT / "hermes_cli" / "dingtalk_auth.py"
    assert path.is_file(), (
        "hermes_cli/dingtalk_auth.py 缺失——上游 left-core 外移把它连带删了（CN dingtalk "
        "adapter 仍 import dingtalk_qr_auth）。请按 D-03 从 v1.1.0 之前的树恢复。"
    )
    from hermes_cli.dingtalk_auth import dingtalk_qr_auth

    assert callable(dingtalk_qr_auth)


def test_cn_platform_behavior_tests_present():
    """五平台 CN 测试套件在位（上游 left-core 静默删掉 40 个 CN 平台测试文件）."""
    gateway_tests = _ROOT / "tests" / "gateway"
    missing = [name for name in _CN_PLATFORM_DIRS if not any(gateway_tests.glob(f"test_{name}*.py"))]
    if not (gateway_tests / "feishu_helpers.py").is_file():
        missing.append("tests/gateway/feishu_helpers.py")
    if not (_ROOT / "tests" / "hermes_cli" / "test_dingtalk_auth.py").is_file():
        missing.append("tests/hermes_cli/test_dingtalk_auth.py")
    assert not missing, (
        "CN 平台测试缺失：{}。上游 left-core 外移把五平台测试一起删了（CN 未改 ⇒ merge "
        "静默删除）——请按 D-03 从 v1.1.0 之前的树恢复。"
    ).format(", ".join(missing))


def test_left_core_migration_skips_bundled_cn_platforms():
    """left_core_migration 不得含 CN 内置平台的迁移行（上游拆包后新增五平台行，D-03）."""
    from hermes_cli.left_core_migration import LEFT_CORE

    bad = sorted(
        {
            getattr(feature, "platform", "")
            for feature in LEFT_CORE
            if getattr(feature, "platform", "") in _CN_FORBIDDEN_LEFT_CORE_PLATFORMS
        }
    )
    assert not bad, (
        "left_core_migration.LEFT_CORE 含 CN 内置平台迁移行：{} —— 存量 home 会被自动"
        "安装 catalog 版插件（CN 平台是 bundled 的）。请按 D-03 在合并上游包时剔除这些行。"
    ).format(", ".join(bad))


def test_cn_platform_display_tier_declared():
    """五平台注册声明 display_tier（K-83 档位守卫；上游插件文件保留声明，merge 后不得丢）."""
    import importlib

    ctx = _RecordingCtx()
    for name in _CN_PLATFORM_DIRS:
        importlib.import_module(f"plugins.platforms.{name}").register(ctx)
    missing = [name for name in _CN_PLATFORM_DIRS if not ctx.platforms[name].get("display_tier")]
    assert not missing, f"五平台 display_tier 未声明：{', '.join(missing)}（K-83 / test_display_config 守卫）"


def test_cn_approval_shape_tests_present():
    """审批 shape 指纹测试在位（11ff07345b 资产；D-05 重放进 approval/gate.py 后仍须在）."""
    missing = [
        rel
        for rel in (
            "tests/tools/test_approval_session_shape.py",
            "tests/tools/test_approval_find_family_samples.py",
        )
        if not (_ROOT / rel).is_file()
    ]
    assert not missing, f"CN 审批 shape 测试缺失：{', '.join(missing)}（11ff07345b / D-05）"


def test_cn_release_tag_parsing_accepts_v1_line():
    """CN 发版 tag 解析兼容 v1.x 线（K-84：v1.1.0+cn.1 必须可识别且胜过纯 core 版本）."""
    from hermes_cli.version_info import _CN_TAG_RE, _release_sort_key

    assert _CN_TAG_RE.fullmatch("v1.1.0+cn.1") is not None
    assert _release_sort_key("1.1.0+cn.1") > _release_sort_key("1.0.8")
    assert _release_sort_key("1.0.8+cn.1") > _release_sort_key("1.0.8")