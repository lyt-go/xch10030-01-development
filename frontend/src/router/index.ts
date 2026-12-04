import { createRouter, createWebHistory } from 'vue-router'

import Overview from '@/views/Overview.vue'
import RestoreDashboard from '@/views/RestoreDashboard.vue'
import RestoreAcceptView from '@/views/RestoreAcceptView.vue'
import RestoreProcessView from '@/views/RestoreProcessView.vue'
import ReworkWorkbench from '@/views/ReworkWorkbench.vue'
import WorkbenchView from '@/views/WorkbenchView.vue'

const router = createRouter({
  history: createWebHistory(),
  routes: [
    { path: '/', name: 'overview', component: Overview },
    { path: '/dashboard', name: 'dashboard', component: RestoreDashboard },
    // 带专用工作台的模块
    { path: '/restore_accept', name: 'restore_accept', component: RestoreAcceptView },
    { path: '/restore_process', name: 'restore_process', component: RestoreProcessView },
    { path: '/rework_order', name: 'rework_order', component: ReworkWorkbench },
    // 其余模块走通用工作台
    { path: '/:moduleKey', name: 'module', component: WorkbenchView, props: true },
  ],
})

export default router
