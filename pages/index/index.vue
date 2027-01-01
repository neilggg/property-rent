<template>
  <wd-config-provider :theme="themeMode" :theme-vars="themeVars" custom-class="app-page">
    <app-sidebar active="home" />
    <app-breadcrumb :items="[{ label: '首页' }]" />
    <app-theme-button />
    <view class="page-body">
      <!-- 月份切换 -->
      <view class="month-bar">
        <view class="month-nav" @click="prevMonth">
          <wd-icon name="arrow-left" size="16" color="var(--pr-primary)" />
        </view>
        <view class="month-center" @click="openMonthPicker">
          <text class="month-title">{{ currentYear }}年{{ currentMonth }}月</text>
          <text class="month-sub">点击切换月份</text>
        </view>
        <view class="month-nav" @click="nextMonth">
          <wd-icon name="arrow-right" size="16" color="var(--pr-primary)" />
        </view>
      </view>

      <!-- 无数据提示 -->
      <wd-card v-if="!hasData" custom-class="page-card">
        <wd-empty
          icon="empty"
          :icon-size="64"
          :tip="currentYear + '年' + currentMonth + '月暂无收租数据'"
        >
          <template #bottom>
            <text class="empty-hint">该月份没有在租物业或收租记录</text>
          </template>
        </wd-empty>
      </wd-card>

      <!-- 汇总卡片 -->
      <view v-if="hasData" class="summary-cards">
        <view class="summary-card summary-primary">
          <text class="summary-label">应收总额</text>
          <text class="summary-value">{{ formatMoney(summary.totalExpected) }}</text>
          <text class="summary-unit">元</text>
        </view>
        <view class="summary-card summary-success">
          <text class="summary-label">已收总额</text>
          <text class="summary-value">{{ formatMoney(summary.totalCollected) }}</text>
          <text class="summary-unit">元</text>
        </view>
        <view class="summary-card summary-danger">
          <text class="summary-label">未收总额</text>
          <text class="summary-value">{{ formatMoney(summary.totalUncollected) }}</text>
          <text class="summary-unit">元</text>
        </view>
      </view>

      <!-- 收租进度 -->
      <wd-card v-if="hasData" custom-class="page-card">
        <template #title>
          <view class="card-head">
            <text class="card-title">收租进度</text>
            <text class="card-sub">{{ summary.collectedCount }}/{{ summary.totalProperties }} 已收</text>
          </view>
        </template>
        <wd-progress :percentage="progressPercent" :color="brandColor" />
        <view class="progress-legend">
          <wd-tag type="success" variant="light" size="small">已收 {{ summary.collectedCount }}</wd-tag>
          <wd-tag type="warning" variant="light" size="small">部分 {{ summary.partialCount }}</wd-tag>
          <wd-tag type="danger" variant="light" size="small">未收 {{ summary.uncollectedCount }}</wd-tag>
        </view>
      </wd-card>

      <!-- 未收租清单 -->
      <wd-card v-if="hasData && summary.details.length > 0" custom-class="page-card">
        <template #title>
          <view class="card-head">
            <view class="card-head-left">
              <text class="card-title">未收租清单</text>
              <wd-tag v-if="uncollectedList.length > 0" type="danger" size="small" custom-class="head-tag">
                {{ uncollectedList.length }}
              </wd-tag>
            </view>
            <view
              v-if="uncollectedList.length > 0"
              class="card-head-action"
              @click="uncollectedExpanded = !uncollectedExpanded"
            >
              <text>{{ uncollectedExpanded ? '收起' : '展开' }}</text>
              <wd-icon :name="uncollectedExpanded ? 'arrow-up' : 'arrow-down'" size="12" color="var(--pr-text-3)" />
            </view>
          </view>
        </template>

        <view v-if="uncollectedList.length === 0" class="completed-tip">
          <wd-icon name="check-circle-fill" size="28" color="var(--pr-success)" />
          <text class="completed-text">本月收租已完成</text>
        </view>

        <wd-collapse v-else-if="uncollectedExpanded" v-model="expandedTypes">
          <wd-collapse-item
            v-for="group in uncollectedGroups"
            :key="group.type"
            :name="group.type"
            custom-body-class="uncollected-body"
          >
            <template #title>
              <view class="group-head">
                <view class="group-head-left">
                  <text class="group-name">{{ group.type }}</text>
                  <wd-tag type="danger" variant="light" size="small">{{ group.items.length }}</wd-tag>
                </view>
                <text class="group-amount">¥{{ formatMoney(group.totalAmount) }}</text>
              </view>
            </template>

            <view
              v-for="item in group.items"
              :key="item.propertyId"
              class="uncollected-item"
              @click="goToCollect(item.propertyId)"
            >
              <view class="uncollected-info">
                <view class="item-title-row">
                  <text class="item-name">{{ item.propertyName }}</text>
                  <wd-tag v-if="item.status === 'partial'" type="warning" variant="light" size="small" custom-class="item-tag">
                    部分
                  </wd-tag>
                </view>
                <text class="item-sub">{{ item.tenantName || '未登记租客' }} · {{ item.address || '未填写地址' }}</text>
              </view>
              <view class="uncollected-right">
                <text class="item-amount">¥{{ formatMoney(item.expectedAmount) }}</text>
                <wd-button size="mini" type="primary" round @click.stop="goToCollect(item.propertyId)">去收租</wd-button>
              </view>
            </view>
          </wd-collapse-item>
        </wd-collapse>
      </wd-card>

      <!-- 快捷操作 -->
      <wd-card custom-class="page-card quick-card">
        <view class="quick-grid">
          <view class="quick-item" @click="goToAddProperty">
            <view class="quick-icon">
              <wd-icon name="plus" size="20" color="var(--pr-primary)" />
            </view>
            <text class="quick-label">添加物业</text>
          </view>
          <view class="quick-item" @click="goToStatistics">
            <view class="quick-icon quick-icon-green">
              <wd-icon name="dashboard" size="20" color="var(--pr-success)" />
            </view>
            <text class="quick-label">统计报表</text>
          </view>
          <view class="quick-item" @click="backupData">
            <view class="quick-icon quick-icon-orange">
              <wd-icon name="download" size="20" color="var(--pr-warning)" />
            </view>
            <text class="quick-label">数据备份</text>
          </view>
          <view class="quick-item" @click="triggerImport">
            <view class="quick-icon quick-icon-purple">
              <wd-icon name="upload" size="20" color="#7C5CFC" />
            </view>
            <text class="quick-label">数据导入</text>
          </view>
          <view class="quick-item" @click="exportSummary">
            <view class="quick-icon quick-icon-red">
              <wd-icon name="file" size="20" color="var(--pr-danger)" />
            </view>
            <text class="quick-label">导出当月汇总</text>
          </view>
        </view>
      </wd-card>
    </view>

    <!-- 月份选择器 -->
    <wd-datetime-picker
      ref="monthPicker"
      v-model="pickerDate"
      type="year-month"
      title="选择月份"
      @confirm="onMonthConfirm"
    />

    <wd-toast />
    <wd-dialog />
  </wd-config-provider>
