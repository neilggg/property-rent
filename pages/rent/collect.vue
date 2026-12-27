<template>
  <view class="container">
    <!-- 物业信息 -->
    <view class="card">
      <view class="flex-between margin-bottom">
        <text class="text-bold text-large">{{ property.name }}</text>
        <text class="text-small text-gray">{{ year }}年{{ month }}月</text>
      </view>
      <view class="info-row">
        <text class="info-label">租客</text>
        <text class="info-value">{{ property.tenantName || '未登记' }}</text>
      </view>
      <view class="info-row" v-if="existingRecord">
        <text class="info-label">已收金额</text>
        <text class="info-value text-success text-bold">{{ formatMoney(existingRecord.paidAmount) }} 元</text>
      </view>
    </view>

    <!-- 费用明细 -->
    <view class="card">
      <view class="text-bold text-large margin-bottom">费用明细</view>

      <!-- 基础租金 -->
      <view class="form-item">
        <text class="form-label">基础租金（元）<text class="required">*</text></text>
        <input :value="form.baseRent" @input="onInput($event, 'baseRent')" class="form-input" type="digit" placeholder="请输入基础租金" />
      </view>

      <!-- 电费 -->
      <view class="fee-section">
        <view class="fee-title">
          <text class="text-bold">电费</text>
          <text class="text-small text-gray">用电 {{ formatMoney(calculatedFees.electricityUsage) }} 度</text>
        </view>
        <view class="form-row">
          <view class="form-item half">
            <text class="form-label">上月电表数</text>
            <input :value="form.electricityPrevReading" @input="onInput($event, 'electricityPrevReading')" class="form-input" type="digit" placeholder="如：1250" />
          </view>
          <view class="form-item half">
            <text class="form-label">本月电表数</text>
            <input :value="form.electricityCurrReading" @input="onInput($event, 'electricityCurrReading')" class="form-input" type="digit" placeholder="如：1380" />
          </view>
        </view>
        <view class="form-row">
          <view class="form-item half">
            <text class="form-label">电费单价（元/度）</text>
            <input :value="form.electricityRate" @input="onInput($event, 'electricityRate')" class="form-input" type="digit" placeholder="默认1.2" />
          </view>
          <view class="form-item half">
            <text class="form-label">电费金额</text>
            <view class="fee-display">
              <text class="text-primary text-bold">{{ formatMoney(calculatedFees.electricityFee) }} 元</text>
            </view>
          </view>
        </view>
      </view>

      <!-- 水费 -->
      <view class="fee-section">
        <view class="fee-title">
          <text class="text-bold">水费</text>
          <text class="text-small text-gray">用水 {{ formatMoney(calculatedFees.waterUsage) }} 吨</text>
        </view>
        <view class="form-row">
          <view class="form-item half">
            <text class="form-label">上月水表数</text>
            <input :value="form.waterPrevReading" @input="onInput($event, 'waterPrevReading')" class="form-input" type="digit" placeholder="如：320" />
          </view>
          <view class="form-item half">
            <text class="form-label">本月水表数</text>
            <input :value="form.waterCurrReading" @input="onInput($event, 'waterCurrReading')" class="form-input" type="digit" placeholder="如：335" />
          </view>
        </view>
        <view class="form-row">
          <view class="form-item half">
            <text class="form-label">水费单价（元/吨）</text>
            <input :value="form.waterRate" @input="onInput($event, 'waterRate')" class="form-input" type="digit" placeholder="默认3.67" />
          </view>
          <view class="form-item half">
            <text class="form-label">水费金额</text>
            <view class="fee-display">
              <text class="text-primary text-bold">{{ formatMoney(calculatedFees.waterFee) }} 元</text>
            </view>
          </view>
        </view>
      </view>

      <!-- 其他费用（多项） -->
      <view class="fee-section">
        <view class="fee-title">
          <text class="text-bold">其他费用</text>
          <text class="text-small text-gray">合计 {{ formatMoney(calculatedFees.otherFee) }} 元</text>
        </view>
        <view v-for="(item, idx) in form.otherFeeItems" :key="idx" class="other-fee-item">
          <view class="other-fee-row">
            <view class="other-fee-name">
              <text class="form-label">费用说明</text>
              <input :value="item.name" @input="onOtherFeeItemInput($event, idx, 'name')" class="form-input" placeholder="如：物业费、网费" />
            </view>
            <view class="other-fee-amount">
              <text class="form-label">金额（元）</text>
              <input :value="item.amount" @input="onOtherFeeItemInput($event, idx, 'amount')" class="form-input" type="digit" placeholder="0" />
            </view>
            <view class="del-fee-btn" @click="removeOtherFeeItem(idx)">
              <text class="del-fee-text">删除</text>
            </view>
          </view>
        </view>
        <view class="add-fee-btn" @click="addOtherFeeItem">
          <text>+ 添加费用项</text>
        </view>
      </view>

      <!-- 应收合计 -->
      <view class="total-section">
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
        <view class="total-divider"></view>
        <view class="total-row total-highlight">
          <text class="total-label text-bold">应收合计</text>
          <text class="total-value text-bold text-primary" style="font-size: 36rpx;">{{ formatMoney(calculatedFees.expectedAmount) }} 元</text>
        </view>
      </view>
    </view>

    <!-- 收款信息 -->
    <view class="card">
      <view class="text-bold text-large margin-bottom">收款登记</view>

      <!-- 实收金额 -->
      <view class="form-item">
        <text class="form-label">实收金额（元）</text>
        <input :value="form.paidAmount" @input="onInput($event, 'paidAmount')" class="form-input" type="digit" placeholder="输入实收金额，未收款可留空" />
      </view>

      <!-- 收款状态提示 -->
      <view v-if="form.paidAmount" class="status-tip">
        <view class="tag" :class="paidStatusClass">
          {{ paidStatusText }}
        </view>
        <text v-if="diffAmount > 0" class="text-small text-danger" style="margin-left: 12rpx;">
          还差 {{ formatMoney(diffAmount) }} 元
        </text>
        <text v-else class="text-small text-success" style="margin-left: 12rpx;">
          已收齐 ✓
        </text>
      </view>

      <!-- 实收日期 -->
      <view class="form-item">
        <text class="form-label">收款日期</text>
        <picker mode="date" :value="form.paidDate" @change="onDateChange">
          <view class="form-input picker-display">
            <text :class="{ 'text-gray': !form.paidDate }">{{ form.paidDate || '请选择日期' }}</text>
          </view>
        </picker>
      </view>

      <!-- 支付方式 -->
      <view class="form-item">
        <text class="form-label">支付方式</text>
        <view class="type-selector">
          <view
            v-for="m in paymentMethods"
            :key="m"
            class="type-item"
            :class="{ active: form.paymentMethod === m }"
            @click="selectPaymentMethod(m)"
          >
            <text>{{ m }}</text>
          </view>
        </view>
      </view>

      <!-- 备注 -->
      <view class="form-item">
        <text class="form-label">备注</text>
        <textarea :value="form.notes" @input="onInput($event, 'notes')" class="form-textarea" placeholder="如：本月水费代收、延迟交租等" />
      </view>
    </view>

    <!-- 操作按钮 -->
    <view class="btn-primary save-btn" @click="saveRecord">
      <text>保存费用数据</text>
    </view>

    <view class="btn-success collect-btn" @click="saveAndReceipt">
      <text>确认收款并生成收据</text>
    </view>

    <view v-if="existingRecord && existingRecord.paidAmount" class="btn-view" @click="viewReceipt">
      <text>查看已有收据</text>
    </view>
  </view>
