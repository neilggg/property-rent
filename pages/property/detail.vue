<template>
  <wd-config-provider :theme="themeMode" :theme-vars="themeVars" custom-class="app-page">
    <app-sidebar active="property" back />
    <app-breadcrumb :items="[{ label: '物业', url: '/pages/property/list' }, { label: '物业详情' }]" />
    <app-theme-button />
    <view class="page-body">
      <!-- 头部信息 -->
      <view class="hero-card">
        <view class="hero-top">
          <text class="hero-name">{{ property.name || '物业详情' }}</text>
          <wd-tag size="small" bg-color="rgba(255,255,255,0.22)" color="#ffffff">
            {{ property.type || '未分类' }}
          </wd-tag>
        </view>
        <view class="hero-rent">
          <text class="hero-rent-value">{{ formatMoney(property.monthlyRent) }}</text>
          <text class="hero-rent-unit">元/月</text>
        </view>
      </view>

      <!-- 物业基本信息 -->
      <wd-cell-group insert custom-class="form-group">
        <wd-cell title="地址" :value="property.address || '-'" />
        <wd-cell title="押金" :value="formatMoney(property.deposit) + ' 元'" />
        <wd-cell title="当前租客" :value="property.tenantName || '未登记'" />
        <wd-cell title="联系电话" :value="property.tenantPhone || '无'" is-link @click="callPhone" />
        <wd-cell v-if="property.tenantIdCard" title="身份证号">
          <view class="id-cell">
            <text class="id-value">{{ showIdCard ? property.tenantIdCard : maskedIdCard }}</text>
            <wd-icon
              :name="showIdCard ? 'eye' : 'eye-invisible'"
              size="18"
              color="var(--pr-text-3)"
              custom-class="id-eye"
              @click="showIdCard = !showIdCard"
            />
          </view>
        </wd-cell>
        <wd-cell title="租期" :value="(property.leaseStart || '未设置') + ' 至 ' + (property.leaseEnd || '未设置')" />
        <wd-cell v-if="property.notes" title="备注" :value="property.notes" />
      </wd-cell-group>

      <!-- 历史租客入口 -->
      <wd-cell-group insert custom-class="form-group">
        <wd-cell title="历史租客" value="查看" is-link prefix-icon="history" @click="goToTenantHistory" />
      </wd-cell-group>

      <!-- 编辑 / 删除 -->
      <view class="action-row">
        <wd-button type="primary" variant="soft" round icon="edit" custom-class="action-btn" @click="goToEdit">
          编辑物业
        </wd-button>
        <wd-button type="danger" variant="soft" round icon="delete" custom-class="action-btn" @click="confirmDelete">
          删除
        </wd-button>
      </view>

      <!-- 年度选择 -->
      <view class="year-bar">
        <view class="year-nav" @click="prevYear">
          <wd-icon name="arrow-left" size="14" color="var(--pr-primary)" />
        </view>
        <text class="year-text">{{ currentYear }}年</text>
        <view class="year-nav" @click="nextYear">
          <wd-icon name="arrow-right" size="14" color="var(--pr-primary)" />
        </view>
        <view class="flex-1"></view>
        <wd-button size="small" variant="text" type="primary" icon="download" @click="exportProperty">
          导出Excel
        </wd-button>
      </view>

      <!-- 年度统计概览 -->
      <wd-card custom-class="page-card">
        <template #title>
          <text class="card-title">{{ currentYear }}年租金统计</text>
        </template>
        <view class="year-stats">
          <view class="year-stat year-stat-primary">
            <text class="year-stat-label">年度应收</text>
            <text class="year-stat-value">{{ formatMoney(yearStats.totalExpected) }}</text>
          </view>
          <view class="year-stat year-stat-success">
            <text class="year-stat-label">年度实收</text>
            <text class="year-stat-value">{{ formatMoney(yearStats.totalCollected) }}</text>
          </view>
          <view class="year-stat year-stat-danger">
            <text class="year-stat-label">年度未收</text>
            <text class="year-stat-value">{{ formatMoney(yearStats.totalUncollected) }}</text>
          </view>
        </view>
        <view v-if="yearStats.totalExpected > 0" class="fee-summary">
          <view class="fee-summary-item">
            <text class="fee-summary-label">基础租金</text>
            <text class="fee-summary-value">{{ formatMoney(yearStats.totalBaseRent) }}</text>
          </view>
          <view class="fee-summary-item">
            <text class="fee-summary-label">电费</text>
            <text class="fee-summary-value">{{ formatMoney(yearStats.totalElecFee) }}</text>
          </view>
          <view class="fee-summary-item">
            <text class="fee-summary-label">水费</text>
            <text class="fee-summary-value">{{ formatMoney(yearStats.totalWaterFee) }}</text>
          </view>
          <view class="fee-summary-item">
            <text class="fee-summary-label">其他</text>
            <text class="fee-summary-value">{{ formatMoney(yearStats.totalOtherFee) }}</text>
          </view>
        </view>
      </wd-card>

      <!-- 月度租金明细 -->
      <wd-card custom-class="page-card">
        <template #title>
          <text class="card-title">月度租金明细</text>
        </template>

        <view class="month-table">
          <!-- 表头 -->
          <view class="table-row table-header">
            <text class="table-cell col-month">月份</text>
            <text class="table-cell col-amount">应收(元)</text>
            <text class="table-cell col-amount">实收(元)</text>
            <text class="table-cell col-status">状态</text>
            <text class="table-cell col-action">操作</text>
          </view>

          <!-- 月份行 -->
          <view
            v-for="m in yearStats.months"
            :key="m.month"
            class="month-block"
            :class="'row-' + m.status"
          >
            <view class="table-row">
              <view
                class="table-cell col-month"
                :class="{ 'month-clickable': m.record != null }"
                @click="m.record != null ? toggleMonth(m.month) : null"
              >
                <wd-icon
                  v-if="m.record != null"
                  :name="isMonthExpanded(m.month) ? 'arrow-down' : 'arrow-right'"
                  size="10"
                  color="var(--pr-text-3)"
                  custom-class="month-arrow"
                />
                <text>{{ m.month }}月</text>
              </view>
              <text class="table-cell col-amount">{{ formatMoney(m.expected) }}</text>
              <text class="table-cell col-amount">{{ formatMoney(m.collected) }}</text>
              <view class="table-cell col-status">
                <wd-tag :type="statusTagType(m.status)" variant="light" size="small">
                  {{ statusText(m.status) }}
                </wd-tag>
              </view>
              <view class="table-cell col-action">
                <wd-button
                  v-if="m.status === 'paid'"
                  size="mini"
                  type="primary"
                  variant="soft"
                  @click="viewReceipt(m.record)"
                >
                  收据
                </wd-button>
                <wd-button v-else size="mini" type="primary" @click="goToCollect(m.month)">
                  编辑
                </wd-button>
              </view>
            </view>

            <!-- 费用明细卡片（可折叠） -->
            <view v-if="m.record != null && isMonthExpanded(m.month)" class="fee-detail-card">
              <!-- 基础租金 -->
              <view class="fee-detail-item fee-rent">
                <view class="fee-detail-top">
                  <text class="fee-detail-name">基础租金</text>
                  <text class="fee-detail-amount">¥{{ formatMoney(m.baseRent) }}</text>
                </view>
              </view>
              <!-- 电费 -->
              <view v-if="m.electricityFee > 0 && m.record" class="fee-detail-item fee-elec">
                <view class="fee-detail-top">
                  <text class="fee-detail-name">电费</text>
                  <text class="fee-detail-amount">¥{{ formatMoney(m.electricityFee) }}</text>
                </view>
                <view class="fee-detail-info">
                  <text class="fee-info-text">上月电表 {{ m.record.electricityPrevReading || 0 }} 度</text>
                  <text class="fee-info-text">本月电表 {{ m.record.electricityCurrReading || 0 }} 度</text>
                  <text class="fee-info-text">用电 {{ ((m.record.electricityCurrReading || 0) - (m.record.electricityPrevReading || 0)) }} 度</text>
                  <text class="fee-info-text">单价 {{ m.record.electricityRate || 1.2 }} 元/度</text>
                </view>
              </view>
              <!-- 水费 -->
              <view v-if="m.waterFee > 0 && m.record" class="fee-detail-item fee-water">
                <view class="fee-detail-top">
                  <text class="fee-detail-name">水费</text>
                  <text class="fee-detail-amount">¥{{ formatMoney(m.waterFee) }}</text>
                </view>
                <view class="fee-detail-info">
                  <text class="fee-info-text">上月水表 {{ m.record.waterPrevReading || 0 }} 吨</text>
                  <text class="fee-info-text">本月水表 {{ m.record.waterCurrReading || 0 }} 吨</text>
                  <text class="fee-info-text">用水 {{ ((m.record.waterCurrReading || 0) - (m.record.waterPrevReading || 0)) }} 吨</text>
                  <text class="fee-info-text">单价 {{ m.record.waterRate || 3.67 }} 元/吨</text>
                </view>
              </view>
              <!-- 其他费用 -->
              <view v-if="m.otherFee > 0" class="fee-detail-item fee-other">
                <view class="fee-detail-top">
                  <text class="fee-detail-name">其他费用</text>
                  <text class="fee-detail-amount">¥{{ formatMoney(m.otherFee) }}</text>
                </view>
                <view v-if="m.otherFeeItems && m.otherFeeItems.length > 0" class="fee-detail-info">
                  <text v-for="(item, idx) in m.otherFeeItems" :key="idx" class="fee-info-text">
                    {{ item.name || '未命名' }}：¥{{ formatMoney(item.amount) }}
                  </text>
                </view>
              </view>
              <!-- 费用合计 -->
              <view class="fee-detail-total">
                <text class="fee-total-label">应收合计</text>
                <text class="fee-total-value">¥{{ formatMoney(m.expected) }}</text>
              </view>
            </view>
          </view>

          <!-- 合计行 -->
          <view class="table-row table-footer">
            <text class="table-cell col-month text-bold">合计</text>
            <text class="table-cell col-amount text-bold">{{ formatMoney(yearStats.totalExpected) }}</text>
            <text class="table-cell col-amount text-bold">{{ formatMoney(yearStats.totalCollected) }}</text>
            <text class="table-cell col-status"></text>
            <text class="table-cell col-action"></text>
          </view>
        </view>
      </wd-card>
    </view>

    <wd-toast />
    <wd-dialog />
  </wd-config-provider>
