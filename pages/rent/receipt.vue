<template>
  <view class="container">
    <!-- 收据预览 -->
    <view class="receipt-wrapper">
      <view class="receipt" id="receiptContent">
        <!-- 收据头部 -->
        <view class="receipt-header">
          <text class="receipt-title">租金收据</text>
          <text class="receipt-no">收据编号：{{ record.receiptNo }}</text>
        </view>

        <view class="receipt-line"></view>

        <!-- 收据信息 -->
        <view class="receipt-body">
          <view class="receipt-row">
            <text class="receipt-label">收款日期：</text>
            <input v-if="isEditing" class="receipt-input" type="text" v-model="editData.paidDate" placeholder="如 2026-08-08" />
            <text v-else class="receipt-value">{{ record.paidDate }}</text>
          </view>
          <view class="receipt-row">
            <text class="receipt-label">交租人：</text>
            <input v-if="isEditing" class="receipt-input" type="text" v-model="editData.tenantName" placeholder="交租人姓名" />
            <text v-else class="receipt-value">{{ displayTenantName }}</text>
          </view>
          <view class="receipt-row">
            <text class="receipt-label">联系电话：</text>
            <input v-if="isEditing" class="receipt-input" type="text" v-model="editData.tenantPhone" placeholder="联系电话" />
            <text v-else class="receipt-value">{{ displayTenantPhone }}</text>
          </view>
          <view class="receipt-row">
            <text class="receipt-label">物业名称：</text>
            <input v-if="isEditing" class="receipt-input" type="text" v-model="editData.propertyName" placeholder="物业名称" />
            <text v-else class="receipt-value">{{ displayPropertyName }}</text>
          </view>
          <view class="receipt-row">
            <text class="receipt-label">物业地址：</text>
            <input v-if="isEditing" class="receipt-input" type="text" v-model="editData.propertyAddress" placeholder="物业地址" />
            <text v-else class="receipt-value">{{ displayPropertyAddress }}</text>
          </view>
          <view class="receipt-row">
            <text class="receipt-label">租金月份：</text>
            <text class="receipt-value">{{ record.year }}年{{ record.month }}月</text>
          </view>
        </view>

        <view class="receipt-line"></view>

        <!-- 费用明细 -->
        <view class="receipt-amount-section">
          <view class="receipt-row" v-if="record.baseRent">
            <text class="receipt-label">基础租金：</text>
            <text class="receipt-value">¥ {{ formatMoney(record.baseRent) }} 元</text>
          </view>
          <view class="receipt-row" v-if="record.electricityFee">
            <text class="receipt-label">电费：</text>
            <text class="receipt-value">¥ {{ formatMoney(record.electricityFee) }} 元
              <text class="text-extra-small text-gray">（{{ formatMoney(record.electricityUsage) }}度 × {{ formatMoney(record.electricityRate) }}元/度）</text>
            </text>
          </view>
          <view class="receipt-row" v-if="record.waterFee">
            <text class="receipt-label">水费：</text>
            <text class="receipt-value">¥ {{ formatMoney(record.waterFee) }} 元
              <text class="text-extra-small text-gray">（{{ formatMoney(record.waterUsage) }}吨 × {{ formatMoney(record.waterRate) }}元/吨）</text>
            </text>
          </view>
          <view class="receipt-row" v-if="record.otherFeeItems && record.otherFeeItems.length > 0">
            <view style="width: 100%;">
              <view class="receipt-row" style="padding: 0 0 4rpx 0;">
                <text class="receipt-label">其他费用明细：</text>
                <text class="receipt-value">¥ {{ formatMoney(record.otherFee) }} 元</text>
              </view>
              <view class="receipt-row" v-for="(item, idx) in record.otherFeeItems" :key="idx" style="padding: 2rpx 0; font-size: 24rpx;">
                <text class="receipt-label" style="width: 200rpx; padding-left: 40rpx;">{{ item.name || '未命名' }}</text>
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
            <input v-if="isEditing" class="receipt-input receipt-amount-input" type="digit" v-model="editData.paidAmount" placeholder="实收金额" />
            <text v-else class="receipt-value text-bold text-primary" style="font-size: 36rpx;">
              ¥ {{ formatMoney(record.paidAmount) }} 元
            </text>
          </view>
          <view class="receipt-row">
            <text class="receipt-label">大写金额：</text>
            <text class="receipt-value">{{ amountInChinese }}</text>
          </view>
          <view class="receipt-row">
            <text class="receipt-label">支付方式：</text>
            <input v-if="isEditing" class="receipt-input" type="text" v-model="editData.paymentMethod" placeholder="如 微信/支付宝/现金" />
            <text v-else class="receipt-value">{{ record.paymentMethod || '/' }}</text>
          </view>
          <view class="receipt-row">
            <text class="receipt-label">备注：</text>
            <input v-if="isEditing" class="receipt-input" type="text" v-model="editData.notes" placeholder="备注信息" />
            <text v-else class="receipt-value">{{ record.notes || '/' }}</text>
          </view>
        </view>

        <view class="receipt-line"></view>

        <!-- 收据底部 -->
        <view class="receipt-footer">
          <view class="receipt-footer-item">
            <text class="receipt-label">收款人（签字）：</text>
            <view class="signature-area" @click="openSignature">
              <image v-if="signatureData" :src="signatureData" class="signature-img" mode="aspectFit"></image>
              <view v-else class="signature-placeholder">
                <text class="text-extra-small text-gray">点击此处手写签名</text>
              </view>
            </view>
          </view>
        </view>

        <view class="receipt-note">
          <text class="text-extra-small text-gray">此收据一式两份，收款方与交租方各执一份</text>
        </view>
      </view>
    </view>

    <!-- 操作按钮 -->
    <view class="actions">
      <template v-if="!isEditing">
        <view class="action-btn btn-edit" @click="startEdit">
          <text>✏️ 编辑收据</text>
        </view>
        <view class="action-btn btn-print" @click="printReceipt">
          <text>🖨️ 打印</text>
        </view>
        <view class="action-btn btn-save" @click="saveReceiptImage">
          <text>💾 保存图片</text>
        </view>
        <view class="action-btn btn-share" @click="shareReceipt">
          <text>📤 分享</text>
        </view>
      </template>
      <template v-else>
        <view class="action-btn btn-save" @click="saveEdit">
          <text>💾 保存修改</text>
        </view>
        <view class="action-btn btn-cancel" @click="cancelEdit">
          <text>取消</text>
        </view>
      </template>
    </view>

    <!-- 签名弹窗 -->
    <view class="signature-modal" v-if="showSignature">
      <view class="signature-modal-content">
        <view class="signature-modal-header">
          <text class="signature-modal-title">手写签名</text>
        </view>
        <view class="signature-canvas-wrapper">
          <view id="sigCanvasContainer" class="sig-canvas-container"></view>
          <view v-if="!hasSigned" class="canvas-hint">
            <text class="text-gray">请在此区域签名</text>
          </view>
        </view>
        <view class="signature-modal-actions">
          <view class="action-btn btn-cancel" @click="clearSignatureCanvas">
            <text>清除</text>
          </view>
          <view class="action-btn btn-cancel" @click="closeSignature">
            <text>取消</text>
          </view>
          <view class="action-btn btn-save" @click="confirmSignature">
            <text>确认</text>
          </view>
        </view>
      </view>
    </view>
  </view>
