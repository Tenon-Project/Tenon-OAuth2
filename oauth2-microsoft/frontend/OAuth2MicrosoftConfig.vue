<template>
  <section class="provider-config">
    <div class="config-header">
      <div class="title-row">
        <v-icon color="primary" size="28">mdi-microsoft</v-icon>
        <div>
          <h2>{{ title }}</h2>
        </div>
      </div>
      <v-btn
        color="primary"
        variant="tonal"
        prepend-icon="mdi-content-save"
        :loading="saving"
        @click="save"
      >
        {{ t('save') }}
      </v-btn>
    </div>

    <v-alert
      v-if="notice.text"
      :type="notice.type"
      variant="tonal"
      density="compact"
    >
      {{ notice.text }}
    </v-alert>

    <div class="form-grid">
      <v-text-field
        v-model="form.tenant"
        :label="t('tenant')"
        placeholder="common / organizations / consumers / Tenant ID"
        variant="outlined"
        density="comfortable"
        hide-details="auto"
        required
      />

      <v-text-field
        v-model="form.client_id"
        label="Microsoft Client ID"
        variant="outlined"
        density="comfortable"
        hide-details="auto"
        required
        autocomplete="off"
      />

      <v-text-field
        v-model="form.client_secret"
        label="Microsoft Client Secret"
        :type="showSecret ? 'text' : 'password'"
        variant="outlined"
        density="comfortable"
        hide-details="auto"
        required
        autocomplete="new-password"
      >
        <template #append-inner>
          <v-btn
            :icon="showSecret ? 'mdi-eye-off' : 'mdi-eye'"
            size="x-small"
            variant="text"
            :title="showSecret ? t('hideSecret') : t('showSecret')"
            @click="showSecret = !showSecret"
          />
        </template>
      </v-text-field>

      <v-text-field
        v-model="form.redirect_uri"
        :label="t('redirectUri')"
        variant="outlined"
        density="comfortable"
        hide-details="auto"
        required
      >
        <template #append-inner>
          <v-btn
            icon="mdi-content-copy"
            size="x-small"
            variant="text"
            :title="t('copy')"
            @click="copyText(form.redirect_uri)"
          />
        </template>
      </v-text-field>
    </div>

    <div class="action-row">
      <v-btn variant="text" prepend-icon="mdi-microsoft-azure" @click="openConsole">
        {{ t('openConsole') }}
      </v-btn>
      <v-btn
        variant="text"
        prepend-icon="mdi-login-variant"
        :disabled="!canAuthorize"
        @click="openAuthorize"
      >
        {{ t('testLogin') }}
      </v-btn>
    </div>
  </section>
</template>

<script setup>
import { computed, inject, onMounted, reactive, ref } from 'vue'
import { resolvePluginApiBase } from '@tenon/plugin-ui'

const props = defineProps({
  pluginId: {
    type: String,
    default: 'oauth2-microsoft'
  },
  title: {
    type: String,
    default: 'Microsoft OAuth2 配置'
  },
  apiBase: {
    type: String,
    default: '/api/plugins'
  }
})

const providerId = 'microsoft'
// 宿主可能传 plugins 根或本插件根，统一归一化后再拼子路径，避免重复 pluginId。
const pluginApiBase = computed(() => resolvePluginApiBase(props.apiBase, props.pluginId))
const defaultRedirectUri = `${window.location.origin}/api/oauth2/callback`
const consoleUrl = 'https://portal.azure.com/#view/Microsoft_AAD_RegisteredApps/ApplicationsListBlade'

const messages = {
  'zh-CN': {
    subtitle: '配置 Microsoft 身份平台 OAuth2 登录服务。',
    save: '保存',
    tenant: 'Microsoft Tenant',
    tenantHint: '可填写 common、organizations、consumers 或具体租户 ID。',
    redirectUri: 'Web 回调 URI',
    redirectHint: '需要与 Azure 应用注册 Authentication 中的 Web redirect URI 一致。',
    showSecret: '显示密钥',
    hideSecret: '隐藏密钥',
    copy: '复制',
    copied: '已复制',
    openConsole: '打开 Azure 应用注册',
    testLogin: '测试登录',
    scopeHint: '插件默认请求 openid、profile、email 和 User.Read，用于读取基础资料。',
    saved: 'Microsoft OAuth2 配置已保存',
    loadFailed: '加载配置失败',
    saveFailed: '保存配置失败'
  },
  'zh-TW': {
    subtitle: '配置 Microsoft 身份平台 OAuth2 登入服務。',
    save: '儲存',
    tenant: 'Microsoft Tenant',
    tenantHint: '可填寫 common、organizations、consumers 或具體租戶 ID。',
    redirectUri: 'Web 回調 URI',
    redirectHint: '需要與 Azure 應用程式註冊 Authentication 中的 Web redirect URI 一致。',
    showSecret: '顯示密鑰',
    hideSecret: '隱藏密鑰',
    copy: '複製',
    copied: '已複製',
    openConsole: '開啟 Azure 應用程式註冊',
    testLogin: '測試登入',
    scopeHint: '外掛預設請求 openid、profile、email 和 User.Read，用於讀取基礎資料。',
    saved: 'Microsoft OAuth2 配置已儲存',
    loadFailed: '載入配置失敗',
    saveFailed: '儲存配置失敗'
  },
  en: {
    subtitle: 'Configure Microsoft identity platform OAuth2 sign-in.',
    save: 'Save',
    tenant: 'Microsoft Tenant',
    tenantHint: 'Use common, organizations, consumers, or a specific tenant ID.',
    redirectUri: 'Web Redirect URI',
    redirectHint: 'Must match a Web redirect URI in the Azure app registration Authentication page.',
    showSecret: 'Show secret',
    hideSecret: 'Hide secret',
    copy: 'Copy',
    copied: 'Copied',
    openConsole: 'Open Azure App Registrations',
    testLogin: 'Test Login',
    scopeHint: 'The plugin requests openid, profile, email, and User.Read to read the basic profile.',
    saved: 'Microsoft OAuth2 configuration saved',
    loadFailed: 'Failed to load configuration',
    saveFailed: 'Failed to save configuration'
  },
  ja: {
    subtitle: 'Microsoft identity platform OAuth2 ログインを設定します。',
    save: '保存',
    tenant: 'Microsoft Tenant',
    tenantHint: 'common、organizations、consumers、または具体的なテナント ID を使用できます。',
    redirectUri: 'Web リダイレクト URI',
    redirectHint: 'Azure アプリ登録の Authentication にある Web redirect URI と一致させてください。',
    showSecret: 'シークレットを表示',
    hideSecret: 'シークレットを隠す',
    copy: 'コピー',
    copied: 'コピーしました',
    openConsole: 'Azure App Registrations を開く',
    testLogin: 'ログインをテスト',
    scopeHint: 'プラグインは基本プロフィール取得のため openid、profile、email、User.Read を要求します。',
    saved: 'Microsoft OAuth2 設定を保存しました',
    loadFailed: '設定の読み込みに失敗しました',
    saveFailed: '設定の保存に失敗しました'
  }
}

