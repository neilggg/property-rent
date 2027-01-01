<template>
  <view class="app-breadcrumb">
    <view class="breadcrumb-inner">
      <template v-for="(item, idx) in items" :key="idx">
        <wd-icon v-if="idx > 0" name="arrow-right" size="10" color="var(--pr-text-3)" custom-class="breadcrumb-sep" />
        <text
          class="breadcrumb-item"
          :class="{ 'is-link': !!item.url, 'is-current': idx === items.length - 1 }"
          @click="navigate(item)"
        >{{ item.label }}</text>
      </template>
    </view>
  </view>
</template>

<script>
export default {
  name: 'AppBreadcrumb',
  props: {
    items: {
      type: Array,
      default: () => []
    }
  },
  methods: {
    navigate(item) {
      if (!item.url) return
      uni.switchTab({ url: item.url })
    }
  }
}
</script>

<style scoped>
.app-breadcrumb {
  display: none;
}

@media screen and (min-width: 768px) and (min-height: 600px) {
  .app-breadcrumb {
    display: block;
    position: sticky;
    top: 0;
    z-index: 4;
    background-color: var(--pr-surface);
    border-bottom: 1px solid var(--pr-border);
    box-shadow: 0 2px 10px var(--pr-shadow);
  }

  .breadcrumb-inner {
    display: flex;
    flex-direction: row;
    align-items: center;
    height: 48px;
    padding: 0 32px;
    box-sizing: border-box;
    font-size: 14px;
  }

  .breadcrumb-item {
    color: var(--pr-text-3);
    line-height: 20px;
  }

  .breadcrumb-item.is-link {
    color: var(--pr-text-2);
    cursor: pointer;
  }

  .breadcrumb-item.is-link:hover {
    color: var(--pr-primary);
  }

  .breadcrumb-item.is-current {
    color: var(--pr-text);
    font-weight: 600;
  }

  .breadcrumb-sep {
    margin: 0 8px;
  }
}
</style>
