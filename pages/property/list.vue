<template>
  <view class="container">
    <!-- 搜索栏 -->
    <view class="search-bar">
      <input
        :value="keyword"
        @input="onSearchInput"
        class="search-input"
        placeholder="搜索物业名称、地址、租客"
      />
    </view>

    <!-- 物业列表 -->
    <view v-if="filteredProperties.length === 0" class="empty-tip">
      <view style="margin-bottom: 20rpx;">📋</view>
      <text>暂无物业数据</text>
      <view class="btn-primary add-btn" @click="goToAdd">+ 添加物业</view>
    </view>

    <view v-else>
      <view
        v-for="item in filteredProperties"
        :key="item.id"
        class="property-card card"
        @click="goToDetail(item.id)"
      >
        <view class="flex-between">
          <view class="flex-col" style="flex: 1;">
            <view class="flex-row" style="align-items: center;">
              <text class="text-bold text-large">{{ item.name }}</text>
              <view class="tag tag-info" style="margin-left: 12rpx;">{{ item.type || '未分类' }}</view>
            </view>
            <text class="text-small text-gray margin-top">📍 {{ item.address }}</text>
            <view class="flex-row margin-top" style="gap: 20rpx;">
              <text class="text-small text-gray">租客：{{ item.tenantName || '未登记' }}</text>
              <text class="text-small text-gray" v-if="item.tenantPhone">📞 {{ item.tenantPhone }}</text>
            </view>
          </view>
          <view class="flex-col" style="align-items: flex-end;">
            <text class="text-bold text-primary text-large">{{ formatMoney(item.monthlyRent) }}</text>
            <text class="text-extra-small text-gray">元/月</text>
          </view>
        </view>
      </view>
    </view>

    <!-- 添加按钮 -->
    <view v-if="filteredProperties.length > 0" class="fab-btn" @click="goToAdd">
      <text class="fab-icon">+</text>
    </view>
  </view>
</template>

<script>
import storage from '../../utils/storage.js'

export default {
  data() {
    return {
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
    onSearchInput(e) {
      this.keyword = e.detail.value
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
.search-bar {
  margin-bottom: 20rpx;
}

.search-input {
  width: 100%;
  height: 84rpx;
  line-height: 84rpx;
  background: #fff;
  border-radius: 12rpx;
  padding: 0 24rpx;
  font-size: 28rpx;
  box-sizing: border-box;
  box-shadow: 0 2rpx 8rpx rgba(0, 0, 0, 0.04);
}

.property-card {
  transition: transform 0.2s;
}

.property-card:active {
  transform: scale(0.98);
}

.add-btn {
  margin-top: 30rpx;
  width: 60%;
  margin-left: auto;
  margin-right: auto;
}

.fab-btn {
  position: fixed;
  right: 40rpx;
  bottom: 140rpx;
  width: 100rpx;
  height: 100rpx;
  background: #2979ff;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  box-shadow: 0 8rpx 24rpx rgba(41, 121, 255, 0.4);
  z-index: 100;
}

.fab-icon {
  font-size: 56rpx;
  color: #fff;
  font-weight: 300;
  line-height: 1;
}
</style>
