<template>
  <wd-config-provider :theme="themeMode" :theme-vars="themeVars" custom-class="app-page">
    <app-sidebar active="home" back />
    <app-breadcrumb :items="[{ label: '首页', url: '/pages/index/index' }, { label: '收租登记' }]" />
    <app-theme-button />
    <view class="page-body">
      <!-- 物业信息 -->
      <wd-card custom-class="page-card">
        <template #title>
          <view class="card-head">
            <text class="card-title">{{ property.name || '收租登记' }}</text>
            <wd-tag type="primary" variant="light" size="small">{{ year }}年{{ month }}月</wd-tag>
          </view>
        </template>
        <view class="info-grid">
          <view class="info-item">
            <text class="info-label">租客</text>
            <text class="info-value">{{ property.tenantName || '未登记' }}</text>
          </view>
          <view class="info-item" v-if="existingRecord">
            <text class="info-label">已收金额</text>
            <text class="info-value success">{{ formatMoney(existingRecord.paidAmount) }} 元</text>
          </view>
        </view>
      </wd-card>

      <!-- 费用明细 -->
      <wd-cell-group insert custom-class="form-group">
        <view class="form-group-title">
          <text>费用明细</text>
        </view>

        <!-- 基础租金 -->
        <wd-cell title="基础租金（元）" required>
          <wd-input v-model="form.baseRent" type="digit" placeholder="请输入基础租金" :compact="true" custom-class="cell-input" />
        </wd-cell>

        <!-- 电费 -->
        <view class="form-group-title">
          <text>电费</text>
          <text class="sub">用电 {{ formatMoney(calculatedFees.electricityUsage) }} 度</text>
        </view>
        <wd-cell title="上月电表数">
          <wd-input v-model="form.electricityPrevReading" type="digit" placeholder="如：1250" :compact="true" custom-class="cell-input" />
        </wd-cell>
        <wd-cell title="本月电表数">
          <wd-input v-model="form.electricityCurrReading" type="digit" placeholder="如：1380" :compact="true" custom-class="cell-input" />
        </wd-cell>
        <wd-cell title="电费单价（元/度）">
          <wd-input v-model="form.electricityRate" type="digit" placeholder="默认1.2" :compact="true" custom-class="cell-input" />
        </wd-cell>
        <wd-cell title="电费金额">
          <text class="fee-amount">{{ formatMoney(calculatedFees.electricityFee) }} 元</text>
        </wd-cell>

        <!-- 水费 -->
        <view class="form-group-title">
          <text>水费</text>
          <text class="sub">用水 {{ formatMoney(calculatedFees.waterUsage) }} 吨</text>
        </view>
        <wd-cell title="上月水表数">
          <wd-input v-model="form.waterPrevReading" type="digit" placeholder="如：320" :compact="true" custom-class="cell-input" />
        </wd-cell>
        <wd-cell title="本月水表数">
          <wd-input v-model="form.waterCurrReading" type="digit" placeholder="如：335" :compact="true" custom-class="cell-input" />
        </wd-cell>
        <wd-cell title="水费单价（元/吨）">
          <wd-input v-model="form.waterRate" type="digit" placeholder="默认3.67" :compact="true" custom-class="cell-input" />
        </wd-cell>
        <wd-cell title="水费金额">
          <text class="fee-amount">{{ formatMoney(calculatedFees.waterFee) }} 元</text>
        </wd-cell>

        <!-- 其他费用（多项） -->
        <view class="form-group-title">
          <text>其他费用</text>
          <text class="sub">合计 {{ formatMoney(calculatedFees.otherFee) }} 元</text>
        </view>
        <view class="other-fee-list">
          <view v-for="(item, idx) in form.otherFeeItems" :key="idx" class="other-fee-item">
            <view class="other-fee-inputs">
              <wd-input
                v-model="item.name"
                placeholder="费用名称，如物业费"
                :compact="true"
                custom-class="other-fee-input other-fee-name"
              />
              <wd-input
                v-model="item.amount"
                type="digit"
                placeholder="金额"
                :compact="true"
                custom-class="other-fee-input other-fee-amount"
              />
            </view>
            <wd-button size="mini" type="danger" variant="soft" custom-class="fee-del-btn" @click="removeOtherFeeItem(idx)">
              删除
            </wd-button>
          </view>
          <view class="add-fee-wrap">
            <wd-button type="primary" variant="dashed" block icon="plus" @click="addOtherFeeItem">添加费用项</wd-button>
          </view>
        </view>
      </wd-cell-group>

      <!-- 应收合计 -->
      <wd-card custom-class="page-card">
        <template #title>
          <text class="card-title">应收合计</text>
        </template>
        <view class="total-row">
          <text class="total-label">基础租金</text>
          <text class="total-value">{{ formatMoney(calculatedFees.baseRent) }} 元</text>
        </view>
        <view class="total-row">
          <text class="total-label">电费</text>
          <text class="total-value">{{ formatMoney(calculatedFees.electricityFee) }} 元</text>
        </view>
        <view class="total-row">
          <text class="total-label">水费</text>
          <text class="total-value">{{ formatMoney(calculatedFees.waterFee) }} 元</text>
        </view>
        <view v-if="calculatedFees.otherFeeItems.length > 0">
          <view class="total-row" v-for="(item, idx) in calculatedFees.otherFeeItems" :key="idx">
            <text class="total-label">{{ item.name || '其他费用' }}</text>
            <text class="total-value">{{ formatMoney(item.amount) }} 元</text>
          </view>
        </view>
        <view class="total-row" v-else>
          <text class="total-label">其他费用</text>
          <text class="total-value">{{ formatMoney(calculatedFees.otherFee) }} 元</text>
        </view>
        <wd-divider custom-class="total-divider" />
        <view class="total-row total-highlight">
          <text class="total-label bold">应收合计</text>
          <text class="total-amount">{{ formatMoney(calculatedFees.expectedAmount) }} 元</text>
        </view>
      </wd-card>

      <!-- 收款登记 -->
      <wd-cell-group insert custom-class="form-group">
        <view class="form-group-title">
          <text>收款登记</text>
        </view>

        <!-- 实收金额 -->
        <wd-cell title="实收金额（元）">
          <wd-input v-model="form.paidAmount" type="digit" placeholder="未收款可留空" :compact="true" custom-class="cell-input" />
        </wd-cell>

        <!-- 收款状态提示 -->
        <wd-cell v-if="form.paidAmount" title="收款状态">
          <view class="pay-status">
            <wd-tag :type="paidStatusType" variant="light" size="small">{{ paidStatusText }}</wd-tag>
            <text v-if="diffAmount > 0" class="diff-text danger">还差 {{ formatMoney(diffAmount) }} 元</text>
            <text v-else class="diff-text success">已收齐 ✓</text>
          </view>
        </wd-cell>

        <!-- 实收日期 -->
        <wd-cell title="收款日期" :value="form.paidDate || '请选择日期'" is-link @click="openDatePicker" />

        <!-- 支付方式 -->
        <view class="form-block">
          <text class="form-block-label">支付方式</text>
          <wd-radio-group v-model="form.paymentMethod" type="button" custom-class="form-radio-group">
            <wd-radio v-for="m in paymentMethods" :key="m" :value="m">{{ m }}</wd-radio>
          </wd-radio-group>
        </view>

        <!-- 备注 -->
        <view class="form-block textarea-block">
          <view class="form-block-label">备注</view>
          <wd-textarea v-model="form.notes" placeholder="如：本月水费代收、延迟交租等" :compact="true" auto-height custom-class="cell-textarea" />
        </view>
      </wd-cell-group>

      <!-- 操作按钮 -->
      <view class="bottom-actions">
        <wd-button type="primary" size="large" block round @click="saveRecord">保存费用数据</wd-button>
        <wd-button type="success" size="large" block round icon="check-circle" @click="saveAndReceipt">确认收款并生成收据</wd-button>
        <wd-button
          v-if="existingRecord && existingRecord.paidAmount"
          type="info"
          variant="soft"
          size="large"
          block
          round
          icon="file"
          @click="viewReceipt"
        >
          查看已有收据
        </wd-button>
      </view>
    </view>

    <!-- 日期选择器 -->
    <wd-datetime-picker
      ref="paidDatePicker"
      v-model="paidDateTs"
      type="date"
      title="收款日期"
      @confirm="onDateConfirm"
    />

    <wd-toast />
  </wd-config-provider>