</template>

<script>
import storage from '../../utils/storage.js'

export default {
  data() {
    const today = storage.formatDate(new Date())
    return {
      propertyId: '',
      year: new Date().getFullYear(),
      month: new Date().getMonth() + 1,
      property: {},
      existingRecord: null,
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
    paidStatusClass() {
      if (!this.form.paidAmount) return 'tag-danger'
      if (this.diffAmount > 0.01) return 'tag-warning'
      return 'tag-success'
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
    onInput(e, field) {
      let value = ''
      if (e && e.detail && e.detail.value !== undefined) {
        value = e.detail.value
      } else if (e && e.target && e.target.value !== undefined) {
        value = e.target.value
      } else if (e && e.value !== undefined) {
        value = e.value
      }
      this.form[field] = value
    },
    selectPaymentMethod(m) {
      this.form.paymentMethod = m
    },
    onDateChange(e) {
      this.form.paidDate = e.detail.value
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
    onOtherFeeItemInput(e, idx, field) {
      let value = ''
      if (e && e.detail && e.detail.value !== undefined) {
        value = e.detail.value
      } else if (e && e.target && e.target.value !== undefined) {
        value = e.target.value
      } else if (e && e.value !== undefined) {
        value = e.value
      }
      this.form.otherFeeItems[idx][field] = value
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
        uni.showToast({ title: '请输入基础租金', icon: 'none' })
        return
      }
      const paidAmount = this.existingRecord ? (parseFloat(this.existingRecord.paidAmount) || 0) : 0
      const record = this.buildRecord(paidAmount)
      try {
        const saved = await storage.saveRentRecord(record)
        this.existingRecord = saved
        uni.showToast({ title: '费用数据已保存', icon: 'success' })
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
        uni.showToast({ title: '请先填写费用信息', icon: 'none' })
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
        uni.showToast({ title: '收款成功', icon: 'success' })
        setTimeout(() => {
          uni.redirectTo({ url: `/pages/rent/receipt?recordId=${saved.id}` })
        }, 1000)
      } else {
        uni.showToast({ title: '费用数据已保存，未登记收款', icon: 'none' })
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
.info-row {
  display: flex;
  flex-direction: row;
  padding: 10rpx 0;
}

.info-label {
  width: 140rpx;
  color: #909399;
  font-size: 26rpx;
}

.info-value {
  flex: 1;
  font-size: 26rpx;
  color: #333;
}

.form-item {
  margin-bottom: 28rpx;
}

.form-row {
  display: flex;
  flex-direction: row;
  gap: 20rpx;
}

.form-item.half {
  flex: 1;
}

.form-label {
  display: block;
  font-size: 26rpx;
  color: #606266;
  margin-bottom: 12rpx;
}

.required {
  color: #fa3534;
}

.form-input {
  width: 100%;
  height: 84rpx;
  line-height: 84rpx;
  background: #f5f6fa;
  border-radius: 10rpx;
  padding: 0 24rpx;
  font-size: 28rpx;
  color: #333;
  box-sizing: border-box;
  border: 1px solid #dcdfe6;
}

.form-textarea {
  width: 100%;
  min-height: 160rpx;
  background: #f5f6fa;
  border-radius: 10rpx;
  padding: 20rpx 24rpx;
  font-size: 28rpx;
  color: #333;
  box-sizing: border-box;
  border: 1px solid #dcdfe6;
}

.picker-display {
  display: flex;
  align-items: center;
  min-height: 40rpx;
}

.fee-display {
  width: 100%;
  height: 84rpx;
  line-height: 84rpx;
  background: #f0f7ff;
  border-radius: 10rpx;
  padding: 0 24rpx;
  font-size: 28rpx;
  box-sizing: border-box;
  border: 1px solid #d0e0ff;
  display: flex;
  align-items: center;
}

.fee-section {
  background: #fafbfc;
  border-radius: 12rpx;
  padding: 24rpx 20rpx;
  margin-bottom: 24rpx;
}

.fee-title {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16rpx;
  padding-bottom: 12rpx;
  border-bottom: 1rpx solid #ebeef5;
}

.total-section {
  background: #f5f6fa;
  border-radius: 12rpx;
  padding: 24rpx;
  margin-top: 8rpx;
}

.total-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 8rpx 0;
}

.total-label {
  font-size: 26rpx;
  color: #606266;
}

.total-value {
  font-size: 26rpx;
  color: #333;
}

.total-divider {
  border-top: 1rpx solid #dcdfe6;
  margin: 12rpx 0;
}

.total-highlight {
  padding: 8rpx 0;
}

.status-tip {
  display: flex;
  flex-direction: row;
  align-items: center;
  margin-bottom: 20rpx;
  padding: 12rpx 16rpx;
  background: #f9fafc;
  border-radius: 8rpx;
}

.type-selector {
  display: flex;
  flex-wrap: wrap;
  gap: 16rpx;
}

.type-item {
  padding: 14rpx 28rpx;
  background: #f5f6fa;
  border-radius: 10rpx;
  font-size: 26rpx;
  color: #606266;
}

.type-item.active {
  background: #2979ff;
  color: #fff;
  font-weight: 600;
}

.save-btn {
  margin-top: 10rpx;
  margin-bottom: 16rpx;
}

.collect-btn {
  margin-bottom: 16rpx;
  text-align: center;
  padding: 20rpx 0;
  border-radius: 12rpx;
  font-size: 30rpx;
  background: #19be6b;
  color: #fff;
}

.btn-view {
  margin-bottom: 60rpx;
  text-align: center;
  padding: 20rpx 0;
  border-radius: 12rpx;
  font-size: 30rpx;
  background: #f5f6fa;
  color: #606266;
}

.other-fee-item {
  margin-bottom: 16rpx;
}

.other-fee-row {
  display: flex;
  flex-direction: row;
  align-items: flex-end;
  gap: 16rpx;
}

.other-fee-name {
  flex: 2;
}

.other-fee-amount {
  flex: 1;
}

.del-fee-btn {
  padding: 0 20rpx;
  height: 84rpx;
  line-height: 84rpx;
  background: #fef0f0;
  border-radius: 10rpx;
  border: 1px solid #fde2e2;
  flex-shrink: 0;
}

.del-fee-text {
  font-size: 26rpx;
  color: #fa3534;
}

.add-fee-btn {
  text-align: center;
  padding: 20rpx 0;
  background: #f0f7ff;
  border-radius: 10rpx;
  border: 2rpx dashed #2979ff;
  margin-top: 8rpx;
}

.add-fee-btn text {
  font-size: 28rpx;
  color: #2979ff;
}
</style>
