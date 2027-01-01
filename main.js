import App from './App'

// #ifndef VUE3
import Vue from 'vue'
Vue.config.productionTip = false
App.mpType = 'app'
const app = new Vue({
  ...App
})
app.$mount()
// #endif

// #ifdef VUE3
import { createSSRApp } from 'vue'
import AppSidebar from './components/AppSidebar.vue'
import AppBreadcrumb from './components/AppBreadcrumb.vue'
import AppThemeButton from './components/AppThemeButton.vue'
export function createApp() {
  const app = createSSRApp(App)
  app.component('AppSidebar', AppSidebar)
  app.component('AppBreadcrumb', AppBreadcrumb)
  app.component('AppThemeButton', AppThemeButton)
  return {
    app
  }
}
// #endif
