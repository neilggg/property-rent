<template>
  <view class="container">
    <!-- 月份选择器 -->
    <view class="month-selector card">
      <view class="flex-between">
        <view class="flex-row" @click="prevMonth">
          <text class="arrow-btn">◀</text>
        </view>
        <view class="flex-col" style="align-items: center;" @click="showMonthPicker = true">
          <text class="text-large text-bold">{{ currentYear }}年{{ currentMonth }}月</text>
          <text class="text-small text-gray margin-top">点击查看月度汇总</text>
        </view>
        <view class="flex-row" @click="nextMonth">
          <text class="arrow-btn">▶</text>
        </view>
      </view>
    </view>

    <!-- 无数据提示 -->
    <view v-if="!hasData" class="card no-data-card">
      <text class="no-data-icon">📭</text>
      <text class="no-data-text">{{ currentYear }}年{{ currentMonth }}月暂无收租数据</text>
      <text class="no-data-hint">该月份没有在租物业或收租记录</text>
    </view>

    <!-- 汇总卡片 -->
    <view v-if="hasData" class="summary-cards">
      <view class="summary-card bg-primary">
        <text class="summary-label">应收总额</text>
        <text class="summary-value">{{ formatMoney(summary.totalExpected) }}</text>
        <text class="summary-unit">元</text>
      </view>
      <view class="summary-card bg-success">
        <text class="summary-label">已收总额</text>
        <text class="summary-value">{{ formatMoney(summary.totalCollected) }}</text>
        <text class="summary-unit">元</text>
      </view>
      <view class="summary-card bg-danger">
        <text class="summary-label">未收总额</text>
        <text class="summary-value">{{ formatMoney(summary.totalUncollected) }}</text>
        <text class="summary-unit">元</text>
      </view>
    </view>

    <!-- 收租进度 -->
    <view v-if="hasData" class="card">
      <view class="flex-between margin-bottom">
        <text class="text-bold text-large">收租进度</text>
        <text class="text-gray text-small">{{ summary.collectedCount }}/{{ summary.totalProperties }} 已收</text>
      </view>
      <view class="progress-bar">
        <view class="progress-bar-bg">
          <view class="progress-bar-fill" :style="{ width: progressPercent + '%' }"></view>
        </view>
      </view>
      <view class="flex-between margin-top">
        <view class="flex-row">
          <view class="dot dot-success"></view>
          <text class="text-small">已收 {{ summary.collectedCount }}</text>
        </view>
        <view class="flex-row">
          <view class="dot dot-warning"></view>
          <text class="text-small">部分 {{ summary.partialCount }}</text>
        </view>
        <view class="flex-row">
          <view class="dot dot-danger"></view>
          <text class="text-small">未收 {{ summary.uncollectedCount }}</text>
        </view>
      </view>
    </view>

    <!-- 未收租清单 -->
    <view v-if="hasData && summary.details.length > 0" class="card">
      <view v-if="uncollectedList.length > 0" class="uncollected-header" @click="uncollectedExpanded = !uncollectedExpanded">
        <view class="flex-row" style="align-items: center;">
          <text class="text-bold text-large">未收租清单</text>
          <view class="tag tag-danger" style="margin-left: 12rpx;">{{ uncollectedList.length }}</view>
        </view>
        <text class="toggle-text">{{ uncollectedExpanded ? '收起' : '展开' }} {{ uncollectedExpanded ? '▲' : '▼' }}</text>
      </view>
      <view v-if="uncollectedList.length > 0 && uncollectedExpanded" class="uncollected-list">
        <view v-for="group in uncollectedGroups" :key="group.type" class="type-group">
          <view class="type-group-header" @click="toggleType(group.type)">
            <view class="flex-row" style="align-items: center;">
              <text class="type-group-arrow">{{ collapsedTypes[group.type] ? '▶' : '▼' }}</text>
              <text class="type-group-name">{{ group.type }}</text>
              <view class="tag tag-danger" style="margin-left: 12rpx;">{{ group.items.length }}</view>
            </view>
            <text class="type-group-amount">{{ formatMoney(group.totalAmount) }}元</text>
          </view>
          <view v-if="!collapsedTypes[group.type]" class="type-group-body">
            <view v-for="item in group.items" :key="item.propertyId" class="uncollected-item" @click="goToCollect(item.propertyId)">
              <view class="flex-between">
                <view class="flex-col" style="flex: 1;">
                  <text class="text-bold">{{ item.propertyName }}</text>
                  <text class="text-small text-gray margin-top">{{ item.tenantName }} · {{ item.address }}</text>
                </view>
                <view class="flex-col" style="align-items: flex-end;">
                  <text class="text-bold text-danger">{{ formatMoney(item.expectedAmount) }}元</text>
                  <text v-if="item.status === 'partial'" class="text-extra-small text-gray">已收 {{ formatMoney(item.paidAmount) }}元</text>
                </view>
              </view>
              <view class="collect-btn" @click.stop="goToCollect(item.propertyId)">
                <text>去收租</text>
              </view>
            </view>
          </view>
        </view>
      </view>
      <view v-if="uncollectedList.length === 0" class="completed-tip">
        <text class="completed-icon">✓</text>
        <text class="completed-text">本月收租已完成</text>
      </view>
    </view>

    <!-- 快捷操作 -->
    <view class="quick-actions">
      <view class="quick-action-btn" @click="goToAddProperty">
        <text class="quick-action-icon">+</text>
        <text class="quick-action-text">添加物业</text>
      </view>
      <view class="quick-action-btn" @click="goToStatistics">
        <text class="quick-action-icon">📊</text>
        <text class="quick-action-text">统计报表</text>
      </view>
      <view class="quick-action-btn" @click="backupData">
        <text class="quick-action-icon">💾</text>
        <text class="quick-action-text">数据备份</text>
      </view>
      <view class="quick-action-btn" @click="triggerImport">
        <text class="quick-action-icon">📥</text>
        <text class="quick-action-text">数据导入</text>
      </view>
      <view class="quick-action-btn" @click="exportSummary">
        <text class="quick-action-icon">📤</text>
        <text class="quick-action-text">导出当月汇总</text>
      </view>
    </view>

    <!-- 月份选择弹窗 -->
    <view v-if="showMonthPicker" class="modal-mask" @click="showMonthPicker = false">
      <view class="modal-content" @click.stop>
        <view class="modal-header">
          <text class="text-large text-bold">选择月份</text>
        </view>
        <view class="year-selector flex-between margin-bottom">
          <text class="arrow-btn" @click="pickerYear--">◀</text>
          <text class="text-bold text-large">{{ pickerYear }}年</text>
          <text class="arrow-btn" @click="pickerYear++">▶</text>
        </view>
        <view class="month-grid">
          <view
            v-for="m in 12"
            :key="m"
            class="month-item"
            :class="{ active: pickerYear === currentYear && m === currentMonth }"
            @click="selectMonth(pickerYear, m)"
          >
            <text>{{ m }}月</text>
          </view>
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
    const { year, month } = storage.getCurrentYearMonth()
    return {
      currentYear: year,
      currentMonth: month,
      summary: {
        totalProperties: 0,
        totalExpected: 0,
        totalCollected: 0,
        totalUncollected: 0,
        totalBaseRent: 0,
        totalElecFee: 0,
        totalWaterFee: 0,
        totalOtherFee: 0,
        collectedCount: 0,
        uncollectedCount: 0,
        partialCount: 0,
        details: []
      },
      showMonthPicker: false,
      pickerYear: year,
      uncollectedExpanded: true,
      collapsedTypes: {},
      hasData: true
    }
  },
  computed: {
    progressPercent() {
      if (this.summary.totalProperties === 0) return 0
      return Math.round((this.summary.collectedCount / this.summary.totalProperties) * 100)
    },
    uncollectedList() {
      return this.summary.details.filter(item => item.status !== 'paid')
    },
    uncollectedGroups() {
      const typeOrder = ['出租屋', '商铺', '其他']
      const groups = {}
      this.uncollectedList.forEach(item => {
        const type = item.propertyType || '其他'
        if (!groups[type]) {
          groups[type] = { type, items: [], totalAmount: 0 }
        }
        groups[type].items.push(item)
        groups[type].totalAmount += item.expectedAmount || 0
      })
      return typeOrder.filter(t => groups[t]).map(t => groups[t])
    }
  },
  async onShow() {
    try {
      await storage.loadState()
      this.loadSummary()
    } catch (e) {
      console.error('加载数据失败', e)
    }
  },
  async onPullDownRefresh() {
    try {
      await storage.loadState()
      this.loadSummary()
    } finally {
      uni.stopPullDownRefresh()
    }
  },
  methods: {
    loadSummary() {
      this.hasData = storage.hasDataForMonth(this.currentYear, this.currentMonth)
      if (this.hasData) {
        this.summary = storage.getSummaryByMonth(this.currentYear, this.currentMonth)
      } else {
        this.summary = {
          totalProperties: 0,
          totalExpected: 0,
          totalCollected: 0,
          totalUncollected: 0,
          totalBaseRent: 0,
          totalElecFee: 0,
          totalWaterFee: 0,
          totalOtherFee: 0,
          collectedCount: 0,
          uncollectedCount: 0,
          partialCount: 0,
          details: []
        }
      }
    },
    toggleType(type) {
      this.$set(this.collapsedTypes, type, !this.collapsedTypes[type])
    },
    formatMoney(amount) {
      return storage.formatMoney(amount)
    },
    statusText(status) {
      const map = { paid: '已收', partial: '部分收', unpaid: '未收' }
      return map[status] || '未收'
    },
    statusTagClass(status) {
      const map = { paid: 'tag-success', partial: 'tag-warning', unpaid: 'tag-danger' }
      return map[status] || 'tag-danger'
    },
    prevMonth() {
      if (this.currentMonth === 1) {
        this.currentMonth = 12
        this.currentYear--
      } else {
        this.currentMonth--
      }
      this.loadSummary()
    },
    nextMonth() {
      if (this.currentMonth === 12) {
        this.currentMonth = 1
        this.currentYear++
      } else {
        this.currentMonth++
      }
      this.loadSummary()
    },
    selectMonth(year, month) {
      this.currentYear = year
      this.currentMonth = month
      this.showMonthPicker = false
      this.loadSummary()
    },
    goToDetail(id) {
      uni.navigateTo({ url: `/pages/property/detail?id=${id}&year=${this.currentYear}&month=${this.currentMonth}` })
    },
    goToCollect(id) {
      uni.navigateTo({ url: `/pages/rent/collect?propertyId=${id}&year=${this.currentYear}&month=${this.currentMonth}` })
    },
    goToAddProperty() {
      uni.navigateTo({ url: '/pages/property/edit' })
    },
    goToStatistics() {
      uni.switchTab({ url: '/pages/statistics/index' })
    },
    async exportSummary() {
      if (this.summary.details.length === 0) {
        uni.showToast({ title: '暂无数据可导出', icon: 'none' })
        return
      }
      uni.showLoading({ title: '导出中...' })
      try {
        await excel.generateSummaryExcel(this.currentYear, this.currentMonth)
        uni.showToast({ title: '导出成功', icon: 'success' })
      } catch (e) {
        console.error('导出失败', e)
      } finally {
        uni.hideLoading()
      }
    },
    backupData() {
      uni.showModal({
        title: '数据备份',
        content: '将导出后端所有物业、租金记录、设置等数据为JSON文件，是否继续？',
        success: async (res) => {
          if (res.confirm) {
            let backupObj
            try {
              backupObj = await storage.exportAllData()
            } catch (e) {
              return
            }
            const jsonStr = JSON.stringify(backupObj, null, 2)
            const now = new Date()
            const pad = (n) => String(n).padStart(2, '0')
            const filename = `物业收租备份_${now.getFullYear()}${pad(now.getMonth() + 1)}${pad(now.getDate())}.json`

            // H5 环境使用 Blob 下载
            // #ifdef H5
            const blob = new Blob([jsonStr], { type: 'application/json' })
            const url = URL.createObjectURL(blob)
            const a = document.createElement('a')
            a.href = url
            a.download = filename
            document.body.appendChild(a)
            a.click()
            document.body.removeChild(a)
            URL.revokeObjectURL(url)
            uni.showToast({ title: '备份成功', icon: 'success' })
            // #endif

            // #ifndef H5
            uni.showToast({ title: '仅支持H5环境备份', icon: 'none' })
            // #endif
          }
        }
      })
    },
    triggerImport() {
      uni.showModal({
        title: '数据导入',
        content: '导入将覆盖当前所有数据，请确保已备份当前数据。是否继续？',
        confirmColor: '#fa3534',
        success: (res) => {
          if (res.confirm) {
            // #ifdef H5
            this.createFileInput()
            // #endif

            // #ifndef H5
            uni.showToast({ title: '仅支持H5环境导入', icon: 'none' })
            // #endif
          }
        }
      })
    },
    createFileInput() {
      // 动态创建 file input 元素
      const existing = document.getElementById('hiddenFileInput')
      if (existing) {
        existing.remove()
      }
      const input = document.createElement('input')
      input.id = 'hiddenFileInput'
      input.type = 'file'
      input.accept = '.json'
      input.style.cssText = 'position:absolute;top:-9999px;left:-9999px;opacity:0;'
      input.addEventListener('change', (e) => {
        this.handleFileImport(e)
      })
      document.body.appendChild(input)
      input.click()
    },
    handleFileImport(event) {
      const file = event.target.files[0]
      if (!file) return

      const reader = new FileReader()
      reader.onload = async (e) => {
        try {
          const backupData = JSON.parse(e.target.result)
          const result = await storage.importAllData(backupData)
          if (result.success) {
            uni.showToast({ title: result.message, icon: 'none', duration: 3000 })
            this.loadSummary()
          } else {
            uni.showModal({
              title: '导入失败',
              content: result.message,
              showCancel: false
            })
          }
        } catch (err) {
          const raw = (err && err.message) || ''
          const isJsonError = raw.indexOf('JSON') !== -1 || raw.indexOf('token') !== -1
          uni.showModal({
            title: '导入失败',
            content: (!raw || isJsonError) ? '文件格式不正确，请选择有效的备份文件' : raw,
            showCancel: false
          })
        }
        // 清理 input 元素
        const input = document.getElementById('hiddenFileInput')
        if (input) input.remove()
      }
      reader.onerror = () => {
        uni.showToast({ title: '读取文件失败', icon: 'none' })
        const input = document.getElementById('hiddenFileInput')
        if (input) input.remove()
      }
      reader.readAsText(file)
    }
  }
}
</script>

