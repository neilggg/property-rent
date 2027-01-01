<template>
  <wd-config-provider :theme="themeMode" :theme-vars="themeVars" custom-class="app-page">
    <app-sidebar active="statistics" />
    <app-breadcrumb :items="[{ label: '统计', url: '/pages/statistics/index' }, { label: '统计报表' }]" />
    <app-theme-button />
    <view class="page-body">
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
        <wd-button size="small" variant="text" type="primary" icon="download" @click="exportAll">
          导出年度报表
        </wd-button>
      </view>

      <!-- 年度概览 -->
      <wd-card custom-class="page-card">
        <template #title>
          <text class="card-title">{{ currentYear }}年收租概览</text>
        </template>
        <view class="overview-grid">
          <view class="overview-item">
            <text class="overview-label">物业总数</text>
            <view class="overview-num">
              <text class="overview-value">{{ properties.length }}</text>
              <text class="overview-unit">套</text>
            </view>
          </view>
          <view class="overview-item">
            <text class="overview-label">年度应收</text>
            <view class="overview-num">
              <text class="overview-value primary">{{ formatMoney(yearTotalExpected) }}</text>
              <text class="overview-unit">元</text>
            </view>
          </view>
          <view class="overview-item">
            <text class="overview-label">年度实收</text>
            <view class="overview-num">
              <text class="overview-value success">{{ formatMoney(yearTotalCollected) }}</text>
              <text class="overview-unit">元</text>
            </view>
          </view>
          <view class="overview-item">
            <text class="overview-label">年度未收</text>
            <view class="overview-num">
              <text class="overview-value danger">{{ formatMoney(yearTotalUncollected) }}</text>
              <text class="overview-unit">元</text>
            </view>
          </view>
        </view>

        <view class="collection-rate">
          <view class="rate-head">
            <text class="rate-label">年度收缴率</text>
            <text class="rate-value" :class="{ 'rate-good': collectionRate >= 80 }">{{ collectionRate }}%</text>
          </view>
          <wd-progress :percentage="collectionRate" :hide-text="true" :color="collectionRate >= 80 ? 'var(--pr-success)' : 'var(--pr-primary)'" />
        </view>
      </wd-card>

      <!-- 月度收租柱状图 -->
      <wd-card custom-class="page-card">
        <template #title>
          <view class="card-head">
            <text class="card-title">{{ currentYear }}年月度收租</text>
            <text class="card-sub">实收 / 未收</text>
          </view>
        </template>
        <view v-if="maxMonthExpected > 0" class="chart">
          <view v-for="item in monthlyChart" :key="item.month" class="chart-col">
            <view class="chart-bar-wrap">
              <view class="chart-bar-unpaid" :style="{ height: item.unpaidHeight + '%' }"></view>
              <view class="chart-bar-paid" :style="{ height: item.paidHeight + '%' }"></view>
            </view>
            <text class="chart-label">{{ item.month }}月</text>
          </view>
        </view>
        <wd-empty v-else icon="empty" :icon-size="48" tip="暂无月度数据" />
        <view class="chart-legend">
          <view class="legend-item">
            <view class="legend-dot legend-paid"></view>
            <text>实收</text>
          </view>
          <view class="legend-item">
            <view class="legend-dot legend-unpaid"></view>
            <text>未收</text>
          </view>
        </view>
      </wd-card>

      <!-- 各物业年度汇总表 -->
      <wd-card custom-class="page-card">
        <template #title>
          <view class="card-head">
            <text class="card-title">各物业年度汇总</text>
            <text v-if="properties.length > 0" class="card-sub">点击查看详情</text>
          </view>
        </template>

        <wd-empty v-if="properties.length === 0" icon="folder" :icon-size="56" tip="暂无物业数据" />

        <view v-else class="stats-table">
          <!-- 表头 -->
          <view class="table-row table-header">
            <text class="table-cell col-name">物业名称</text>
            <text class="table-cell col-money">已收</text>
            <text class="table-cell col-money">未收</text>
            <text class="table-cell col-rate">收缴率</text>
          </view>

          <!-- 按物业类型分组 -->
          <view v-for="group in groupedPropertyStats" :key="group.type" class="group-block">
            <view class="table-row type-group-header">
              <text class="table-cell col-name text-bold">{{ group.type }}（{{ group.items.length }}套）</text>
              <text class="table-cell col-money text-success text-bold">{{ formatMoney(group.totalCollected) }}</text>
              <text class="table-cell col-money text-danger text-bold">{{ formatMoney(group.totalUnpaid) }}</text>
              <text class="table-cell col-rate text-bold">{{ group.rate }}%</text>
            </view>

            <view
              v-for="prop in group.items"
              :key="prop.id"
              class="table-row prop-row"
              @click="goToPropertyDetail(prop.id)"
            >
              <text class="table-cell col-name prop-name">{{ prop.name }}</text>
              <text class="table-cell col-money text-success">{{ formatMoney(prop.collected) }}</text>
              <text class="table-cell col-money text-danger">{{ formatMoney(prop.unpaid) }}</text>
              <text class="table-cell col-rate">{{ prop.rate }}%</text>
            </view>
          </view>

          <!-- 合计行 -->
          <view class="table-row table-footer">
            <text class="table-cell col-name text-bold">合计</text>
            <text class="table-cell col-money text-success text-bold">{{ formatMoney(yearTotalCollected) }}</text>
            <text class="table-cell col-money text-danger text-bold">{{ formatMoney(yearTotalUncollected) }}</text>
            <text class="table-cell col-rate text-bold">{{ collectionRate }}%</text>
          </view>
        </view>
      </wd-card>
    </view>

    <wd-toast />
  </wd-config-provider>
