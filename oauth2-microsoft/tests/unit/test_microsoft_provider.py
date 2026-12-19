from src.tests.plugin_modules import plugin_paths_for
import importlib.util
from pathlib import Path
from types import SimpleNamespace

import yaml


BACKEND_PATH = plugin_paths_for(__file__).root / 'backend' / '__init__.py'
ROOT = plugin_paths_for(__file__).root


def _backend():
    spec = importlib.util.spec_from_file_location('oauth2_microsoft_backend_for_tests', BACKEND_PATH)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


def _context(values):
    return SimpleNamespace(settings=SimpleNamespace(get=lambda key, default=None: values.get(key, default)))


def test_microsoft_provider_is_disabled_when_credentials_are_missing():
    provider = _backend()._provider_definition(_context({
        'tenant': 'common', 'client_id': '', 'client_secret': '',
        'redirect_uri': 'http://localhost:8000/api/oauth2/callback',
    }))
    assert provider['enabled'] is False
    assert provider['configured'] is False
    assert provider['missing_config'] == ['client_id', 'client_secret']


def test_microsoft_provider_maps_avatar_candidates():
    provider = _backend()._provider_definition(_context({
        'tenant': 'common', 'client_id': 'client-id', 'client_secret': 'secret',
        'redirect_uri': 'http://localhost:8000/api/oauth2/callback',
    }))
    assert provider['enabled'] is True
    assert provider['profile_map']['avatar'] == ['photo', 'avatar', 'picture']


def test_microsoft_provider_definition_uses_tenant_v2_endpoints_and_graph_scope():
    provider = _backend()._provider_definition(_context({
        'tenant': 'organizations', 'client_id': 'client-id', 'client_secret': 'secret',
        'redirect_uri': 'https://panel.example.test/api/oauth2/callback', 'enabled': True,
    }))
    assert provider['enabled'] is True
    assert provider['configured'] is True
    assert provider['authorization_url'] == 'https://login.microsoftonline.com/organizations/oauth2/v2.0/authorize'
    assert provider['token_url'] == 'https://login.microsoftonline.com/organizations/oauth2/v2.0/token'
    assert provider['userinfo_url'] == 'https://graph.microsoft.com/v1.0/me'
    assert 'User.Read' in provider['scopes']
    assert provider['profile_map']['email'] == ['mail', 'userPrincipalName']


def test_microsoft_manifest_uses_password_component_for_client_secret():
    manifest = yaml.safe_load((ROOT / 'plugin.yaml').read_text(encoding='utf-8'))
    settings = {item['key']: item for item in manifest['settings']}
    assert settings['client_secret']['ui']['component'] == 'password'


def test_microsoft_setting_change_refreshes_provider_registration():
    backend = _backend()
    calls = []
    backend.register_adapter = lambda _: calls.append(True)
    event = SimpleNamespace(data={'changed': ['plugin.oauth2-microsoft.client_secret']})
    backend.on_setting_changed(_context({}), event)
    assert calls == [True]
