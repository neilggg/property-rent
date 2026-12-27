/**
 * 数据存储管理模块
 * 数据统一保存在后端 SQLite 数据库，所有设备共享；本模块维护一份从后端拉取的状态快照，
 * 并按后端 API 执行所有写操作。
 */

const API_BASE = (() => {
  try {
    return (import.meta && import.meta.env && import.meta.env.VITE_API_BASE) || ''
  } catch (e) {
    return ''
  }
})()

// 从后端获取的状态快照（只读，写操作一律走 API）
let state = {
  properties: [],
  rentRecords: [],
  tenantHistory: [],
  settings: {
    landlordName: '',
    landlordPhone: '',
    companyName: ''
  },
  initialized: false
}

const AUTH_STORAGE_KEY = 'pr_access_token'
const MIGRATED_STORAGE_KEY = 'pr_local_migrated'

let loadingPromise = null
let bootstrapPromise = null
let authPromise = null
let accessToken = ''

function showError(message) {
  if (typeof uni !== 'undefined' && uni.showToast) {
    uni.showToast({ title: message, icon: 'none', duration: 2500 })
  }
}

function getStoredToken() {
  try {
    return uni.getStorageSync(AUTH_STORAGE_KEY) || ''
  } catch (e) {
    return ''
  }
}

function setAccessToken(token) {
  accessToken = String(token || '').trim()
  try {
    if (accessToken) {
      uni.setStorageSync(AUTH_STORAGE_KEY, accessToken)
    } else {
      uni.removeStorageSync(AUTH_STORAGE_KEY)
    }
  } catch (e) {
    console.error('保存访问密码失败', e)
  }
}

/**
 * 统一的后端请求封装（自动携带访问密码，401 时清除本地凭证）
 */
function request(method, path, data) {
  return new Promise((resolve, reject) => {
    const header = { 'Content-Type': 'application/json' }
    if (accessToken) header['X-Access-Token'] = accessToken
    uni.request({
      url: `${API_BASE}/api${path}`,
      method,
      data: data || undefined,
      header,
      timeout: 15000,
      success: (res) => {
        if (res.statusCode >= 200 && res.statusCode < 300) {
          resolve(res.data)
        } else {
          const msg = (res.data && res.data.error) || `请求失败(${res.statusCode})`
          if (res.statusCode === 401) {
            setAccessToken('')
          }
          showError(msg)
          const err = new Error(msg)
          err.status = res.statusCode
          reject(err)
        }
      },
      fail: () => {
        const msg = '无法连接服务器，请检查网络或服务状态'
        showError(msg)
        const err = new Error(msg)
        err.status = 0
        reject(err)
      }
    })
  })
}

/**
 * 校验访问密码并保存凭证
 */
async function login(password) {
  const res = await request('POST', '/login', { password })
  if (!res || !res.ok) {
    throw new Error('访问密码错误')
  }
  setAccessToken(password)
  return await fetchState()
}

function promptForPassword() {
  return new Promise((resolve, reject) => {
    uni.showModal({
      title: '访问验证',
      content: '请输入服务器访问密码（首次部署见 docker logs 或 /app/data/access_token）',
      editable: true,
      placeholderText: '访问密码',
      confirmText: '进入',
      cancelText: '退出',
      success: async (res) => {
        if (!res.confirm) {
          return reject(new Error('未通过访问验证'))
        }
        const pwd = (res.content || '').trim()
        if (!pwd) {
          showError('请输入访问密码')
          try {
            resolve(await promptForPassword())
          } catch (e) {
            reject(e)
          }
          return
        }
        try {
          resolve(await login(pwd))
        } catch (e) {
          try {
            resolve(await promptForPassword())
          } catch (err) {
            reject(err)
          }
        }
      },
      fail: reject
    })
  })
}

/**
 * 确保已通过后端访问验证
 */
