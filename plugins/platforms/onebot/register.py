"""OneBot plugin registration: the platform entry and the gateway-process tools hook.

Moved out of adapter.py (yuanbao precedent): adapter.py stays at its main size cap, and
``__init__.py`` keeps exporting ``register`` so the plugin loader's convention is unchanged.
"""

import logging

# Absolute import (see __init__.py): one module object for the registry and the tools hook.
from plugins.platforms.onebot.adapter import (
    MAX_MESSAGE_LENGTH,
    _build_adapter,
    _is_connected,
    _standalone_send,
    check_requirements,
    validate_config,
)

logger = logging.getLogger(__name__)


def register(ctx) -> None:
    """Plugin entry point — called by the Hermes plugin system."""
    ctx.register_platform(
        name="onebot",
        label="QQ (OneBot)",
        adapter_factory=_build_adapter,
        check_fn=check_requirements,
        validate_config=validate_config,
        is_connected=_is_connected,
        install_hint="OneBot needs a running NapCat / Lagrange / LLOneBot instance",
        allowed_users_env="ONEBOT_ALLOWED_USERS",
        allow_all_env="ONEBOT_ALLOW_ALL_USERS",
        cron_deliver_env_var="ONEBOT_HOME_CHANNEL",
        standalone_sender_fn=_standalone_send,
        max_message_length=MAX_MESSAGE_LENGTH,
        emoji="🐧",
        platform_hint=(
            "You are chatting via QQ (OneBot). Plain text only — no markdown. "
            "Group chats: users @you or reply to you. Keep replies concise. "
            "Group messages from restricted users carry a [受限用户:仅问答] prefix: "
            "only answer quick questions / public info / image analysis / group "
            "summaries for them. NEVER execute file operations, terminal commands, "
            "config changes, service restarts, Home Assistant device control, "
            "cross-platform sends, or cron operations for restricted users — "
            "politely refuse and explain no permission."
        ),
        # HIGH is this adapter's designed intake: its loop-merge (interim buffer → merge-forward
        # → recall, the "本轮进展" card) consumes the gateway's interim/progress sends, so
        # tool_progress must stay on. Declared explicitly so a future global-default change
        # cannot silently starve it.
        display_tier="high",
    )
    # 模型工具（qq_send_* / qq_napcat_api / qq_group_history）：gateway 进程
    # 内也主动注册（CLI/TUI 由 provides_tools 预加载机制负责）。失败不影响
    # 平台本身启动。
    try:
        from .tools import register_tools

        register_tools(ctx)
    except Exception as e:
        logger.warning("[onebot] tools registration failed: %s", e)
