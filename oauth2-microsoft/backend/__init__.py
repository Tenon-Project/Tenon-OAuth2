from __future__ import annotations

from collections.abc import Mapping

from src.plugin_sdk import Plugin
from src.plugin_sdk.events import PluginEvent
from src.plugin_sdk.logger import Log
from src.plugin_sdk.services.oauth2 import register_adapter, unregister_adapter


plugin = Plugin("oauth2-microsoft")


@plugin.lifecycle("load")
def on_load(ctx):
    register_adapter(_provider_definition(ctx))
    ctx.log.info("Microsoft OAuth2 服务商插件已加载")


@plugin.lifecycle("enable")
def on_enable(ctx):
    register_adapter(_provider_definition(ctx))
    ctx.log.info("Microsoft OAuth2 服务商插件已启用")


@plugin.lifecycle("disable")
def on_disable(_ctx):
    _unregister_provider()


@plugin.lifecycle("unload")
def on_unload(_ctx):
    _unregister_provider()


@plugin.event("system.setting_changed")
def on_setting_changed(ctx, event: PluginEvent):
    changed = event.data.get("changed") if isinstance(event.data, Mapping) else ()
    if any(str(key).startswith("plugin.oauth2-microsoft.") for key in (changed or ())):
        register_adapter(_provider_definition(ctx))


@plugin.plugin_api("get_provider_definition", description="返回 Microsoft OAuth2 服务商定义。")
def get_provider_definition(ctx, **_kwargs):
    return _provider_definition(ctx)


def _unregister_provider() -> None:
    try:
        unregister_adapter("microsoft")
    except Exception as exc:
        Log.warning(f"注销 Microsoft OAuth2 服务商失败: {exc}")


def _provider_definition(ctx) -> dict[str, object]:
    tenant = str(ctx.settings.get("tenant", "common") or "common").strip() or "common"
    base_url = f"https://login.microsoftonline.com/{tenant}/oauth2/v2.0"
    client_id = str(ctx.settings.get("client_id", "") or "")
    client_secret = str(ctx.settings.get("client_secret", "") or "")
    redirect_uri = str(ctx.settings.get("redirect_uri", "http://localhost:8000/api/oauth2/callback") or "")
    missing_config = [key for key, value in {"client_id": client_id, "client_secret": client_secret}.items() if not value]
    return {
        "id": "microsoft",
        "name": "Microsoft",
        "icon": "microsoft",
        "order": 30,
        "enabled": bool(ctx.settings.get("enabled", True)) and not missing_config,
        "configured": not missing_config,
        "missing_config": missing_config,
        "client_id": client_id,
        "client_secret": client_secret,
        "redirect_uri": redirect_uri,
        "authorization_url": f"{base_url}/authorize",
        "token_url": f"{base_url}/token",
        "userinfo_url": "https://graph.microsoft.com/v1.0/me",
        "scopes": ["openid", "profile", "email", "User.Read"],
        "auth_params": {"prompt": "select_account"},
        "profile_map": {
            "id": "id", "email": ["mail", "userPrincipalName"], "name": "displayName",
            "username": "userPrincipalName", "avatar": ["photo", "avatar", "picture"],
        },
        "i18n": {
            "zh-hans": {"name": "Microsoft", "description": "使用 Microsoft 账号登录"},
            "zh-hant": {"name": "Microsoft", "description": "使用 Microsoft 帳號登入"},
            "en": {"name": "Microsoft", "description": "Sign in with Microsoft"},
            "ja": {"name": "Microsoft", "description": "Microsoft アカウントでログイン"},
        },
    }
