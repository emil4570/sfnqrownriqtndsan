import { createRouter, createWebHistory } from 'vue-router'
import LoginView from '../views/LoginView.vue'
import ProductDetail from '@/views/ProductDetail.vue'
import WorkshopView from '@/views/WorkshopView.vue'
import SellView from '../views/SellView.vue'
import BuyView from '../views/BuyView.vue'
import OrdersView from '../views/OrdersView.vue'
import { useAuthStore } from '../stores/auth'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    {
      path: '/',
      name: 'home',
      redirect: '/workshops',
    },
    {
      path: '/login',
      name: 'login',
      component: LoginView,
    },
    {
      path: '/about',
      name: 'about',
      // route level code-splitting
      // this generates a separate chunk (About.[hash].js) for this route
      // which is lazy-loaded when the route is visited.
      component: () => import('../views/AboutView.vue'),
    },
    {
      path: '/product/:id',
      name: 'product-detail',
      // route level code-splitting
      // this generates a separate chunk (About.[hash].js) for this route
      // which is lazy-loaded when the route is visited.
      component: ProductDetail,
    },
    {
      path: '/workshops',
      name: 'workshops',
      component: WorkshopView,
    },
    {
      path: '/sell/:id', // :id - это динамический параметр (ID товара)
      name: 'sell',
      component: SellView,
    },
    {
      path: '/buy/:id',
      name: 'buy',
      component: BuyView,
    },
    {
      path: '/orders',
      name: 'orders',
      component: OrdersView,
    },
  ],
})

// ВРЕМЕННО ОТКЛЮЧАЕМ ПРОВЕРКУ

router.beforeEach((to, from) => {
  const authStore = useAuthStore()

  if (to.name !== 'login' && !authStore.token) {
    return '/login'
  } else if (to.name === 'login' && authStore.token) {
    return '/'
  } else {
    return
  }
})

export default router