</template>

<script>
import storage from '../../utils/storage.js'
import excel from '../../utils/excel.js'
import { themeVars, themeMode, BRAND_COLOR } from '../../utils/theme.js'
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
    const { year, month } = storage.getCurrentYearMonth()
    return {
      themeVars,
      brandColor: BRAND_COLOR,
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
      pickerDate: new Date(year, month - 1, 1).getTime(),
      uncollectedExpanded: true,
      expandedTypes: ['出租屋', '商铺', '其他'],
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
    formatMoney(amount) {
      return storage.formatMoney(amount)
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
    openMonthPicker() {
      this.pickerDate = new Date(this.currentYear, this.currentMonth - 1, 1).getTime()
      this.$nextTick(() => {
        if (this.$refs.monthPicker) this.$refs.monthPicker.open()
      })
    },
    onMonthConfirm(e) {
      const d = new Date(e.value)
      if (isNaN(d.getTime())) return
      this.currentYear = d.getFullYear()
      this.currentMonth = d.getMonth() + 1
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
        this.toast.info('暂无数据可导出')
        return
      }
      this.toast.loading('导出中...')
      try {
        await excel.generateSummaryExcel(this.currentYear, this.currentMonth)
        this.toast.close()
        this.toast.success('导出成功')
      } catch (e) {
        this.toast.close()
        console.error('导出失败', e)
        this.toast.error('导出失败')
      }
    },
    async backupData() {
      let confirmed = false
      try {
        const res = await this.dialog.confirm({
          title: '数据备份',
          msg: '将导出后端所有物业、租金记录、设置等数据为JSON文件，是否继续？',
          confirmButtonText: '继续导出',
          cancelButtonText: '取消'
        })
        confirmed = res.action === 'confirm'
      } catch (e) {
        confirmed = false
      }
      if (!confirmed) return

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
      this.toast.success('备份成功')
      // #endif

      // #ifndef H5
      this.toast.info('仅支持H5环境备份')
      // #endif
    },
    async triggerImport() {
      let confirmed = false
      try {
        const res = await this.dialog.confirm({
          title: '数据导入',
          msg: '导入将覆盖当前所有数据，请确保已备份当前数据。是否继续？',
          confirmButtonText: '继续导入',
          cancelButtonText: '取消',
          confirmButtonProps: { type: 'danger' }
        })
        confirmed = res.action === 'confirm'
      } catch (e) {
        confirmed = false
      }
      if (!confirmed) return

      // #ifdef H5
      this.createFileInput()
      // #endif

      // #ifndef H5
      this.toast.info('仅支持H5环境导入')
      // #endif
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
            this.toast.show({ msg: result.message, iconName: 'success', duration: 2500 })
            this.loadSummary()
          } else {
            this.dialog.alert({
              title: '导入失败',
              msg: result.message,
              showCancelButton: false
            })
          }
        } catch (err) {
          const raw = (err && err.message) || ''
          const isJsonError = raw.indexOf('JSON') !== -1 || raw.indexOf('token') !== -1
          this.dialog.alert({
            title: '导入失败',
            msg: (!raw || isJsonError) ? '文件格式不正确，请选择有效的备份文件' : raw,
            showCancelButton: false
          })
        }
        // 清理 input 元素
        const input = document.getElementById('hiddenFileInput')
        if (input) input.remove()
      }
      reader.onerror = () => {
        this.toast.error('读取文件失败')
        const input = document.getElementById('hiddenFileInput')
        if (input) input.remove()
      }
      reader.readAsText(file)
    }
  }
}
</script>