function ensureAuth() {
  if (authPromise) return authPromise
  authPromise = (async () => {
    accessToken = getStoredToken()
    if (accessToken) {
      try {
        await fetchState()
        return true
      } catch (e) {
        if (!e || e.status !== 401) throw e
        setAccessToken('')
      }
    }
    await promptForPassword()
    return true
  })().finally(() => {
    authPromise = null
  })
  return authPromise
}

/**
 * 从后端刷新共享数据快照（页面 onShow / onLoad 时调用并 await）
 */
function fetchState() {
  if (loadingPromise) return loadingPromise
  loadingPromise = request('GET', '/state')
    .then(data => {
      state = {
        properties: data.properties || [],
        rentRecords: data.rentRecords || [],
        tenantHistory: data.tenantHistory || [],
        settings: data.settings || { landlordName: '', landlordPhone: '', companyName: '' },
        initialized: !!data.initialized
      }
      return state
    })
    .finally(() => {
      loadingPromise = null
    })
  return loadingPromise
}

/**
 * 页面调用：确保鉴权与初始化完成后再拉取状态，避免读到空数据或 401
 */
function loadState() {
  if (authPromise) return authPromise.then(() => fetchState())
  if (!accessToken) return ensureAuth().then(() => fetchState())
  return bootstrapPromise ? bootstrapPromise.then(() => fetchState()) : fetchState()
}

/**
 * 生成唯一ID（用于本地临时编号，正式记录ID由后端生成）
 */
function generateId() {
  return Date.now().toString(36) + Math.random().toString(36).substr(2, 6)
}

/**
 * 获取当前年月
 */
function getCurrentYearMonth() {
  const now = new Date()
  return {
    year: now.getFullYear(),
    month: now.getMonth() + 1
  }
}

/**
 * 格式化金额
 */
function formatMoney(amount) {
  if (amount === null || amount === undefined || amount === '') return '0.00'
  const num = parseFloat(amount)
  if (isNaN(num)) return '0.00'
  return num.toLocaleString('zh-CN', { minimumFractionDigits: 2, maximumFractionDigits: 2 })
}

/**
 * 格式化金额带¥符号
 */
function formatMoneyYuan(amount) {
  return '¥' + formatMoney(amount)
}

/**
 * 格式化日期
 */
function formatDate(date) {
  if (!date) return ''
  const d = new Date(date)
  const y = d.getFullYear()
  const m = String(d.getMonth() + 1).padStart(2, '0')
  const day = String(d.getDate()).padStart(2, '0')
  return `${y}-${m}-${day}`
}

// ========== 物业管理 ==========

/**
 * 获取所有物业（来自共享状态快照）
 */
function getProperties() {
  return state.properties || []
}

/**
 * 根据ID获取物业
 */
function getPropertyById(id) {
  return getProperties().find(item => item.id === id)
}

/**
 * 保存物业（新增或更新），租客变更历史由后端自动记录
 */
async function saveProperty(property) {
  const res = await request('POST', '/properties', property)
  await loadState()
  return res.property
}

/**
 * 删除物业（级联删除关联租金记录与租客历史）
 */
async function deleteProperty(id) {
  await request('DELETE', `/properties/${encodeURIComponent(id)}`)
  await loadState()
}

// ========== 租客历史管理 ==========

/**
 * 获取物业的租客历史记录
 */
function getTenantHistory(propertyId) {
  return (state.tenantHistory || [])
    .filter(item => item.propertyId === propertyId)
    .sort((a, b) => (b.endTime || 0) - (a.endTime || 0))
}

/**
 * 添加租客历史记录
 */
async function addTenantHistory(propertyId, tenantInfo) {
  const res = await request('POST', `/properties/${encodeURIComponent(propertyId)}/tenant-history`, tenantInfo)
  await loadState()
  return res.history
}

/**
 * 删除指定租客历史记录
 */
