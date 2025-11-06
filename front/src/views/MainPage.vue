<template>
  <div class="home-page" :class="{ 'dark-mode': isDark }">

    <!-- Theme Toggle -->
    <button class="theme-toggle" @click="toggleTheme">
      <i :class="isDark ? 'fas fa-sun' : 'fas fa-moon'"></i>
    </button>

    <!-- SECTION 1: 2×2 Grid (User Stats) -->
    <section class="section section-grid">
      <div class="container">
        <h2 class="section-title">
          <i class="fas fa-chart-line"></i>
          Hisob Holati
        </h2>

        <!-- Loading / Error -->
        <div v-if="loading" class="loading">
          <i class="fas fa-spinner fa-spin"></i> Yuklanmoqda...
        </div>
        <div v-else-if="error" class="error">
          <i class="fas fa-exclamation-triangle"></i> {{ error }}
        </div>

        <!-- 4 Cards Grid -->
        <div v-else class="cards-grid">
          <!-- Balans -->
          <div class="card card-1">
            <i class="fas fa-wallet"></i>
            <h3>Balans</h3>
            <p>{{ user.amount }} so'm</p>
          </div>

          <!-- Kanallar -->
          <div class="card card-2" @click="goTo('/about')">
            <i class="fas fa-broadcast-tower"></i>
            <h3>Kanallar</h3>
            <p>{{ user.channels }}</p>
          </div>

          <!-- Tasdiqlanganlar -->
          <div class="card card-3">
            <i class="fas fa-check-double"></i>
            <h3>Tasdiqlanganlar</h3>
            <p>{{ user.approved }}</p>
          </div>

          <!-- To'lovlar -->
          <div class="card card-4">
            <i class="fas fa-credit-card"></i>
            <h3>To'lovlar</h3>
            <p>{{ user.payments || 0 }}</p>
          </div>
        </div>
      </div>
    </section>

    <!-- SECTION 2: 3 Large Cards (Actions) -->
    <section class="section section-large">
      <div class="container">
        <h2 class="section-title">
          <i class="fas fa-cogs"></i>
          Boshqaruv
        </h2>

        <div class="cards-large">
          <!-- Kanallarni boshqarish -->
          <div class="card large card-1" @click="goTo('/about')">
            <i class="fas fa-sliders-h"></i>
            <div class="content">
              <h3>Kanallarni Boshqarish</h3>
              <p>Kanallaringizni qo'shing, tahrirlang va so'rovlarini tasdiqlang.</p>
            </div>
            <i class="fas fa-arrow-right arrow"></i>
          </div>

          <!-- Hisobni to'ldirish -->
          <div class="card large card-2" @click="goTo('/payment')">
            <i class="fas fa-plus-circle"></i>
            <div class="content">
              <h3>Hisobni To'ldirish</h3>
              <p>Balansingizni tez va xavfsiz ravishda to'ldiring.</p>
            </div>
            <i class="fas fa-arrow-right arrow"></i>
          </div>

          <!-- Yordam va Qo'llab-quvvatlash -->
          <div class="card large card-3" @click="goToSupport">
            <i class="fas fa-headset"></i>
            <div class="content">
              <h3>Yordam va Qo'llab-quvvatlash</h3>
              <p>24/7 yordam. Savollaringiz bo'lsa, murojaat qiling!</p>
            </div>
            <i class="fas fa-arrow-right arrow"></i>
          </div>
        </div>

        <div class="more-btn-container">
          <button class="btn-more" @click="goTo('/services')">
            Profilga o'tish
            <i class="fas fa-arrow-right"></i>
          </button>
        </div>
      </div>
    </section>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import Cookies from 'js-cookie'
import axios from 'axios'

const router = useRouter()
const route = useRoute()

const API_URL = 'http://localhost:1234' // o'zgartiring

// State
const isDark = ref(false)
const user = ref({})
const loading = ref(true)
const error = ref(null)

// Fetch user data
const fetchUser = async () => {
  const userId = Cookies.get('user_id')
  if (!userId) {
    error.value = 'Foydalanuvchi ID topilmadi. Iltimos, qayta kiring.'
    loading.value = false
    return
  }

  try {
    const { data } = await axios.get(`${API_URL}/user/${userId}`)
    if (data.user_details) {
      user.value = {
        ...data.user_details
      }
      console.log(user.value)
    } else {
      error.value = 'Ma\'lumot topilmadi.'
    }
  } catch (err) {
    error.value = 'Xato: ' + err.message
  } finally {
    loading.value = false
  }
}

// Navigation
const goTo = (path) => {
  router.push(path)
}
const goToSupport = () => {
  window.open('https://t.me/TGzayfka', '_blank')
}

