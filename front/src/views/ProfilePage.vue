<template>
  <div class="profile-page" :class="{ 'dark-mode': isDark }">
    <div class="container">

      <!-- Loading / Error -->
      <div v-if="loading" class="loading">
        <i class="fas fa-spinner fa-spin"></i> Yuklanmoqda...
      </div>
      <div v-else-if="error" class="error">
        <i class="fas fa-exclamation-triangle"></i> {{ error }}
      </div>

      <!-- Profile Content -->
      <div v-else>
        <!-- User Info Header -->
        <div class="profile-header">
          <div class="avatar">
            <i class="fas fa-user-circle"></i>
          </div>
          <div class="user-info">
            <h2>{{ user.first_name }} {{ user.last_name }}</h2>
            <p class="username">@{{ user.user_name }}</p>
          </div>
        </div>

        <!-- 4 Cards Grid (2x2) -->
        <div class="stats-grid">
          <!-- Balans -->
          <div class="stat-card">
            <div class="icon">
              <i class="fas fa-wallet"></i>
            </div>
            <div class="content">
              <h3>Balans</h3>
              <p class="value">{{ user.amount }} so'm</p>
            </div>
          </div>

          <!-- Kanallar -->
          <div class="stat-card">
            <div class="icon">
              <i class="fas fa-broadcast-tower"></i>
            </div>
            <div class="content">
              <h3>Kanallar</h3>
              <p class="value">{{ user.channels }}</p>
            </div>
          </div>

          <!-- Tasdiqlangan -->
          <div class="stat-card">
            <div class="icon">
              <i class="fas fa-check-circle"></i>
            </div>
            <div class="content">
              <h3>Tasdiqlangan</h3>
              <p class="value">0</p> <!-- API da yo'q, o'zingiz qo'shishingiz mumkin -->
            </div>
          </div>

          <!-- To'lovlar -->
          <div class="stat-card">
            <div class="icon">
              <i class="fas fa-credit-card"></i>
            </div>
            <div class="content">
              <h3>To'lovlar</h3>
              <p class="value">0</p> <!-- API da yo'q -->
            </div>
          </div>
        </div>

        <!-- Big Card: Balans To'ldirish -->
        <div class="action-card" @click="goToPayment">
          <div class="action-content">
            <div class="action-icon">
              <i class="fas fa-plus-circle"></i>
            </div>
            <div class="action-text">
              <h3>Balansni To'ldirish</h3>
              <p>Hisobingizni tez va xavfsiz to'ldiring</p>
            </div>
            <div class="arrow">
              <i class="fas fa-arrow-right"></i>
            </div>
          </div>
        </div>
      </div>
    </div>
    <div style="margin-bottom: 100px;"></div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import axios from 'axios'
import Cookies from 'js-cookie'
const route = useRoute()
const router = useRouter()

const API_URL = 'http://localhost:1234' // o'zgartiring

// State
const user = ref({})
const loading = ref(true)
const error = ref(null)
const isDark = ref(false)

// Fetch user data
const fetchUser = async () => {
  const userId = Cookies.get("user_id")
  if (!userId) {
    error.value = 'Foydalanuvchi ID topilmadi.'
    loading.value = false
    return
  }

  loading.value = true
  try {
    const { data } = await axios.get(`${API_URL}/user/${userId}`)
    if (data.user_details) {
      user.value = data.user_details
    } else {
      error.value = 'Ma\'lumot topilmadi.'
    }
  } catch (err) {
    error.value = 'Xato: ' + err.message
  } finally {
    loading.value = false
  }
}

// Balans to'ldirish sahifasiga o'tish
const goToPayment = () => {
  router.push('/payment') // yoki kerakli yo'l
}

// Theme
onMounted(() => {
  const saved = localStorage.getItem('theme')
  if (saved === 'dark' || (!saved && window.matchMedia('(prefers-color-scheme: dark)').matches)) {
    isDark.value = true
    document.documentElement.classList.add('dark-mode')
  }
  fetchUser()
})
</script>

<script></script>

<style scoped>
* { margin:0; padding:0; box-sizing:border-box; }

.profile-page {
  background: linear-gradient(135deg, #6ee7b7 0%, #3b82f6 100%);
  color: #fff;
  min-height: 100vh;
  padding: 2rem 0;
}
.profile-page.dark-mode {
  background: linear-gradient(135deg, #1e293b 0%, #0f172a 100%);
  color: #e2e8f0;
}

.container { max-width: 1000px; margin: 0 auto; padding: 0 1rem; }

/* Header */
.profile-header {
  display: flex; align-items: center; gap: 1.5rem; margin-bottom: 2rem; flex-wrap: wrap;
}
.avatar {
  font-size: 4rem; color: rgba(255,255,255,.8);
}
.user-info h2 {
  font-size: 1.8rem; font-weight: 700; margin-bottom: .3rem;
}
.username {
  color: rgba(255,255,255,.7); font-size: 1rem;
}

/* 4 Cards Grid */
.stats-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 1.5rem;
  margin-bottom: 2rem;
}
.stat-card {
  background: rgba(255,255,255,.15);
  backdrop-filter: blur(12px);
  border-radius: 18px;
  padding: 1.5rem;
  display: flex; align-items: center; gap: 1rem;
  border: 1px solid rgba(255,255,255,.2);
  transition: all .3s ease;
}
.dark-mode .stat-card {
  background: rgba(30,41,59,.45);
  border-color: #475569;
}
.stat-card:hover {
  transform: translateY(-6px);
  box-shadow: 0 12px 30px rgba(0,0,0,.15);
}
.icon {
  font-size: 2rem;
  width: 56px; height: 56px;
  background: rgba(255,255,255,.2);
  border-radius: 50%;
  display: flex; align-items: center; justify-content: center;
}
.content h3 {
  font-size: 1rem; margin-bottom: .3rem; color: rgba(255,255,255,.9);
}
.value {
  font-size: 1.5rem; font-weight: 700; color: #fff;
}

/* Big Action Card */
.action-card {
  background: rgba(255,255,255,.15);
  backdrop-filter: blur(12px);
  border-radius: 20px;
  padding: 1.8rem;
  border: 1px solid rgba(255,255,255,.2);
  cursor: pointer;
  transition: all .3s ease;
}
.dark-mode .action-card {
  background: rgba(30,41,59,.45);
  border-color: #475569;
}
.action-card:hover {
  transform: translateY(-6px);
  box-shadow: 0 15px 35px rgba(0,0,0,.2);
}
.action-content {
  display: flex; align-items: center; justify-content: space-between; gap: 1rem;
}
.action-icon {
  font-size: 2.5rem; color: #34d399;
}
.action-text h3 {
  font-size: 1.3rem; margin-bottom: .4rem;
}
.action-text p {
  color: rgba(255,255,255,.8); font-size: .95rem;
}
.arrow {
  font-size: 1.5rem; color: #34d399;
  transition: transform .3s ease;
}
.action-card:hover .arrow {
  transform: translateX(8px);
}

/* States */
.loading, .error {
  text-align: center; padding: 3rem; font-size: 1.2rem;
}
.error { color: #f87171; }
.spin { animation: spin 1s linear infinite; }
@keyframes spin { to { transform: rotate(360deg); } }

/* Responsive */
@media (max-width: 640px) {
  .stats-grid {
    grid-template-columns: 1fr;
  }
  .profile-header {
    flex-direction: column; text-align: center;
  }
  .action-content {
    flex-direction: column; text-align: center;
  }
  .arrow { display: none; }
}
</style>