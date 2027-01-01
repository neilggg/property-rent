<template>
  <wd-config-provider :theme="themeMode" :theme-vars="themeVars" custom-class="app-page">
    <app-sidebar active="property" back />
    <app-breadcrumb :items="[{ label: '物业', url: '/pages/property/list' }, { label: '历史租客' }]" />
    <app-theme-button />
    <view class="page-body">
      <wd-cell-group v-if="property.name" insert custom-class="form-group">
        <view class="form-group-title">
          <text>物业信息</text>
        </view>
        <wd-cell title="物业名称" :value="property.name" />
        <wd-cell title="物业类型">
          <wd-tag type="primary" variant="light" size="small">{{ property.type || '未分类' }}</wd-tag>
        </wd-cell>
        <wd-cell title="地址" :value="property.address || '-'" />
        <wd-cell title="当前租客" :value="property.tenantName || '未登记'" />
      </wd-cell-group>

      <view class="section-head">
        <text class="section-title">历史租客</text>
        <text v-if="tenantHistory.length > 0" class="section-sub">{{ tenantHistory.length }}位</text>
      </view>

      <!-- 空状态 -->
      <wd-card v-if="tenantHistory.length === 0" custom-class="page-card">
        <wd-empty icon="user" :icon-size="56" tip="暂无历史租客记录" />
      </wd-card>

      <!-- 历史租客列表 -->
      <wd-card
        v-for="(tenant, idx) in tenantHistory"
        :key="idx"
        custom-class="page-card tenant-card"
      >
        <view class="tenant-head">
          <view class="tenant-head-left">
            <view class="tenant-avatar">
              <wd-icon name="user" size="16" color="var(--pr-primary)" />
            </view>
            <text class="tenant-name">{{ tenant.tenantName || '未登记' }}</text>
          </view>
          <text class="tenant-date">{{ formatHistoryDate(tenant.endTime) }}</text>
        </view>

        <view class="tenant-row" v-if="tenant.tenantPhone">
          <text class="tenant-label">电话</text>
          <text class="tenant-value">{{ tenant.tenantPhone }}</text>
        </view>
        <view class="tenant-row" v-if="tenant.tenantIdCard">
          <text class="tenant-label">身份证</text>
          <view class="tenant-value id-row">
            <text class="id-text">{{ isExpanded(idx) ? tenant.tenantIdCard : maskIdCard(tenant.tenantIdCard) }}</text>
            <wd-icon
              :name="isExpanded(idx) ? 'eye' : 'eye-invisible'"
              size="18"
              color="var(--pr-text-3)"
              custom-class="eye-icon"
              @click="toggleEye(idx)"
            />
          </view>
        </view>
        <view class="tenant-row" v-if="tenant.leaseStart || tenant.leaseEnd">
          <text class="tenant-label">租期</text>
          <text class="tenant-value">{{ tenant.leaseStart || '?' }} 至 {{ tenant.leaseEnd || '?' }}</text>
        </view>

        <view class="tenant-foot">
          <wd-button size="small" type="danger" variant="soft" round icon="delete" @click="deleteHistory(tenant, idx)">
            删除
          </wd-button>
        </view>
      </wd-card>
    </view>

    <wd-toast />
    <wd-dialog />
  </wd-config-provider>
</template>

<script>
import storage from '../../utils/storage.js'
import { themeVars, themeMode } from '../../utils/theme.js'
import { useToast } from '@wot-ui/ui/components/wd-toast'
import { useDialog } from '@wot-ui/ui/components/wd-dialog'

export default {
  setup() {
    return {
      toast: useToast(),
      dialog: useDialog(),
      themeMode
    }
  },
  data() {
    return {
      themeVars,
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
    async deleteHistory(tenant, idx) {
      let confirmed = false
      try {
        const res = await this.dialog.confirm({
          title: '确认删除',
          msg: `确定要删除历史租客"${tenant.tenantName || '未登记'}"的记录吗？`,
          confirmButtonText: '删除',
          cancelButtonText: '取消',
          confirmButtonProps: { type: 'danger' }
        })
        confirmed = res.action === 'confirm'
      } catch (e) {
        confirmed = false
      }
      if (!confirmed) return

      try {
        await storage.deleteTenantHistory(this.propertyId, tenant.id)
        this.toast.success('已删除')
        this.loadData()
      } catch (e) {
        console.error('删除历史租客失败', e)
      }
    }
  }
}
</script>

<style scoped>
.tenant-head {
  display: flex;
  flex-direction: row;
  align-items: center;
  justify-content: space-between;
  padding-bottom: 16rpx;
  border-bottom: 1rpx solid var(--pr-border);
}

.tenant-head-left {
  display: flex;
  flex-direction: row;
  align-items: center;
  min-width: 0;
}

.tenant-avatar {
  width: 56rpx;
  height: 56rpx;
  border-radius: 50%;
  background: var(--pr-primary-soft);
  display: flex;
  align-items: center;
  justify-content: center;
  margin-right: 16rpx;
  flex-shrink: 0;
}

.tenant-name {
  font-size: 30rpx;
  font-weight: 600;
  color: var(--pr-text);
}

.tenant-date {
  font-size: 22rpx;
  color: var(--pr-text-3);
  flex-shrink: 0;
  margin-left: 16rpx;
}

.tenant-row {
  display: flex;
  flex-direction: row;
  align-items: flex-start;
  padding: 12rpx 0 0;
}

.tenant-label {
  width: 110rpx;
  flex-shrink: 0;
  font-size: 24rpx;
  color: var(--pr-text-3);
  line-height: 1.6;
}

.tenant-value {
  flex: 1;
  min-width: 0;
  font-size: 26rpx;
  color: var(--pr-text-2);
  line-height: 1.6;
  word-break: break-all;
}

.id-row {
  display: flex;
  flex-direction: row;
  align-items: center;
}

.id-text {
  flex: 1;
  min-width: 0;
}

.eye-icon {
  margin-left: 16rpx;
  flex-shrink: 0;
}

.tenant-foot {
  display: flex;
  flex-direction: row;
  justify-content: flex-end;
  padding-top: 20rpx;
  margin-top: 16rpx;
  border-top: 1rpx solid var(--pr-border);
}
</style>