<style scoped>
.month-bar {
  display: flex;
  flex-direction: row;
  align-items: center;
  justify-content: space-between;
  margin: 0 32rpx 28rpx;
  padding: 20rpx 24rpx;
  background: var(--pr-surface);
  border-radius: 24rpx;
  box-shadow: 0 8rpx 28rpx var(--pr-shadow);
}

.month-nav {
  width: 68rpx;
  height: 68rpx;
  border-radius: 50%;
  background: var(--pr-primary-soft);
  display: flex;
  align-items: center;
  justify-content: center;
}

.month-center {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
}

.month-title {
  font-size: 38rpx;
  font-weight: 700;
  color: var(--pr-text);
  letter-spacing: 1rpx;
}

.month-sub {
  font-size: 22rpx;
  color: var(--pr-text-3);
  margin-top: 4rpx;
}

.summary-cards {
  display: flex;
  flex-direction: row;
  gap: 16rpx;
  margin: 0 32rpx 28rpx;
}

.summary-card {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 26rpx 12rpx;
  border-radius: 24rpx;
  color: #ffffff;
  box-shadow: 0 10rpx 24rpx rgba(31, 35, 41, 0.12);
}

.summary-primary {
  background: linear-gradient(135deg, #2F6BFF 0%, #5C8BFF 100%);
}

.summary-success {
  background: linear-gradient(135deg, #16A34A 0%, #34D399 100%);
}

.summary-danger {
  background: linear-gradient(135deg, #EF4444 0%, #FB7185 100%);
}

.summary-label {
  font-size: 22rpx;
  opacity: 0.88;
  margin-bottom: 10rpx;
}

.summary-value {
  font-size: 34rpx;
  font-weight: 700;
  line-height: 1.2;
  text-align: center;
  word-break: break-all;
}

.summary-unit {
  font-size: 20rpx;
  opacity: 0.75;
  margin-top: 6rpx;
}

.card-sub {
  font-size: 24rpx;
  color: var(--pr-text-3);
}

.head-tag {
  margin-left: 12rpx;
}

.progress-legend {
  display: flex;
  flex-direction: row;
  align-items: center;
  justify-content: space-between;
  margin-top: 20rpx;
}

.completed-tip {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 12rpx;
  padding: 28rpx 0 12rpx;
}

.completed-text {
  font-size: 28rpx;
  font-weight: 600;
  color: var(--pr-success);
}

.empty-hint {
  display: block;
  margin-top: 10rpx;
  font-size: 24rpx;
  color: var(--pr-text-3);
  text-align: center;
}

.group-head {
  display: flex;
  flex-direction: row;
  align-items: center;
  justify-content: space-between;
  width: 100%;
  padding-right: 8rpx;
}

.group-head-left {
  display: flex;
  flex-direction: row;
  align-items: center;
  gap: 12rpx;
}

.group-name {
  font-size: 28rpx;
  font-weight: 600;
  color: var(--pr-text);
}

.group-amount {
  font-size: 28rpx;
  font-weight: 600;
  color: var(--pr-danger);
}

:deep(.uncollected-body) {
  padding: 0 8rpx 8rpx;
}

.uncollected-item {
  display: flex;
  flex-direction: row;
  align-items: center;
  justify-content: space-between;
  padding: 20rpx 0;
  border-bottom: 1rpx solid var(--pr-border);
}

.uncollected-item:last-child {
  border-bottom: none;
}

.uncollected-info {
  flex: 1;
  min-width: 0;
  padding-right: 16rpx;
}

.item-title-row {
  display: flex;
  flex-direction: row;
  align-items: center;
}

.item-name {
  font-size: 28rpx;
  font-weight: 600;
  color: var(--pr-text);
}

.item-tag {
  margin-left: 10rpx;
}

.item-sub {
  display: block;
  margin-top: 6rpx;
  font-size: 22rpx;
  color: var(--pr-text-3);
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.uncollected-right {
  display: flex;
  flex-direction: column;
  align-items: flex-end;
  gap: 10rpx;
  flex-shrink: 0;
}

.item-amount {
  font-size: 28rpx;
  font-weight: 700;
  color: var(--pr-danger);
}

.quick-grid {
  display: flex;
  flex-direction: row;
  align-items: flex-start;
  justify-content: space-between;
}

.quick-item {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
}

.quick-icon {
  width: 76rpx;
  height: 76rpx;
  border-radius: 24rpx;
  background: var(--pr-primary-soft);
  display: flex;
  align-items: center;
  justify-content: center;
  margin-bottom: 12rpx;
}

.quick-icon-green {
  background: var(--pr-success-soft);
}

.quick-icon-orange {
  background: var(--pr-warning-soft);
}

.quick-icon-purple {
  background: var(--pr-purple-soft);
}

.quick-icon-red {
  background: var(--pr-danger-soft);
}

.quick-label {
  font-size: 20rpx;
  line-height: 1.3;
  color: var(--pr-text-2);
  text-align: center;
}
</style>
