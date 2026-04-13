import { createRouter, createWebHistory } from 'vue-router'
import { useAuthStore } from '../stores/auth'
import Home from '../views/Home.vue'
import BookCatalog from '../views/BookCatalog.vue'
import BookDetail from '../views/BookDetail.vue'
import Cart from '../views/Cart.vue'
import Checkout from '../views/Checkout.vue'
import OrderConfirmation from '../views/OrderConfirmation.vue'
import Login from '../views/Auth/Login.vue'
import Register from '../views/Auth/Register.vue'
import UserProfile from '../views/UserProfile.vue'
import OrderHistory from '../views/OrderHistory.vue'
import OrderProcessing from '../views/OrderProcessing.vue'
import Shipping from '../views/Shipping.vue'
import Returns from '../views/Returns.vue'

// Admin routes
import AdminDashboard from '../views/Admin/Dashboard.vue'
import BookManagement from '../views/Admin/BookManagement.vue'
import OrderManagement from '../views/Admin/OrderManagement.vue'
import UserManagement from '../views/Admin/UserManagement.vue'
import CourseManagement from '../views/Admin/CourseManagement.vue'
import EventManagement from '../views/Admin/EventManagement.vue'

// Blog routes
import BlogList from '../views/Blog/BlogList.vue'
import BlogPost from '../views/Blog/BlogPost.vue'

// Course routes
import CourseCatalog from '../views/CourseCatalog.vue'
import CourseDetail from '../views/CourseDetail.vue'
import MyCourses from '../views/MyCourses.vue'

const routes = [
  {
    path: '/',
    name: 'Home',
    component: Home,
  },
  {
    path: '/books',
    name: 'BookCatalog',
    component: BookCatalog,
  },
  {
    path: '/books/:id',
    name: 'BookDetail',
    component: BookDetail,
  },
  {
    path: '/cart',
    name: 'Cart',
    component: Cart,
  },
  {
    path: '/checkout',
    name: 'Checkout',
    component: Checkout,
    meta: { requiresAuth: true },
  },
  {
    path: '/order-confirmation/:orderId',
    name: 'OrderConfirmation',
    component: OrderConfirmation,
    meta: { requiresAuth: true },
  },
  {
    path: '/login',
    name: 'Login',
    component: Login,
  },
  {
    path: '/register',
    name: 'Register',
    component: Register,
  },
  {
    path: '/profile',
    name: 'UserProfile',
    component: UserProfile,
    meta: { requiresAuth: true },
  },
  {
    path: '/orders',
    name: 'OrderHistory',
    component: OrderHistory,
    meta: { requiresAuth: true },
  },
  {
    path: '/order-processing',
    name: 'OrderProcessing',
    component: OrderProcessing,
    meta: { requiresAuth: true, requiresOrderManager: true },
  },
  {
    path: '/shipping',
    name: 'Shipping',
    component: Shipping,
  },
  {
    path: '/returns',
    name: 'Returns',
    component: Returns,
  },
  {
    path: '/admin',
    name: 'AdminDashboard',
    component: AdminDashboard,
    meta: { requiresAuth: true, requiresAdmin: true },
  },
  {
    path: '/admin/books',
    name: 'BookManagement',
    component: BookManagement,
    meta: { requiresAuth: true, requiresAdmin: true },
  },
  {
    path: '/admin/orders',
    name: 'OrderManagement',
    component: OrderManagement,
    meta: { requiresAuth: true, requiresAdmin: true },
  },
  {
    path: '/admin/users',
    name: 'UserManagement',
    component: UserManagement,
    meta: { requiresAuth: true, requiresAdmin: true },
  },
  {
    path: '/admin/courses',
    name: 'CourseManagement',
    component: CourseManagement,
    meta: { requiresAuth: true, requiresAdmin: true },
  },
  {
    path: '/admin/events',
    name: 'EventManagement',
    component: EventManagement,
    meta: { requiresAuth: true, requiresAdmin: true },
  },
  {
    path: '/blog',
    name: 'BlogList',
    component: BlogList,
  },
  {
    path: '/blog/:slug',
    name: 'BlogPost',
    component: BlogPost,
  },
  {
    path: '/courses',
    name: 'CourseCatalog',
    component: CourseCatalog,
  },
  {
    path: '/courses/:id',
    name: 'CourseDetail',
    component: CourseDetail,
  },
  {
    path: '/my-courses',
    name: 'MyCourses',
    component: MyCourses,
    meta: { requiresAuth: true },
  },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
  scrollBehavior(to, from, savedPosition) {
    if (savedPosition) {
      return savedPosition
    } else {
      return { top: 0 }
    }
  },
})

// Navigation guards
router.beforeEach((to, from, next) => {
  const authStore = useAuthStore()

  if (to.meta.requiresAuth && !authStore.isAuthenticated) {
    next({ name: 'Login', query: { redirect: to.fullPath } })
  } else if (to.meta.requiresAdmin && !authStore.isAdmin) {
    next({ name: 'Home' })
  } else if (to.meta.requiresOrderManager && !authStore.isOrderManager) {
    next({ name: 'Home' })
  } else {
    next()
  }
})

export default router
