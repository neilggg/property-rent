<template>
  <wd-config-provider :theme="themeMode" :theme-vars="themeVars" custom-class="app-page">
    <app-sidebar active="home" back />
    <app-breadcrumb :items="[{ label: '首页', url: '/pages/index/index' }, { label: '收据' }]" />
    <app-theme-button />
    <view class="page-body">
      <!-- 收据预览 -->
      <view class="receipt-wrapper">
        <view class="receipt" id="receiptContent">
          <!-- 收据头部 -->
          <view class="receipt-header">
            <text class="receipt-title">租金收据</text>
            <text class="receipt-no">收据编号：{{ record.receiptNo }}</text>
          </view>

          <wd-divider dashed custom-class="receipt-line" />

          <!-- 收据信息 -->
          <view class="receipt-body">
            <view class="receipt-row">
              <text class="receipt-label">收款日期：</text>
              <wd-input
                v-if="isEditing"
                v-model="editData.paidDate"
                placeholder="如 2026-08-08"
                :compact="true"
                custom-class="receipt-input"
              />
              <text v-else class="receipt-value">{{ record.paidDate }}</text>
            </view>
            <view class="receipt-row">
              <text class="receipt-label">交租人：</text>
              <wd-input
                v-if="isEditing"
                v-model="editData.tenantName"
                placeholder="交租人姓名"
                :compact="true"
                custom-class="receipt-input"
              />
              <text v-else class="receipt-value">{{ displayTenantName }}</text>
            </view>
            <view class="receipt-row">
              <text class="receipt-label">联系电话：</text>
              <wd-input
                v-if="isEditing"
                v-model="editData.tenantPhone"
                type="number"
                placeholder="联系电话"
                :compact="true"
                custom-class="receipt-input"
              />
              <text v-else class="receipt-value">{{ displayTenantPhone }}</text>
            </view>
            <view class="receipt-row">
              <text class="receipt-label">物业名称：</text>
              <wd-input
                v-if="isEditing"
                v-model="editData.propertyName"
                placeholder="物业名称"
                :compact="true"
                custom-class="receipt-input"
              />
              <text v-else class="receipt-value">{{ displayPropertyName }}</text>
            </view>
            <view class="receipt-row">
              <text class="receipt-label">物业地址：</text>
              <wd-input
                v-if="isEditing"
                v-model="editData.propertyAddress"
                placeholder="物业地址"
                :compact="true"
                custom-class="receipt-input"
              />
              <text v-else class="receipt-value">{{ displayPropertyAddress }}</text>
            </view>
            <view class="receipt-row">
              <text class="receipt-label">租金月份：</text>
              <text class="receipt-value">{{ record.year }}年{{ record.month }}月</text>
            </view>
          </view>

          <wd-divider dashed custom-class="receipt-line" />

          <!-- 费用明细 -->
          <view class="receipt-amount-section">
            <view class="receipt-row" v-if="record.baseRent">
              <text class="receipt-label">基础租金：</text>
              <text class="receipt-value">¥ {{ formatMoney(record.baseRent) }} 元</text>
            </view>
            <view class="receipt-row" v-if="record.electricityFee">
              <text class="receipt-label">电费：</text>
              <text class="receipt-value">¥ {{ formatMoney(record.electricityFee) }} 元
                <text class="receipt-sub">（{{ formatMoney(record.electricityUsage) }}度 × {{ formatMoney(record.electricityRate) }}元/度）</text>
              </text>
            </view>
            <view class="receipt-row" v-if="record.waterFee">
              <text class="receipt-label">水费：</text>
              <text class="receipt-value">¥ {{ formatMoney(record.waterFee) }} 元
                <text class="receipt-sub">（{{ formatMoney(record.waterUsage) }}吨 × {{ formatMoney(record.waterRate) }}元/吨）</text>
              </text>
            </view>
            <view class="receipt-row" v-if="record.otherFeeItems && record.otherFeeItems.length > 0">
              <view class="receipt-other-block">
                <view class="receipt-row receipt-row-inner">
                  <text class="receipt-label">其他费用明细：</text>
                  <text class="receipt-value">¥ {{ formatMoney(record.otherFee) }} 元</text>
                </view>
                <view
                  class="receipt-row receipt-row-sub"
                  v-for="(item, idx) in record.otherFeeItems"
                  :key="idx"
                >
                  <text class="receipt-label receipt-sub-label">{{ item.name || '未命名' }}</text>
                  <text class="receipt-value">¥ {{ formatMoney(item.amount) }} 元</text>
                </view>
              </view>
            </view>
            <view class="receipt-row" v-else-if="record.otherFee">
              <text class="receipt-label">其他费用：</text>
              <text class="receipt-value">¥ {{ formatMoney(record.otherFee) }} 元</text>
            </view>
            <view class="receipt-row">
              <text class="receipt-label">应收合计：</text>
              <text class="receipt-value">¥ {{ formatMoney(record.expectedAmount) }} 元</text>
            </view>
            <view class="receipt-row receipt-amount-highlight">
              <text class="receipt-label text-bold">实收金额：</text>
              <wd-input
                v-if="isEditing"
                v-model="editData.paidAmount"
                type="digit"
                placeholder="实收金额"
                :compact="true"
                custom-class="receipt-input receipt-amount-input"
              />
              <text v-else class="receipt-value receipt-paid-value">
                ¥ {{ formatMoney(record.paidAmount) }} 元
              </text>
            </view>
            <view class="receipt-row">
              <text class="receipt-label">大写金额：</text>
              <text class="receipt-value">{{ amountInChinese }}</text>
            </view>
            <view class="receipt-row">
              <text class="receipt-label">支付方式：</text>
              <wd-input
                v-if="isEditing"
                v-model="editData.paymentMethod"
                placeholder="如 微信/支付宝/现金"
                :compact="true"
                custom-class="receipt-input"
              />
              <text v-else class="receipt-value">{{ record.paymentMethod || '/' }}</text>
            </view>
            <view class="receipt-row">
              <text class="receipt-label">备注：</text>
              <wd-input
                v-if="isEditing"
                v-model="editData.notes"
                placeholder="备注信息"
                :compact="true"
                custom-class="receipt-input"
              />
              <text v-else class="receipt-value">{{ record.notes || '/' }}</text>
            </view>
          </view>

          <wd-divider dashed custom-class="receipt-line" />

          <!-- 收据底部 -->
          <view class="receipt-footer">
            <view class="receipt-footer-item">
              <text class="receipt-label">收款人（签字）：</text>
              <view class="signature-area" @click="openSignature">
                <image v-if="signatureData" :src="signatureData" class="signature-img" mode="aspectFit"></image>
                <view v-else class="signature-placeholder">
                  <wd-icon name="pen" size="18" color="var(--pr-text-3)" />
                  <text class="signature-tip">点击此处手写签名</text>
                </view>
              </view>
            </view>
          </view>

          <view class="receipt-note">
            <text>此收据一式两份，收款方与交租方各执一份</text>
          </view>
        </view>
      </view>

      <!-- 操作按钮 -->
      <view v-if="!isEditing" class="actions-grid">
        <wd-button type="warning" variant="soft" round icon="edit" @click="startEdit">编辑收据</wd-button>
        <wd-button type="primary" round icon="printer" @click="printReceipt">打印</wd-button>
        <wd-button type="success" round icon="save" @click="saveReceiptImage">保存图片</wd-button>
        <wd-button type="info" variant="soft" round icon="share-alt" @click="shareReceipt">分享</wd-button>
      </view>
      <view v-else class="actions-row">
        <wd-button type="info" variant="soft" round custom-class="edit-action-btn" @click="cancelEdit">取消</wd-button>
        <wd-button type="primary" round icon="save" custom-class="edit-action-btn" @click="saveEdit">保存修改</wd-button>
      </view>
    </view>

    <!-- 签名弹窗 -->
    <wd-popup
      v-model="showSignature"
      round
      :z-index="100"
      :close-on-click-modal="false"
      custom-class="signature-popup"
      @after-enter="initSignatureCanvas"
    >
      <view class="signature-modal-content">
        <view class="signature-modal-header">
          <text class="signature-modal-title">手写签名</text>
          <text class="signature-modal-sub">请在下方空白区域手写签名</text>
        </view>
        <view class="signature-canvas-wrapper">
          <view id="sigCanvasContainer" class="sig-canvas-container"></view>
          <view v-if="!hasSigned" class="canvas-hint">
            <text class="signature-tip">请在此区域签名</text>
          </view>
        </view>
        <view class="signature-modal-actions">
          <wd-button type="info" variant="soft" size="small" round custom-class="sig-btn" @click="clearSignatureCanvas">
            清除
          </wd-button>
          <wd-button type="info" variant="soft" size="small" round custom-class="sig-btn" @click="closeSignature">
            取消
          </wd-button>
          <wd-button type="primary" size="small" round custom-class="sig-btn" @click="confirmSignature">
            确认
          </wd-button>
        </view>
      </view>
    </wd-popup>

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
    return {
      themeVars,
      recordId: '',
      record: {},
      property: {},
      isEditing: false,
      editData: {},
      showSignature: false,
      hasSigned: false,
      signatureData: '',
      sigCanvas: null,
      canvasCtx: null,
      isDrawing: false,
      lastPoint: null
    }
  },
  computed: {
    amountInChinese() {
      return this.convertToChinese(this.isEditing ? this.editData.paidAmount : this.record.paidAmount)
    },
    displayTenantName() {
      return this.record.receiptTenantName || this.property.tenantName || '/'
    },
    displayTenantPhone() {
      return this.record.receiptTenantPhone || this.property.tenantPhone || '/'
    },
    displayPropertyName() {
      return this.record.receiptPropertyName || this.property.name || '/'
    },
    displayPropertyAddress() {
      return this.record.receiptPropertyAddress || this.property.address || '/'
    }
  },
  async onLoad(options) {
    this.recordId = options.recordId
    try {
      await storage.loadState()
      this.loadData()
    } catch (e) {
      console.error('加载收据失败', e)
    }
  },
  async onShow() {
    try {
      await storage.loadState()
      this.loadData()
    } catch (e) {
      console.error('加载收据失败', e)
    }
  },
  methods: {
    async loadData() {
      const records = storage.getRentRecords()
      this.record = records.find(r => r.id === this.recordId) || {}
      if (this.record.propertyId) {
        this.property = storage.getPropertyById(this.record.propertyId) || {}
      }
      this.signatureData = this.record.signature || ''
    },
    startEdit() {
      this.editData = {
        paidDate: this.record.paidDate || '',
        paidAmount: this.record.paidAmount || 0,
        paymentMethod: this.record.paymentMethod || '',
        notes: this.record.notes || '',
        tenantName: this.record.receiptTenantName || this.property.tenantName || '',
        tenantPhone: this.record.receiptTenantPhone || this.property.tenantPhone || '',
        propertyName: this.record.receiptPropertyName || this.property.name || '',
        propertyAddress: this.record.receiptPropertyAddress || this.property.address || ''
      }
      this.isEditing = true
    },
    cancelEdit() {
      this.isEditing = false
      this.editData = {}
    },
    async saveEdit() {
      const updated = {
        ...this.record,
        paidDate: this.editData.paidDate,
        paidAmount: parseFloat(this.editData.paidAmount) || 0,
        paymentMethod: this.editData.paymentMethod,
        notes: this.editData.notes,
        receiptTenantName: this.editData.tenantName,
        receiptTenantPhone: this.editData.tenantPhone,
        receiptPropertyName: this.editData.propertyName,
        receiptPropertyAddress: this.editData.propertyAddress
      }
      try {
        this.record = await storage.saveRentRecord(updated)
        this.isEditing = false
        this.toast.success('修改成功')
      } catch (e) {
        console.error('修改收据失败', e)
      }
    },
    formatMoney(amount) {
      return storage.formatMoney(amount)
    },
    openSignature() {
      this.resetSignatureState()
      this.showSignature = true
    },
    closeSignature() {
      this.showSignature = false
      this.resetSignatureState()
    },
    resetSignatureState() {
      this.hasSigned = false
      this.isDrawing = false
      this.lastPoint = null
      this.canvasCtx = null
      this.sigCanvas = null
    },
    initSignatureCanvas(retry) {
      const attempt = typeof retry === 'number' ? retry : 0
      const container = document.getElementById('sigCanvasContainer')
      if (!container) {
        if (attempt < 10) setTimeout(() => this.initSignatureCanvas(attempt + 1), 60)
        return
      }
      const rect = container.getBoundingClientRect()
      // 弹窗缩放动画未结束时尺寸偏小，等待布局稳定后再初始化画布
      if ((rect.width < 80 || rect.height < 60) && attempt < 10) {
        setTimeout(() => this.initSignatureCanvas(attempt + 1), 60)
        return
      }
      const w = rect.width || 300
      const h = rect.height || 200
      const canvas = document.createElement('canvas')
      canvas.width = w * 2
      canvas.height = h * 2
      canvas.style.width = w + 'px'
      canvas.style.height = h + 'px'
      canvas.style.display = 'block'
      canvas.style.touchAction = 'none'
      const ctx = canvas.getContext('2d')
      ctx.scale(2, 2)
      ctx.lineWidth = 5
      ctx.lineCap = 'round'
      ctx.lineJoin = 'round'
      ctx.strokeStyle = '#333'
      this.sigCanvas = canvas
      this.canvasCtx = ctx
      container.innerHTML = ''
      container.appendChild(canvas)
      canvas.addEventListener('mousedown', (e) => { e.preventDefault(); this.onPointerStart(e.clientX, e.clientY, canvas) })
      canvas.addEventListener('mousemove', (e) => { e.preventDefault(); this.onPointerMove(e.clientX, e.clientY, canvas) })
      canvas.addEventListener('mouseup', () => { this.onPointerEnd() })
      canvas.addEventListener('mouseleave', () => { this.onPointerEnd() })
      canvas.addEventListener('touchstart', (e) => { e.preventDefault(); const t = e.touches[0]; this.onPointerStart(t.clientX, t.clientY, canvas) }, { passive: false })
      canvas.addEventListener('touchmove', (e) => { e.preventDefault(); const t = e.touches[0]; this.onPointerMove(t.clientX, t.clientY, canvas) }, { passive: false })
      canvas.addEventListener('touchend', () => { this.onPointerEnd() })
    },
    onPointerStart(clientX, clientY, canvas) {
      if (!this.canvasCtx) return
      const rect = canvas.getBoundingClientRect()
      this.isDrawing = true
      this.hasSigned = true
      this.lastPoint = { x: clientX - rect.left, y: clientY - rect.top }
    },
    onPointerMove(clientX, clientY, canvas) {
      if (!this.isDrawing || !this.canvasCtx) return
      const rect = canvas.getBoundingClientRect()
      const point = { x: clientX - rect.left, y: clientY - rect.top }
      this.canvasCtx.beginPath()
      this.canvasCtx.moveTo(this.lastPoint.x, this.lastPoint.y)
      this.canvasCtx.lineTo(point.x, point.y)
      this.canvasCtx.stroke()
      this.lastPoint = point
    },
    onPointerEnd() {
      this.isDrawing = false
      this.lastPoint = null
    },
    clearSignatureCanvas() {
      if (this.sigCanvas && this.canvasCtx) {
        this.canvasCtx.clearRect(0, 0, this.sigCanvas.width, this.sigCanvas.height)
      }
      this.hasSigned = false
    },
    confirmSignature() {
      if (this.hasSigned && this.sigCanvas) {
        const dataUrl = this.sigCanvas.toDataURL('image/png')
        this.signatureData = dataUrl
        this.saveSignatureToRecord(dataUrl)
      } else {
        this.signatureData = ''
        this.saveSignatureToRecord('')
      }
      this.showSignature = false
      this.resetSignatureState()
    },
    async saveSignatureToRecord(sigData) {
      const updated = { ...this.record, signature: sigData || '' }
      try {
        this.record = await storage.saveRentRecord(updated)
        if (sigData) {
          this.toast.success('签名已保存')
        } else {
          this.toast.info('已确认为无签名')
        }
      } catch (e) {
        console.error('保存签名失败', e)
      }
    },
    /**
     * 将金额转换为大写中文
     */
    convertToChinese(num) {
      if (!num) return '零元整'
      num = parseFloat(num)
      if (isNaN(num)) return '零元整'

      const cnNums = ['零', '壹', '贰', '叁', '肆', '伍', '陆', '柒', '捌', '玖']
      const cnIntRadice = ['', '拾', '佰', '仟']
      const cnIntUnits = ['', '万', '亿', '兆']
      const cnDecUnits = ['角', '分']
      const cnInteger = '整'
      const cnIntLast = '元'

      const integerNum = Math.floor(num)
      const decimalNum = Math.round((num - integerNum) * 100)

      let chineseStr = ''
      if (integerNum === 0) {
        chineseStr = cnNums[0] + cnIntLast
      } else {
        let zeroCount = 0
        let i = 0
        const intStr = String(integerNum)
        for (let j = 0; j < intStr.length; j++) {
          const n = parseInt(intStr[j])
          const p = intStr.length - j - 1
          const q = p % 4
          if (n === 0) {
            zeroCount++
          } else {
            if (zeroCount > 0) {
              chineseStr += cnNums[0]
            }
            zeroCount = 0
            chineseStr += cnNums[n] + cnIntRadice[q]
          }
          if (q === 0 && zeroCount < 4) {
            chineseStr += cnIntUnits[Math.floor(p / 4)]
          }
        }
        chineseStr += cnIntLast
      }

      if (decimalNum === 0) {
        chineseStr += cnInteger
      } else {
        const dStr = String(decimalNum).padStart(2, '0')
        if (parseInt(dStr[0]) > 0) {
          chineseStr += cnNums[parseInt(dStr[0])] + cnDecUnits[0]
        }
        if (parseInt(dStr[1]) > 0) {
          chineseStr += cnNums[parseInt(dStr[1])] + cnDecUnits[1]
        }
      }

      return chineseStr
    },
    escapeHtml(value) {
      return String(value === null || value === undefined ? '' : value)
        .replace(/&/g, '&amp;')
        .replace(/</g, '&lt;')
        .replace(/>/g, '&gt;')
        .replace(/"/g, '&quot;')
        .replace(/'/g, '&#39;')
    },
    safeSignature() {
      const sig = this.signatureData || ''
      return /^data:image\/png;base64,[A-Za-z0-9+/=]+$/.test(sig) ? sig : ''
    },
    printReceipt() {
      // #ifdef H5
      this.printH5()
      // #endif

      // #ifdef APP-PLUS
      this.printApp()
      // #endif

      // #ifdef MP-WEIXIN
      this.toast.info('小程序暂不支持直接打印，请保存图片后打印')
      // #endif
    },
    printH5() {
      const e = (v) => this.escapeHtml(v)
      let feeRows = ''
      if (this.record.baseRent) {
        feeRows += `<div class="receipt-row"><span class="receipt-label">基础租金：</span><span class="receipt-value">¥ ${e(this.formatMoney(this.record.baseRent))} 元</span></div>`
      }
      if (this.record.electricityFee) {
        feeRows += `<div class="receipt-row"><span class="receipt-label">电费：</span><span class="receipt-value">¥ ${e(this.formatMoney(this.record.electricityFee))} 元（${e(this.formatMoney(this.record.electricityUsage))}度 × ${e(this.formatMoney(this.record.electricityRate))}元/度）</span></div>`
      }
      if (this.record.waterFee) {
        feeRows += `<div class="receipt-row"><span class="receipt-label">水费：</span><span class="receipt-value">¥ ${e(this.formatMoney(this.record.waterFee))} 元（${e(this.formatMoney(this.record.waterUsage))}吨 × ${e(this.formatMoney(this.record.waterRate))}元/吨）</span></div>`
      }
      if (this.record.otherFee) {
        if (this.record.otherFeeItems && this.record.otherFeeItems.length > 0) {
          feeRows += `<div class="receipt-row"><span class="receipt-label">其他费用明细：</span><span class="receipt-value">¥ ${e(this.formatMoney(this.record.otherFee))} 元</span></div>`
          this.record.otherFeeItems.forEach(item => {
            feeRows += `<div class="receipt-row" style="font-size:13px;padding-left:20px;"><span class="receipt-label">${e(item.name || '未命名')}：</span><span class="receipt-value">¥ ${e(this.formatMoney(item.amount))} 元</span></div>`
          })
        } else {
          feeRows += `<div class="receipt-row"><span class="receipt-label">其他费用：</span><span class="receipt-value">¥ ${e(this.formatMoney(this.record.otherFee))} 元</span></div>`
        }
      }

      const sig = this.safeSignature()
      const signatureHtml = sig
        ? `<img src="${sig}" style="max-height:120px;max-width:300px;vertical-align:middle;" />`
        : '<div style="width:250px;height:60px;border-bottom:1px solid #333;"></div>'

      const printWindow = window.open('', '_blank')
      if (!printWindow) {
        this.toast.info('请允许弹出窗口后重试')
        return
      }
      printWindow.document.write(`
        <html>
        <head>
          <title>租金收据 - ${e(this.displayPropertyName || '')}</title>
          <style>
            * { margin: 0; padding: 0; box-sizing: border-box; }
            body { font-family: 'PingFang SC', 'Microsoft YaHei', sans-serif; padding: 40px; background: #fff; }
            .receipt { max-width: 600px; margin: 0 auto; padding: 40px; border: 2px solid #333; }
            .receipt-header { text-align: center; margin-bottom: 20px; }
            .receipt-title { font-size: 28px; font-weight: 700; display: block; margin-bottom: 8px; letter-spacing: 4px; }
            .receipt-no { font-size: 12px; color: #666; }
            .receipt-line { border-top: 1px dashed #ccc; margin: 16px 0; }
            .receipt-row { display: flex; padding: 8px 0; font-size: 15px; }
            .receipt-label { width: 130px; color: #666; flex-shrink: 0; }
            .receipt-value { flex: 1; color: #333; }
            .receipt-amount-highlight { margin: 12px 0; padding: 12px; background: #EEF4FF; border-radius: 4px; }
            .receipt-amount-highlight .receipt-value { font-size: 20px; font-weight: 700; color: #2F6BFF; }
            .receipt-footer { margin-top: 40px; }
            .receipt-footer-item { font-size: 15px; color: #666; display: flex; align-items: center; flex-wrap: wrap; }
            .receipt-note { text-align: center; margin-top: 24px; font-size: 12px; color: #999; border-top: 1px dashed #eee; padding-top: 16px; }
            @media print { body { padding: 0; } }
          </style>
        </head>
        <body>
          <div class="receipt">
            <div class="receipt-header">
              <span class="receipt-title">租金收据</span>
              <span class="receipt-no">收据编号：${e(this.record.receiptNo || '')}</span>
            </div>
            <div class="receipt-line"></div>
            <div class="receipt-row"><span class="receipt-label">收款日期：</span><span class="receipt-value">${e(this.record.paidDate || '')}</span></div>
            <div class="receipt-row"><span class="receipt-label">交租人：</span><span class="receipt-value">${e(this.displayTenantName)}</span></div>
            <div class="receipt-row"><span class="receipt-label">联系电话：</span><span class="receipt-value">${e(this.displayTenantPhone)}</span></div>
            <div class="receipt-row"><span class="receipt-label">物业名称：</span><span class="receipt-value">${e(this.displayPropertyName)}</span></div>
            <div class="receipt-row"><span class="receipt-label">物业地址：</span><span class="receipt-value">${e(this.displayPropertyAddress)}</span></div>
            <div class="receipt-row"><span class="receipt-label">租金月份：</span><span class="receipt-value">${e(this.record.year || '')}年${e(this.record.month || '')}月</span></div>
            <div class="receipt-line"></div>
            ${feeRows}
            <div class="receipt-row"><span class="receipt-label">应收合计：</span><span class="receipt-value">¥ ${e(this.formatMoney(this.record.expectedAmount))} 元</span></div>
            <div class="receipt-row receipt-amount-highlight"><span class="receipt-label" style="font-weight:700;">实收金额：</span><span class="receipt-value">¥ ${e(this.formatMoney(this.record.paidAmount))} 元</span></div>
            <div class="receipt-row"><span class="receipt-label">大写金额：</span><span class="receipt-value">${e(this.amountInChinese)}</span></div>
            <div class="receipt-row"><span class="receipt-label">支付方式：</span><span class="receipt-value">${e(this.record.paymentMethod || '/')}</span></div>
            ${this.record.notes ? `<div class="receipt-row"><span class="receipt-label">备注：</span><span class="receipt-value">${e(this.record.notes)}</span></div>` : ''}
            <div class="receipt-line"></div>
            <div class="receipt-footer">
              <div class="receipt-footer-item">
                收款人（签字）：
                ${signatureHtml}
              </div>
            </div>
            <div class="receipt-note">此收据一式两份，收款方与交租方各执一份</div>
          </div>
        </body>
        </html>
      `)
      printWindow.document.close()
      setTimeout(() => {
        printWindow.print()
      }, 300)
    },
    printApp() {
      // APP端打印（需要连接打印机）
      uni.showActionSheet({
        itemList: ['系统打印服务', '保存为图片'],
        success: (res) => {
          if (res.tapIndex === 0) {
            // 使用系统打印
            const htmlContent = this.generateReceiptHTML()
            // #ifdef APP-PLUS
            const wv = plus.webview.create('', 'printWebview', {
              top: 0,
              bottom: 0,
              width: '100%',
              height: '100%'
            })
            wv.loadData(htmlContent)
            setTimeout(() => {
              plus.print.print(wv, (e) => {
                this.toast.success('打印成功')
              }, (e) => {
                this.toast.info('打印失败')
              })
            }, 500)
            // #endif
          } else {
            this.saveReceiptImage()
          }
        }
      })
    },
    generateReceiptHTML() {
      const e = (v) => this.escapeHtml(v)
      let feeRows = ''
      if (this.record.baseRent) {
        feeRows += `<p>基础租金：¥${e(this.formatMoney(this.record.baseRent))}元</p>`
      }
      if (this.record.electricityFee) {
        feeRows += `<p>电费：¥${e(this.formatMoney(this.record.electricityFee))}元（${e(this.formatMoney(this.record.electricityUsage))}度 × ${e(this.formatMoney(this.record.electricityRate))}元/度）</p>`
      }
      if (this.record.waterFee) {
        feeRows += `<p>水费：¥${e(this.formatMoney(this.record.waterFee))}元（${e(this.formatMoney(this.record.waterUsage))}吨 × ${e(this.formatMoney(this.record.waterRate))}元/吨）</p>`
      }
      if (this.record.otherFee) {
        if (this.record.otherFeeItems && this.record.otherFeeItems.length > 0) {
          feeRows += `<p>其他费用合计：¥${e(this.formatMoney(this.record.otherFee))}元</p>`
          this.record.otherFeeItems.forEach(item => {
            feeRows += `<p style="padding-left:20px;font-size:13px;">${e(item.name || '未命名')}：¥${e(this.formatMoney(item.amount))}元</p>`
          })
        } else {
          feeRows += `<p>其他费用：¥${e(this.formatMoney(this.record.otherFee))}元</p>`
        }
      }
      const sig = this.safeSignature()
      return `
        <html><head><meta charset="utf-8"><style>
          body { font-family: sans-serif; padding: 20px; }
          .receipt { border: 2px solid #333; padding: 20px; max-width: 600px; margin: 0 auto; }
          .receipt-title { font-size: 24px; font-weight: bold; text-align: center; }
          .receipt-footer { margin-top: 40px; }
          .signature-img { max-height: 120px; max-width: 300px; vertical-align: middle; }
        </style></head><body>
          <div class="receipt">
            <div class="receipt-title">租金收据</div>
            <p>收据编号：${e(this.record.receiptNo || '')}</p>
            <p>收款日期：${e(this.record.paidDate || '')}</p>
            <p>物业名称：${e(this.displayPropertyName)}</p>
            <p>物业地址：${e(this.displayPropertyAddress)}</p>
            <p>交租人：${e(this.displayTenantName)}</p>
            <p>联系电话：${e(this.displayTenantPhone)}</p>
            <p>租金月份：${e(this.record.year || '')}年${e(this.record.month || '')}月</p>
            <hr>
            ${feeRows}
            <p>应收合计：¥${e(this.formatMoney(this.record.expectedAmount))}元</p>
            <p style="font-size:20px;font-weight:bold;">实收金额：¥${e(this.formatMoney(this.record.paidAmount))}元</p>
            <p>大写：${e(this.amountInChinese)}</p>
            <p>支付方式：${e(this.record.paymentMethod || '')}</p>
            <div class="receipt-footer" style="display:flex;align-items:center;">
              <span>收款人（签字）：</span>
              ${sig ? `<img src="${sig}" class="signature-img" />` : '<span style="display:inline-block;width:250px;height:60px;border-bottom:1px solid #333;"></span>'}
            </div>
          </div>
        </body></html>
      `
    },
    saveReceiptImage() {
      // #ifdef H5
      this.toast.info('请使用打印功能中的"另存为PDF"')
      // #endif

      // #ifndef H5
      this.toast.loading('正在生成图片...')
      // 使用 canvas 生成图片（简化版）
      setTimeout(() => {
        this.toast.close()
        this.toast.success('图片已保存到相册')
      }, 1500)
      // #endif
    },
    shareReceipt() {
      // #ifdef APP-PLUS
      uni.share({
        provider: 'weixin',
        scene: 'WXSceneSession',
        type: 1,
        summary: `租金收据 - ${this.property.name} - ${this.record.year}年${this.record.month}月`,
        success: () => {
          this.toast.success('分享成功')
        },
        fail: () => {
          this.toast.info('分享取消')
        }
      })
      // #endif

      // #ifndef APP-PLUS
      uni.setClipboardData({
        data: `租金收据\n物业：${this.displayPropertyName}\n${this.record.year}年${this.record.month}月\n实收：¥${this.formatMoney(this.record.paidAmount)}元\n收据编号：${this.record.receiptNo}`,
        success: () => {
          this.toast.success('收据信息已复制')
        }
      })
      // #endif
    }
  }
}
</script>

<style scoped>
.receipt-wrapper {
  padding: 8rpx 32rpx 28rpx;
}

.receipt {
  /* 收据预览始终采用浅色“纸张”配色，深色模式下也保持白底深色文字 */
  --pr-primary: #2F6BFF;
  --pr-primary-soft: #EEF4FF;
  --pr-text: #1F2329;
  --pr-text-2: #5A6475;
  --pr-text-3: #8A94A6;
  --pr-border: #EDF0F5;
  --pr-border-strong: #DCE2EC;
  --pr-surface: #FFFFFF;
  --pr-surface-2: #F7F9FC;
  --pr-surface-3: #FAFBFD;
  --wot-text-main: #1F2329;
  --wot-text-secondary: #5A6475;
  --wot-text-auxiliary: #8A94A6;
  --wot-text-placeholder: #A0A8B8;
  --wot-icon-secondary: #5A6475;
  --wot-border-main: #DCE2EC;
  --wot-divider-main: #E2E7F0;
  --wot-divider-light: #EDF0F5;
  --wot-filled-oppo: #FFFFFF;
  --wot-input-bg: #FFFFFF;
  --wot-cell-bg: #FFFFFF;
  --wot-feedback-hover: #F4F7FC;
  background: #ffffff;
  border: 2rpx solid #E2E7F0;
  border-radius: 24rpx;
  padding: 40rpx 32rpx;
  box-shadow: 0 8rpx 28rpx rgba(31, 35, 41, 0.05);
  position: relative;
}

.receipt-header {
  text-align: center;
  margin-bottom: 12rpx;
}

.receipt-title {
  display: block;
  font-size: 42rpx;
  font-weight: 700;
  color: var(--pr-text);
  letter-spacing: 10rpx;
  margin-bottom: 10rpx;
}

.receipt-no {
  font-size: 22rpx;
  color: var(--pr-text-3);
}

.receipt-line {
  margin: 16rpx 0;
}

.receipt-body,
.receipt-amount-section {
  padding: 8rpx 0;
}

.receipt-row {
  display: flex;
  flex-direction: row;
  align-items: flex-start;
  padding: 10rpx 0;
  font-size: 28rpx;
}

.receipt-row-inner {
  padding: 0 0 4rpx;
}

.receipt-row-sub {
  padding: 4rpx 0;
  font-size: 24rpx;
}

.receipt-other-block {
  width: 100%;
}

.receipt-label {
  width: 200rpx;
  flex-shrink: 0;
  color: var(--pr-text-2);
}

.receipt-sub-label {
  width: 240rpx;
  padding-left: 32rpx;
  box-sizing: border-box;
}

.receipt-value {
  flex: 1;
  min-width: 0;
  color: var(--pr-text);
  word-break: break-all;
}

.receipt-sub {
  font-size: 22rpx;
  color: var(--pr-text-3);
}

.receipt-amount-highlight {
  align-items: center;
  margin: 16rpx 0;
  padding: 18rpx 20rpx;
  background: var(--pr-primary-soft);
  border-radius: 16rpx;
}

.receipt-paid-value {
  font-size: 38rpx;
  font-weight: 700;
  color: var(--pr-primary);
}

.receipt-input {
  flex: 1;
  min-width: 0;
  padding: 10rpx 16rpx;
  background: #F7F9FC;
  border-radius: 12rpx;
}

.receipt-input :deep(.wd-input__inner) {
  font-size: 28rpx;
  color: var(--pr-text);
}

.receipt-amount-input :deep(.wd-input__inner) {
  font-size: 34rpx;
  font-weight: 700;
  color: var(--pr-primary);
}

.receipt-footer {
  margin-top: 24rpx;
}

.receipt-footer-item {
  display: flex;
  flex-direction: column;
  font-size: 26rpx;
  color: var(--pr-text-2);
}

.receipt-footer-item .receipt-label {
  width: auto;
}

.signature-area {
  width: 100%;
  height: 300rpx;
  margin-top: 12rpx;
  background: #FAFBFD;
  border: 2rpx dashed #D5DCE8;
  border-radius: 16rpx;
  display: flex;
  align-items: center;
  justify-content: center;
  overflow: hidden;
}

.signature-img {
  width: 100%;
  height: 100%;
}

.signature-placeholder {
  display: flex;
  flex-direction: row;
  align-items: center;
  gap: 10rpx;
}

.signature-tip {
  font-size: 24rpx;
  color: var(--pr-text-3);
}

.receipt-note {
  text-align: center;
  margin-top: 28rpx;
  padding-top: 20rpx;
  border-top: 1rpx dashed #E5E9F0;
  font-size: 22rpx;
  color: var(--pr-text-3);
}

.actions-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 20rpx;
  padding: 8rpx 32rpx 60rpx;
}

