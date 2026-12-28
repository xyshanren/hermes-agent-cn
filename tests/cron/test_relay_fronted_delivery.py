"""Cron delivery for relay-fronted logical platforms.

Bug report: a deployment where Feishu is fronted by the relay connector
(``GATEWAY_RELAY_PLATFORMS=feishu``) could not use ``deliver='feishu'``:

1. Resolution read ONLY the legacy ``FEISHU_HOME_CHANNEL`` env mirror, never
   the canonical ``platforms.feishu.home_channel`` block that ``/sethome``
   persists to config.yaml — so the target silently resolved to nothing and
   the job fell back to local-only.
2. Even with a resolved target, the delivery loop's native
   ``pconfig.enabled`` gate rejected the platform ("not configured/enabled")
   although ``resolve_delivery_transport`` had already produced a live relay
   transport that fronts it — a relay-fronted logical platform is
   deliberately NOT natively enabled (its credential lives in the connector).
"""

import asyncio
from concurrent.futures import Future
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from cron import scheduler as sched
from cron.scheduler import _deliver_result, _resolve_delivery_targets
from cron.scheduler_delivery import _get_home_target_chat_id, _get_home_target_thread_id
from gateway.config import HomeChannel, Platform


def _gateway_config_with_home(platform=Platform.FEISHU, chat_id="1517373704248758474",
                              thread_id=None):
    """A gateway config whose ONLY home-channel source is config.yaml."""
    home = HomeChannel(platform=platform, chat_id=chat_id, name="Home",
                      thread_id=thread_id)
    config = MagicMock()
    config.platforms = {}
    config.get_home_channel = lambda p: home if p == platform else None
    return config


def _clear_home_env(monkeypatch):
    for var in ("FEISHU_HOME_CHANNEL", "FEISHU_HOME_CHANNEL_THREAD_ID"):
        monkeypatch.delenv(var, raising=False)


# ---------------------------------------------------------------------------
# Resolution: config.yaml home_channel fallback
# ---------------------------------------------------------------------------

class TestConfigHomeChannelFallback:

    def test_env_mirror_still_wins_over_config(self, monkeypatch):
        """Operator env override keeps precedence over the config block."""
        monkeypatch.setenv("FEISHU_HOME_CHANNEL", "999")
        with patch("gateway.config.load_gateway_config",
                   return_value=_gateway_config_with_home()):
            assert _get_home_target_chat_id("feishu") == "999"

    def test_thread_id_falls_back_to_config_home_channel(self, monkeypatch):
        _clear_home_env(monkeypatch)
        with patch("gateway.config.load_gateway_config",
                   return_value=_gateway_config_with_home(thread_id="777")):
            assert _get_home_target_thread_id("feishu") == "777"

    def test_config_thread_not_used_when_chat_came_from_env(self, monkeypatch):
        """Thread affinity: a config thread_id must not be grafted onto an
        env-provided chat id (they may point at different conversations)."""
        monkeypatch.setenv("FEISHU_HOME_CHANNEL", "999")
        monkeypatch.delenv("FEISHU_HOME_CHANNEL_THREAD_ID", raising=False)
        with patch("gateway.config.load_gateway_config",
                   return_value=_gateway_config_with_home(thread_id="777")):
            assert _get_home_target_thread_id("feishu") is None

    def test_no_source_returns_empty(self, monkeypatch):
        _clear_home_env(monkeypatch)
        config = MagicMock()
        config.platforms = {}
        config.get_home_channel = lambda p: None
        with patch("gateway.config.load_gateway_config", return_value=config):
            assert _get_home_target_chat_id("feishu") == ""

    def test_config_load_failure_fails_safe(self, monkeypatch):
        _clear_home_env(monkeypatch)
        with patch("gateway.config.load_gateway_config",
                   side_effect=RuntimeError("boom")):
            assert _get_home_target_chat_id("feishu") == ""

    def test_deliver_feishu_resolves_via_config_home(self, monkeypatch):
        """End to end: deliver='feishu' on a job with no origin resolves a
        concrete target from the config.yaml home_channel alone."""
        _clear_home_env(monkeypatch)
        job = {"id": "j1", "deliver": "feishu"}
        with patch("gateway.config.load_gateway_config",
                   return_value=_gateway_config_with_home()):
            targets = _resolve_delivery_targets(job)
        assert targets == [{
            "platform": "feishu",
            "chat_id": "1517373704248758474",
            "thread_id": None,
            "_resolved_from": "home",
        }]
