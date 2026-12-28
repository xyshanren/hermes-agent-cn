"""Successful complete YAML loads retract only their unchanged, bridge-owned leftovers."""
import os

import pytest

from hermes_yaml import YAMLError

from gateway.config_loader import load_yaml_layer
from gateway.platforms._shared import bridged_env_digest, bridged_env_marker


_NAMES = ("DINGTALK_REQUIRE_MENTION", "DINGTALK_ALLOWED_USERS")


@pytest.fixture(autouse=True)
def clean_bridge(monkeypatch):
    from hermes_cli import env_loader

    monkeypatch.setattr(env_loader, "_LOADED_DOTENV_KEYS", set())
    monkeypatch.setattr(env_loader, "_MANAGED_DOTENV_KEYS", set())
    for name in _NAMES:
        for key in (name, bridged_env_marker(name)):
            monkeypatch.setenv(key, "")
            monkeypatch.delenv(key)


def _load(home, text):
    (home / "config.yaml").write_text(text, encoding="utf-8")
    data = {}
    load_yaml_layer(home, data)
    return data


@pytest.mark.parametrize("replacement", [
    "dingtalk:\n  allowed_users: ['111']\n",  # one key removed
    "display:\n  tool_preview_length: 100\n",  # whole platform removed
    "{}\n",  # empty mapping
    "",  # empty file
])
def test_removed_yaml_keys_retract_only_their_own_previous_values(tmp_path, replacement):
    _load(tmp_path, "dingtalk:\n  require_mention: false\n  allowed_users: ['111']\n")
    assert os.environ["DINGTALK_REQUIRE_MENTION"] == "false"

    _load(tmp_path, replacement)

    assert "DINGTALK_REQUIRE_MENTION" not in os.environ
    assert bridged_env_marker("DINGTALK_REQUIRE_MENTION") not in os.environ
    if "allowed_users" in replacement:
        assert os.environ["DINGTALK_ALLOWED_USERS"] == "111"


@pytest.mark.parametrize("owner", ["shell", "dotenv", "managed"])
def test_removed_key_preserves_operator_owned_value(tmp_path, monkeypatch, owner):
    from hermes_cli import env_loader

    _load(tmp_path, "dingtalk:\n  require_mention: false\n")
    if owner == "shell":
        monkeypatch.setenv("DINGTALK_REQUIRE_MENTION", "true")
    elif owner == "dotenv":
        (tmp_path / ".env").write_text("DINGTALK_REQUIRE_MENTION=false\n", encoding="utf-8")
        env_loader.load_hermes_dotenv(hermes_home=tmp_path, load_external_secrets=False)
        assert "DINGTALK_REQUIRE_MENTION" in env_loader.launch_dotenv_keys()
    else:
        monkeypatch.setattr(env_loader, "_MANAGED_DOTENV_KEYS", {"DINGTALK_REQUIRE_MENTION"})
    _load(tmp_path, "{}\n")
    assert os.environ["DINGTALK_REQUIRE_MENTION"] == ("true" if owner == "shell" else "false")


def test_malformed_yaml_never_retracts_last_successful_value(tmp_path):
    _load(tmp_path, "dingtalk:\n  require_mention: false\n")
    with pytest.raises(YAMLError):
        _load(tmp_path, "dingtalk: [\n")
    assert os.environ["DINGTALK_REQUIRE_MENTION"] == "false"
    assert os.environ[bridged_env_marker("DINGTALK_REQUIRE_MENTION")] == bridged_env_digest("false")


@pytest.mark.parametrize("failure", ["discovery", "hook", "core"])
def test_failed_load_does_not_treat_unseen_keys_as_deleted(tmp_path, monkeypatch, failure):
    from gateway import config_loader
    from gateway.platform_registry import platform_registry
    from hermes_cli import plugins

    _load(tmp_path, "dingtalk:\n  require_mention: false\n")

    def fail(*args, **kwargs):
        raise RuntimeError("test load failure")

    if failure == "discovery":
        monkeypatch.setattr(plugins, "discover_plugins", fail)
    elif failure == "hook":
        monkeypatch.setattr(platform_registry.get("dingtalk"), "apply_yaml_config_fn", fail)
    else:
        monkeypatch.setattr(config_loader, "bridge_core_env_settings", fail)
    if failure == "core":
        with pytest.raises(RuntimeError, match="test load failure"):
            _load(tmp_path, "dingtalk: {}\n")
    else:
        _load(tmp_path, "dingtalk: {}\n")
    assert os.environ["DINGTALK_REQUIRE_MENTION"] == "false"
    assert os.environ[bridged_env_marker("DINGTALK_REQUIRE_MENTION")] == bridged_env_digest("false")


def test_secondary_load_neither_refreshes_nor_retracts_launch_environment(tmp_path):
    from agent.secret_scope import reset_secret_scope, set_multiplex_active, set_secret_scope

    _load(tmp_path, "dingtalk:\n  require_mention: false\n")
    set_multiplex_active(True)
    token = set_secret_scope({})
    try:
        _load(tmp_path, "{}\n")
        _load(tmp_path, "dingtalk:\n  require_mention: true\n")
        assert os.environ["DINGTALK_REQUIRE_MENTION"] == "false"
        assert os.environ[bridged_env_marker("DINGTALK_REQUIRE_MENTION")] == bridged_env_digest("false")
    finally:
        reset_secret_scope(token)
        set_multiplex_active(False)


def test_missing_config_file_also_retracts_a_previous_bridge_value(tmp_path):
    _load(tmp_path, "dingtalk:\n  require_mention: false\n")
    (tmp_path / "config.yaml").unlink()
    load_yaml_layer(tmp_path, {})
    assert "DINGTALK_REQUIRE_MENTION" not in os.environ
    assert bridged_env_marker("DINGTALK_REQUIRE_MENTION") not in os.environ


def test_nested_load_does_not_clear_the_outer_loads_partial_writes(tmp_path, monkeypatch):
    from gateway.platform_registry import platform_registry

    _load(tmp_path, "dingtalk:\n  require_mention: false\n")
    entry = platform_registry.get("dingtalk")
    hook = entry.apply_yaml_config_fn
    nested = tmp_path / "nested"
    nested.mkdir()

    def nested_hook(yaml_cfg, effective):
        result = hook(yaml_cfg, effective)
        _load(nested, "{}\n")
        assert os.environ["DINGTALK_REQUIRE_MENTION"] == "true"
        return result

    monkeypatch.setattr(entry, "apply_yaml_config_fn", nested_hook)
    _load(tmp_path, "dingtalk:\n  require_mention: true\n")
    assert os.environ["DINGTALK_REQUIRE_MENTION"] == "true"


def test_a_copied_context_in_another_thread_gets_a_complete_new_load(tmp_path):
    from concurrent.futures import ThreadPoolExecutor
    from contextvars import copy_context
    from gateway.platforms._shared import yaml_env_refresh

    _load(tmp_path, "dingtalk:\n  require_mention: false\n")
    with yaml_env_refresh():
        context = copy_context()
    assert "DINGTALK_REQUIRE_MENTION" not in os.environ
    _load(tmp_path, "dingtalk:\n  require_mention: false\n")
    with ThreadPoolExecutor(max_workers=1) as pool:
        pool.submit(context.run, _load, tmp_path, "{}\n").result(timeout=60)
    assert "DINGTALK_REQUIRE_MENTION" not in os.environ