</template>

<script>
import storage from '../../utils/storage.js'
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
    const today = storage.formatDate(new Date())
    return {
      themeVars,
      propertyId: '',
      year: new Date().getFullYear(),
      month: new Date().getMonth() + 1,
      property: {},
      existingRecord: null,
      paidDateTs: new Date(today.replace(/-/g, '/')).getTime() || Date.now(),
      paymentMethods: ['微信转账', '支付宝', '银行转账', '现金', '其他'],
      form: {
        baseRent: '',
        electricityPrevReading: '',
        electricityCurrReading: '',
        electricityRate: '1.2',
        waterPrevReading: '',
        waterCurrReading: '',
        waterRate: '3.67',
        otherFeeItems: [{ name: '', amount: '' }],
        paidAmount: '',
        paidDate: today,
        paymentMethod: '微信转账',
        notes: ''
      }
    }
  },
  computed: {
    calculatedFees() {
      return storage.calculateFees(this.form)
    },
    diffAmount() {
      const expected = this.calculatedFees.expectedAmount
      const paid = parseFloat(this.form.paidAmount) || 0
      return expected - paid
    },
    paidStatusText() {
      if (!this.form.paidAmount) return '未收款'
      if (this.diffAmount > 0.01) return '部分收款'
      if (this.diffAmount < -0.01) return '超额收款'
      return '已收齐'
    },
    paidStatusType() {
      if (!this.form.paidAmount) return 'danger'
      if (this.diffAmount > 0.01) return 'warning'
      return 'success'
    }
  },
  async onLoad(options) {
    this.propertyId = options.propertyId
    if (options.year) this.year = parseInt(options.year)
    if (options.month) this.month = parseInt(options.month)
    try {
      await storage.loadState()
      this.loadData()
    } catch (e) {
      console.error('加载收租数据失败', e)
    }
  },
  async onShow() {
    try {
      await storage.loadState()
      this.loadData()
    } catch (e) {
      console.error('加载收租数据失败', e)
    }
  },
  methods: {
    loadData() {
      this.property = storage.getPropertyById(this.propertyId) || {}
      this.form.baseRent = this.property.monthlyRent ? String(this.property.monthlyRent) : ''

      // 计算上个月（处理跨年）
      let prevYear = this.year
      let prevMonth = this.month - 1
      if (prevMonth < 1) {
        prevMonth = 12
        prevYear = this.year - 1
      }
      const prevRecord = storage.getRentRecord(this.propertyId, prevYear, prevMonth)

      // 检查是否已有记录
      this.existingRecord = storage.getRentRecord(this.propertyId, this.year, this.month)
      if (this.existingRecord) {
        this.form.baseRent = this.existingRecord.baseRent != null ? String(this.existingRecord.baseRent) : (this.property.monthlyRent ? String(this.property.monthlyRent) : '')
        this.form.electricityPrevReading = this.existingRecord.electricityPrevReading != null ? String(this.existingRecord.electricityPrevReading) : ''
        this.form.electricityCurrReading = this.existingRecord.electricityCurrReading != null ? String(this.existingRecord.electricityCurrReading) : ''
        this.form.electricityRate = this.existingRecord.electricityRate != null ? String(this.existingRecord.electricityRate) : '1.2'
        this.form.waterPrevReading = this.existingRecord.waterPrevReading != null ? String(this.existingRecord.waterPrevReading) : ''
        this.form.waterCurrReading = this.existingRecord.waterCurrReading != null ? String(this.existingRecord.waterCurrReading) : ''
        this.form.waterRate = this.existingRecord.waterRate != null ? String(this.existingRecord.waterRate) : '3.67'
        // 加载其他费用明细项
        if (Array.isArray(this.existingRecord.otherFeeItems) && this.existingRecord.otherFeeItems.length > 0) {
          this.form.otherFeeItems = this.existingRecord.otherFeeItems.map(item => ({
            name: item.name || '',
            amount: item.amount != null ? String(item.amount) : ''
          }))
        } else if (this.existingRecord.otherFee != null && parseFloat(this.existingRecord.otherFee) > 0) {
          // 向后兼容：旧数据只有 otherFee 总额
          this.form.otherFeeItems = [{ name: '其他费用', amount: String(this.existingRecord.otherFee) }]
        }
        this.form.paidAmount = this.existingRecord.paidAmount ? String(this.existingRecord.paidAmount) : ''
        this.form.paidDate = this.existingRecord.paidDate || this.form.paidDate
        this.form.paymentMethod = this.existingRecord.paymentMethod || this.form.paymentMethod
        this.form.notes = this.existingRecord.notes || ''
      } else {
        // 新记录：自动继承最近有记录月份的数据
        // 先找紧邻上月的记录（用于继承表数）
        // 如果上月没记录，继续往前找最近有记录的月份（用于继承基础租金和单价）
        let recentRecord = prevRecord
        if (!recentRecord) {
          let sy = prevYear
          let sm = prevMonth
          for (let i = 0; i < 12; i++) {
            sm--
            if (sm < 1) {
              sm = 12
              sy--
            }
            const r = storage.getRentRecord(this.propertyId, sy, sm)
            if (r) {
              recentRecord = r
              break
            }
          }
        }

        if (recentRecord) {
          // 继承最近有记录月份的基础租金
          if (recentRecord.baseRent != null && recentRecord.baseRent !== '') {
            this.form.baseRent = String(recentRecord.baseRent)
          }
          // 继承单价
          if (recentRecord.electricityRate != null) {
            this.form.electricityRate = String(recentRecord.electricityRate)
          }
          if (recentRecord.waterRate != null) {
            this.form.waterRate = String(recentRecord.waterRate)
          }
        }

        // 表数仅从紧邻上月继承（水电表是连续的）
        if (prevRecord) {
          if (prevRecord.electricityCurrReading != null && prevRecord.electricityCurrReading !== '') {
            this.form.electricityPrevReading = String(prevRecord.electricityCurrReading)
          }
          if (prevRecord.waterCurrReading != null && prevRecord.waterCurrReading !== '') {
            this.form.waterPrevReading = String(prevRecord.waterCurrReading)
          }
        }
      }
    },
    formatMoney(amount) {
      return storage.formatMoney(amount)
    },
    formatDateValue(value) {
      let d
      if (value instanceof Date) {
        d = value
      } else if (typeof value === 'number') {
        d = new Date(value)
      } else if (typeof value === 'string' && value) {
        d = new Date(value.replace(/-/g, '/'))
      } else {
        d = new Date()
      }
      if (isNaN(d.getTime())) d = new Date()
      const pad = (n) => String(n).padStart(2, '0')
      return `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}`
    },
    openDatePicker() {
      const str = this.form.paidDate || storage.formatDate(new Date())
      const t = new Date(String(str).replace(/-/g, '/')).getTime()
      this.paidDateTs = isNaN(t) ? Date.now() : t
      this.$nextTick(() => {
        if (this.$refs.paidDatePicker) this.$refs.paidDatePicker.open()
      })
    },
    onDateConfirm(e) {
      this.form.paidDate = this.formatDateValue(e.value)
    },
    addOtherFeeItem() {
      this.form.otherFeeItems.push({ name: '', amount: '' })
    },
    removeOtherFeeItem(idx) {
      if (this.form.otherFeeItems.length <= 1) {
        this.form.otherFeeItems = [{ name: '', amount: '' }]
      } else {
        this.form.otherFeeItems.splice(idx, 1)
      }
    },
    buildRecord(paidAmount) {
      const fees = this.calculatedFees
      const record = {
        propertyId: this.propertyId,
        year: this.year,
        month: this.month,
        baseRent: fees.baseRent,
        electricityPrevReading: fees.electricityPrevReading,
        electricityCurrReading: fees.electricityCurrReading,
        electricityRate: fees.electricityRate,
        electricityUsage: fees.electricityUsage,
        electricityFee: fees.electricityFee,
        waterPrevReading: fees.waterPrevReading,
        waterCurrReading: fees.waterCurrReading,
        waterRate: fees.waterRate,
        waterUsage: fees.waterUsage,
        waterFee: fees.waterFee,
        otherFee: fees.otherFee,
        otherFeeItems: fees.otherFeeItems,
        expectedAmount: fees.expectedAmount,
        paidAmount: paidAmount,
        paidDate: this.form.paidDate,
        paymentMethod: this.form.paymentMethod,
        notes: this.form.notes
      }

      let status = 'unpaid'
      if (paidAmount > 0 && paidAmount >= fees.expectedAmount && fees.expectedAmount > 0) {
        status = 'paid'
      } else if (paidAmount > 0) {
        status = 'partial'
      }

      record.status = status
      record.receiptNo = (this.existingRecord && this.existingRecord.receiptNo) || storage.generateReceiptNo()

      if (this.existingRecord) {
        record.id = this.existingRecord.id
        record.updatedAt = this.existingRecord.updatedAt
      }

      return record
    },
    async saveRecord() {
      if (!this.form.baseRent || parseFloat(this.form.baseRent) < 0) {
        this.toast.info('请输入基础租金')
        return
      }
      const paidAmount = this.existingRecord ? (parseFloat(this.existingRecord.paidAmount) || 0) : 0
      const record = this.buildRecord(paidAmount)
      try {
        const saved = await storage.saveRentRecord(record)
        this.existingRecord = saved
        this.toast.success('费用数据已保存')
        setTimeout(() => {
          uni.navigateBack()
        }, 1500)
      } catch (e) {
        console.error('保存租金记录失败', e)
      }
    },
    async saveAndReceipt() {
      const expected = this.calculatedFees.expectedAmount
      let paidAmount = parseFloat(this.form.paidAmount) || 0

      if (expected <= 0) {
        this.toast.info('请先填写费用信息')
        return
      }

      const record = this.buildRecord(paidAmount)
      let saved
      try {
        saved = await storage.saveRentRecord(record)
      } catch (e) {
        console.error('保存收款记录失败', e)
        return
      }

      if (paidAmount > 0) {
        this.toast.success('收款成功')
        setTimeout(() => {
          uni.redirectTo({ url: `/pages/rent/receipt?recordId=${saved.id}` })
        }, 1000)
      } else {
        this.toast.info('费用数据已保存，未登记收款')
      }
    },
    viewReceipt() {
      if (this.existingRecord) {
        uni.navigateTo({ url: `/pages/rent/receipt?recordId=${this.existingRecord.id}` })
      }
    }
  }
}
</script>

