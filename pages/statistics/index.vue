<template>
  <view class="container">
    <!-- 年度选择 -->
    <view class="card">
      <view class="flex-between">
        <view class="flex-row" style="align-items: center; gap: 20rpx;">
          <text class="arrow-btn" @click="prevYear">◀</text>
          <text class="text-bold text-large">{{ currentYear }}年</text>
          <text class="arrow-btn" @click="nextYear">▶</text>
        </view>
        <text class="text-primary text-small" @click="exportAll">导出年度报表</text>
      </view>
    </view>

    <!-- 年度概览 -->
    <view class="card">
      <view class="text-bold text-large margin-bottom">{{ currentYear }}年收租概览</view>
      <view class="overview-grid">
        <view class="overview-item">
          <text class="overview-label">物业总数</text>
          <text class="overview-value">{{ properties.length }}</text>
          <text class="overview-unit">套</text>
        </view>
        <view class="overview-item">
          <text class="overview-label">年度应收</text>
          <text class="overview-value text-primary">{{ formatMoney(yearTotalExpected) }}</text>
          <text class="overview-unit">元</text>
        </view>
        <view class="overview-item">
          <text class="overview-label">年度实收</text>
          <text class="overview-value text-success">{{ formatMoney(yearTotalCollected) }}</text>
          <text class="overview-unit">元</text>
        </view>
        <view class="overview-item">
          <text class="overview-label">年度未收</text>
          <text class="overview-value text-danger">{{ formatMoney(yearTotalUncollected) }}</text>
          <text class="overview-unit">元</text>
        </view>
      </view>
      <view class="collection-rate">
        <text class="text-small text-gray">收缴率</text>
        <view class="rate-bar">
          <view class="rate-fill" :style="{ width: collectionRate + '%' }"></view>
        </view>
        <text class="text-bold text-primary">{{ collectionRate }}%</text>
      </view>
    </view>

    <!-- 月度收租柱状图 -->
    <view class="card">
      <view class="flex-between margin-bottom">
        <text class="text-bold text-large">{{ currentYear }}年月度收租</text>
        <text class="text-small text-gray">实收 / 未收</text>
      </view>
      <view v-if="maxMonthExpected > 0" class="chart">
        <view v-for="item in monthlyChart" :key="item.month" class="chart-col">
          <view class="chart-bar-wrap">
            <view class="chart-bar-paid" :style="{ height: item.paidHeight + '%' }"></view>
            <view class="chart-bar-unpaid" :style="{ height: item.unpaidHeight + '%' }"></view>
          </view>
          <text class="chart-label">{{ item.month }}月</text>
        </view>
      </view>
      <view v-else class="empty-tip">暂无月度数据</view>
      <view class="chart-legend">
        <view class="legend-item"><view class="legend-dot legend-paid"></view><text>实收</text></view>
        <view class="legend-item"><view class="legend-dot legend-unpaid"></view><text>未收</text></view>
      </view>
    </view>

    <!-- 各物业年度汇总表 -->
    <view class="card">
      <view class="flex-between margin-bottom">
        <text class="text-bold text-large">各物业年度汇总</text>
      </view>

      <view v-if="properties.length === 0" class="empty-tip">
        暂无物业数据
      </view>

      <view v-else class="stats-table">
        <!-- 表头 -->
        <view class="table-row table-header">
          <text class="table-cell" style="flex: 1.5;">物业名称</text>
          <text class="table-cell" style="flex: 1;">已收</text>
          <text class="table-cell" style="flex: 1;">未收</text>
          <text class="table-cell" style="flex: 0.8;">收缴率</text>
        </view>

        <!-- 按物业类型分组 -->
        <view v-for="group in groupedPropertyStats" :key="group.type">
          <!-- 类型分组标题 -->
          <view class="table-row type-group-header">
            <text class="table-cell text-bold" style="flex: 1.5;">{{ group.type }}（{{ group.items.length }}套）</text>
            <text class="table-cell text-bold text-success" style="flex: 1;">{{ formatMoney(group.totalCollected) }}</text>
            <text class="table-cell text-bold text-danger" style="flex: 1;">{{ formatMoney(group.totalUnpaid) }}</text>
            <text class="table-cell text-bold" style="flex: 0.8;">{{ group.rate }}%</text>
          </view>

          <!-- 该类型下的物业 -->
          <view
            v-for="prop in group.items"
            :key="prop.id"
            class="table-row"
            @click="goToPropertyDetail(prop.id)"
          >
            <text class="table-cell text-small" style="flex: 1.5;">{{ prop.name }}</text>
            <text class="table-cell text-small text-success" style="flex: 1;">{{ formatMoney(prop.collected) }}</text>
            <text class="table-cell text-small text-danger" style="flex: 1;">{{ formatMoney(prop.unpaid) }}</text>
            <text class="table-cell text-small" style="flex: 0.8;">{{ prop.rate }}%</text>
          </view>
        </view>

        <!-- 合计行 -->
        <view class="table-row table-footer">
          <text class="table-cell text-bold" style="flex: 1.5;">合计</text>
          <text class="table-cell text-bold text-success" style="flex: 1;">{{ formatMoney(yearTotalCollected) }}</text>
          <text class="table-cell text-bold text-danger" style="flex: 1;">{{ formatMoney(yearTotalUncollected) }}</text>
          <text class="table-cell text-bold" style="flex: 0.8;">{{ collectionRate }}%</text>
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
        uni.showToast({ title: '暂无数据可导出', icon: 'none' })
        return
      }
      uni.showLoading({ title: '导出中...' })
      try {
        await excel.generateAllPropertiesExcel(this.currentYear)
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
.arrow-btn {
  font-size: 28rpx;
  padding: 6rpx 16rpx;
  color: #2979ff;
}

.overview-grid {
  display: flex;
  flex-wrap: wrap;
  gap: 16rpx;
}

.overview-item {
  flex: 1;
  min-width: 45%;
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 20rpx 0;
  background: #f5f6fa;
  border-radius: 12rpx;
}

.overview-label {
  font-size: 22rpx;
  color: #909399;
  margin-bottom: 8rpx;
}

.overview-value {
  font-size: 36rpx;
  font-weight: 700;
}

.overview-unit {
  font-size: 20rpx;
  color: #909399;
  margin-top: 4rpx;
}

.collection-rate {
  display: flex;
  flex-direction: row;
  align-items: center;
  gap: 16rpx;
  margin-top: 24rpx;
  padding: 20rpx;
  background: #f5f6fa;
  border-radius: 12rpx;
}

.rate-bar {
  flex: 1;
  height: 20rpx;
  background: #e0e0e0;
  border-radius: 10rpx;
  overflow: hidden;
}

.rate-fill {
  height: 100%;
  background: linear-gradient(90deg, #2979ff, #19be6b);
  border-radius: 10rpx;
  transition: width 0.3s;
}

.stats-table {
  width: 100%;
}

.table-row {
  display: flex;
  flex-direction: row;
  align-items: center;
  padding: 16rpx 8rpx;
  border-bottom: 1rpx solid #f0f0f0;
}

.table-header {
  background: #f5f6fa;
  border-radius: 8rpx;
  font-weight: 600;
  font-size: 24rpx;
  color: #606266;
}

.table-footer {
  background: #f0f7ff;
  border-radius: 8rpx;
  border-bottom: none;
  margin-top: 4rpx;
}

.type-group-header {
  background: #f5f6fa;
  border-top: 2rpx solid #dcdfe6;
  border-bottom: 1rpx solid #dcdfe6;
}

.type-group-header .table-cell {
  color: #303133;
  font-size: 26rpx;
}

.table-cell {
  text-align: center;
  font-size: 24rpx;
  padding: 0 4rpx;
}

.chart {
  display: flex;
  flex-direction: row;
  align-items: flex-end;
  height: 260rpx;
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
  height: 210rpx;
  display: flex;
  flex-direction: column;
  justify-content: flex-end;
  border-radius: 8rpx 8rpx 0 0;
  overflow: hidden;
  background: #f5f6fa;
}

.chart-bar-paid {
  width: 100%;
  background: #19be6b;
}

.chart-bar-unpaid {
  width: 100%;
  background: #fa3534;
}

.chart-label {
  font-size: 20rpx;
  color: #909399;
  margin-top: 8rpx;
}

.chart-legend {
  display: flex;
  flex-direction: row;
  justify-content: flex-end;
  gap: 24rpx;
  margin-top: 16rpx;
}

.legend-item {
  display: flex;
  flex-direction: row;
  align-items: center;
  gap: 8rpx;
  font-size: 22rpx;
  color: #909399;
}

.legend-dot {
  width: 16rpx;
  height: 16rpx;
  border-radius: 4rpx;
}

.legend-paid { background: #19be6b; }
.legend-unpaid { background: #fa3534; }
</style>
