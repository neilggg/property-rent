<template>
  <view class="app-sidebar">
    <view class="sidebar-brand">
      <view class="brand-logo">
        <wd-icon name="home" size="20" color="#ffffff" />
      </view>
      <view class="brand-info">
        <text class="brand-name">物业收租管理</text>
        <text class="brand-sub">PROPERTY RENT</text>
      </view>
    </view>

    <view class="sidebar-menu">
      <view v-if="back" class="menu-item menu-item-back" @click="goBack">
        <wd-icon name="arrow-left" size="18" color="var(--pr-text-3)" />
        <text class="menu-label">返回</text>
      </view>
      <view
        v-for="item in menus"
        :key="item.key"
        class="menu-item"
        :class="{ 'is-active': active === item.key }"
        @click="navigate(item)"
      >
        <wd-icon :name="item.icon" size="18" :color="active === item.key ? 'var(--pr-primary)' : 'var(--pr-text-3)'" />
        <text class="menu-label">{{ item.label }}</text>
      </view>
    </view>

    <view class="sidebar-footer">
      <view class="theme-toggle" @click="toggleTheme">
        <view class="theme-toggle-left">
          <wd-icon :name="isDark ? 'moon' : 'sun'" size="16" :color="isDark ? 'var(--pr-primary)' : 'var(--pr-text-3)'" />
          <text class="theme-toggle-text">{{ isDark ? '深色模式' : '浅色模式' }}</text>
        </view>
        <view class="theme-switch" :class="{ 'is-on': isDark }">
          <view class="theme-switch-dot"></view>
        </view>
      </view>
      <view class="clock-date">{{ dateText }}</view>
      <view class="clock-time">{{ timeText }}</view>
    </view>
  </view>
</template>

<script>
import { themeMode, toggleThemeMode } from '../utils/theme.js'

export default {
  name: 'AppSidebar',
  props: {
    active: {
      type: String,
      default: ''
    },
    back: {
      type: Boolean,
      default: false
    }
  },
  data() {
    return {
      now: new Date(),
      timer: null,
      menus: [
        { key: 'home', label: '首页', icon: 'home', url: '/pages/index/index' },
        { key: 'property', label: '物业', icon: 'location', url: '/pages/property/list' },
        { key: 'statistics', label: '统计', icon: 'dashboard', url: '/pages/statistics/index' }
      ]
    }
  },
  computed: {
    isDark() {
      return themeMode.value === 'dark'
    },
    dateText() {
      const d = this.now
      const weeks = ['星期日', '星期一', '星期二', '星期三', '星期四', '星期五', '星期六']
      return `${d.getFullYear()}年${d.getMonth() + 1}月${d.getDate()}日 ${weeks[d.getDay()]}`
    },
    timeText() {
      const d = this.now
      const pad = n => String(n).padStart(2, '0')
      return `${pad(d.getHours())}:${pad(d.getMinutes())}:${pad(d.getSeconds())}`
    }
  },
  mounted() {
    this.timer = setInterval(() => {
      this.now = new Date()
    }, 1000)
  },
  beforeUnmount() {
    if (this.timer) {
      clearInterval(this.timer)
      this.timer = null
    }
  },
  methods: {
    toggleTheme() {
      toggleThemeMode()
    },
    navigate(item) {
      uni.switchTab({ url: item.url })
    },
    goBack() {
      try {
        const pages = getCurrentPages()
        if (pages && pages.length > 1) {
          uni.navigateBack()
          return
        }
      } catch (e) {
        // 获取页面栈失败时回到首页
      }
      uni.switchTab({ url: '/pages/index/index' })
    }
  }
}
</script>

<style scoped>
.app-sidebar {
  display: none;
}

@media screen and (min-width: 768px) and (min-height: 600px) {
  .app-sidebar {
    display: flex;
    flex-direction: column;
    position: fixed;
    top: 0;
    left: 0;
    bottom: 0;
    width: 220px;
    box-sizing: border-box;
    padding: 22px 14px 18px;
    background-color: var(--pr-surface);
    border-right: 1px solid var(--pr-border);
    box-shadow: 4px 0 18px var(--pr-shadow);
    z-index: 5;
  }

  .sidebar-brand {
    display: flex;
    flex-direction: row;
    align-items: center;
    padding: 0 8px 20px;
    border-bottom: 1px solid var(--pr-border);
  }

  .brand-logo {
    flex: none;
    display: flex;
    align-items: center;
    justify-content: center;
    width: 40px;
    height: 40px;
    border-radius: 12px;
    background: linear-gradient(135deg, #2f6bff 0%, #5c8bff 100%);
    box-shadow: 0 6px 14px rgba(47, 107, 255, 0.28);
  }

  .brand-info {
    display: flex;
    flex-direction: column;
    margin-left: 10px;
  }

  .brand-name {
    font-size: 16px;
    font-weight: 700;
    line-height: 22px;
    color: var(--pr-text);
    letter-spacing: 0.5px;
  }

  .brand-sub {
    font-size: 10px;
    line-height: 14px;
    color: var(--pr-text-3);
    letter-spacing: 1.2px;
  }

  .sidebar-menu {
    flex: 1;
    margin-top: 18px;
  }

  .menu-item {
    display: flex;
    flex-direction: row;
    align-items: center;
    height: 44px;
    padding: 0 14px;
    margin-bottom: 8px;
    border-radius: 10px;
    font-size: 15px;
    color: var(--pr-text-2);
    cursor: pointer;
    transition: background-color 0.2s, color 0.2s;
  }

  .menu-item:hover {
    background-color: var(--pr-surface-2);
  }

  .menu-item.is-active {
    background-color: var(--pr-primary-soft);
    color: var(--pr-primary);
    font-weight: 600;
  }

  .menu-item-back {
    color: var(--pr-text-3);
  }

  .menu-label {
    margin-left: 10px;
  }

  .sidebar-footer {
    padding: 14px 8px 6px;
    border-top: 1px solid var(--pr-border);
  }

  .theme-toggle {
    display: flex;
    flex-direction: row;
    align-items: center;
    justify-content: space-between;
    padding: 6px 0 12px;
    margin-bottom: 8px;
    border-bottom: 1px solid var(--pr-border);
    cursor: pointer;
  }

  .theme-toggle-left {
    display: flex;
    flex-direction: row;
    align-items: center;
  }

  .theme-toggle-text {
    margin-left: 8px;
    font-size: 13px;
    color: var(--pr-text-2);
  }

  .theme-switch {
    position: relative;
    width: 34px;
    height: 20px;
    border-radius: 10px;
    background-color: var(--pr-border-strong);
    transition: background-color 0.2s;
  }

  .theme-switch-dot {
    position: absolute;
    top: 2px;
    left: 2px;
    width: 16px;
    height: 16px;
    border-radius: 50%;
    background-color: #ffffff;
    box-shadow: 0 1px 3px rgba(0, 0, 0, 0.2);
    transition: transform 0.2s;
  }

  .theme-switch.is-on {
    background-color: var(--pr-primary);
  }

  .theme-switch.is-on .theme-switch-dot {
    transform: translateX(14px);
  }

  .clock-date {
    font-size: 12px;
    line-height: 18px;
    color: var(--pr-text-3);
  }

  .clock-time {
    margin-top: 2px;
    font-size: 22px;
    font-weight: 700;
    line-height: 28px;
    color: var(--pr-text);
    letter-spacing: 1px;
    font-variant-numeric: tabular-nums;
  }
}
</style>
