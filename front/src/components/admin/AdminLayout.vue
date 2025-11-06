<template>
  <div class="admin-layout">
    <aside class="admin-sidebar">
      <div class="sidebar-header">
        <h2>Admin Panel</h2>
      </div>
      <nav class="sidebar-nav">
        <router-link to="/admin" class="nav-item">
          <i class="fas fa-tachometer-alt"></i>
          <span>Dashboard</span>
        </router-link>
        <router-link to="/admin/users" class="nav-item">
          <i class="fas fa-users"></i>
          <span>Foydalanuvchilar</span>
        </router-link>
        <router-link to="/admin/channels" class="nav-item">
          <i class="fas fa-broadcast-tower"></i>
          <span>Kanallar</span>
        </router-link>
        <router-link to="/admin/settings" class="nav-item">
          <i class="fas fa-cog"></i>
          <span>Sozlamalar</span>
        </router-link>
        <button @click="logout" class="nav-item logout-btn">
          <i class="fas fa-sign-out-alt"></i>
          <span>Chiqish</span>
        </button>
      </nav>
    </aside>
    <main class="admin-main">
      <header class="admin-header">
        <h1>{{ pageTitle }}</h1>
        <div class="user-info">
          <span>Admin</span>
        </div>
      </header>
      <div class="admin-content">
        <slot></slot>
      </div>
    </main>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'

const route = useRoute()
const router = useRouter()

const pageTitle = computed(() => {
  const titles = {
    'AdminDashboard': 'Dashboard',
    'AdminUsers': 'Foydalanuvchilar',
    'AdminChannels': 'Kanallar',
    'AdminSettings': 'Sozlamalar'
  }
  return titles[route.name] || 'Admin Panel'
})

const logout = () => {
  localStorage.removeItem('isAdmin')
  router.push('/')
}
</script>

<style scoped>
.admin-layout {
  display: flex;
  min-height: 100vh;
  background: #f5f5f5;
}

.admin-sidebar {
  width: 250px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  position: fixed;
  height: 100vh;
  left: 0;
  top: 0;
}

.sidebar-header {
  padding: 1.5rem;
  border-bottom: 1px solid rgba(255,255,255,0.1);
}

.sidebar-header h2 {
  margin: 0;
  font-size: 1.25rem;
}

.sidebar-nav {
  padding: 1rem 0;
}

.nav-item {
  display: flex;
  align-items: center;
  gap: 0.75rem;
  padding: 0.75rem 1.5rem;
  color: white;
  text-decoration: none;
  transition: all 0.3s ease;
  border: none;
  background: none;
  width: 100%;
  text-align: left;
  cursor: pointer;
}

.nav-item:hover {
  background: rgba(255,255,255,0.1);
}

.nav-item.router-link-active {
  background: rgba(255,255,255,0.2);
  border-right: 3px solid white;
}

.logout-btn {
  margin-top: 2rem;
  color: #ff6b6b;
}

.admin-main {
  flex: 1;
  margin-left: 250px;
}

.admin-header {
  background: white;
  padding: 1rem 2rem;
  border-bottom: 1px solid #e2e8f0;
  display: flex;
  justify-content: between;
  align-items: center;
  box-shadow: 0 1px 3px rgba(0,0,0,0.1);
}

.admin-header h1 {
  margin: 0;
  color: #2d3748;
}

.user-info {
  color: #718096;
}

.admin-content {
  padding: 2rem;
}
</style>