const locale = computed(() => {
  const stored = window.localStorage.getItem('tenon-locale') || navigator.language || 'zh-CN'
  const normalized = stored.replace('_', '-').toLowerCase()
  if (normalized.startsWith('zh-tw') || normalized.startsWith('zh-hk') || normalized.startsWith('zh-hant')) return 'zh-TW'
  if (normalized.startsWith('en')) return 'en'
  if (normalized.startsWith('ja')) return 'ja'
  return 'zh-CN'
})
const t = (key) => messages[locale.value]?.[key] || messages['zh-CN'][key] || key

const form = reactive({
  tenant: 'common',
  client_id: '',
  client_secret: '',
  redirect_uri: defaultRedirectUri
})
const saving = ref(false)
const showSecret = ref(false)
const notice = reactive({ type: 'success', text: '' })
const httpClient = inject('httpClient', null)

const canAuthorize = computed(() => (
  form.tenant && form.client_id && form.client_secret && form.redirect_uri
))

function showNotice(type, text) {
  notice.type = type
  notice.text = text
}

function requireHttpClient() {
  if (!httpClient || typeof httpClient.get !== 'function' || typeof httpClient.put !== 'function') {
    throw new Error('插件 HTTP 客户端未注入')
  }
  return httpClient
}

async function loadConfig() {
  try {
    const res = await requireHttpClient().get(`${pluginApiBase.value}/config`)
    Object.assign(form, {
      tenant: 'common',
      client_id: '',
      client_secret: '',
      redirect_uri: defaultRedirectUri,
      ...(res.data?.values || {})
    })
  } catch (error) {
    showNotice('error', `${t('loadFailed')}: ${error.message}`)
  }
}

async function save() {
  saving.value = true
  try {
    await requireHttpClient().put(`${pluginApiBase.value}/config`, {
      values: {
        tenant: form.tenant || 'common',
        client_id: form.client_id || '',
        client_secret: form.client_secret || '',
        redirect_uri: form.redirect_uri || ''
      }
    })
    showNotice('success', t('saved'))
  } catch (error) {
    showNotice('error', `${t('saveFailed')}: ${error.message}`)
  } finally {
    saving.value = false
  }
}

async function copyText(text) {
  await navigator.clipboard.writeText(text || '')
  showNotice('success', t('copied'))
}

function openConsole() {
  window.open(consoleUrl, '_blank', 'noopener,noreferrer')
}

function openAuthorize() {
  const url = `${window.location.origin}/api/oauth2/authorize?provider=${providerId}`
  window.open(url, '_blank', 'noopener,noreferrer')
}

onMounted(loadConfig)
</script>

<style scoped>
.provider-config {
  display: grid;
  gap: 16px;
}

.config-header {
  align-items: flex-start;
  display: flex;
  gap: 16px;
  justify-content: space-between;
}

.title-row {
  align-items: center;
  display: flex;
  gap: 12px;
}

.config-header h2 {
  font-size: 20px;
  font-weight: 650;
  line-height: 1.3;
  margin: 0;
}

.config-header p {
  color: rgba(var(--v-theme-on-surface), 0.68);
  margin: 4px 0 0;
}

.switch-row {
  align-items: center;
  border: 1px solid rgba(var(--v-theme-on-surface), 0.14);
  border-radius: 8px;
  display: flex;
  gap: 16px;
  justify-content: space-between;
  min-height: 76px;
  padding: 12px 16px;
}

.switch-row span {
  display: grid;
  gap: 4px;
}

.switch-row small {
  color: rgba(var(--v-theme-on-surface), 0.62);
}

.form-grid {
  display: grid;
  gap: 16px;
  grid-template-columns: repeat(2, minmax(0, 1fr));
}

.action-row {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  justify-content: flex-end;
}

@media (max-width: 720px) {
  .config-header {
    align-items: stretch;
    flex-direction: column;
  }

  .form-grid {
    grid-template-columns: 1fr;
  }
}
</style>