async function deleteTenantHistory(propertyId, historyId) {
  await request('DELETE', `/properties/${encodeURIComponent(propertyId)}/tenant-history/${encodeURIComponent(historyId)}`)
  await loadState()
}

// ========== 租金记录管理 ==========

/**
 * 获取所有租金记录
 */
function getRentRecords() {
  return state.rentRecords || []
}

/**
 * 根据物业ID获取租金记录
 */
function getRentRecordsByPropertyId(propertyId) {
  return getRentRecords().filter(item => item.propertyId === propertyId)
}

/**
 * 获取指定年月的租金记录
 */
function getRentRecordsByMonth(year, month) {
  return getRentRecords().filter(item => item.year === year && item.month === month)
}

/**
 * 获取指定物业指定年月的租金记录
 */
function getRentRecord(propertyId, year, month) {
  return getRentRecords().find(item => item.propertyId === propertyId && item.year === year && item.month === month)
}

/**
 * 保存租金记录（新增或更新，按物业+年月唯一）
 */
async function saveRentRecord(record) {
  const res = await request('POST', '/rent-records', record)
  await loadState()
  return res.record
}

/**
 * 删除租金记录
 */
async function deleteRentRecord(id) {
  await request('DELETE', `/rent-records/${encodeURIComponent(id)}`)
  await loadState()
}

/**
 * 生成收据编号
 */
function generateReceiptNo() {
  const now = new Date()
  const y = now.getFullYear()
  const m = String(now.getMonth() + 1).padStart(2, '0')
  const d = String(now.getDate()).padStart(2, '0')
  const h = String(now.getHours()).padStart(2, '0')
  const min = String(now.getMinutes()).padStart(2, '0')
  const s = String(now.getSeconds()).padStart(2, '0')
  return `RCT${y}${m}${d}${h}${min}${s}`
}

// ========== 统计汇总 ==========

/**
 * 计算租金记录中的各项费用
 * 根据水电表读数和单价自动计算费用
 */
function calculateFees(record) {
  const baseRent = parseFloat(record.baseRent) || 0

  // 其他费用多项
  let otherFeeItems = []
  if (Array.isArray(record.otherFeeItems) && record.otherFeeItems.length > 0) {
    otherFeeItems = record.otherFeeItems.map(item => ({
      name: (item.name || '').trim(),
      amount: Math.round((parseFloat(item.amount) || 0) * 100) / 100
    })).filter(item => item.name !== '' || item.amount > 0)
  }

  // 其他费用合计：优先从明细项计算，否则用 otherFee 字段
  let otherFee = 0
  if (otherFeeItems.length > 0) {
    otherFee = otherFeeItems.reduce((sum, item) => sum + item.amount, 0)
  } else {
    otherFee = parseFloat(record.otherFee) || 0
  }
  otherFee = Math.round(otherFee * 100) / 100

  // 电费计算
  const elecPrev = parseFloat(record.electricityPrevReading) || 0
  const elecCurr = parseFloat(record.electricityCurrReading) || 0
  const elecRate = parseFloat(record.electricityRate) || 1.2
  const elecUsage = Math.max(0, elecCurr - elecPrev)
  const elecFee = Math.round(elecUsage * elecRate * 100) / 100

  // 水费计算
  const waterPrev = parseFloat(record.waterPrevReading) || 0
  const waterCurr = parseFloat(record.waterCurrReading) || 0
  const waterRate = parseFloat(record.waterRate) || 3.67
  const waterUsage = Math.max(0, waterCurr - waterPrev)
  const waterFee = Math.round(waterUsage * waterRate * 100) / 100

  // 总应收 = 租金 + 电费 + 水费 + 其他
  const expectedAmount = Math.round((baseRent + elecFee + waterFee + otherFee) * 100) / 100

  return {
    baseRent,
    electricityPrevReading: elecPrev,
    electricityCurrReading: elecCurr,
    electricityRate: elecRate,
    electricityUsage: elecUsage,
    electricityFee: elecFee,
    waterPrevReading: waterPrev,
    waterCurrReading: waterCurr,
    waterRate: waterRate,
    waterUsage: waterUsage,
    waterFee: waterFee,
    otherFee,
    otherFeeItems,
    expectedAmount
  }
}

