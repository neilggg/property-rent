import { reactive, ref } from 'vue'

/**
 * 全局品牌主题（与 Wot UI 主题变量保持一致），支持浅色 / 深色两种模式
 */
export const BRAND_COLOR = '#2F6BFF'

const LIGHT_THEME_VARS = {
  primary1: '#EEF4FF',
  primary2: '#DCE8FF',
  primary3: '#B8CFFF',
  primary4: '#8FAEFF',
  primary5: '#5C8BFF',
  primary6: '#2F6BFF',
  primary7: '#1F54E0',
  primary8: '#1842B8',
  primary9: '#12328F',
  primary10: '#0C2366'
}

const DARK_THEME_VARS = {
  primary1: '#1A2742',
  primary2: '#1F3054',
  primary3: '#263D6E',
  primary4: '#2F4D8C',
  primary5: '#4474F2',
  primary6: '#5C8BFF',
  primary7: '#7AA2FF',
  primary8: '#98B8FF',
  primary9: '#B8CFFF',
  primary10: '#DCE8FF'
}

export const themeVars = reactive({ ...LIGHT_THEME_VARS })

export const themeMode = ref('light')

const STORAGE_KEY = 'pr_theme_mode'

function applyThemeToDom(mode) {
  if (typeof document === 'undefined' || !document.documentElement) return
  document.documentElement.setAttribute('data-theme', mode)
}

/**
 * 启动时读取本地保存的主题模式
 */
export function initTheme() {
  let mode = 'light'
  try {
    if (typeof uni !== 'undefined' && uni.getStorageSync) {
      const stored = uni.getStorageSync(STORAGE_KEY)
      if (stored === 'dark') mode = 'dark'
    }
  } catch (e) {
    // 读取本地主题失败时使用浅色
  }
  themeMode.value = mode
  Object.assign(themeVars, mode === 'dark' ? DARK_THEME_VARS : LIGHT_THEME_VARS)
  applyThemeToDom(mode)
  return mode
}

/**
 * 设置主题模式：'light' | 'dark'
 */
export function setThemeMode(mode) {
  const next = mode === 'dark' ? 'dark' : 'light'
  themeMode.value = next
  Object.assign(themeVars, next === 'dark' ? DARK_THEME_VARS : LIGHT_THEME_VARS)
  applyThemeToDom(next)
  try {
    if (typeof uni !== 'undefined' && uni.setStorageSync) {
      uni.setStorageSync(STORAGE_KEY, next)
    }
  } catch (e) {
    // 忽略本地持久化失败
  }
}

export function toggleThemeMode() {
  setThemeMode(themeMode.value === 'dark' ? 'light' : 'dark')
}
