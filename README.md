# Tenon-OAuth2

[Tenon](https://github.com/Tenon-Project/Tenon) 的内置 OAuth2 登录插件组，支持 GitHub、Google、Microsoft 账号登录。

## 包含插件

| 插件 ID | 说明 |
|---|---|
| `oauth2-github` | GitHub OAuth2 登录与账号绑定适配器 |
| `oauth2-google` | Google OAuth2 / OIDC 登录适配器 |
| `oauth2-microsoft` | Microsoft / Entra ID OAuth2 登录适配器 |

## 开发与测试

插件通过主仓 `src/plugin_sdk` 与认证中心交互，测试需在 Tenon 主仓根目录下运行：

```bash
DJANGO_SETTINGS_MODULE=Tenon.settings DEBUG=True SKIP_READY_DB_ACCESS=1 \
  python3 -m pytest src/plugins/oauth2/<plugin-id>/tests
```

## 许可证

沿用上游 ServerManager 的 **GPL-3.0** 协议，详见 [LICENSE](./LICENSE)。
