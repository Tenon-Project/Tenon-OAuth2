from src.tests.plugin_modules import plugin_paths_for
import importlib.util
from pathlib import Path
from types import SimpleNamespace

import yaml


BACKEND_PATH = plugin_paths_for(__file__).root / 'backend' / '__init__.py'
ROOT = plugin_paths_for(__file__).root


def _backend():
    spec = importlib.util.spec_from_file_location('oauth2_google_backend_for_tests', BACKEND_PATH)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


def test_google_provider_is_disabled_when_credentials_are_missing():
    backend = _backend()
    settings = SimpleNamespace(get=lambda key, default=None: {
        'client_id': '',
        'client_secret': '',
        'redirect_uri': 'http://localhost:8000/api/oauth2/callback',
    }.get(key, default))

    provider = backend._provider_definition(SimpleNamespace(settings=settings))

    assert provider['enabled'] is False
    assert provider['configured'] is False
    assert provider['missing_config'] == ['client_id', 'client_secret']


def test_google_provider_definition_contains_oidc_endpoints_and_profile_map():
    backend = _backend()
    settings = SimpleNamespace(get=lambda key, default=None: {
        'client_id': 'google-client',
        'client_secret': 'google-secret',
        'redirect_uri': 'https://panel.example.test/api/oauth2/callback',
        'enabled': True,
    }.get(key, default))

    provider = backend._provider_definition(SimpleNamespace(settings=settings))

    assert provider['enabled'] is True
    assert provider['configured'] is True
    assert provider['authorization_url'] == 'https://accounts.google.com/o/oauth2/v2/auth'
    assert provider['token_url'] == 'https://oauth2.googleapis.com/token'
    assert provider['userinfo_url'] == 'https://openidconnect.googleapis.com/v1/userinfo'
    assert {'openid', 'email', 'profile'} <= set(provider['scopes'])
    assert provider['profile_map']['id'] == 'sub'
    assert provider['profile_map']['avatar'] == 'picture'


def test_google_manifest_uses_password_component_for_client_secret():
    manifest = yaml.safe_load((ROOT / 'plugin.yaml').read_text(encoding='utf-8'))
    settings = {item['key']: item for item in manifest['settings']}

    assert settings['client_secret']['ui']['component'] == 'password'


def test_google_setting_change_refreshes_provider_registration():
    backend = _backend()
    calls = []
    backend.register_adapter = lambda _definition: calls.append(True)
    settings = SimpleNamespace(get=lambda _key, default=None: default)
    event = SimpleNamespace(data={'changed': ['plugin.oauth2-google.client_secret']})
    backend.on_setting_changed(SimpleNamespace(settings=settings), event)

    assert calls == [True]
