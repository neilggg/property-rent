<template>
  <view class="mobile-theme-btn" @click="toggle">
    <wd-icon :name="isDark ? 'sun' : 'moon'" size="18" color="#ffffff" />
  </view>
</template>

<script>
import { themeMode, toggleThemeMode } from '../utils/theme.js'

export default {
  name: 'AppThemeButton',
  computed: {
    isDark() {
      return themeMode.value === 'dark'
    }
  },
  methods: {
    toggle() {
      toggleThemeMode()
    }
  }
}
</script>

<style scoped>
.mobile-theme-btn {
  display: none;
}

@media screen and (max-width: 767px), screen and (max-height: 599px) {
  .mobile-theme-btn {
    display: flex;
    align-items: center;
    justify-content: center;
    position: fixed;
    top: calc(7px + env(safe-area-inset-top));
    right: calc(10px + env(safe-area-inset-right));
    width: 30px;
    height: 30px;
    border-radius: 50%;
    background-color: rgba(255, 255, 255, 0.2);
    z-index: 999;
    cursor: pointer;
  }
}
</style>
