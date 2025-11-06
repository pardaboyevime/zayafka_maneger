import { createRouter, createWebHistory } from 'vue-router'
import MainPage from '@/views/MainPage.vue'
import AboutPage from '@/views/AboutPage.vue'
import ServicePage from '@/views/ServicePage.vue'
import ProfilePage from '@/views/ProfilePage.vue'
import payments from '@/views/payments.vue'
import AdminDashboard from '@/views/admin/Dashboard.vue'
import AdminUsers from '@/views/admin/Users.vue'
import AdminChannels from '@/views/admin/Channels.vue'
import AdminAnalytics from '@/views/admin/Analytics.vue'
import AdminSettings from '@/views/admin/Settings.vue'

const routes = [
  {
    path: '/',
    name: 'Home',
    component: MainPage
  },
  {
    path: '/about',
    name: 'About',
    component: AboutPage
  },
  {
    path: '/contact',
    name: 'Services',
    component: ServicePage
  },
  {
    path: '/services',
    name: 'Contact',
    component: ProfilePage
  },
  {
    path: '/payment',
    name: 'payments',
    component: payments
  },
  // Admin routes
  {
    path: '/admin',
    name: 'AdminDashboard',
    component: AdminDashboard,
    meta: { requiresAdmin: true }
  },
  {
    path: '/admin/users',
    name: 'AdminUsers',
    component: AdminUsers,
    meta: { requiresAdmin: true }
  },
  {
    path: '/admin/channels',
    name: 'AdminChannels',
    component: AdminChannels,
    meta: { requiresAdmin: true }
  },
  {
    path: '/admin/analytics',
    name: 'AdminAnalytics',
    component: AdminAnalytics,
    meta: { requiresAdmin: true }
  },
  {
    path: '/admin/settings',
    name: 'AdminSettings',
    component: AdminSettings,
    meta: { requiresAdmin: true }
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})



export default router