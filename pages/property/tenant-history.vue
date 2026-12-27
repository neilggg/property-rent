<template>
  <view class="container">
    <view class="card" v-if="property.name">
      <view class="flex-between margin-bottom">
        <text class="text-bold text-large">{{ property.name }}</text>
        <view class="tag tag-info">{{ property.type || '未分类' }}</view>
      </view>
      <view class="info-row">
        <text class="info-label">地址</text>
        <text class="info-value">{{ property.address }}</text>
      </view>
      <view class="info-row">
        <text class="info-label">当前租客</text>
        <text class="info-value">{{ property.tenantName || '未登记' }}</text>
      </view>
    </view>

    <!-- 历史租客列表 -->
    <view class="card">
      <view class="flex-between margin-bottom">
        <text class="text-bold text-large">历史租客</text>
        <text class="text-small text-gray" v-if="tenantHistory.length > 0">{{ tenantHistory.length }}位</text>
      </view>

      <view v-if="tenantHistory.length === 0" class="empty-tip">
        <text class="empty-text">暂无历史租客记录</text>
      </view>

      <view v-for="(tenant, idx) in tenantHistory" :key="idx" class="history-item">
        <view class="history-item-top">
          <text class="history-name">{{ tenant.tenantName || '未登记' }}</text>
          <text class="history-date">{{ formatHistoryDate(tenant.endTime) }}</text>
        </view>
        <view class="history-info-row" v-if="tenant.tenantPhone">
          <text class="history-label">电话</text>
          <text class="history-value">{{ tenant.tenantPhone }}</text>
        </view>
        <view class="history-info-row" v-if="tenant.tenantIdCard">
          <text class="history-label">身份证</text>
          <view class="id-card-row">
            <text class="history-value">{{ isExpanded(idx) ? tenant.tenantIdCard : maskIdCard(tenant.tenantIdCard) }}</text>
            <text class="eye-btn" @click="toggleEye(idx)">{{ isExpanded(idx) ? '🙈' : '👁' }}</text>
          </view>
        </view>
        <view class="history-info-row" v-if="tenant.leaseStart || tenant.leaseEnd">
          <text class="history-label">租期</text>
          <text class="history-value">{{ tenant.leaseStart || '?' }} 至 {{ tenant.leaseEnd || '?' }}</text>
        </view>
        <view class="history-actions">
          <view class="history-delete-btn" @click="deleteHistory(tenant, idx)">
            <text>删除</text>
          </view>
        </view>
      </view>
    </view>
  </view>
</template>

<script>
import storage from '../../utils/storage.js'

export default {
  data() {
    return {
      propertyId: '',
      property: {},
      tenantHistory: [],
      expandedIds: {}
    }
  },
  async onLoad(options) {
    this.propertyId = options.id
    try {
      await storage.loadState()
      this.loadData()
    } catch (e) {
      console.error('加载历史租客失败', e)
    }
  },
  async onShow() {
    try {
      await storage.loadState()
      this.loadData()
    } catch (e) {
      console.error('加载历史租客失败', e)
    }
  },
  methods: {
    loadData() {
      this.property = storage.getPropertyById(this.propertyId) || {}
      this.tenantHistory = storage.getTenantHistory(this.propertyId)
    },
    maskIdCard(idCard) {
      if (!idCard || idCard.length < 10) return idCard || ''
      const len = idCard.length
      return idCard.substring(0, 5) + '*'.repeat(len - 9) + idCard.substring(len - 4)
    },
    formatHistoryDate(timestamp) {
      if (!timestamp) return ''
      const d = new Date(timestamp)
      return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`
    },
    isExpanded(idx) {
      return this.expandedIds[idx] === true
    },
    toggleEye(idx) {
      this.$set(this.expandedIds, idx, !this.expandedIds[idx])
    },
    deleteHistory(tenant, idx) {
      uni.showModal({
        title: '确认删除',
        content: `确定要删除历史租客"${tenant.tenantName || '未登记'}"的记录吗？`,
        confirmColor: '#fa3534',
        success: async (res) => {
          if (res.confirm) {
            try {
              await storage.deleteTenantHistory(this.propertyId, tenant.id)
              uni.showToast({ title: '已删除', icon: 'success' })
              this.loadData()
            } catch (e) {
              console.error('删除历史租客失败', e)
            }
          }
        }
      })
    }
  }
}
</script>

<style scoped>
.info-row {
  display: flex;
  flex-direction: row;
  padding: 12rpx 0;
  border-bottom: 1rpx solid #f8f8f8;
}

.info-row:last-child {
  border-bottom: none;
}

.info-label {
  width: 160rpx;
  color: #909399;
  font-size: 26rpx;
  flex-shrink: 0;
}

.info-value {
  flex: 1;
  font-size: 26rpx;
  color: #333;
}

.empty-tip {
  padding: 60rpx 0;
  display: flex;
  align-items: center;
  justify-content: center;
}

.empty-text {
  font-size: 28rpx;
  color: #909399;
}

.history-item {
  padding: 20rpx 0;
  border-bottom: 1rpx solid #f0f0f0;
}

.history-item:last-child {
  border-bottom: none;
}

.history-item-top {
  display: flex;
  flex-direction: row;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 12rpx;
}

.history-name {
  font-size: 30rpx;
  font-weight: 700;
  color: #333;
}

.history-date {
  font-size: 22rpx;
  color: #909399;
}

.history-info-row {
  display: flex;
  flex-direction: row;
  padding: 6rpx 0;
}

.history-label {
  width: 100rpx;
  font-size: 24rpx;
  color: #909399;
  flex-shrink: 0;
}

.history-value {
  flex: 1;
  font-size: 24rpx;
  color: #606266;
}

.id-card-row {
  flex: 1;
  display: flex;
  flex-direction: row;
  align-items: center;
}

.eye-btn {
  font-size: 36rpx;
  padding: 0 16rpx;
  flex-shrink: 0;
}

.history-actions {
  display: flex;
  flex-direction: row;
  justify-content: flex-end;
  margin-top: 12rpx;
}

.history-delete-btn {
  padding: 8rpx 24rpx;
  border-radius: 8rpx;
  background: #fef0f0;
  color: #fa3534;
  font-size: 24rpx;
}
</style>