/**
 * 检查指定年月是否有数据（是否有物业的租期覆盖该月）
 */
function hasDataForMonth(year, month) {
  const properties = getProperties()
  if (properties.length === 0) return false

  const records = getRentRecordsByMonth(year, month)
  if (records.length > 0) return true

  const hasCoverage = properties.some(prop => {
    if (!prop.leaseStart) return true

    const leaseStart = new Date(prop.leaseStart)
    const startYear = leaseStart.getFullYear()
    const startMonth = leaseStart.getMonth() + 1

    if (year < startYear || (year === startYear && month < startMonth)) {
      return false
    }

    if (prop.leaseEnd) {
      const leaseEnd = new Date(prop.leaseEnd)
      const endYear = leaseEnd.getFullYear()
      const endMonth = leaseEnd.getMonth() + 1
      if (year > endYear || (year === endYear && month > endMonth)) {
        return false
      }
    }

    return true
  })

  return hasCoverage
}

/**
 * 获取汇总数据（指定年月）
 */
function getSummaryByMonth(year, month) {
  const properties = getProperties()
  const records = getRentRecordsByMonth(year, month)

  let totalExpected = 0
  let totalCollected = 0
  let totalUncollected = 0
  let totalBaseRent = 0
  let totalElecFee = 0
  let totalWaterFee = 0
  let totalOtherFee = 0
  let collectedCount = 0
  let uncollectedCount = 0
  let partialCount = 0

  const details = properties.map(prop => {
    const record = records.find(r => r.propertyId === prop.id)

    let fees
    if (record) {
      fees = calculateFees(record)
    } else {
      fees = calculateFees({ baseRent: prop.monthlyRent })
    }

    const expected = fees.expectedAmount
    let collected = 0
    let status = 'unpaid'

    if (record) {
      collected = parseFloat(record.paidAmount) || 0
      if (collected >= expected && expected > 0) {
        status = 'paid'
        collectedCount++
      } else if (collected > 0) {
        status = 'partial'
        partialCount++
      } else {
        uncollectedCount++
      }
    } else {
      uncollectedCount++
    }

    totalExpected += expected
    totalCollected += collected
    totalUncollected += (expected - collected)
    totalBaseRent += fees.baseRent
    totalElecFee += fees.electricityFee
    totalWaterFee += fees.waterFee
    totalOtherFee += fees.otherFee

    return {
      propertyId: prop.id,
      propertyName: prop.name,
      propertyType: prop.type || '其他',
      address: prop.address,
      tenantName: prop.tenantName,
      monthlyRent: fees.baseRent,
      paidAmount: collected,
      unpaidAmount: expected - collected,
      expectedAmount: expected,
      baseRent: fees.baseRent,
      electricityFee: fees.electricityFee,
      waterFee: fees.waterFee,
      otherFee: fees.otherFee,
      otherFeeItems: fees.otherFeeItems,
      electricityUsage: fees.electricityUsage,
      waterUsage: fees.waterUsage,
      status,
      record: record || null
    }
  })

  return {
    year,
    month,
    totalProperties: properties.length,
    totalExpected,
    totalCollected,
    totalUncollected,
    totalBaseRent,
    totalElecFee,
    totalWaterFee,
    totalOtherFee,
    collectedCount,
    uncollectedCount,
    partialCount,
    details
  }
}

/**
 * 获取物业全年租金统计
 */