</template>

<script>
import storage from '../../utils/storage.js'
import excel from '../../utils/excel.js'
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
      currentYear: new Date().getFullYear(),
      currentMonth: new Date().getMonth() + 1,
      yearStats: { months: [], totalExpected: 0, totalCollected: 0, totalUncollected: 0, totalBaseRent: 0, totalElecFee: 0, totalWaterFee: 0, totalOtherFee: 0 },
      expandedMonths: {},
      showIdCard: false
    }
  },
  async onLoad(options) {
    this.propertyId = options.id
    if (options.year) this.currentYear = parseInt(options.year)
    if (options.month) this.currentMonth = parseInt(options.month)
    try {
      await storage.loadState()
      this.loadData()
    } catch (e) {
      console.error('加载物业详情失败', e)
    }
  },
  async onShow() {
    try {
      await storage.loadState()
      this.loadData()
    } catch (e) {
      console.error('加载物业详情失败', e)
    }
  },
  computed: {
    maskedIdCard() {
      const id = this.property.tenantIdCard || ''
      if (!id || id.length < 10) return id
      const len = id.length
      return id.substring(0, 5) + '*'.repeat(len - 9) + id.substring(len - 4)
    }
  },
  methods: {
    loadData() {
      this.property = storage.getPropertyById(this.propertyId) || {}
      this.yearStats = storage.getPropertyYearlyStats(this.propertyId, this.currentYear)
      if (this.yearStats && this.yearStats.months) {
        this.yearStats.months.forEach(m => {
          if (this.expandedMonths[m.month] === undefined) {
            this.$set(this.expandedMonths, m.month, m.month === this.currentMonth && m.record != null)
          }
        })
      }
    },
    toggleMonth(month) {
      this.$set(this.expandedMonths, month, !this.expandedMonths[month])
    },
    isMonthExpanded(month) {
      return this.expandedMonths[month] === true
    },
    formatMoney(amount) {
      return storage.formatMoney(amount)
    },
    maskIdCard(idCard) {
      if (!idCard || idCard.length < 10) return idCard || ''
      const len = idCard.length
      return idCard.substring(0, 5) + '*'.repeat(len - 9) + idCard.substring(len - 4)
    },
    goToTenantHistory() {
      uni.navigateTo({
        url: `/pages/property/tenant-history?id=${this.propertyId}`
      })
    },
    statusText(status) {
      const map = { paid: '已收', partial: '部分', unpaid: '未收' }
      return map[status] || '未收'
    },
    statusTagType(status) {
      const map = { paid: 'success', partial: 'warning', unpaid: 'danger' }
      return map[status] || 'danger'
    },
    prevYear() {
      this.currentYear--
      this.loadData()
    },
    nextYear() {
      this.currentYear++
      this.loadData()
    },
    goToEdit() {
      uni.navigateTo({ url: `/pages/property/edit?id=${this.propertyId}` })
    },
    goToCollect(month) {
      uni.navigateTo({
        url: `/pages/rent/collect?propertyId=${this.propertyId}&year=${this.currentYear}&month=${month}`
      })
    },
    viewReceipt(record) {
      if (!record) {
        this.toast.info('暂无收据')
        return
      }
      uni.navigateTo({ url: `/pages/rent/receipt?recordId=${record.id}` })
    },
    callPhone() {
      if (this.property.tenantPhone) {
        uni.makePhoneCall({ phoneNumber: this.property.tenantPhone })
      }
    },
    async confirmDelete() {
      let confirmed = false
      try {
        const res = await this.dialog.confirm({
          title: '确认删除',
          msg: `确定要删除物业"${this.property.name}"吗？相关租金记录也会被删除。`,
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
        await storage.deleteProperty(this.propertyId)
        this.toast.success('已删除')
        setTimeout(() => uni.navigateBack(), 1000)
      } catch (e) {
        console.error('删除物业失败', e)
      }
    },
    async exportProperty() {
      this.toast.loading('导出中...')
      try {
        await excel.generatePropertyExcel(this.propertyId, this.currentYear)
        this.toast.close()
        this.toast.success('导出成功')
      } catch (e) {
        this.toast.close()
        console.error('导出失败', e)
        this.toast.error('导出失败')
      }
    }
  }
}
</script>

<style scoped>
.hero-card {
  margin: 0 32rpx 28rpx;
  padding: 32rpx;
  border-radius: 28rpx;
  background: linear-gradient(135deg, #2F6BFF 0%, #5C8BFF 100%);
  box-shadow: 0 12rpx 32rpx rgba(47, 107, 255, 0.28);
  color: #ffffff;
}

.hero-top {
  display: flex;
  flex-direction: row;
  align-items: center;
  justify-content: space-between;
  gap: 16rpx;
}

.hero-name {
  flex: 1;
  min-width: 0;
  font-size: 38rpx;
  font-weight: 700;
  color: #ffffff;
  word-break: break-all;
}

.hero-rent {
  display: flex;
  flex-direction: row;
  align-items: baseline;
  margin-top: 20rpx;
}

.hero-rent-value {
  font-size: 60rpx;
  font-weight: 700;
  line-height: 1.1;
  color: #ffffff;
}

.hero-rent-unit {
  font-size: 24rpx;
  margin-left: 10rpx;
  color: rgba(255, 255, 255, 0.82);
}

.id-cell {
  display: flex;
  flex-direction: row;
  align-items: center;
  justify-content: flex-end;
}

.id-value {
  font-size: 28rpx;
  color: var(--pr-text-2);
  text-align: right;
  word-break: break-all;
}

.id-eye {
  margin-left: 16rpx;
  flex-shrink: 0;
}

.action-row {
  display: flex;
  flex-direction: row;
  gap: 20rpx;
  margin: 0 32rpx 28rpx;
}

.action-btn {
  flex: 1;
}

.year-bar {
  display: flex;
  flex-direction: row;
  align-items: center;
  margin: 0 32rpx 28rpx;
  padding: 14rpx 24rpx;
  background: var(--pr-surface);
  border-radius: 24rpx;
  box-shadow: 0 8rpx 28rpx var(--pr-shadow);
}

.year-nav {
  width: 56rpx;
  height: 56rpx;
  border-radius: 50%;
  background: var(--pr-primary-soft);
  display: flex;
  align-items: center;
  justify-content: center;
}

.year-text {
  margin: 0 24rpx;
  font-size: 32rpx;
  font-weight: 700;
  color: var(--pr-text);
}

.card-title {
  font-size: 32rpx;
  font-weight: 600;
  color: var(--pr-text);
}

.year-stats {
  display: flex;
  flex-direction: row;
  gap: 12rpx;
}

.year-stat {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 20rpx 8rpx;
  border-radius: 16rpx;
  background: var(--pr-surface-2);
}

.year-stat-label {
  font-size: 22rpx;
  color: var(--pr-text-3);
  margin-bottom: 8rpx;
}

.year-stat-value {
  font-size: 30rpx;
  font-weight: 700;
  color: var(--pr-text);
  word-break: break-all;
}

.year-stat-primary .year-stat-value {
  color: var(--pr-primary);
}

.year-stat-success .year-stat-value {
  color: var(--pr-success);
}

.year-stat-danger .year-stat-value {
  color: var(--pr-danger);
}

.fee-summary {
  display: flex;
  flex-direction: row;
  gap: 10rpx;
  margin-top: 18rpx;
  padding-top: 18rpx;
  border-top: 1rpx solid var(--pr-border);
}

.fee-summary-item {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 12rpx 0;
  background: var(--pr-surface-3);
  border-radius: 12rpx;
}

.fee-summary-label {
  font-size: 20rpx;
  color: var(--pr-text-3);
  margin-bottom: 4rpx;
}

.fee-summary-value {
  font-size: 24rpx;
  font-weight: 600;
  color: var(--pr-text);
}

.month-table {
  width: 100%;
}

.table-row {
  display: flex;
  flex-direction: row;
  align-items: center;
  padding: 16rpx 0;
}

.table-header {
  background: var(--pr-surface-2);
  border-radius: 12rpx;
  padding: 16rpx 0;
  font-size: 24rpx;
  font-weight: 600;
  color: var(--pr-text-2);
}

.table-footer {
  background: var(--pr-primary-soft);
  border-radius: 12rpx;
  padding: 16rpx 0;
  margin-top: 8rpx;
}

.table-cell {
  text-align: center;
  font-size: 26rpx;
  padding: 0 4rpx;
  box-sizing: border-box;
}

.col-month {
  flex: 0.9;
  display: flex;
  flex-direction: row;
  align-items: center;
  justify-content: center;
}

.col-amount {
  flex: 1;
}

.col-status {
  flex: 0.9;
  display: flex;
  flex-direction: row;
  align-items: center;
  justify-content: center;
}

.col-action {
  flex: 1.1;
  display: flex;
  flex-direction: row;
  align-items: center;
  justify-content: center;
}

.month-block {
  border-bottom: 1rpx solid var(--pr-border);
}

.month-block:last-of-type {
  border-bottom: none;
}

.month-clickable {
  cursor: pointer;
}

.month-arrow {
  margin-right: 4rpx;
}

.row-paid {
  background: rgba(22, 163, 74, 0.035);
}

.row-partial {
  background: rgba(245, 158, 11, 0.04);
}

.row-unpaid {
  background: rgba(239, 68, 68, 0.03);
}

/* 水电费明细卡片 */
.fee-detail-card {
  margin: 4rpx 0 16rpx;
  background: var(--pr-surface-2);
  border-radius: 16rpx;
  padding: 16rpx 24rpx;
}

.fee-detail-item {
  padding: 14rpx 0;
  border-bottom: 1rpx solid var(--pr-border);
}

.fee-detail-item:last-of-type {
  border-bottom: none;
}

.fee-detail-top {
  display: flex;
  flex-direction: row;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 6rpx;
}

.fee-detail-name {
  font-size: 28rpx;
  font-weight: 600;
  color: var(--pr-text);
}

.fee-detail-amount {
  font-size: 32rpx;
  font-weight: 700;
}

.fee-rent .fee-detail-name,
.fee-rent .fee-detail-amount {
  color: var(--pr-primary);
}

.fee-elec .fee-detail-name,
.fee-elec .fee-detail-amount {
  color: var(--pr-warning);
}

.fee-water .fee-detail-name,
.fee-water .fee-detail-amount {
  color: #3B82F6;
}

.fee-other .fee-detail-name,
.fee-other .fee-detail-amount {
  color: var(--pr-text-2);
}

.fee-detail-info {
  display: flex;
  flex-direction: row;
  flex-wrap: wrap;
  gap: 8rpx 24rpx;
}

.fee-info-text {
  font-size: 24rpx;
  color: var(--pr-text-2);
  line-height: 1.6;
}

.fee-detail-total {
  display: flex;
  flex-direction: row;
  align-items: center;
  justify-content: space-between;
  margin-top: 10rpx;
  padding-top: 14rpx;
  border-top: 2rpx solid var(--pr-border-strong);
}

.fee-total-label {
  font-size: 28rpx;
  font-weight: 700;
  color: var(--pr-text);
}

.fee-total-value {
  font-size: 34rpx;
  font-weight: 700;
  color: var(--pr-danger);
}
</style>
