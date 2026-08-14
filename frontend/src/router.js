import { createRouter, createWebHistory } from 'vue-router'
import StrategyList from './views/StrategyList.vue'
import StrategyDetail from './views/StrategyDetail.vue'
import PriceTrack from './views/PriceTrack.vue'
import AdminCheck from './views/AdminCheck.vue'

export default createRouter({
  history: createWebHistory(),
  routes: [
    { path: '/', name: 'list', component: StrategyList },
    { path: '/strategy/:strategyUuid', name: 'detail', component: StrategyDetail },
    { path: '/price', name: 'price', component: PriceTrack },
    { path: '/admin', name: 'admin', component: AdminCheck },
    { path: '/:pathMatch(.*)*', redirect: '/' },
  ],
  scrollBehavior() {
    return { top: 0 }
  },
})
