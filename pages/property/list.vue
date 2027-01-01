<template>
  <wd-config-provider :theme="themeMode" :theme-vars="themeVars" custom-class="app-page">
    <app-sidebar active="property" />
    <app-breadcrumb :items="[{ label: '物业', url: '/pages/property/list' }, { label: '物业列表' }]" />
    <app-theme-button />
    <view class="page-body">
      <!-- 搜索栏 -->
      <view class="search-wrap">
        <wd-search v-model="keyword" placeholder="搜索物业名称、地址、租客" hide-cancel />
      </view>

      <!-- 空状态 -->
      <wd-card v-if="filteredProperties.length === 0" custom-class="page-card">
        <wd-empty
          :icon="keyword ? 'search-line' : 'folder'"
          :icon-size="64"
          :tip="keyword ? '未找到匹配的物业' : '暂无物业数据'"
        >
          <template #bottom>
            <wd-button type="primary" round icon="plus" custom-class="empty-btn" @click="goToAdd">添加物业</wd-button>
          </template>
        </wd-empty>
      </wd-card>

      <!-- 物业列表 -->
      <view v-else>
        <wd-card
          v-for="item in filteredProperties"
          :key="item.id"
          custom-class="page-card property-card"
          @click="goToDetail(item.id)"
        >
          <view class="prop-head">
            <view class="prop-title-wrap">
              <text class="prop-name">{{ item.name }}</text>
              <wd-tag type="primary" variant="light" size="small" custom-class="prop-type">
                {{ item.type || '未分类' }}
              </wd-tag>
            </view>
            <view class="prop-price">
              <text class="prop-rent">{{ formatMoney(item.monthlyRent) }}</text>
              <text class="prop-unit">元/月</text>
            </view>
          </view>

          <view class="prop-rows">
            <view class="prop-row">
              <wd-icon name="location" size="14" color="var(--pr-text-3)" />
              <text class="prop-text">{{ item.address || '未填写地址' }}</text>
            </view>
            <view class="prop-row">
              <wd-icon name="user" size="14" color="var(--pr-text-3)" />
              <text class="prop-text">{{ item.tenantName || '未登记租客' }}</text>
              <template v-if="item.tenantPhone">
                <wd-icon name="phone" size="14" color="var(--pr-text-3)" custom-class="phone-icon" />
                <text class="prop-text">{{ item.tenantPhone }}</text>
              </template>
            </view>
          </view>
        </wd-card>
      </view>
    </view>

    <!-- 悬浮添加按钮 -->
    <wd-fab
      v-if="filteredProperties.length > 0"
      type="primary"
      inactive-icon="plus"
      :expandable="false"
      custom-class="list-fab"
      @click="goToAdd"
    />
  </wd-config-provider>
</template>

<script>
import storage from '../../utils/storage.js'
import { themeVars, themeMode } from '../../utils/theme.js'

export default {
  setup() {
    return {
      themeMode
    }
  },
  data() {
    return {
      themeVars,
      properties: [],
      keyword: ''
    }
  },
  computed: {
    filteredProperties() {
      if (!this.keyword.trim()) return this.properties
      const kw = this.keyword.toLowerCase()
      return this.properties.filter(p =>
        (p.name && p.name.toLowerCase().includes(kw)) ||
        (p.address && p.address.toLowerCase().includes(kw)) ||
        (p.tenantName && p.tenantName.toLowerCase().includes(kw))
      )
    }
  },
  async onShow() {
    try {
      await storage.loadState()
      this.loadProperties()
    } catch (e) {
      console.error('加载物业列表失败', e)
    }
  },
  methods: {
    loadProperties() {
      this.properties = storage.getProperties()
    },
    formatMoney(amount) {
      return storage.formatMoney(amount)
    },
    goToDetail(id) {
      const { year, month } = storage.getCurrentYearMonth()
      uni.navigateTo({ url: `/pages/property/detail?id=${id}&year=${year}&month=${month}` })
    },
    goToAdd() {
      uni.navigateTo({ url: '/pages/property/edit' })
    }
  }
}
</script>

<style scoped>
.search-wrap {
  margin: 0 32rpx 24rpx;
  border-radius: 24rpx;
  overflow: hidden;
  box-shadow: 0 8rpx 28rpx rgba(31, 35, 41, 0.05);
}

.empty-btn {
  margin-top: 24rpx;
  min-width: 240rpx;
}

.property-card {
  transition: transform 0.15s ease;
}

.property-card:active {
  transform: scale(0.985);
}

.prop-head {
  display: flex;
  flex-direction: row;
  align-items: flex-start;
  justify-content: space-between;
}

.prop-title-wrap {
  flex: 1;
  min-width: 0;
  display: flex;
  flex-direction: row;
  align-items: center;
  flex-wrap: wrap;
  gap: 10rpx;
  padding-right: 16rpx;
}

.prop-name {
  font-size: 32rpx;
  font-weight: 600;
  color: var(--pr-text);
}

.prop-type {
  flex-shrink: 0;
}

.prop-price {
  display: flex;
  flex-direction: column;
  align-items: flex-end;
  flex-shrink: 0;
}

.prop-rent {
  font-size: 34rpx;
  font-weight: 700;
  color: var(--pr-primary);
  line-height: 1.2;
}

.prop-unit {
  font-size: 20rpx;
  color: var(--pr-text-3);
  margin-top: 4rpx;
}

.prop-rows {
  margin-top: 18rpx;
  padding-top: 16rpx;
  border-top: 1rpx solid var(--pr-border);
}

.prop-row {
  display: flex;
  flex-direction: row;
  align-items: center;
  margin-top: 10rpx;
}

.prop-row:first-child {
  margin-top: 0;
}

.prop-text {
  margin-left: 10rpx;
  font-size: 24rpx;
  color: var(--pr-text-2);
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.phone-icon {
  margin-left: 24rpx;
}
</style>
