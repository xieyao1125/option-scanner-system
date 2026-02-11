import { createRouter, createWebHistory } from 'vue-router'
import Monitor from '@/views/Monitor.vue'
import Backtest from '@/views/Backtest.vue'
import Config from '@/views/Config.vue'
import Search from '@/views/Search.vue'
import Watchlist from '@/views/Watchlist.vue'
import StockDetail from '@/views/StockDetail.vue'
import Models from '@/views/Models.vue'
import Strategy from '@/views/Strategy.vue'

const routes = [
  {
    path: '/',
    redirect: '/monitor'
  },
  {
    path: '/monitor',
    name: 'Monitor',
    component: Monitor
  },
  {
    path: '/search',
    name: 'Search',
    component: Search
  },
  {
    path: '/watchlist',
    name: 'Watchlist',
    component: Watchlist
  },
  {
    path: '/stock/:symbol',
    name: 'StockDetail',
    component: StockDetail
  },
  {
    path: '/models',
    name: 'Models',
    component: Models
  },
  {
    path: '/strategy',
    name: 'Strategy',
    component: Strategy
  },
  {
    path: '/backtest',
    name: 'Backtest',
    component: Backtest
  },
  {
    path: '/config',
    name: 'Config',
    component: Config
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

export default router
