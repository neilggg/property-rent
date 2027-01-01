<script>
import storage from './utils/storage.js'
import { initTheme } from './utils/theme.js'

export default {
  onLaunch: async function() {
    console.log('App Launch - 物业收租管理系统启动')
    initTheme()
    try {
      await storage.initSampleData()
      await storage.migrateLegacyLocalData()
    } catch (e) {
      console.error('初始化后端数据失败', e)
    }
    this.startTabBarWatcher()
  },
  methods: {
    startTabBarWatcher() {
      const tabRoutes = ['pages/index/index', 'pages/property/list', 'pages/statistics/index']

      const getActiveIndex = () => {
        let currentRoute = ''
        // H5 下优先用地址栏 hash 判断当前路由，避免直接改 hash 跳转时页面栈未及时更新
        if (typeof window !== 'undefined' && window.location && window.location.hash) {
          const match = window.location.hash.match(/^#\/?(pages\/[^?]+)/)
          if (match) currentRoute = match[1]
        }
        if (!currentRoute) {
          try {
            if (typeof getCurrentPages === 'function') {
              const pages = getCurrentPages()
              if (pages && pages.length > 0) {
                currentRoute = pages[pages.length - 1].route || ''
              }
            }
          } catch (e) {
            // 忽略获取页面栈失败，继续用 hash 判断
          }
        }
        if (!currentRoute) return -1
        for (let i = 0; i < tabRoutes.length; i++) {
          if (currentRoute.indexOf(tabRoutes[i]) !== -1) return i
        }
        return -1
      }

      const applyStyles = () => {
        if (typeof document === 'undefined') return
        const activeIndex = getActiveIndex()

        const tabItems = document.querySelectorAll('.uni-tabbar__item')
        if (!tabItems || tabItems.length === 0) return

        tabItems.forEach((item, index) => {
          const isActive = index === activeIndex
          item.classList.toggle('pr-tab-active', isActive)
          item.style.removeProperty('background-color')
        })
      }

      applyStyles()
      // 页面切换后 uni-app 会重写 tabBar 内联样式，定时与路由变化时同步高亮
      setInterval(applyStyles, 300)
      setTimeout(applyStyles, 300)
      if (typeof window !== 'undefined' && window.addEventListener) {
        window.addEventListener('hashchange', () => setTimeout(applyStyles, 50))
        window.addEventListener('popstate', () => setTimeout(applyStyles, 50))
      }
    }
  }
}
</script>

<style lang="scss">
@use '@wot-ui/ui/styles/theme/base/index.scss' as *;

/* 全局主题变量 */
/* 全局主题变量（浅色） */
page,
html {
  --pr-primary: #2F6BFF;
  --pr-primary-soft: #EEF4FF;
  --pr-primary-deep: #1F54E0;
  --pr-success: #16A34A;
  --pr-success-soft: #E9F9EF;
  --pr-warning: #F59E0B;
  --pr-warning-soft: #FFF6E5;
  --pr-danger: #EF4444;
  --pr-danger-soft: #FEECEC;
  --pr-purple-soft: #F1EEFF;
  --pr-bg: #F4F6FB;
  --pr-surface: #FFFFFF;
  --pr-surface-2: #F7F9FC;
  --pr-surface-3: #FAFBFD;
  --pr-track: #F4F6FA;
  --pr-text: #1F2329;
  --pr-text-2: #5A6475;
  --pr-text-3: #8A94A6;
  --pr-border: #EDF0F5;
  --pr-border-strong: #DCE2EC;
  --pr-shadow: rgba(31, 35, 41, 0.05);
  --pr-shadow-strong: rgba(31, 35, 41, 0.12);
}

page {
  background-color: var(--pr-bg);
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'PingFang SC', 'Hiragino Sans GB', 'Microsoft YaHei', sans-serif;
  font-size: 28rpx;
  color: var(--pr-text);
}

/* 深色主题变量 */
html[data-theme='dark'],
html[data-theme='dark'] page,
html[data-theme='dark'] .wot-theme-dark {
  --pr-primary: #5C8BFF;
  --pr-primary-soft: rgba(47, 107, 255, 0.18);
  --pr-primary-deep: #7AA2FF;
  --pr-success: #34D399;
  --pr-success-soft: rgba(52, 211, 153, 0.14);
  --pr-warning: #FBBF24;
  --pr-warning-soft: rgba(251, 191, 36, 0.14);
  --pr-danger: #F87171;
  --pr-danger-soft: rgba(248, 113, 113, 0.14);
  --pr-purple-soft: rgba(124, 92, 252, 0.16);
  --pr-bg: #0F141D;
  --pr-surface: #171E2B;
  --pr-surface-2: #1F293A;
  --pr-surface-3: #1B2434;
  --pr-track: #222D40;
  --pr-text: #E6EAF2;
  --pr-text-2: #B4BECE;
  --pr-text-3: #7E8A9E;
  --pr-border: #283346;
  --pr-border-strong: #34425B;
  --pr-shadow: rgba(0, 0, 0, 0.35);
  --pr-shadow-strong: rgba(0, 0, 0, 0.45);
  /* 统一 wot 组件深色底色，避免默认纯黑与页面卡片不协调 */
  --wot-filled-oppo: #171E2B;
  --wot-card-bg: #171E2B;
  --wot-cell-bg: #171E2B;
  --wot-cell-group-bg: #171E2B;
  --wot-search-bg: #171E2B;
  --wot-collapse-bg: #171E2B;
  --wot-input-bg: #171E2B;
}

html[data-theme='dark'] {
  background-color: #0F141D;
  color-scheme: dark;
}

html[data-theme='dark'] page {
  background-color: #0F141D;
  color: #E6EAF2;
}

.app-page {
  min-height: 100vh;
  background-color: var(--pr-bg);
  box-sizing: border-box;
  padding-left: env(safe-area-inset-left);
  padding-right: env(safe-area-inset-right);
}

html {
  -webkit-text-size-adjust: 100%;
  text-size-adjust: 100%;
  background-color: var(--pr-bg);
}

.page-body {
  padding: 24rpx 0 64rpx;
}

/* 页面卡片（wd-card 外观微调） */
.app-page .wd-card.page-card {
  margin: 0 32rpx 28rpx;
  border-radius: 24rpx;
  background-color: var(--pr-surface);
  color: var(--pr-text);
  box-shadow: 0 8rpx 28rpx var(--pr-shadow);
}

.wd-card.page-card .wd-card__title {
  padding: 28rpx 32rpx 8rpx;
}

.wd-card.page-card .wd-card__content {
  padding: 20rpx 32rpx 28rpx;
}

/* 表单分组（wd-cell-group insert 外观微调） */
.app-page .wd-cell-group--insert.form-group {
  margin: 0 32rpx 28rpx;
  border-radius: 24rpx;
  overflow: hidden;
  background: var(--pr-surface);
  box-shadow: 0 8rpx 28rpx var(--pr-shadow);
}

.app-page .form-group .wd-cell {
  padding-left: 32rpx;
  padding-right: 32rpx;
}

.app-page .form-group .wd-cell__title {
  color: var(--pr-text-2);
  font-size: 28rpx;
}

.form-group-title {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 22rpx 32rpx;
  background: var(--pr-surface-2);
  border-bottom: 1rpx solid var(--pr-border);
  border-top: 1rpx solid var(--pr-border);
  font-size: 26rpx;
  font-weight: 600;
  color: var(--pr-text-2);
}

.form-group-title:first-child {
  border-top: none;
}

.form-group-title .sub {
  font-size: 24rpx;
  font-weight: 400;
  color: var(--pr-text-3);
}

.form-block {
  padding: 24rpx 32rpx;
  background: var(--pr-surface);
  border-bottom: 1rpx solid var(--pr-border);
}

.form-block:last-child {
  border-bottom: none;
}

.form-block-label {
  display: block;
  font-size: 26rpx;
  color: var(--pr-text-2);
  margin-bottom: 16rpx;
}

.form-radio-group {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
}

.form-radio-group .wd-radio.is-button {
  margin-right: 16rpx;
  margin-bottom: 8rpx;
}

/* 单元格内嵌输入控件 */
.cell-input.wd-input {
  width: 100%;
  padding: 0;
  background: transparent;
}

.cell-input .wd-input__inner {
  text-align: right;
}

.cell-textarea.wd-textarea {
  width: 100%;
  padding: 0;
  background: transparent;
  text-align: left;
}

.cell-textarea .wd-textarea__inner {
  text-align: left;
}

/* 整行备注文本域：圆角浅灰底、固定最小高度 */
.textarea-block .cell-textarea.wd-textarea.is-compact {
  padding: 20rpx 24rpx;
  background: var(--pr-surface-2);
  border-radius: 16rpx;
  box-sizing: border-box;
}

.textarea-block .cell-textarea .wd-textarea__inner,
.textarea-block .cell-textarea .uni-textarea-wrapper {
  min-height: 120rpx;
  text-align: left;
}

/* 常用布局 / 文本工具类 */
.flex-row {
  display: flex;
  flex-direction: row;
  align-items: center;
}

.flex-between {
  display: flex;
  flex-direction: row;
  align-items: center;
  justify-content: space-between;
}

.flex-col {
  display: flex;
  flex-direction: column;
}

.flex-1 {
  flex: 1;
  min-width: 0;
}

.text-primary {
  color: var(--pr-primary);
}

.text-success {
  color: var(--pr-success);
}

.text-warning {
  color: var(--pr-warning);
}

.text-danger {
  color: var(--pr-danger);
}

.text-gray {
  color: var(--pr-text-3);
}

.text-bold {
  font-weight: 600;
}

.text-large {
  font-size: 34rpx;
}

.text-small {
  font-size: 24rpx;
}

.text-extra-small {
  font-size: 22rpx;
}

.margin-top {
  margin-top: 20rpx;
}

.margin-bottom {
  margin-bottom: 20rpx;
}

/* 卡片标题行 */
.card-head {
  display: flex;
  flex-direction: row;
  align-items: center;
  justify-content: space-between;
  width: 100%;
}

.card-head-left {
  display: flex;
  flex-direction: row;
  align-items: center;
}

.card-title {
  font-size: 32rpx;
  font-weight: 600;
  color: var(--pr-text);
}

.card-head-action {
  display: flex;
  flex-direction: row;
  align-items: center;
  gap: 6rpx;
  font-size: 24rpx;
  color: var(--pr-text-3);
}

/* 分组标题（页面级） */
.section-head {
  display: flex;
  flex-direction: row;
  align-items: center;
  justify-content: space-between;
  padding: 8rpx 40rpx 20rpx;
}

.section-title {
  font-size: 30rpx;
  font-weight: 600;
  color: var(--pr-text);
}

.section-sub {
  font-size: 24rpx;
  color: var(--pr-text-3);
}

/* 底部 tabBar 样式（H5端）：参考微信底部菜单栏 —— 白底、顶部细分割线、图标 + 文字，默认灰色，选中主题色 */
uni-tabbar .uni-tabbar-border,
.uni-tabbar .uni-tabbar-border {
  background-color: var(--pr-border) !important;
}

uni-tabbar .uni-tabbar__item,
.uni-tabbar .uni-tabbar__item {
  padding: 6px 0 !important;
  border-right: none !important;
  background-color: transparent !important;
  position: relative !important;
}

uni-tabbar .uni-tabbar__item .uni-tabbar__bd,
.uni-tabbar .uni-tabbar__item .uni-tabbar__bd {
  height: auto !important;
}

/* 图标使用 wot 图标字体绘制在文字上方 */
uni-tabbar .uni-tabbar__item .uni-tabbar__bd::before,
.uni-tabbar .uni-tabbar__item .uni-tabbar__bd::before {
  display: block;
  height: 26px;
  font-family: 'wd-icons' !important;
  font-size: 23px;
  font-weight: normal;
  line-height: 26px;
  color: var(--pr-text-3);
  -webkit-font-smoothing: antialiased;
  -moz-osx-font-smoothing: grayscale;
}

/* 各菜单图标：首页 / 物业 / 统计 */
uni-tabbar .uni-tabbar__item:nth-last-child(3) .uni-tabbar__bd::before,
.uni-tabbar .uni-tabbar__item:nth-last-child(3) .uni-tabbar__bd::before {
  content: '\e711';
}

uni-tabbar .uni-tabbar__item:nth-last-child(2) .uni-tabbar__bd::before,
.uni-tabbar .uni-tabbar__item:nth-last-child(2) .uni-tabbar__bd::before {
  content: '\e7a4';
}

uni-tabbar .uni-tabbar__item:nth-last-child(1) .uni-tabbar__bd::before,
.uni-tabbar .uni-tabbar__item:nth-last-child(1) .uni-tabbar__bd::before {
  content: '\e7c0';
}

/* 选中态：图标变为主题色 */
uni-tabbar .uni-tabbar__item.pr-tab-active .uni-tabbar__bd::before,
.uni-tabbar .uni-tabbar__item.pr-tab-active .uni-tabbar__bd::before {
  color: var(--pr-primary);
}

uni-tabbar .uni-tabbar__label,
.uni-tabbar .uni-tabbar__label,
.uni-tabbar__label {
  margin-top: 2px !important;
  font-size: 12px !important;
  font-weight: 500 !important;
  line-height: 16px !important;
  color: var(--pr-text-3) !important;
}

/* 选中态：文字变为主题色并略微加粗 */
uni-tabbar .uni-tabbar__item.pr-tab-active .uni-tabbar__label,
.uni-tabbar .uni-tabbar__item.pr-tab-active .uni-tabbar__label {
  color: var(--pr-primary) !important;
  font-weight: 600 !important;
}

/* tabBar 背景与高度（自动避开 iPhone 底部 Home 指示条安全区） */
uni-tabbar .uni-tabbar,
.uni-tabbar {
  background-color: var(--pr-surface) !important;
  height: 64px !important;
  height: calc(64px + constant(safe-area-inset-bottom)) !important;
  height: calc(64px + env(safe-area-inset-bottom)) !important;
}

/* 深色模式下 uni.showModal 登录弹窗配色 */
html[data-theme='dark'] .uni-modal {
  background-color: #1B2434;
  color: #E6EAF2;
}

html[data-theme='dark'] .uni-modal__title {
  color: #E6EAF2;
}

html[data-theme='dark'] .uni-modal__bd {
  color: #B4BECE;
}

html[data-theme='dark'] .uni-modal__btn_default {
  color: #B4BECE;
}

html[data-theme='dark'] .uni-modal__btn_primary {
  color: #5C8BFF;
}

html[data-theme='dark'] .uni-modal__input {
  background-color: #131A26;
  color: #E6EAF2;
}

/* 导航栏与 tabBar 横向避开刘海 / 挖孔安全区（横屏时生效） */
uni-page-head .uni-page-head {
  padding-left: calc(3px + env(safe-area-inset-left));
  padding-right: calc(3px + env(safe-area-inset-right));
}

uni-tabbar .uni-tabbar,
.uni-tabbar {
  padding-left: env(safe-area-inset-left) !important;
  padding-right: env(safe-area-inset-right) !important;
}

/* 物业列表悬浮添加按钮：固定在右下角；手机端避开底部 tabBar 与 Home 指示条安全区 */
.list-fab.wd-fab {
  top: auto !important;
  left: auto !important;
  right: 20px !important;
  bottom: 32px !important;
}

@media screen and (max-width: 767px), screen and (max-height: 599px) {
  .list-fab.wd-fab {
    bottom: calc(80px + constant(safe-area-inset-bottom)) !important;
    bottom: calc(80px + env(safe-area-inset-bottom)) !important;
  }
}

/* 电脑 / 平板布局（宽 >= 768px 且高 >= 600px）：隐藏底部 tabBar，左侧菜单栏 + 居中内容区 */
@media screen and (min-width: 768px) and (min-height: 600px) {
  html {
    font-size: 16px !important;
  }

  uni-tabbar {
    display: none !important;
  }

  /* 电脑 / 平板隐藏顶部导航栏，页面直接从侧边栏顶部开始 */
  uni-page-head {
    display: none !important;
  }

  .app-page {
    padding-left: 220px;
  }

  .app-page .page-body {
    width: 100%;
    box-sizing: border-box;
    padding: 24px 16px 48px;
  }
}
</style>