</template>

<script>
import storage from '../../utils/storage.js'
import excel from '../../utils/excel.js'
import { themeVars, themeMode } from '../../utils/theme.js'
import { useToast } from '@wot-ui/ui/components/wd-toast'

export default {
  setup() {
    return {
      toast: useToast(),
      themeMode
    }
  },
  data() {
    return {
      themeVars,
      currentYear: new Date().getFullYear(),
      properties: [],
      propertyStats: []
    }
  },
  computed: {
    yearTotalExpected() {
      return this.propertyStats.reduce((sum, p) => sum + p.expected, 0)
    },
    yearTotalCollected() {
      return this.propertyStats.reduce((sum, p) => sum + p.collected, 0)
    },
    yearTotalUncollected() {
      return this.propertyStats.reduce((sum, p) => sum + p.unpaid, 0)
    },
    groupedPropertyStats() {
      const typeOrder = ['出租屋', '商铺', '其他']
      const groups = {}
      this.propertyStats.forEach(prop => {
        const type = prop.type || '其他'
        if (!groups[type]) {
          groups[type] = { type, items: [], totalCollected: 0, totalUnpaid: 0, totalExpected: 0 }
        }
        groups[type].items.push(prop)
        groups[type].totalCollected += prop.collected
        groups[type].totalUnpaid += prop.unpaid
        groups[type].totalExpected += prop.expected
      })
      return typeOrder.filter(t => groups[t]).map(t => {
        const g = groups[t]
        g.rate = g.totalExpected > 0 ? Math.round((g.totalCollected / g.totalExpected) * 100) : 0
        return g
      })
    },
    collectionRate() {
      if (this.yearTotalExpected === 0) return 0
      return Math.round((this.yearTotalCollected / this.yearTotalExpected) * 100)
    },
    monthlyChart() {
      const items = []
      let max = 0
      for (let m = 1; m <= 12; m++) {
        const s = storage.getSummaryByMonth(this.currentYear, m)
        max = Math.max(max, s.totalExpected)
        items.push({
          month: m,
          expected: s.totalExpected,
          collected: s.totalCollected,
          unpaid: s.totalUncollected
        })
      }
      return items.map(item => ({
        ...item,
        paidHeight: max > 0 ? Math.round((item.collected / max) * 100) : 0,
        unpaidHeight: max > 0 ? Math.round((item.unpaid / max) * 100) : 0
      }))
    },
    maxMonthExpected() {
      return Math.max(0, ...this.monthlyChart.map(item => item.expected))
    }
  },
  async onShow() {
    try {
      await storage.loadState()
      this.loadData()
    } catch (e) {
      console.error('加载统计数据失败', e)
    }
  },
  methods: {
    loadData() {
      this.properties = storage.getProperties()
      this.loadPropertyStats()
    },
    loadPropertyStats() {
      this.propertyStats = this.properties.map(prop => {
        const stats = storage.getPropertyYearlyStats(prop.id, this.currentYear)
        const rate = stats.totalExpected > 0
          ? Math.round((stats.totalCollected / stats.totalExpected) * 100)
          : 0
        return {
          id: prop.id,
          name: prop.name,
          type: prop.type || '其他',
          expected: stats.totalExpected,
          collected: stats.totalCollected,
          unpaid: stats.totalUncollected,
          rate
        }
      })
    },
    formatMoney(amount) {
      return storage.formatMoney(amount)
    },
    prevYear() {
      this.currentYear--
      this.loadData()
    },
    nextYear() {
      this.currentYear++
      this.loadData()
    },
    goToPropertyDetail(id) {
      uni.navigateTo({ url: `/pages/property/detail?id=${id}&year=${this.currentYear}` })
    },
    async exportAll() {
      if (this.properties.length === 0) {
        this.toast.info('暂无数据可导出')
        return
      }
      this.toast.loading('导出中...')
      try {
        await excel.generateAllPropertiesExcel(this.currentYear)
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

.card-sub {
  font-size: 24rpx;
  color: var(--pr-text-3);
}

.overview-grid {
  display: flex;
  flex-direction: row;
  flex-wrap: wrap;
  gap: 16rpx;
}

.overview-item {
  flex: 1;
  min-width: calc(50% - 8rpx);
  box-sizing: border-box;
  display: flex;
  flex-direction: column;
  padding: 24rpx 20rpx;
  background: var(--pr-surface-2);
  border-radius: 16rpx;
}

.overview-label {
  font-size: 22rpx;
  color: var(--pr-text-3);
  margin-bottom: 10rpx;
}

.overview-num {
  display: flex;
  flex-direction: row;
  align-items: baseline;
  flex-wrap: wrap;
}

.overview-value {
  font-size: 36rpx;
  font-weight: 700;
  color: var(--pr-text);
  line-height: 1.2;
  word-break: break-all;
}

.overview-value.primary {
  color: var(--pr-primary);
}

.overview-value.success {
  color: var(--pr-success);
}

.overview-value.danger {
  color: var(--pr-danger);
}

.overview-unit {
  font-size: 20rpx;
  color: var(--pr-text-3);
  margin-left: 6rpx;
}

.collection-rate {
  margin-top: 24rpx;
  padding: 22rpx 24rpx;
  background: var(--pr-surface-2);
  border-radius: 16rpx;
}

.rate-head {
  display: flex;
  flex-direction: row;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 12rpx;
}

.rate-label {
  font-size: 26rpx;
  color: var(--pr-text-2);
}

.rate-value {
  font-size: 30rpx;
  font-weight: 700;
  color: var(--pr-primary);
}

.rate-value.rate-good {
  color: var(--pr-success);
}

.chart {
  display: flex;
  flex-direction: row;
  align-items: flex-end;
  height: 280rpx;
  gap: 8rpx;
}

.chart-col {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  height: 100%;
  justify-content: flex-end;
}

.chart-bar-wrap {
  width: 70%;
  height: 220rpx;
  display: flex;
  flex-direction: column;
  justify-content: flex-end;
  border-radius: 8rpx 8rpx 4rpx 4rpx;
  overflow: hidden;
  background: var(--pr-track);
}

.chart-bar-paid {
  width: 100%;
  background: linear-gradient(180deg, #34D399 0%, #16A34A 100%);
  transition: height 0.3s ease;
  min-height: 2rpx;
}

.chart-bar-unpaid {
  width: 100%;
  background: #FCA5A5;
  transition: height 0.3s ease;
  min-height: 2rpx;
}

.chart-label {
  font-size: 20rpx;
  color: var(--pr-text-3);
  margin-top: 10rpx;
}

.chart-legend {
  display: flex;
  flex-direction: row;
  justify-content: flex-end;
  gap: 28rpx;
  margin-top: 20rpx;
}

.legend-item {
  display: flex;
  flex-direction: row;
  align-items: center;
  gap: 8rpx;
  font-size: 22rpx;
  color: var(--pr-text-3);
}

.legend-dot {
  width: 16rpx;
  height: 16rpx;
  border-radius: 4rpx;
}

.legend-paid {
  background: #16A34A;
}

.legend-unpaid {
  background: #FCA5A5;
}

.stats-table {
  width: 100%;
}

.table-row {
  display: flex;
  flex-direction: row;
  align-items: center;
  padding: 18rpx 0;
}

.table-header {
  background: var(--pr-surface-2);
  border-radius: 12rpx;
  padding: 16rpx 8rpx;
  font-size: 24rpx;
  font-weight: 600;
  color: var(--pr-text-2);
}

.table-footer {
  background: var(--pr-primary-soft);
  border-radius: 12rpx;
  padding: 16rpx 8rpx;
  margin-top: 8rpx;
}

.group-block {
  border-bottom: 1rpx solid var(--pr-border);
}

.type-group-header {
  background: var(--pr-surface-3);
  padding: 16rpx 8rpx;
  font-size: 26rpx;
  color: var(--pr-text);
}

.prop-row {
  padding: 18rpx 8rpx;
  border-top: 1rpx solid var(--pr-border);
}

.prop-name {
  color: var(--pr-primary);
}

.table-cell {
  text-align: center;
  font-size: 24rpx;
  padding: 0 4rpx;
  box-sizing: border-box;
}

.col-name {
  flex: 1.5;
  text-align: left;
  padding-left: 12rpx;
}

.col-money {
  flex: 1;
}

.col-rate {
  flex: 0.8;
}
</style>
