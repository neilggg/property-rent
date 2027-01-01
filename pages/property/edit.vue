<template>
  <wd-config-provider :theme="themeMode" :theme-vars="themeVars" custom-class="app-page">
    <app-sidebar active="property" back />
    <app-breadcrumb :items="[{ label: '物业', url: '/pages/property/list' }, { label: isEdit ? '编辑物业' : '添加物业' }]" />
    <app-theme-button />
    <view class="page-body">
      <wd-cell-group insert custom-class="form-group">
        <view class="form-group-title">
          <text>{{ isEdit ? '编辑物业' : '添加物业' }}</text>
        </view>

        <!-- 物业名称 -->
        <wd-cell title="物业名称" required>
          <wd-input v-model="form.name" placeholder="如：阳光花园3栋201室" :compact="true" custom-class="cell-input" />
        </wd-cell>

        <!-- 物业地址 -->
        <wd-cell title="详细地址">
          <wd-input v-model="form.address" placeholder="请输入详细地址" :compact="true" custom-class="cell-input" />
        </wd-cell>

        <!-- 物业类型 -->
        <view class="form-block">
          <text class="form-block-label">物业类型</text>
          <wd-radio-group v-model="form.type" type="button" custom-class="form-radio-group">
            <wd-radio v-for="t in types" :key="t" :value="t">{{ t }}</wd-radio>
          </wd-radio-group>
        </view>

        <!-- 月租金 -->
        <wd-cell title="月租金（元）" required>
          <wd-input v-model="form.monthlyRent" type="digit" placeholder="请输入月租金金额" :compact="true" custom-class="cell-input" />
        </wd-cell>

        <!-- 押金 -->
        <wd-cell title="押金（元）">
          <wd-input v-model="form.deposit" type="digit" placeholder="请输入押金金额" :compact="true" custom-class="cell-input" />
        </wd-cell>

        <view class="form-group-title">
          <text>租客信息</text>
        </view>

        <!-- 租客姓名 -->
        <wd-cell title="租客姓名">
          <wd-input v-model="form.tenantName" placeholder="请输入租客姓名" :compact="true" custom-class="cell-input" />
        </wd-cell>

        <!-- 租客电话 -->
        <wd-cell title="租客电话">
          <wd-input v-model="form.tenantPhone" type="number" placeholder="请输入联系电话" :compact="true" custom-class="cell-input" />
        </wd-cell>

        <!-- 租客身份证 -->
        <wd-cell title="身份证号">
          <wd-input v-model="form.tenantIdCard" placeholder="请输入身份证号码" :compact="true" custom-class="cell-input" />
        </wd-cell>

        <view class="form-group-title">
          <text>租约信息</text>
        </view>

        <!-- 租约开始 -->
        <wd-cell title="租约开始日期" :value="form.leaseStart || '请选择日期'" is-link @click="openLeaseStart" />

        <!-- 租约结束 -->
        <wd-cell title="租约结束日期" :value="form.leaseEnd || '请选择日期'" is-link @click="openLeaseEnd" />

        <!-- 备注 -->
        <view class="form-block textarea-block">
          <view class="form-block-label">备注</view>
          <wd-textarea v-model="form.notes" placeholder="如：押二付一、含物业费等" :compact="true" auto-height custom-class="cell-textarea" />
        </view>
      </wd-cell-group>

      <!-- 保存按钮 -->
      <view class="save-wrap">
        <wd-button type="primary" size="large" block round @click="save">保存</wd-button>
      </view>
    </view>

    <!-- 日期选择器 -->
    <wd-datetime-picker
      ref="leaseStartPicker"
      v-model="leaseStartTs"
      type="date"
      title="租约开始日期"
      @confirm="onLeaseStartConfirm"
    />
    <wd-datetime-picker
      ref="leaseEndPicker"
      v-model="leaseEndTs"
      type="date"
      title="租约结束日期"
      @confirm="onLeaseEndConfirm"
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
    return {
      themeVars,
      isEdit: false,
      propertyId: '',
      types: ['出租屋', '商铺', '其他'],
      leaseStartTs: Date.now(),
      leaseEndTs: Date.now(),
      form: {
        name: '',
        address: '',
        type: '出租屋',
        monthlyRent: '',
        deposit: '',
        tenantName: '',
        tenantPhone: '',
        tenantIdCard: '',
        leaseStart: '',
        leaseEnd: '',
        notes: ''
      }
    }
  },
  async onLoad(options) {
    try {
      await storage.loadState()
      if (options.id) {
        this.isEdit = true
        this.propertyId = options.id
        const prop = storage.getPropertyById(options.id)
        if (prop) {
          this.form = { ...prop }
        }
        uni.setNavigationBarTitle({ title: '编辑物业' })
      } else {
        uni.setNavigationBarTitle({ title: '添加物业' })
      }
    } catch (e) {
      console.error('加载物业数据失败', e)
    }
  },
  methods: {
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
    toTimestamp(dateStr) {
      if (!dateStr) return Date.now()
      const t = new Date(String(dateStr).replace(/-/g, '/')).getTime()
      return isNaN(t) ? Date.now() : t
    },
    openLeaseStart() {
      this.leaseStartTs = this.toTimestamp(this.form.leaseStart)
      this.$nextTick(() => {
        if (this.$refs.leaseStartPicker) this.$refs.leaseStartPicker.open()
      })
    },
    openLeaseEnd() {
      this.leaseEndTs = this.toTimestamp(this.form.leaseEnd)
      this.$nextTick(() => {
        if (this.$refs.leaseEndPicker) this.$refs.leaseEndPicker.open()
      })
    },
    onLeaseStartConfirm(e) {
      this.form.leaseStart = this.formatDateValue(e.value)
    },
    onLeaseEndConfirm(e) {
      this.form.leaseEnd = this.formatDateValue(e.value)
    },
    async save() {
      // 验证
      if (!this.form.name || !this.form.name.trim()) {
        this.toast.info('请输入物业名称')
        return
      }
      if (!this.form.monthlyRent || parseFloat(this.form.monthlyRent) <= 0) {
        this.toast.info('请输入有效的月租金')
        return
      }

      const data = {
        ...this.form,
        monthlyRent: parseFloat(this.form.monthlyRent) || 0,
        deposit: parseFloat(this.form.deposit) || 0
      }

      if (this.isEdit) {
        data.id = this.propertyId
      }

      try {
        await storage.saveProperty(data)
        this.toast.success('保存成功')
        setTimeout(() => uni.navigateBack(), 1000)
      } catch (e) {
        console.error('保存物业失败', e)
      }
    }
  }
}
</script>

<style scoped>
.save-wrap {
  padding: 8rpx 32rpx 60rpx;
}
</style>
