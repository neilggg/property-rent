/**
 * Excel/CSV 导出工具
 * 支持 H5 端导出 xlsx 格式（通过 SheetJS）和其他端导出 CSV
 */
import storage from './storage.js'

/**
 * 将数据导出为 CSV 文件
 * @param {String} filename 文件名
 * @param {Array} headers 表头 [{title, key}]
 * @param {Array} rows 数据行
 */
function exportCSV(filename, headers, rows) {
  // 构建CSV内容
  let csvContent = '\uFEFF' // BOM头，确保中文正确显示

  // 表头
  const headerTitles = headers.map(h => h.title)
  csvContent += headerTitles.join(',') + '\n'

  // 数据行
  rows.forEach(row => {
    const values = headers.map(h => {
      let val = row[h.key]
      if (val === null || val === undefined) val = ''
      val = String(val)
      // 防止 CSV/Excel 公式注入（CWE-1236）
      if (/^[=+\-@\t\r]/.test(val)) val = "'" + val
      // 包含逗号的内容用双引号包裹
      if (val.includes(',') || val.includes('"') || val.includes('\n')) {
        val = '"' + val.replace(/"/g, '""') + '"'
      }
      return val
    })
    csvContent += values.join(',') + '\n'
  })

  // #ifdef H5
  // H5 环境使用 Blob 下载
  const blob = new Blob([csvContent], { type: 'text/csv;charset=utf-8;' })
  const link = document.createElement('a')
  const url = URL.createObjectURL(blob)
  link.setAttribute('href', url)
  link.setAttribute('download', filename + '.csv')
  link.style.visibility = 'hidden'
  document.body.appendChild(link)
  link.click()
  document.body.removeChild(link)
  // #endif

  // #ifndef H5
  // 非H5环境保存到本地
  const fs = uni.getFileSystemManager()
  const filePath = `${uni.env.USER_DATA_PATH}/${filename}.csv`
  fs.writeFile({
    filePath: filePath,
    data: csvContent,
    encoding: 'utf8',
    success() {
      uni.showModal({
        title: '导出成功',
        content: '文件已保存到：' + filePath,
        showCancel: false
      })
    },
    fail(err) {
      uni.showToast({ title: '导出失败', icon: 'none' })
      console.error('导出CSV失败:', err)
    }
  })
  // #endif
}

/**
 * 生成汇总表 Excel 数据
 */
async function generateSummaryExcel(year, month) {
  await storage.loadState()
  const summary = storage.getSummaryByMonth(year, month)

  const headers = [
    { title: '序号', key: 'index' },
    { title: '物业名称', key: 'propertyName' },
    { title: '地址', key: 'address' },
    { title: '租客姓名', key: 'tenantName' },
    { title: '基础租金(元)', key: 'baseRent' },
    { title: '用电度数', key: 'electricityUsage' },
    { title: '电费(元)', key: 'electricityFee' },
    { title: '用水吨数', key: 'waterUsage' },
    { title: '水费(元)', key: 'waterFee' },
    { title: '其他费用(元)', key: 'otherFee' },
    { title: '其他费用明细', key: 'otherFeeDetail' },
    { title: '应收合计(元)', key: 'expectedAmount' },
    { title: '已收金额(元)', key: 'paidAmount' },
    { title: '未收金额(元)', key: 'unpaidAmount' },
    { title: '收租状态', key: 'statusText' }
  ]

  const statusMap = {
    paid: '已收',
    partial: '部分收',
    unpaid: '未收'
  }

  const rows = summary.details.map((d, index) => {
    const otherFeeDetail = (d.otherFeeItems && d.otherFeeItems.length > 0)
      ? d.otherFeeItems.map(item => `${item.name || '未命名'}:${item.amount}`).join('; ')
      : ''
    return {
      ...d,
      index: index + 1,
      otherFeeDetail,
      statusText: statusMap[d.status] || '未收'
    }
  })

  // 添加合计行
  rows.push({
    index: '合计',
    propertyName: '',
    address: '',
    tenantName: '',
    baseRent: summary.totalBaseRent.toFixed(2),
    electricityUsage: '',
    electricityFee: summary.totalElecFee.toFixed(2),
    waterUsage: '',
    waterFee: summary.totalWaterFee.toFixed(2),
    otherFee: summary.totalOtherFee.toFixed(2),
    otherFeeDetail: '',
    expectedAmount: summary.totalExpected.toFixed(2),
    paidAmount: summary.totalCollected.toFixed(2),
    unpaidAmount: summary.totalUncollected.toFixed(2),
    statusText: ''
  })

  const filename = `租金汇总表_${year}年${month}月`
  exportCSV(filename, headers, rows)
}

/**
 * 生成单个物业的年度租金明细 Excel
 */
async function generatePropertyExcel(propertyId, year) {
  await storage.loadState()
  const prop = storage.getPropertyById(propertyId)
  if (!prop) {
    uni.showToast({ title: '物业不存在', icon: 'none' })
    return
  }

  const stats = storage.getPropertyYearlyStats(propertyId, year)

  const headers = [
    { title: '月份', key: 'monthText' },
    { title: '基础租金(元)', key: 'baseRent' },
    { title: '上月电表', key: 'elecPrev' },
    { title: '本月电表', key: 'elecCurr' },
    { title: '用电度数', key: 'elecUsage' },
    { title: '电费(元)', key: 'elecFee' },
    { title: '上月水表', key: 'waterPrev' },
    { title: '本月水表', key: 'waterCurr' },
    { title: '用水吨数', key: 'waterUsage' },
    { title: '水费(元)', key: 'waterFee' },
    { title: '其他费用(元)', key: 'otherFee' },
    { title: '其他费用明细', key: 'otherFeeDetail' },
    { title: '应收合计(元)', key: 'expected' },
    { title: '实收租金(元)', key: 'collected' },
    { title: '未收金额(元)', key: 'unpaid' },
    { title: '收租状态', key: 'statusText' },
    { title: '实收日期', key: 'paidDate' },
    { title: '支付方式', key: 'paymentMethod' },
    { title: '收据编号', key: 'receiptNo' }
  ]

  const statusMap = {
    paid: '已收',
    partial: '部分收',
    unpaid: '未收'
  }

  const rows = stats.months.map(m => {
    const r = m.record || {}
    const otherFeeDetail = (m.otherFeeItems && m.otherFeeItems.length > 0)
      ? m.otherFeeItems.map(item => `${item.name || '未命名'}:${item.amount}`).join('; ')
      : ''
    return {
      monthText: `${year}年${m.month}月`,
      baseRent: m.baseRent.toFixed(2),
      elecPrev: r.electricityPrevReading != null ? r.electricityPrevReading : '',
      elecCurr: r.electricityCurrReading != null ? r.electricityCurrReading : '',
      elecUsage: m.electricityUsage || 0,
      elecFee: m.electricityFee.toFixed(2),
      waterPrev: r.waterPrevReading != null ? r.waterPrevReading : '',
      waterCurr: r.waterCurrReading != null ? r.waterCurrReading : '',
      waterUsage: m.waterUsage || 0,
      waterFee: m.waterFee.toFixed(2),
      otherFee: m.otherFee.toFixed(2),
      otherFeeDetail,
      expected: m.expected.toFixed(2),
      collected: m.collected.toFixed(2),
      unpaid: (m.expected - m.collected).toFixed(2),
      statusText: statusMap[m.status] || '未收',
      paidDate: r.paidDate || '',
      paymentMethod: r.paymentMethod || '',
      receiptNo: r.receiptNo || ''
    }
  })

  // 添加合计行
  rows.push({
    monthText: '年度合计',
    baseRent: stats.totalBaseRent.toFixed(2),
    elecPrev: '',
    elecCurr: '',
    elecUsage: '',
    elecFee: stats.totalElecFee.toFixed(2),
    waterPrev: '',
    waterCurr: '',
    waterUsage: '',
    waterFee: stats.totalWaterFee.toFixed(2),
    otherFee: stats.totalOtherFee.toFixed(2),
    otherFeeDetail: '',
    expected: stats.totalExpected.toFixed(2),
    collected: stats.totalCollected.toFixed(2),
    unpaid: stats.totalUncollected.toFixed(2),
    statusText: '',
    paidDate: '',
    paymentMethod: '',
    receiptNo: ''
  })

  const filename = `${prop.name}_${year}年租金明细`
  exportCSV(filename, headers, rows)
}

/**
 * 生成所有物业的年度汇总 Excel
 */
async function generateAllPropertiesExcel(year) {
  await storage.loadState()
  const properties = storage.getProperties()
  const headers = [
    { title: '序号', key: 'index' },
    { title: '物业名称', key: 'propertyName' },
    { title: '地址', key: 'address' },
    { title: '物业类型', key: 'type' },
    { title: '租客姓名', key: 'tenantName' },
    { title: '联系电话', key: 'tenantPhone' },
    { title: '月租金(元)', key: 'monthlyRent' },
    { title: '年度基础租金(元)', key: 'yearBaseRent' },
    { title: '年度电费(元)', key: 'yearElecFee' },
    { title: '年度水费(元)', key: 'yearWaterFee' },
    { title: '年度其他费用(元)', key: 'yearOtherFee' },
    { title: '年度应收(元)', key: 'yearExpected' },
    { title: '年度实收(元)', key: 'yearCollected' },
    { title: '年度未收(元)', key: 'yearUnpaid' }
  ]

  const rows = []
  let grandExpected = 0
  let grandCollected = 0
  let grandBaseRent = 0
  let grandElecFee = 0
  let grandWaterFee = 0
  let grandOtherFee = 0

  properties.forEach((prop, index) => {
    const stats = storage.getPropertyYearlyStats(prop.id, year)
    const monthRent = parseFloat(prop.monthlyRent) || 0
    grandExpected += stats.totalExpected
    grandCollected += stats.totalCollected
    grandBaseRent += stats.totalBaseRent
    grandElecFee += stats.totalElecFee
    grandWaterFee += stats.totalWaterFee
    grandOtherFee += stats.totalOtherFee

    rows.push({
      index: index + 1,
      propertyName: prop.name,
      address: prop.address,
      type: prop.type || '',
      tenantName: prop.tenantName || '',
      tenantPhone: prop.tenantPhone || '',
      monthlyRent: monthRent.toFixed(2),
      yearBaseRent: stats.totalBaseRent.toFixed(2),
      yearElecFee: stats.totalElecFee.toFixed(2),
      yearWaterFee: stats.totalWaterFee.toFixed(2),
      yearOtherFee: stats.totalOtherFee.toFixed(2),
      yearExpected: stats.totalExpected.toFixed(2),
      yearCollected: stats.totalCollected.toFixed(2),
      yearUnpaid: stats.totalUncollected.toFixed(2)
    })
  })

  rows.push({
    index: '合计',
    propertyName: '',
    address: '',
    type: '',
    tenantName: '',
    tenantPhone: '',
    monthlyRent: '',
    yearBaseRent: grandBaseRent.toFixed(2),
    yearElecFee: grandElecFee.toFixed(2),
    yearWaterFee: grandWaterFee.toFixed(2),
    yearOtherFee: grandOtherFee.toFixed(2),
    yearExpected: grandExpected.toFixed(2),
    yearCollected: grandCollected.toFixed(2),
    yearUnpaid: (grandExpected - grandCollected).toFixed(2)
  })

  const filename = `全部物业租金统计_${year}年`
  exportCSV(filename, headers, rows)
}

export {
  exportCSV,
  generateSummaryExcel,
  generatePropertyExcel,
  generateAllPropertiesExcel
}

export default {
  exportCSV,
  generateSummaryExcel,
  generatePropertyExcel,
  generateAllPropertiesExcel
}
