<template>
  <view class="container">
    <!-- 物业基本信息 -->
    <view class="card">
      <view class="flex-between margin-bottom">
        <text class="text-bold text-large">{{ property.name }}</text>
        <view class="tag tag-info">{{ property.type || '未分类' }}</view>
      </view>
      <view class="info-row">
        <text class="info-label">地址</text>
        <text class="info-value">{{ property.address }}</text>
      </view>
      <view class="info-row">
        <text class="info-label">月租金</text>
        <text class="info-value text-primary text-bold">{{ formatMoney(property.monthlyRent) }} 元</text>
      </view>
      <view class="info-row">
        <text class="info-label">押金</text>
        <text class="info-value">{{ formatMoney(property.deposit) }} 元</text>
      </view>
      <view class="info-row">
        <text class="info-label">当前租客</text>
        <text class="info-value">{{ property.tenantName || '未登记' }}</text>
      </view>
      <view class="info-row">
        <text class="info-label">电话</text>
        <text class="info-value" @click="callPhone">{{ property.tenantPhone || '无' }}</text>
      </view>
      <view class="info-row" v-if="property.tenantIdCard">
        <text class="info-label">身份证</text>
        <view class="id-card-row">
          <text class="info-value">{{ showIdCard ? property.tenantIdCard : maskedIdCard }}</text>
          <text class="eye-btn" @click="showIdCard = !showIdCard">{{ showIdCard ? '🙈' : '👁' }}</text>
        </view>
      </view>
      <view class="info-row">
        <text class="info-label">租期</text>
        <text class="info-value">{{ property.leaseStart || '未设置' }} 至 {{ property.leaseEnd || '未设置' }}</text>
      </view>
      <view class="info-row" v-if="property.notes">
        <text class="info-label">备注</text>
        <text class="info-value">{{ property.notes }}</text>
      </view>

      <!-- 历史租客按钮 -->
      <view class="divider"></view>
      <view class="history-btn" @click="goToTenantHistory">
        <text>历史租客</text>
        <text class="history-btn-arrow">▶</text>
      </view>

      <view class="divider"></view>
      <view class="flex-row" style="gap: 20rpx;">
        <view class="action-btn edit-btn" @click="goToEdit">
          <text>编辑</text>
        </view>
        <view class="action-btn delete-btn" @click="confirmDelete">
          <text>删除</text>
        </view>
      </view>
    </view>

    <!-- 年度选择 -->
    <view class="card">
      <view class="flex-between">
        <view class="flex-row" style="align-items: center; gap: 20rpx;">
          <text class="arrow-btn" @click="prevYear">◀</text>
          <text class="text-bold text-large">{{ currentYear }}年</text>
          <text class="arrow-btn" @click="nextYear">▶</text>
        </view>
        <text class="text-primary text-small" @click="exportProperty">导出Excel</text>
      </view>
    </view>

    <!-- 年度统计概览 -->
    <view class="card">
      <view class="flex-between margin-bottom">
        <text class="text-bold">{{ currentYear }}年租金统计</text>
      </view>
      <view class="year-stats">
        <view class="year-stat-item">
          <text class="year-stat-label">年度应收</text>
          <text class="year-stat-value text-primary">{{ formatMoney(yearStats.totalExpected) }}</text>
        </view>
        <view class="year-stat-item">
          <text class="year-stat-label">年度实收</text>
          <text class="year-stat-value text-success">{{ formatMoney(yearStats.totalCollected) }}</text>
        </view>
        <view class="year-stat-item">
          <text class="year-stat-label">年度未收</text>
          <text class="year-stat-value text-danger">{{ formatMoney(yearStats.totalUncollected) }}</text>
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
    </view>

    <!-- 月度租金明细 -->
    <view class="card">
      <view class="flex-between margin-bottom">
        <text class="text-bold text-large">月度租金明细</text>
      </view>

      <view class="month-table">
        <!-- 表头 -->
        <view class="table-row table-header">
          <text class="table-cell" style="flex: 0.5;">月份</text>
          <text class="table-cell" style="flex: 1;">应收(元)</text>
          <text class="table-cell" style="flex: 1;">实收(元)</text>
          <text class="table-cell" style="flex: 0.8;">状态</text>
          <text class="table-cell" style="flex: 1;">操作</text>
        </view>

        <!-- 月份行 -->
        <view
          v-for="m in yearStats.months"
          :key="m.month"
          class="table-row-wrap"
          :class="{ 'row-paid': m.status === 'paid', 'row-partial': m.status === 'partial', 'row-unpaid': m.status === 'unpaid' }"
        >
          <view class="table-row">
            <view
              class="table-cell month-cell"
              style="flex: 0.5;"
              :class="{ 'month-clickable': m.record != null }"
              @click="m.record != null ? toggleMonth(m.month) : null"
            >
              <text v-if="m.record != null" class="toggle-arrow">{{ isMonthExpanded(m.month) ? '▼' : '▶' }}</text>
              <text>{{ m.month }}月</text>
            </view>
            <text class="table-cell" style="flex: 1;">{{ formatMoney(m.expected) }}</text>
            <text class="table-cell" style="flex: 1;">{{ formatMoney(m.collected) }}</text>
            <view class="table-cell" style="flex: 0.8;">
              <view class="tag" :class="statusTagClass(m.status)">
                {{ statusText(m.status) }}
              </view>
            </view>
            <view class="table-cell" style="flex: 1;">
              <view v-if="m.status === 'paid'" class="mini-btn" @click="viewReceipt(m.record)">
                <text class="text-primary">打印收据</text>
              </view>
              <view v-else class="mini-btn collect-mini-btn" @click="goToCollect(m.month)">
                <text>编辑</text>
              </view>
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
          <text class="table-cell text-bold" style="flex: 0.5;">合计</text>
          <text class="table-cell text-bold" style="flex: 1;">{{ formatMoney(yearStats.totalExpected) }}</text>
          <text class="table-cell text-bold" style="flex: 1;">{{ formatMoney(yearStats.totalCollected) }}</text>
          <text class="table-cell" style="flex: 0.8;"></text>
          <text class="table-cell" style="flex: 1;"></text>
        </view>
      </view>
    </view>
  </view>
