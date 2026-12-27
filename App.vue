<script>
import storage from './utils/storage.js'

export default {
  onLaunch: async function() {
    console.log('App Launch - 物业收租管理系统启动')
    try {
      await storage.initSampleData()
      await storage.migrateLegacyLocalData()
    } catch (e) {
      console.error('初始化后端数据失败', e)
    }
    this.startTabBarWatcher()
  },
  methods: {
    startTabBarWatcher() {
      const tabRoutes = ['pages/index/index', 'pages/property/list', 'pages/statistics/index']
      let lastActiveIndex = -1

      const getActiveIndex = () => {
        const pages = getCurrentPages()
        if (!pages || pages.length === 0) return -1
        const currentRoute = pages[pages.length - 1].route || ''
        for (let i = 0; i < tabRoutes.length; i++) {
          if (currentRoute.indexOf(tabRoutes[i]) !== -1) return i
        }
        return -1
      }

      const applyStyles = () => {
        const activeIndex = getActiveIndex()
        if (activeIndex < 0) return

        const tabItems = document.querySelectorAll('.uni-tabbar__item')
        if (!tabItems || tabItems.length === 0) return

        // 检查选中项是否已经是蓝底，是则跳过（避免重复设置导致闪烁）
        const activeItem = tabItems[activeIndex]
        if (activeItem) {
          const bg = window.getComputedStyle(activeItem).backgroundColor
          if (bg === 'rgb(41, 121, 255)' && lastActiveIndex === activeIndex) return
        }

        lastActiveIndex = activeIndex

        tabItems.forEach((item, index) => {
          const labels = item.querySelectorAll('.uni-tabbar__label')
          if (index === activeIndex) {
            item.style.setProperty('background-color', '#2979ff', 'important')
            labels.forEach(label => label.style.setProperty('color', '#ffffff', 'important'))
          } else {
            item.style.setProperty('background-color', '#ffffff', 'important')
            labels.forEach(label => label.style.setProperty('color', '#999999', 'important'))
          }
        })
      }

      // 初始延迟应用一次
      setTimeout(applyStyles, 300)

      // 用 MutationObserver 监听 tabBar DOM 变化，框架重渲染时才补样式
      const tryObserve = setInterval(() => {
        const tabbar = document.querySelector('.uni-tabbar, uni-tabbar')
        if (tabbar) {
          clearInterval(tryObserve)
          const observer = new MutationObserver(() => {
            applyStyles()
          })
          observer.observe(tabbar, {
            childList: true,
            subtree: true,
            attributes: true,
            attributeFilter: ['style', 'class']
          })
          applyStyles()
        }
      }, 200)
    }
  }
}
</script>

<style>
/* 全局样式 */
page {
  background-color: #f5f6fa;
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'PingFang SC', 'Hiragino Sans GB', 'Microsoft YaHei', sans-serif;
  font-size: 28rpx;
  color: #333;
}

/* 常用样式类 */
.container {
  padding: 20rpx;
}

.card {
  background: #fff;
  border-radius: 16rpx;
  padding: 30rpx;
  margin-bottom: 20rpx;
  box-shadow: 0 2rpx 12rpx rgba(0, 0, 0, 0.06);
}

.flex-row {
  display: flex;
  flex-direction: row;
  align-items: center;
}

.flex-between {
  display: flex;
  flex-direction: row;
  align-items: center;
  justify-content: space-between;
}

.flex-col {
  display: flex;
  flex-direction: column;
}

.text-primary {
  color: #2979ff;
}

.text-success {
  color: #19be6b;
}

.text-warning {
  color: #ff9900;
}

.text-danger {
  color: #fa3534;
}

.text-gray {
  color: #909399;
}

.text-bold {
  font-weight: 600;
}

.text-large {
  font-size: 36rpx;
}

.text-small {
  font-size: 24rpx;
}

.text-extra-small {
  font-size: 20rpx;
}

.margin-top {
  margin-top: 20rpx;
}

.margin-bottom {
  margin-bottom: 20rpx;
}

.padding-sm {
  padding: 10rpx;
}

.tag {
  display: inline-block;
  padding: 4rpx 16rpx;
  border-radius: 20rpx;
  font-size: 22rpx;
}

.tag-success {
  background: #e8f7f0;
  color: #19be6b;
}

.tag-warning {
  background: #fff8eb;
  color: #ff9900;
}

.tag-danger {
  background: #fef0f0;
  color: #fa3534;
}

.tag-info {
  background: #f4f4f5;
  color: #909399;
}

.btn-primary {
  background: #2979ff;
  color: #fff;
  border: none;
  border-radius: 12rpx;
  padding: 20rpx 0;
  text-align: center;
  font-size: 30rpx;
}

.btn-success {
  background: #19be6b;
  color: #fff;
  border: none;
  border-radius: 12rpx;
  padding: 20rpx 0;
  text-align: center;
  font-size: 30rpx;
}

.divider {
  height: 1rpx;
  background: #ebeef5;
  margin: 20rpx 0;
}

.empty-tip {
  text-align: center;
  padding: 80rpx 0;
  color: #909399;
  font-size: 28rpx;
}

/* 底部 tabBar 样式（H5端） */
/* 文字：加粗 + 放大 */
uni-tabbar .uni-tabbar__label,
.uni-tabbar .uni-tabbar__label,
.uni-tabbar__label {
  font-size: 20px !important;
  font-weight: bold !important;
}
uni-tabbar .uni-tabbar__icon,
.uni-tabbar .uni-tabbar__icon,
.uni-tabbar__icon {
  width: 30px !important;
  height: 30px !important;
}
/* 每个菜单项：白底 + 分隔线 */
uni-tabbar .uni-tabbar__item,
.uni-tabbar .uni-tabbar__item {
  padding: 10px 0 !important;
  border-right: 1px solid #dcdcdc !important;
  background-color: #ffffff !important;
  position: relative !important;
}
uni-tabbar .uni-tabbar__item:last-child,
.uni-tabbar .uni-tabbar__item:last-child {
  border-right: none !important;
}
/* tabBar 整体加高 */
uni-tabbar .uni-tabbar,
.uni-tabbar {
  height: 70px !important;
}
</style>
