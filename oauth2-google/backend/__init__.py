from __future__ import annotations

from collections.abc import Mapping

from src.plugin_sdk import Plugin
from src.plugin_sdk.events import PluginEvent
from src.plugin_sdk.logger import Log
from src.plugin_sdk.services.oauth2 import register_adapter, unregister_adapter


plugin = Plugin("oauth2-google")


@plugin.lifecycle("load")
def on_load(ctx):
    register_adapter(_provider_definition(ctx))
    ctx.log.info("Google OAuth2 服务商插件已加载")


@plugin.lifecycle("enable")
def on_enable(ctx):
    register_adapter(_provider_definition(ctx))
    ctx.log.info("Google OAuth2 服务商插件已启用")


@plugin.lifecycle("disable")
def on_disable(_ctx):
    _unregister_provider()


@plugin.lifecycle("unload")
def on_unload(_ctx):
    _unregister_provider()


@plugin.event("system.setting_changed")
def on_setting_changed(ctx, event: PluginEvent):
    changed = event.data.get("changed") if isinstance(event.data, Mapping) else ()
    if any(str(key).startswith("plugin.oauth2-google.") for key in (changed or ())):
        register_adapter(_provider_definition(ctx))


@plugin.plugin_api("get_provider_definition", description="返回 Google OAuth2 服务商定义。")
def get_provider_definition(ctx, **_kwargs):
    return _provider_definition(ctx)


def _unregister_provider() -> None:
    try:
        unregister_adapter("google")
    except Exception as exc:
        Log.warning(f"注销 Google OAuth2 服务商失败: {exc}")


def _provider_definition(ctx) -> dict[str, object]:
    client_id = str(ctx.settings.get("client_id", "") or "")
    client_secret = str(ctx.settings.get("client_secret", "") or "")
    redirect_uri = str(ctx.settings.get("redirect_uri", "http://localhost:8000/api/oauth2/callback") or "")
    missing_config = [key for key, value in {"client_id": client_id, "client_secret": client_secret}.items() if not value]
    return {
        "id": "google",
        "name": "Google",
        "icon": "google",
        "order": 10,
        "enabled": bool(ctx.settings.get("enabled", True)) and not missing_config,
        "configured": not missing_config,
        "missing_config": missing_config,
        "client_id": client_id,
        "client_secret": client_secret,
        "redirect_uri": redirect_uri,
        "authorization_url": "https://accounts.google.com/o/oauth2/v2/auth",
        "token_url": "https://oauth2.googleapis.com/token",
        "userinfo_url": "https://openidconnect.googleapis.com/v1/userinfo",
        "scopes": ["openid", "email", "profile"],
        "auth_params": {"access_type": "offline", "prompt": "select_account"},
        "profile_map": {"id": "sub", "email": "email", "name": "name", "username": "email", "avatar": "picture"},
        "i18n": {
            "zh-hans": {"name": "Google", "description": "使用 Google 账号登录"},
            "zh-hant": {"name": "Google", "description": "使用 Google 帳號登入"},
            "en": {"name": "Google", "description": "Sign in with Google"},
            "ja": {"name": "Google", "description": "Google アカウントでログイン"},
        },
    }