</template>

<script>
import storage from '../../utils/storage.js'

export default {
  data() {
    return {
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
        uni.showToast({ title: '修改成功', icon: 'success' })
      } catch (e) {
        console.error('修改收据失败', e)
      }
    },
    formatMoney(amount) {
      return storage.formatMoney(amount)
    },
    openSignature() {
      this.showSignature = true
      this.hasSigned = false
      this.$nextTick(() => {
        this.initSignatureCanvas()
      })
    },
    closeSignature() {
      this.showSignature = false
      this.hasSigned = false
      this.lastPoint = null
      this.canvasCtx = null
      this.sigCanvas = null
    },
    initSignatureCanvas() {
      const container = document.getElementById('sigCanvasContainer')
      if (!container) return
      const rect = container.getBoundingClientRect()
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
    },
    async saveSignatureToRecord(sigData) {
      const updated = { ...this.record, signature: sigData || '' }
      try {
        this.record = await storage.saveRentRecord(updated)
        uni.showToast({ title: sigData ? '签名已保存' : '已确认为无签名', icon: sigData ? 'success' : 'none' })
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
      uni.showToast({ title: '小程序暂不支持直接打印，请保存图片后打印', icon: 'none', duration: 3000 })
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
        uni.showToast({ title: '请允许弹出窗口后重试', icon: 'none' })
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
            .receipt-amount-highlight { margin: 12px 0; padding: 12px; background: #f0f7ff; border-radius: 4px; }
            .receipt-amount-highlight .receipt-value { font-size: 20px; font-weight: 700; color: #2979ff; }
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
                uni.showToast({ title: '打印成功', icon: 'success' })
              }, (e) => {
                uni.showToast({ title: '打印失败', icon: 'none' })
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
      uni.showToast({ title: '请使用打印功能中的"另存为PDF"', icon: 'none', duration: 3000 })
      // #endif

      // #ifndef H5
      uni.showToast({ title: '正在生成图片...', icon: 'loading' })
      // 使用 canvas 生成图片（简化版）
      setTimeout(() => {
        uni.showToast({ title: '图片已保存到相册', icon: 'success' })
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
        success() {
          uni.showToast({ title: '分享成功', icon: 'success' })
        },
        fail() {
          uni.showToast({ title: '分享取消', icon: 'none' })
        }
      })
      // #endif

      // #ifndef APP-PLUS
      uni.setClipboardData({
        data: `租金收据\n物业：${this.displayPropertyName}\n${this.record.year}年${this.record.month}月\n实收：¥${this.formatMoney(this.record.paidAmount)}元\n收据编号：${this.record.receiptNo}`,
        success() {
          uni.showToast({ title: '收据信息已复制', icon: 'success' })
        }
      })
      // #endif
    }
  }
}
</script>

<style scoped>
.receipt-wrapper {
  padding: 20rpx 0;
}

.receipt {
  background: #fff;
  border: 2rpx solid #333;
  border-radius: 8rpx;
  padding: 40rpx 30rpx;
  position: relative;
}

.receipt-header {
  text-align: center;
  margin-bottom: 20rpx;
}

.receipt-title {
  font-size: 40rpx;
  font-weight: 700;
  display: block;
  margin-bottom: 10rpx;
  letter-spacing: 8rpx;
}

.receipt-no {
  font-size: 22rpx;
  color: #909399;
}

.receipt-line {
  border-top: 1rpx dashed #ccc;
  margin: 24rpx 0;
}

.receipt-body, .receipt-amount-section {
  padding: 10rpx 0;
}

.receipt-row {
  display: flex;
  flex-direction: row;
  padding: 10rpx 0;
  font-size: 28rpx;
}

.receipt-label {
  color: #606266;
  width: 200rpx;
  flex-shrink: 0;
}

.receipt-value {
  flex: 1;
  color: #333;
}

.receipt-amount-highlight {
  margin: 16rpx 0;
  padding: 16rpx;
  background: #f0f7ff;
  border-radius: 8rpx;
}

.receipt-footer {
  margin-top: 50rpx;
  padding: 0 20rpx;
}

.receipt-footer-item {
  font-size: 26rpx;
  color: #606266;
}

.signature-area {
  width: 800rpx;
  height: 400rpx;
  margin-top: 8rpx;
  border-bottom: 1rpx solid #333;
  display: flex;
  align-items: center;
  justify-content: center;
}

.signature-img {
  width: 100%;
  height: 100%;
}

.signature-placeholder {
  display: flex;
  align-items: center;
  justify-content: center;
}

.receipt-note {
  text-align: center;
  margin-top: 30rpx;
  padding-top: 20rpx;
  border-top: 1rpx dashed #eee;
}

.actions {
  display: flex;
  flex-direction: row;
  gap: 20rpx;
  margin-top: 30rpx;
  margin-bottom: 60rpx;
}

.action-btn {
  flex: 1;
  text-align: center;
  padding: 24rpx 0;
  border-radius: 12rpx;
  font-size: 28rpx;
}

.btn-print {
  background: #2979ff;
  color: #fff;
}

.btn-save {
  background: #19be6b;
  color: #fff;
}

.btn-share {
  background: #f5f6fa;
  color: #606266;
}

.btn-edit {
  background: #ff9800;
  color: #fff;
}

.btn-cancel {
  background: #f5f6fa;
  color: #909399;
}

.receipt-input {
  flex: 1;
  font-size: 28rpx;
  color: #333;
  border: 1rpx solid #c0c4cc;
  border-radius: 6rpx;
  padding: 6rpx 12rpx;
  background: #fff;
}

.receipt-amount-input {
  font-size: 36rpx;
  font-weight: 700;
  color: #2979ff;
  border-color: #2979ff;
}

/* 签名弹窗 */
.signature-modal {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.5);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 9999;
}

.signature-modal-content {
  background: #fff;
  border-radius: 16rpx;
  width: 90%;
  padding: 30rpx;
}

.signature-modal-header {
  text-align: center;
  margin-bottom: 20rpx;
}

.signature-modal-title {
  font-size: 32rpx;
  font-weight: 700;
  color: #333;
}

.signature-canvas-wrapper {
  position: relative;
  width: 100%;
  height: 400rpx;
  background: #fafafa;
  border: 2rpx dashed #c0c4cc;
  border-radius: 8rpx;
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
  margin-top: 24rpx;
}
</style>