<style scoped>
.info-grid {
  display: flex;
  flex-direction: row;
  flex-wrap: wrap;
  gap: 12rpx 24rpx;
}

.info-item {
  flex: 1;
  min-width: 40%;
  display: flex;
  flex-direction: column;
}

.info-label {
  font-size: 22rpx;
  color: var(--pr-text-3);
  margin-bottom: 4rpx;
}

.info-value {
  font-size: 28rpx;
  font-weight: 500;
  color: var(--pr-text);
}

.info-value.success {
  color: var(--pr-success);
  font-weight: 700;
}

.fee-amount {
  font-size: 28rpx;
  font-weight: 700;
  color: var(--pr-primary);
}

.other-fee-list {
  padding: 16rpx 32rpx 24rpx;
  background: var(--pr-surface);
}

.other-fee-item {
  display: flex;
  flex-direction: row;
  align-items: center;
  gap: 16rpx;
  margin-bottom: 16rpx;
}

.other-fee-inputs {
  flex: 1;
  min-width: 0;
  display: flex;
  flex-direction: row;
  gap: 12rpx;
}

.other-fee-input.wd-input {
  background: var(--pr-surface-2);
  border-radius: 12rpx;
  padding: 14rpx 16rpx;
}

.other-fee-name {
  flex: 1.4;
}

.other-fee-amount {
  flex: 0.8;
}

.fee-del-btn {
  flex-shrink: 0;
}

.add-fee-wrap {
  margin-top: 8rpx;
}

.total-row {
  display: flex;
  flex-direction: row;
  align-items: center;
  justify-content: space-between;
  padding: 8rpx 0;
  font-size: 26rpx;
  color: var(--pr-text-2);
}

.total-value {
  color: var(--pr-text);
}

.total-divider {
  margin: 14rpx 0;
}

.total-label.bold {
  font-size: 30rpx;
  font-weight: 700;
  color: var(--pr-text);
}

.total-amount {
  font-size: 38rpx;
  font-weight: 700;
  color: var(--pr-primary);
}

.pay-status {
  display: flex;
  flex-direction: row;
  flex-wrap: wrap;
  align-items: center;
  justify-content: flex-end;
  gap: 12rpx;
}

.diff-text {
  font-size: 24rpx;
}

.diff-text.danger {
  color: var(--pr-danger);
}

.diff-text.success {
  color: var(--pr-success);
}

.bottom-actions {
  display: flex;
  flex-direction: column;
  gap: 20rpx;
  padding: 8rpx 32rpx 60rpx;
}
</style>