function getPropertyYearlyStats(propertyId, year) {
  const records = getRentRecordsByPropertyId(propertyId)
  const yearlyRecords = records.filter(r => r.year === year)
  const prop = getPropertyById(propertyId)

  let startMonth = 1
  if (prop && prop.leaseStart) {
    const leaseStartDate = new Date(prop.leaseStart)
    const leaseStartYear = leaseStartDate.getFullYear()
    const leaseStartMonth = leaseStartDate.getMonth() + 1
    if (leaseStartYear === year) {
      startMonth = leaseStartMonth
    } else if (leaseStartYear > year) {
      startMonth = 13
    }
  }

  const months = []
  let totalExpected = 0
  let totalCollected = 0
  let totalBaseRent = 0
  let totalElecFee = 0
  let totalWaterFee = 0
  let totalOtherFee = 0

  for (let m = startMonth; m <= 12; m++) {
    const record = yearlyRecords.find(r => r.month === m)

    let expected = 0
    let collected = 0
    let status = 'unpaid'
    let baseRent = 0
    let electricityFee = 0
    let electricityUsage = 0
    let waterFee = 0
    let waterUsage = 0
    let otherFee = 0
    let otherFeeItems = []

    if (record) {
      const fees = calculateFees(record)
      baseRent = fees.baseRent
      electricityFee = fees.electricityFee
      electricityUsage = fees.electricityUsage
      waterFee = fees.waterFee
      waterUsage = fees.waterUsage
      otherFee = fees.otherFee
      otherFeeItems = fees.otherFeeItems
      expected = fees.expectedAmount
      collected = parseFloat(record.paidAmount) || 0
      if (collected >= expected && expected > 0) {
        status = 'paid'
      } else if (collected > 0) {
        status = 'partial'
      }
    } else {
      const now = new Date()
      const currentMonth = now.getMonth() + 1
      const currentYear = now.getFullYear()

      let inheritedBaseRent = prop ? prop.monthlyRent : 0

      if (year === currentYear && m > currentMonth) {
        for (let pm = currentMonth; pm >= 1; pm--) {
          const prevRecord = yearlyRecords.find(r => r.month === pm)
          if (prevRecord && prevRecord.baseRent != null) {
            inheritedBaseRent = parseFloat(prevRecord.baseRent) || (prop ? prop.monthlyRent : 0)
            break
          }
        }
      }

      const fees = calculateFees({ baseRent: inheritedBaseRent })
      baseRent = fees.baseRent
      expected = fees.expectedAmount
    }

    totalExpected += expected
    totalCollected += collected
    totalBaseRent += baseRent
    totalElecFee += electricityFee
    totalWaterFee += waterFee
    totalOtherFee += otherFee

    months.push({
      month: m,
      expected,
      collected,
      status,
      baseRent,
      electricityFee,
      electricityUsage,
      waterFee,
      waterUsage,
      otherFee,
      otherFeeItems,
      record: record || null
    })
  }

  return {
    year,
    months,
    totalExpected,
    totalCollected,
    totalUncollected: totalExpected - totalCollected,
    totalBaseRent,
    totalElecFee,
    totalWaterFee,
    totalOtherFee
  }
}

// ========== 设置管理 ==========

/**
 * 获取设置
 */
function getSettings() {
  return state.settings || { landlordName: '', landlordPhone: '', companyName: '' }
}

/**
 * 保存设置
 */
async function saveSettings(settings) {
  await request('PUT', '/settings', settings)
  await loadState()
}

// ========== 数据备份与导入 ==========

/**
 * 从后端导出所有数据为备份对象
 */
async function exportAllData() {
  return await request('GET', '/export')
}

/**
 * 从备份数据恢复（覆盖后端所有共享数据）
 * @param {Object} backupData - 备份数据对象
 * @returns {Promise<{success: boolean, message: string}>}
 */
async function importAllData(backupData) {
  const res = await request('POST', '/import', backupData)
  await loadState()
  return { success: true, message: res.message }
}

// ========== 初始化示例数据 ==========