<style scoped>
.month-selector {
  text-align: center;
}

.arrow-btn {
  font-size: 32rpx;
  padding: 10rpx 30rpx;
  color: #2979ff;
}

.summary-cards {
  display: flex;
  flex-direction: row;
  gap: 12rpx;
  margin-bottom: 20rpx;
}

.summary-card {
  flex: 1;
  border-radius: 16rpx;
  padding: 24rpx 16rpx;
  display: flex;
  flex-direction: column;
  align-items: center;
}

.summary-label {
  font-size: 22rpx;
  color: rgba(255, 255, 255, 0.85);
  margin-bottom: 8rpx;
}

.summary-value {
  font-size: 36rpx;
  font-weight: 700;
  color: #fff;
}

.summary-unit {
  font-size: 20rpx;
  color: rgba(255, 255, 255, 0.7);
  margin-top: 4rpx;
}

.bg-primary { background: linear-gradient(135deg, #2979ff, #1c6fe8); }
.bg-success { background: linear-gradient(135deg, #19be6b, #16a05d); }
.bg-danger { background: linear-gradient(135deg, #fa3534, #d63031); }

.progress-bar {
  margin: 10rpx 0;
}

.progress-bar-bg {
  height: 16rpx;
  background: #ebeef5;
  border-radius: 8rpx;
  overflow: hidden;
}

.progress-bar-fill {
  height: 100%;
  background: linear-gradient(90deg, #19be6b, #2bd47e);
  border-radius: 8rpx;
  transition: width 0.3s ease;
}

.dot {
  width: 16rpx;
  height: 16rpx;
  border-radius: 50%;
  margin-right: 8rpx;
}

.dot-success { background: #19be6b; }
.dot-warning { background: #ff9900; }
.dot-danger { background: #fa3534; }

.rent-item {
  padding: 24rpx 0;
  border-bottom: 1rpx solid #f0f0f0;
}

.rent-item:last-child {
  border-bottom: none;
}

.collect-btn {
  margin-top: 16rpx;
  background: #2979ff;
  color: #fff;
  text-align: center;
  padding: 12rpx 0;
  border-radius: 8rpx;
  font-size: 26rpx;
}

.uncollected-header {
  display: flex;
  flex-direction: row;
  justify-content: space-between;
  align-items: center;
  padding-bottom: 16rpx;
  border-bottom: 1rpx solid #f0f0f0;
}

.toggle-text {
  font-size: 24rpx;
  color: #909399;
}

.uncollected-list {
  padding-top: 8rpx;
}

.type-group {
  margin-bottom: 8rpx;
}

.type-group-header {
  display: flex;
  flex-direction: row;
  justify-content: space-between;
  align-items: center;
  padding: 16rpx 0;
  border-bottom: 1rpx solid #f0f0f0;
}

.type-group-arrow {
  font-size: 24rpx;
  color: #909399;
  margin-right: 8rpx;
}

.type-group-name {
  font-size: 28rpx;
  font-weight: 600;
  color: #303133;
}

.type-group-amount {
  font-size: 26rpx;
  font-weight: 600;
  color: #fa3534;
}

.type-group-body {
  padding-top: 4rpx;
}

.uncollected-item {
  padding: 20rpx 0;
  border-bottom: 1rpx solid #f5f5f5;
}

.uncollected-item:last-child {
  border-bottom: none;
}

.text-danger {
  color: #fa3534;
}

.completed-tip {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 40rpx 0;
}

.completed-icon {
  font-size: 64rpx;
  color: #19be6b;
  font-weight: bold;
  margin-bottom: 12rpx;
}

.completed-text {
  font-size: 30rpx;
  color: #19be6b;
  font-weight: 600;
}

.fee-breakdown {
  display: flex;
  flex-direction: row;
  gap: 12rpx;
  flex-wrap: wrap;
}

.fee-breakdown-item {
  flex: 1;
  min-width: 160rpx;
  background: #f5f6fa;
  border-radius: 12rpx;
  padding: 20rpx 16rpx;
  display: flex;
  flex-direction: column;
  align-items: center;
}

.fee-breakdown-label {
  font-size: 22rpx;
  color: #909399;
  margin-bottom: 8rpx;
}

.fee-breakdown-value {
  font-size: 28rpx;
  font-weight: 600;
  color: #333;
}

.quick-actions {
  display: flex;
  flex-direction: row;
  flex-wrap: wrap;
  gap: 20rpx;
  margin-top: 10rpx;
}

.quick-action-btn {
  flex: 1;
  min-width: calc(50% - 10rpx);
  background: #fff;
  border-radius: 16rpx;
  padding: 30rpx 0;
  display: flex;
  flex-direction: column;
  align-items: center;
  box-shadow: 0 2rpx 12rpx rgba(0, 0, 0, 0.06);
}

.quick-action-icon {
  font-size: 48rpx;
  margin-bottom: 8rpx;
}

.quick-action-text {
  font-size: 26rpx;
  color: #333;
}

.no-data-card {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 80rpx 40rpx;
}

.no-data-icon {
  font-size: 80rpx;
  margin-bottom: 24rpx;
}

.no-data-text {
  font-size: 32rpx;
  color: #606266;
  font-weight: 600;
  margin-bottom: 12rpx;
}

.no-data-hint {
  font-size: 24rpx;
  color: #909399;
}

/* 弹窗样式 */
.modal-mask {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.5);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 999;
}

.modal-content {
  background: #fff;
  border-radius: 20rpx;
  padding: 40rpx;
  width: 80%;
  max-width: 600rpx;
}

.modal-header {
  text-align: center;
  margin-bottom: 30rpx;
}

.year-selector {
  margin-bottom: 24rpx;
  padding: 0 20rpx;
}

.month-grid {
  display: flex;
  flex-wrap: wrap;
  gap: 16rpx;
}

.month-item {
  width: calc((100% - 48rpx) / 4);
  text-align: center;
  padding: 20rpx 0;
  border-radius: 12rpx;
  background: #f5f6fa;
  font-size: 28rpx;
}

.month-item.active {
  background: #2979ff;
  color: #fff;
  font-weight: 600;
}
</style>