// Theme
const toggleTheme = () => {
  isDark.value = !isDark.value
  document.documentElement.classList.toggle('dark-mode', isDark.value)
  localStorage.setItem('theme', isDark.value ? 'dark' : 'light')
}

// Cookie & Query Param
onMounted(() => {
  // Theme
  const saved = localStorage.getItem('theme')
  if (saved === 'dark' || (!saved && window.matchMedia('(prefers-color-scheme: dark)').matches)) {
    isDark.value = true
    document.documentElement.classList.add('dark-mode')
  }

  // Cookie dan user_id olish yoki URL dan olish
  if (!Cookies.get('user_id')) {
    const userId = route.query.user_id
    if (userId) {
      Cookies.set('user_id', userId, { expires: 7 })
      console.log('User ID cookie yaratildi:', userId)
    }
  }

  // Ma'lumot yuklash
  fetchUser()
})
</script>

<style scoped>
/* ────────────────────── TO'LIQ EKRAN ────────────────────── */
*,
*::before,
*::after {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

html, body, #app, .home-page {
  height: 100%;
  width: 100%;
  margin: 0;
  padding: 0;
  overflow-x: hidden;
}

/* ────────────────────── LIGHT & DARK MODE ────────────────────── */
.home-page {
  min-height: 100vh;
  padding-bottom: 100px;
  font-family: 'Segoe UI', system-ui, sans-serif;
  transition: background 0.6s ease;
  position: relative;
}