/**
 * 由后端判断是否首次启动并初始化示例数据（全局只初始化一次，所有设备共享）
 */
function bootstrapOnce() {
  if (bootstrapPromise) return bootstrapPromise
  bootstrapPromise = request('POST', '/bootstrap')
    .then(() => fetchState())
    .finally(() => {
      bootstrapPromise = null
    })
  return bootstrapPromise
}

async function initSampleData() {
  await ensureAuth()
  return await bootstrapOnce()
}

/**
 * 首次切换到后端版本时，提示将旧版浏览器 localStorage 数据迁移到服务器
 */
function migrateLegacyLocalData() {
  let oldProperties
  let migratedFlag
  try {
    oldProperties = uni.getStorageSync('rent_properties')
    migratedFlag = uni.getStorageSync(MIGRATED_STORAGE_KEY)
  } catch (e) {
    return Promise.resolve({ migrated: false })
  }
  if (migratedFlag || !Array.isArray(oldProperties) || oldProperties.length === 0) {
    return Promise.resolve({ migrated: false })
  }
  return new Promise((resolve) => {
    uni.showModal({
      title: '迁移旧版本地数据',
      content: `检测到旧版浏览器本地数据（${oldProperties.length} 条物业），是否导入到共享服务器？`,
      confirmText: '迁移',
      cancelText: '跳过',
      success: async (res) => {
        if (!res.confirm) {
          try {
            uni.setStorageSync(MIGRATED_STORAGE_KEY, true)
          } catch (e) {}
          return resolve({ migrated: false })
        }
        try {
          const backup = {
            version: '1.0',
            app: 'property-rent-management',
            data: {
              properties: oldProperties,
              rentRecords: uni.getStorageSync('rent_records') || [],
              settings: uni.getStorageSync('rent_settings') || {},
              tenantHistory: uni.getStorageSync('rent_tenant_history') || []
            }
          }
          const result = await importAllData(backup)
          uni.setStorageSync(MIGRATED_STORAGE_KEY, true)
          showError(result.message)
          resolve({ migrated: true, message: result.message })
        } catch (e) {
          resolve({ migrated: false })
        }
      },
      fail: () => resolve({ migrated: false })
    })
  })
}

const storageApi = {
  API_BASE,
  request,
  loadState,
  generateId,
  getCurrentYearMonth,
  formatMoney,
  formatMoneyYuan,
  formatDate,
  generateReceiptNo,
  calculateFees,
  getProperties,
  getPropertyById,
  saveProperty,
  deleteProperty,
  getRentRecords,
  getRentRecordsByPropertyId,
  getRentRecordsByMonth,
  getRentRecord,
  saveRentRecord,
  deleteRentRecord,
  getSummaryByMonth,
  hasDataForMonth,
  getPropertyYearlyStats,
  getSettings,
  saveSettings,
  getTenantHistory,
  addTenantHistory,
  deleteTenantHistory,
  exportAllData,
  importAllData,
  initSampleData,
  ensureAuth,
  login,
  setAccessToken,
  migrateLegacyLocalData
}

export {
  API_BASE,
  request,
  loadState,
  generateId,
  getCurrentYearMonth,
  formatMoney,
  formatMoneyYuan,
  formatDate,
  generateReceiptNo,
  calculateFees,
  getProperties,
  getPropertyById,
  saveProperty,
  deleteProperty,
  getRentRecords,
  getRentRecordsByPropertyId,
  getRentRecordsByMonth,
  getRentRecord,
  saveRentRecord,
  deleteRentRecord,
  getSummaryByMonth,
  hasDataForMonth,
  getPropertyYearlyStats,
  getSettings,
  saveSettings,
  getTenantHistory,
  addTenantHistory,
  deleteTenantHistory,
  exportAllData,
  importAllData,
  initSampleData,
  ensureAuth,
  login,
  setAccessToken,
  migrateLegacyLocalData
}

export default storageApi
