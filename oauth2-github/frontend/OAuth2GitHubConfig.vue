<template>
  <section class="provider-config">
    <div class="config-header">
      <div class="title-row">
        <v-icon color="primary" size="28">mdi-github</v-icon>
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
        v-model="form.client_id"
        label="GitHub Client ID"
        variant="outlined"
        density="comfortable"
        hide-details="auto"
        required
        autocomplete="off"
      />

      <v-text-field
        v-model="form.client_secret"
        label="GitHub Client Secret"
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
        class="wide-field"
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
      <v-btn variant="text" prepend-icon="mdi-github" @click="openConsole">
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
    default: 'oauth2-github'
  },
  title: {
    type: String,
    default: 'GitHub OAuth2 配置'
  },
  apiBase: {
    type: String,
    default: '/api/plugins'
  }
})

const providerId = 'github'
// 宿主可能传 plugins 根或本插件根，统一归一化后再拼子路径，避免重复 pluginId。
const pluginApiBase = computed(() => resolvePluginApiBase(props.apiBase, props.pluginId))
const defaultRedirectUri = `${window.location.origin}/api/oauth2/callback`
const consoleUrl = 'https://github.com/settings/developers'

const messages = {
  'zh-CN': {
    subtitle: '配置 GitHub OAuth App 登录服务。',
    save: '保存',
    redirectUri: 'Authorization callback URL',
    redirectHint: '需要与 GitHub OAuth App 中配置的回调地址一致。',
    showSecret: '显示密钥',
    hideSecret: '隐藏密钥',
    copy: '复制',
    copied: '已复制',
    openConsole: '打开 GitHub Developer settings',
    testLogin: '测试登录',
    scopeHint: '插件默认请求 read:user 和 user:email，用于读取基础资料和主邮箱。',
    saved: 'GitHub OAuth2 配置已保存',
    loadFailed: '加载配置失败',
    saveFailed: '保存配置失败'
  },
  'zh-TW': {
    subtitle: '配置 GitHub OAuth App 登入服務。',
    save: '儲存',
    redirectUri: 'Authorization callback URL',
    redirectHint: '需要與 GitHub OAuth App 中配置的回調位址一致。',
    showSecret: '顯示密鑰',
    hideSecret: '隱藏密鑰',
    copy: '複製',
    copied: '已複製',
    openConsole: '開啟 GitHub Developer settings',
    testLogin: '測試登入',
    scopeHint: '外掛預設請求 read:user 和 user:email，用於讀取基礎資料和主信箱。',
    saved: 'GitHub OAuth2 配置已儲存',
    loadFailed: '載入配置失敗',
    saveFailed: '儲存配置失敗'
  },
  en: {
    subtitle: 'Configure GitHub OAuth App sign-in.',
    save: 'Save',
    redirectUri: 'Authorization callback URL',
    redirectHint: 'Must match the callback URL configured in the GitHub OAuth App.',
    showSecret: 'Show secret',
    hideSecret: 'Hide secret',
    copy: 'Copy',
    copied: 'Copied',
    openConsole: 'Open GitHub Developer settings',
    testLogin: 'Test Login',
    scopeHint: 'The plugin requests read:user and user:email to read the basic profile and primary email.',
    saved: 'GitHub OAuth2 configuration saved',
    loadFailed: 'Failed to load configuration',
    saveFailed: 'Failed to save configuration'
  },
  ja: {
    subtitle: 'GitHub OAuth App ログインを設定します。',
    save: '保存',
    redirectUri: 'Authorization callback URL',
    redirectHint: 'GitHub OAuth App に設定した callback URL と一致させてください。',
    showSecret: 'シークレットを表示',
    hideSecret: 'シークレットを隠す',
    copy: 'コピー',
    copied: 'コピーしました',
    openConsole: 'GitHub Developer settings を開く',
    testLogin: 'ログインをテスト',
    scopeHint: 'プラグインは基本プロフィールと主メール取得のため read:user と user:email を要求します。',
    saved: 'GitHub OAuth2 設定を保存しました',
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
  client_id: '',
  client_secret: '',
  redirect_uri: defaultRedirectUri
})
const saving = ref(false)
const showSecret = ref(false)
const notice = reactive({ type: 'success', text: '' })
const httpClient = inject('httpClient', null)

const canAuthorize = computed(() => form.client_id && form.client_secret && form.redirect_uri)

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

.wide-field {
  grid-column: 1 / -1;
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
