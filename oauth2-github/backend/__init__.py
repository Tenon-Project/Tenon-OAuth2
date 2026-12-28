"""GitHub OAuth2 登录服务商插件后端。

向 OAuth2 公共服务注册 GitHub 服务商适配器，声明授权、令牌、用户
信息与邮箱接口地址及资料字段映射，供宿主完成第三方登录流程。
"""

from __future__ import annotations

from collections.abc import Mapping

from src.plugin_sdk import Plugin
from src.plugin_sdk.events import PluginEvent
from src.plugin_sdk.logger import Log
from src.plugin_sdk.services.oauth2 import register_adapter, unregister_adapter


plugin = Plugin("oauth2-github")


@plugin.lifecycle("load")
def on_load(ctx):
    """插件加载时注册 GitHub OAuth2 服务商适配器。"""
    register_adapter(_provider_definition(ctx))
    ctx.log.info("GitHub OAuth2 服务商插件已加载")


@plugin.lifecycle("enable")
def on_enable(ctx):
    """插件启用时重新注册 GitHub OAuth2 服务商适配器。"""
    register_adapter(_provider_definition(ctx))
    ctx.log.info("GitHub OAuth2 服务商插件已启用")


@plugin.lifecycle("disable")
def on_disable(_ctx):
    """插件禁用时注销 GitHub OAuth2 服务商适配器。"""
    _unregister_provider()


@plugin.lifecycle("unload")
def on_unload(_ctx):
    """插件卸载时注销 GitHub OAuth2 服务商适配器。"""
    _unregister_provider()


@plugin.event("system.setting_changed")
def on_setting_changed(ctx, event: PluginEvent):
    """监听系统设置变更事件，仅当 GitHub 插件自身配置变化时重新注册适配器。"""
    changed = event.data.get("changed") if isinstance(event.data, Mapping) else ()
    if any(str(key).startswith("plugin.oauth2-github.") for key in (changed or ())):
        register_adapter(_provider_definition(ctx))


@plugin.plugin_api("get_provider_definition", description="返回 GitHub OAuth2 服务商定义。")
def get_provider_definition(ctx, **_kwargs):
    """返回 GitHub OAuth2 服务商定义字典。"""
    return _provider_definition(ctx)


def _unregister_provider() -> None:
    """注销 GitHub OAuth2 服务商适配器，失败时仅记录警告。"""
    try:
        unregister_adapter("github")
    except Exception as exc:
        Log.warning(f"注销 GitHub OAuth2 服务商失败: {exc}")


def _provider_definition(ctx) -> dict[str, object]:
    """构建 GitHub OAuth2 服务商定义，包含各接口地址、请求头与资料字段映射。"""
    client_id = str(ctx.settings.get("client_id", "") or "")
    client_secret = str(ctx.settings.get("client_secret", "") or "")
    redirect_uri = str(ctx.settings.get("redirect_uri", "http://localhost:8000/api/oauth2/callback") or "")
    missing_config = [key for key, value in {"client_id": client_id, "client_secret": client_secret}.items() if not value]
    return {
        "id": "github",
        "name": "GitHub",
        "icon": "github",
        "order": 20,
        "enabled": bool(ctx.settings.get("enabled", True)) and not missing_config,
        "configured": not missing_config,
        "missing_config": missing_config,
        "client_id": client_id,
        "client_secret": client_secret,
        "redirect_uri": redirect_uri,
        "authorization_url": "https://github.com/login/oauth/authorize",
        "token_url": "https://github.com/login/oauth/access_token",
        "userinfo_url": "https://api.github.com/user",
        "email_url": "https://api.github.com/user/emails",
        "scopes": ["read:user", "user:email"],
        "token_headers": {"Accept": "application/json"},
        "userinfo_headers": {"Accept": "application/vnd.github+json", "X-GitHub-Api-Version": "2022-11-28"},
        "email_headers": {"Accept": "application/vnd.github+json", "X-GitHub-Api-Version": "2022-11-28"},
        "profile_map": {
            "id": "id", "email": ["email", "_oauth2_primary_email"], "name": ["name", "login"],
            "username": "login", "avatar": "avatar_url",
        },
        "i18n": {
            "zh-hans": {"name": "GitHub", "description": "使用 GitHub 账号登录"},
            "zh-hant": {"name": "GitHub", "description": "使用 GitHub 帳號登入"},
            "en": {"name": "GitHub", "description": "Sign in with GitHub"},
            "ja": {"name": "GitHub", "description": "GitHub アカウントでログイン"},
        },
    }
