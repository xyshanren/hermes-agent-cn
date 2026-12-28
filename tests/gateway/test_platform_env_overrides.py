"""Invariants for the env -> GatewayConfig bridge that platform plugins declare on their
``PlatformEntry`` (``env_overrides`` / ``env_enable_credentials``, applied by
``gateway.config_env._apply_env_overrides``)."""

from gateway.config import Platform
from gateway.platform_registry import platform_registry

# Core-only platforms keep their env rows in gateway/config_env.py.
_CORE_ONLY = {"local", "api_server", "webhook", "msgraph_webhook", "relay"}


def _entries():
    from hermes_cli.plugins import discover_plugins
    discover_plugins()
    return platform_registry.all_entries()


def test_env_override_secrets_stay_in_terminal_secret_blocklist():
    """The terminal tool's adapter-secret blocklist is built at import time and cannot load adapters,
    so every secret a plugin's env rows read must already be declared where that policy looks."""
    from hermes_cli.config import PLATFORM_SECRET_ENV_SUFFIXES
    from hermes_cli.profile_channels import config_env_table_keys
    from terminal_backends.local_env_policy import _ADAPTER_SECRET_ENV

    secrets = {name.upper() for name in config_env_table_keys(_entries())
               if name.upper().endswith(PLATFORM_SECRET_ENV_SUFFIXES)}
    assert "FEISHU_APP_SECRET" in secrets  # the rows were actually read
    assert sorted(secrets - _ADAPTER_SECRET_ENV) == []
