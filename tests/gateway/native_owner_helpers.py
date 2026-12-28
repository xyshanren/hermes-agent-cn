"""Shared gateway owner fixtures for native admission tests (retained-platform variant).

Derived from upstream ``tests/gateway/test_automation_notification_category.py``, whose Discord
sample adapter is cut from the CN fork; the CN fixture uses the retained Feishu platform.
"""

from gateway.config import GatewayConfig, Platform, PlatformConfig
from gateway.platforms.event import MessageEvent
from gateway.run import GatewayRunner
from gateway.session_authority import SessionAuthority, initialize_session_authority

_SOURCE = dict(chat_id='oc_fixture', chat_type='dm', user_id='ou_42', user_name='human')


async def _authority(tmp_path, monkeypatch):
    monkeypatch.setenv('HERMES_HOME', str(tmp_path))
    monkeypatch.setattr(SessionAuthority, '_schedule', lambda self, ref: None)
    monkeypatch.setattr('gateway.session_bot._watch_reply', lambda *args: None)
    runner = GatewayRunner(GatewayConfig(sessions_dir=tmp_path / 'sessions'))
    authority = await initialize_session_authority(runner, profile_id='default', instance_id='category-fixture')
    return runner, authority


async def _native_owner(tmp_path, monkeypatch, human_message_id, fields=_SOURCE, **config):
    from gateway.session_ingress_context import native_callback, register_transport_home
    from plugins.platforms.feishu.adapter import FeishuAdapter

    runner, authority = await _authority(tmp_path, monkeypatch)
    vars(runner.session_store.config).update(config)
    monkeypatch.setenv('FEISHU_ALLOW_ALL_USERS', 'true')
    adapter = FeishuAdapter(PlatformConfig(enabled=True, extra={}, typing_indicator=False))
    runner.adapters = {Platform.FEISHU: adapter}
    runner._wire_adapter_handlers(adapter)
    register_transport_home(runner, None, tmp_path)
    source = adapter.build_source(**fields)
    # The committed human turn keeps its platform reply anchor on the source.
    human = MessageEvent(text='human', source=adapter.build_source(**fields, message_id=human_message_id),
                         message_id=human_message_id)
    with native_callback(runner, human, tmp_path):
        await authority.admit_native(human)
    route = runner.session_store._generate_session_key(source)
    metadata = {'gateway_session_key': route, 'gateway_session_id': runner.session_store.peek_session_id(route)}
    return runner, authority, adapter, source, metadata
