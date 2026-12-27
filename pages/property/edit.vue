<template>
  <view class="container">
    <view class="card">
      <view class="form-title text-bold text-large margin-bottom">
        {{ isEdit ? '编辑物业' : '添加物业' }}
      </view>

      <!-- 物业名称 -->
      <view class="form-item">
        <text class="form-label">物业名称 <text class="required">*</text></text>
        <input :value="form.name" @input="onInput($event, 'name')" class="form-input" placeholder="如：阳光花园3栋201室" />
      </view>

      <!-- 物业地址 -->
      <view class="form-item">
        <text class="form-label">详细地址</text>
        <input :value="form.address" @input="onInput($event, 'address')" class="form-input" placeholder="请输入详细地址" />
      </view>

      <!-- 物业类型 -->
      <view class="form-item">
        <text class="form-label">物业类型</text>
        <view class="type-selector">
          <view
            v-for="t in types"
            :key="t"
            class="type-item"
            :class="{ active: form.type === t }"
            @click="selectType(t)"
          >
            <text>{{ t }}</text>
          </view>
        </view>
      </view>

      <!-- 月租金 -->
      <view class="form-item">
        <text class="form-label">月租金（元）<text class="required">*</text></text>
        <input :value="form.monthlyRent" @input="onInput($event, 'monthlyRent')" class="form-input" type="digit" placeholder="请输入月租金金额" />
      </view>

      <!-- 押金 -->
      <view class="form-item">
        <text class="form-label">押金（元）</text>
        <input :value="form.deposit" @input="onInput($event, 'deposit')" class="form-input" type="digit" placeholder="请输入押金金额" />
      </view>

      <!-- 租客姓名 -->
      <view class="form-item">
        <text class="form-label">租客姓名</text>
        <input :value="form.tenantName" @input="onInput($event, 'tenantName')" class="form-input" placeholder="请输入租客姓名" />
      </view>

      <!-- 租客电话 -->
      <view class="form-item">
        <text class="form-label">租客电话</text>
        <input :value="form.tenantPhone" @input="onInput($event, 'tenantPhone')" class="form-input" type="number" placeholder="请输入联系电话" />
      </view>

      <!-- 租客身份证 -->
      <view class="form-item">
        <text class="form-label">租客身份证号</text>
        <input :value="form.tenantIdCard" @input="onInput($event, 'tenantIdCard')" class="form-input" placeholder="请输入身份证号码" />
      </view>

      <!-- 租约开始 -->
      <view class="form-item">
        <text class="form-label">租约开始日期</text>
        <picker mode="date" :value="form.leaseStart" @change="onLeaseStartChange">
          <view class="form-input picker-display">
            <text :class="{ 'text-gray': !form.leaseStart }">{{ form.leaseStart || '请选择日期' }}</text>
          </view>
        </picker>
      </view>

      <!-- 租约结束 -->
      <view class="form-item">
        <text class="form-label">租约结束日期</text>
        <picker mode="date" :value="form.leaseEnd" @change="onLeaseEndChange">
          <view class="form-input picker-display">
            <text :class="{ 'text-gray': !form.leaseEnd }">{{ form.leaseEnd || '请选择日期' }}</text>
          </view>
        </picker>
      </view>

      <!-- 备注 -->
      <view class="form-item">
        <text class="form-label">备注</text>
        <textarea :value="form.notes" @input="onInput($event, 'notes')" class="form-textarea" placeholder="如：押二付一、含物业费等" />
      </view>
    </view>

    <!-- 保存按钮 -->
    <view class="btn-primary save-btn" @click="save">
      <text>保存</text>
    </view>
  </view>
</template>

<script>
import storage from '../../utils/storage.js'

export default {
  data() {
    return {
      isEdit: false,
      propertyId: '',
      types: ['出租屋', '商铺', '其他'],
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
    onInput(e, field) {
      // 兼容 H5 / 小程序 / APP 不同事件对象结构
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
    selectType(t) {
      this.form.type = t
    },
    onLeaseStartChange(e) {
      this.form.leaseStart = e.detail.value
    },
    onLeaseEndChange(e) {
      this.form.leaseEnd = e.detail.value
    },
    async save() {
      // 验证
      if (!this.form.name || !this.form.name.trim()) {
        uni.showToast({ title: '请输入物业名称', icon: 'none' })
        return
      }
      if (!this.form.monthlyRent || parseFloat(this.form.monthlyRent) <= 0) {
        uni.showToast({ title: '请输入有效的月租金', icon: 'none' })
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
        uni.showToast({ title: '保存成功', icon: 'success' })
        setTimeout(() => uni.navigateBack(), 1000)
      } catch (e) {
        console.error('保存物业失败', e)
      }
    }
  }
}
</script>

<style scoped>
.form-title {
  margin-bottom: 30rpx;
}

.form-item {
  margin-bottom: 28rpx;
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
  margin-top: 30rpx;
  margin-bottom: 60rpx;
}
</style>
