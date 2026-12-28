"""Microsoft OAuth2 插件 v3 边界测试。

验证插件清单声明、backend 不再依赖旧版基类，以及租户端点与生命周期
处理器的注册行为。
"""

import importlib.util
from pathlib import Path
from types import SimpleNamespace

import yaml


ROOT = Path(__file__).resolve().parents[1]


def _backend():
    """按文件路径加载 backend 模块，返回已执行的模块对象。"""
    spec = importlib.util.spec_from_file_location('oauth2_microsoft_v3_backend', ROOT / 'backend' / '__init__.py')
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


def test_microsoft_oauth_adapter_uses_v3_plugin_declarations():
    """验证清单声明 v3、租户端点正确且生命周期处理器已注册。"""
    manifest = yaml.safe_load((ROOT / 'plugin.yaml').read_text(encoding='utf-8'))
    source = (ROOT / 'backend' / '__init__.py').read_text(encoding='utf-8')
    assert manifest['api_version'] == 2
    assert manifest['sdk_version'] == '^3.0'
    assert 'src.apps.plugin.base' not in source

    backend = _backend()
    settings = SimpleNamespace(get=lambda key, default=None: {'client_id': 'id', 'client_secret': 'secret'}.get(key, default))
    provider = backend.get_provider_definition(SimpleNamespace(settings=settings))
    assert provider['configured'] is True
    assert provider['authorization_url'].endswith('/common/oauth2/v2.0/authorize')
    assert backend.plugin.get_lifecycle_handler('load') is backend.on_load