</template>

<script>
import storage from '../../utils/storage.js'
import excel from '../../utils/excel.js'

export default {
  data() {
    return {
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
    statusTagClass(status) {
      const map = { paid: 'tag-success', partial: 'tag-warning', unpaid: 'tag-danger' }
      return map[status] || 'tag-danger'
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
        uni.showToast({ title: '暂无收据', icon: 'none' })
        return
      }
      uni.navigateTo({ url: `/pages/rent/receipt?recordId=${record.id}` })
    },
    callPhone() {
      if (this.property.tenantPhone) {
        uni.makePhoneCall({ phoneNumber: this.property.tenantPhone })
      }
    },
    confirmDelete() {
      uni.showModal({
        title: '确认删除',
        content: `确定要删除物业"${this.property.name}"吗？相关租金记录也会被删除。`,
        confirmColor: '#fa3534',
        success: async (res) => {
          if (res.confirm) {
            try {
              await storage.deleteProperty(this.propertyId)
              uni.showToast({ title: '已删除', icon: 'success' })
              setTimeout(() => uni.navigateBack(), 1000)
            } catch (e) {
              console.error('删除物业失败', e)
            }
          }
        }
      })
    },
    async exportProperty() {
      uni.showLoading({ title: '导出中...' })
      try {
        await excel.generatePropertyExcel(this.propertyId, this.currentYear)
        uni.showToast({ title: '导出成功', icon: 'success' })
      } catch (e) {
        console.error('导出失败', e)
      } finally {
        uni.hideLoading()
      }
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
  width: 140rpx;
  color: #909399;
  font-size: 26rpx;
  flex-shrink: 0;
}

.info-value {
  flex: 1;
  font-size: 26rpx;
  color: #333;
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

/* 历史租客按钮 */
.history-btn {
  display: flex;
  flex-direction: row;
  align-items: center;
  justify-content: space-between;
  padding: 20rpx 24rpx;
  background: #f0f7ff;
  border-radius: 12rpx;
  font-size: 28rpx;
  font-weight: 600;
  color: #2979ff;
}

.history-btn-arrow {
  font-size: 24rpx;
  color: #2979ff;
}

.action-btn {
  flex: 1;
  text-align: center;
  padding: 16rpx 0;
  border-radius: 10rpx;
  font-size: 28rpx;
}

.edit-btn {
  background: #e8f0ff;
  color: #2979ff;
}

.delete-btn {
  background: #fef0f0;
  color: #fa3534;
}

.arrow-btn {
  font-size: 28rpx;
  padding: 6rpx 16rpx;
  color: #2979ff;
}

.year-stats {
  display: flex;
  flex-direction: row;
  gap: 12rpx;
}

.year-stat-item {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 16rpx 0;
  background: #f5f6fa;
  border-radius: 12rpx;
}

.year-stat-label {
  font-size: 22rpx;
  color: #909399;
  margin-bottom: 8rpx;
}

.year-stat-value {
  font-size: 30rpx;
  font-weight: 700;
}

.fee-summary {
  display: flex;
  flex-direction: row;
  gap: 10rpx;
  margin-top: 16rpx;
  padding-top: 16rpx;
  border-top: 1rpx solid #f0f0f0;
}

.fee-summary-item {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 12rpx 0;
  background: #fafbfc;
  border-radius: 8rpx;
}

.fee-summary-label {
  font-size: 20rpx;
  color: #909399;
  margin-bottom: 4rpx;
}

.fee-summary-value {
  font-size: 24rpx;
  font-weight: 600;
  color: #333;
}

.month-table {
  width: 100%;
}

.table-row {
  display: flex;
  flex-direction: row;
  align-items: center;
  padding: 16rpx 0;
  border-bottom: 1rpx solid #f0f0f0;
}

.table-row-wrap {
  padding: 0 8rpx;
  border-bottom: 1rpx solid #f0f0f0;
}

/* 水电费明细卡片 */
.fee-detail-card {
  margin: 8rpx 0 12rpx;
  background: #f8f9fb;
  border-radius: 12rpx;
  padding: 16rpx 20rpx;
}

.fee-detail-item {
  padding: 14rpx 0;
  border-bottom: 1rpx solid #eaecef;
}

.fee-detail-item:last-of-type {
  border-bottom: none;
}

.fee-detail-top {
  display: flex;
  flex-direction: row;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 8rpx;
}

.fee-detail-name {
  font-size: 30rpx;
  font-weight: 700;
  color: #333;
}

.fee-detail-amount {
  font-size: 34rpx;
  font-weight: 700;
}

.fee-elec .fee-detail-name {
  color: #e6a23c;
}

.fee-elec .fee-detail-amount {
  color: #e6a23c;
}

.fee-rent .fee-detail-name {
  color: #2979ff;
}

.fee-rent .fee-detail-amount {
  color: #2979ff;
}

.fee-water .fee-detail-name {
  color: #409eff;
}

.fee-water .fee-detail-amount {
  color: #409eff;
}

.fee-other .fee-detail-name {
  color: #909399;
}

.fee-other .fee-detail-amount {
  color: #909399;
}

.fee-detail-info {
  display: flex;
  flex-direction: row;
  flex-wrap: wrap;
  gap: 8rpx 24rpx;
}

.fee-info-text {
  font-size: 26rpx;
  color: #606266;
  line-height: 1.6;
}

.fee-detail-total {
  display: flex;
  flex-direction: row;
  align-items: center;
  justify-content: space-between;
  margin-top: 12rpx;
  padding-top: 12rpx;
  border-top: 2rpx solid #dcdfe6;
}

.fee-total-label {
  font-size: 30rpx;
  font-weight: 700;
  color: #333;
}

.fee-total-value {
  font-size: 36rpx;
  font-weight: 700;
  color: #fa3534;
}

.table-header {
  background: #f5f6fa;
  border-radius: 8rpx;
  padding: 16rpx 8rpx;
  font-weight: 600;
  font-size: 26rpx;
  color: #606266;
}

.table-footer {
  background: #f0f7ff;
  border-radius: 8rpx;
  padding: 16rpx 8rpx;
  border-bottom: none;
  margin-top: 4rpx;
}

.table-cell {
  text-align: center;
  font-size: 28rpx;
  padding: 0 4rpx;
}

.row-paid {
  background: rgba(25, 190, 107, 0.04);
}

.row-partial {
  background: rgba(255, 153, 0, 0.04);
}

.row-unpaid {
  background: rgba(250, 53, 52, 0.03);
}

.mini-btn {
  padding: 10rpx 20rpx;
  border-radius: 8rpx;
  background: #e8f0ff;
  display: inline-block;
  font-size: 26rpx;
}

.collect-mini-btn {
  background: #2979ff;
}

.collect-mini-btn text {
  color: #fff !important;
}

.month-cell {
  display: flex;
  flex-direction: row;
  align-items: center;
  justify-content: center;
  gap: 6rpx;
}

.month-clickable {
  cursor: pointer;
}

.toggle-arrow {
  font-size: 22rpx;
  color: #909399;
}
</style>