.home-page {
  background: linear-gradient(135deg, #6ee7b7 0%, #3b82f6 100%);
  color: #ffffff;
}

.home-page.dark-mode {
  background: linear-gradient(135deg, #1e293b 0%, #0f172a 100%);
  color: #e2e8f0;
}

.home-page::before {
  content: '';
  position: fixed;
  top: 0; left: 0; right: 0; bottom: 0;
  background: inherit;
  filter: blur(80px);
  opacity: 0.7;
  z-index: -1;
  pointer-events: none;
}

/* ────────────────────── THEME TOGGLE ────────────────────── */
.theme-toggle {
  position: fixed;
  top: 20px;
  right: 20px;
  z-index: 1001;
  background: rgba(255, 255, 255, 0.2);
  backdrop-filter: blur(10px);
  border: 1px solid rgba(255, 255, 255, 0.3);
  color: white;
  width: 50px;
  height: 50px;
  border-radius: 50%;
  font-size: 1.3rem;
  cursor: pointer;
  transition: all 0.3s ease;
  box-shadow: 0 4px 15px rgba(0, 0, 0, 0.2);
}

.theme-toggle:hover {
  transform: scale(1.1);
  background: rgba(255, 255, 255, 0.4);
}

.dark-mode .theme-toggle {
  background: rgba(30, 41, 59, 0.4);
  border-color: #475569;
}

/* ────────────────────── CONTAINER & SECTION ────────────────────── */
.container {
  max-width: 1280px;
  margin: 0 auto;
  padding: 0 1.5rem;
}

.section {
  padding: 4rem 0;
}

.section-title {
  display: flex;
  align-items: center;
  gap: 1rem;
  font-size: 2rem;
  font-weight: 700;
  margin-bottom: 3rem;
  color: white;
  text-shadow: 0 2px 8px rgba(0,0,0,0.3);
}

.dark-mode .section-title {
  color: #e2e8f0;
  text-shadow: 0 2px 8px rgba(0,0,0,0.5);
}

.section-title i {
  font-size: 1.8rem;
  background: white;
  color: #3b82f6;
  width: 48px;
  height: 48px;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 50%;
  box-shadow: 0 4px 15px rgba(0,0,0,0.2);
}

.dark-mode .section-title i {
  background: #334155;
  color: #60a5fa;
}

/* ────────────────────── 4 CARDS GRID ────────────────────── */
.cards-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 2rem;
}

@media (max-width: 640px) {
  .cards-grid { grid-template-columns: 1fr; }
}

/* ────────────────────── CARD BASE (Glassmorphism) ────────────────────── */
.card {
  background: rgba(255, 255, 255, 0.15);
  backdrop-filter: blur(12px);
  -webkit-backdrop-filter: blur(12px);
  border-radius: 24px;
  padding: 2rem;
  text-align: center;
  box-shadow: 0 8px 32px rgba(0, 0, 0, 0.15);
  border: 1px solid rgba(255, 255, 255, 0.2);
  transition: all 0.4s ease;
  position: relative;
  overflow: hidden;
  cursor: pointer;
}

.dark-mode .card {
  background: rgba(30, 41, 59, 0.4);
  border-color: #475569;
  box-shadow: 0 8px 32px rgba(0, 0, 0, 0.3);
}

.card::before {
  content: '';
  position: absolute;
  top: 0; left: 0;
  width: 100%; height: 6px;
  background: var(--card-gradient);
  border-radius: 24px 24px 0 0;
}

.card:hover {
  transform: translateY(-12px) scale(1.03);
  box-shadow: 0 20px 40px rgba(0, 0, 0, 0.25);
}

.card i {
  font-size: 2.6rem;
  margin-bottom: 1rem;
  background: var(--card-gradient);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  filter: drop-shadow(0 2px 4px rgba(0,0,0,0.2));
  transition: transform 0.4s ease;
}

.card:hover i {
  transform: scale(1.3) rotate(10deg);
}

.card h3 {
  font-size: 1.35rem;
  font-weight: 600;
  color: white;
  margin: 0.6rem 0;
  text-shadow: 0 1px 3px rgba(0,0,0,0.3);
}

.dark-mode .card h3 {
  color: #e2e8f0;
  text-shadow: 0 1px 3px rgba(0,0,0,0.5);
}

.card p {
  font-size: 1.3rem;
  font-weight: 700;
  color: rgba(255, 255, 255, 0.95);
  line-height: 1.6;
}

.dark-mode .card p {
  color: #ffffff;
}

/* ────────────────────── CARD RANGLARI ────────────────────── */
.card-1 { --card-gradient: linear-gradient(45deg, #34d399, #10b981); }
.card-2 { --card-gradient: linear-gradient(45deg, #60a5fa, #3b82f6); }
.card-3 { --card-gradient: linear-gradient(45deg, #f87171, #ef4444); }
.card-4 { --card-gradient: linear-gradient(45deg, #fbbf24, #f59e0b); }

/* ────────────────────── LARGE CARDS ────────────────────── */
.cards-large {
  display: flex;
  flex-direction: column;
  gap: 2rem;
  margin: 0 -1.5rem;
}

.card.large {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 2rem;
  padding: 2.5rem 2rem;
  margin: 0 1.5rem;
  border-radius: 28px;
  text-align: left;
  cursor: pointer;
  position: relative;
}

.card.large i:first-child {
  font-size: 3.5rem;
  flex-shrink: 0;
  background: var(--card-gradient);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
}

.card.large .content h3 {
  font-size: 1.6rem;
  margin: 0 0 0.6rem;
  color: white;
}

.dark-mode .card.large .content h3 {
  color: #e2e8f0;
}

.card.large .content p {
  font-size: 1.05rem;
  margin: 0;
  color: rgba(255,255,255,0.9);
}

.dark-mode .card.large .content p {
  color: rgba(226,232,240,0.8);
}

.arrow {
  font-size: 1.8rem;
  color: #34d399;
  transition: transform 0.3s ease;
}

.card.large:hover .arrow {
  transform: translateX(10px);
}

@media (max-width: 768px) {
  .card.large {
    flex-direction: column;
    text-align: center;
    padding: 2.2rem 1.8rem;
    margin: 0 1rem;
  }
  .card.large i:first-child { font-size: 3rem; }
  .arrow { display: none; }
}

/* ────────────────────── KO'PROQ TUGMASI ────────────────────── */
.more-btn-container {
  text-align: center;
  margin-top: 3rem;
}

.btn-more {
  background: linear-gradient(45deg, #10b981, #34d399);
  color: white;
  border: none;
  padding: 1rem 2.5rem;
  font-size: 1.1rem;
  font-weight: 600;
  border-radius: 50px;
  cursor: pointer;
  display: inline-flex;
  align-items: center;
  gap: 0.8rem;
  box-shadow: 0 8px 25px rgba(0, 0, 0, 0.25);
  transition: all 0.4s ease;
}

.dark-mode .btn-more {
  background: linear-gradient(45deg, #60a5fa, #34d399);
}

.btn-more:hover {
  transform: translateY(-4px);
  box-shadow: 0 15px 30px rgba(0, 0, 0, 0.35);
}

.btn-more i {
  transition: transform 0.3s ease;
}

.btn-more:hover i {
  transform: translateX(6px);
}

/* ────────────────────── LOADING / ERROR ────────────────────── */
.loading, .error {
  text-align: center;
  padding: 3rem;
  font-size: 1.2rem;
  color: white;
}

.error { color: #f87171; }

/* ────────────────────── RESPONSIVE ────────────────────── */
@media (max-width: 480px) {
  .section { padding: 3rem 0; }
  .section-title { font-size: 1.7rem; }
  .card { padding: 1.5rem; }
  .card i { font-size: 2.2rem; }
}
</style>