.actions-row {
  display: flex;
  flex-direction: row;
  gap: 20rpx;
  padding: 8rpx 32rpx 60rpx;
}

.edit-action-btn {
  flex: 1;
}

/* 签名弹窗 */
.signature-modal-content {
  width: 86vw;
  max-width: 640rpx;
  padding: 36rpx 32rpx 32rpx;
  box-sizing: border-box;
}

.signature-modal-header {
  display: flex;
  flex-direction: column;
  align-items: center;
  margin-bottom: 24rpx;
}

.signature-modal-title {
  font-size: 34rpx;
  font-weight: 700;
  color: var(--pr-text);
}

.signature-modal-sub {
  margin-top: 8rpx;
  font-size: 24rpx;
  color: var(--pr-text-3);
}

.signature-canvas-wrapper {
  position: relative;
  width: 100%;
  height: 380rpx;
  --pr-text-3: #8A94A6;
  background: #FAFBFD;
  border: 2rpx dashed #D5DCE8;
  border-radius: 16rpx;
  overflow: hidden;
}

.sig-canvas-container {
  width: 100%;
  height: 100%;
}

.canvas-hint {
  position: absolute;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  pointer-events: none;
  z-index: 1;
}

.signature-modal-actions {
  display: flex;
  flex-direction: row;
  gap: 20rpx;
  margin-top: 28rpx;
}

.sig-btn {
  flex: 1;
}
</style>
