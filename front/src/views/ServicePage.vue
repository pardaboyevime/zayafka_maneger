<template>
  <div class="support-page" :class="{ 'dark-mode': isDark }">
    <div class="container">
      <!-- Header -->
      <div class="header">
        <h1 class="page-title">
          Botni Ishlatish Yo'riqnomasi
        </h1>
      </div>

      <!-- Support Steps -->
      <div class="steps-grid">
        <!-- Step 1 -->
        <div class="step-card">
          <div class="step-number">1</div>
          <div class="step-icon">
            <i class="fab fa-telegram-plane"></i>
          </div>
          <h3>@TGzayfka Botga kirish</h3>
          <p>
            Quyidagi tugmani bosing va botni ishga tushiring.
          </p>
          <a href="https://t.me/TGzayfka" target="_blank" class="btn-step">
            Botga o'tish
          </a>
        </div>

        <!-- Step 2 -->
        <div class="step-card">
          <div class="step-number">2</div>
          <div class="step-icon">
            <i class="fas fa-users-cog"></i>
          </div>
          <h3>Kanalga Admin qilib qo'shish</h3>
          <p>
            Botni o'z kanalingizga <strong>admin sifatida qo'shing</strong>.<br>
            <strong>Hamma ruxsatlarni bering</strong> (ayniqsa, join so'rovlarini boshqarish).
          </p>
          <div class="tip">
            <i class="fas fa-info-circle"></i>
            Bot faqat admin bo'lsa, so'rovlar bilan ishlay oladi.
          </div>
        </div>

        <!-- Step 3 -->
        <div class="step-card">
          <div class="step-number">3</div>
          <div class="step-icon">
            <i class="fas fa-link"></i>
          </div>
          <h3>Taklif havolasini olish</h3>
          <p>
            Bot sizga kanalning <strong>taklif havolasini</strong> yuboradi.<br>
            Ushbu havola orqali foydalanuvchilar so'rov yuboradi.
          </p>
          <div class="tip">
            <i class="fas fa-lightbulb"></i>
            Havolani reklama qiling – ko'proq so'rov!
          </div>
        </div>

        <!-- Step 4 -->
        <div class="step-card">
          <div class="step-number">4</div>
          <div class="step-icon">
            <i class="fas fa-dashboard"></i>
          </div>
          <h3>Panel orqali boshqarish</h3>
          <p>
            Ushbu panelda:
          </p>
          <ul class="feature-list">
            <li>Hammasini tasdiqlash / bekor qilish</li>
            <li>Maxsus vaqt yoki miqdor bo'yicha</li>
            <li>Avto-tasdiqlash yoqish</li>
            <li>Habar matnini tahrirlash</li>
          </ul>
        </div>

        <!-- Step 5 -->
        <div class="step-card">
          <div class="step-number">5</div>
          <div class="step-icon">
            <i class="fas fa-check-circle"></i>
          </div>
          <h3>Tayyor!</h3>
          <p>
            Endi bot avtomatik ishlaydi.<br>
            So'rovlar kelganda siz faqat panel orqali boshqarasiz.
          </p>
          <button class="btn-finish" @click="goToChannels">
            Kanallar Ro'yxatiga o'tish
          </button>
        </div>
      </div>

      <!-- Back Button -->
      <div class="back-action">
        <button class="btn-back" @click="goBack">
          Orqaga
        </button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'

const isDark = ref(false)
const router = useRouter()

const goToChannels = () => {
  router.push('/about') // yoki '/'
}

const goBack = () => {
  router.back()
}

onMounted(() => {
  const saved = localStorage.getItem('theme')
  if (saved === 'dark' || (!saved && window.matchMedia('(prefers-color-scheme: dark)').matches)) {
    isDark.value = true
    document.documentElement.classList.add('dark-mode')
  }
})
</script>

<style scoped>
* { margin:0; padding:0; box-sizing:border-box; }

.support-page {
  background: linear-gradient(135deg, #6ee7b7 0%, #3b82f6 100%);
  color: #fff;
  min-height: 100vh;
  padding: 2rem 0 100px;
}
.support-page.dark-mode {
  background: linear-gradient(135deg, #1e293b 0%, #0f172a 100%);
  color: #e2e8f0;
}

.container { max-width: 1200px; margin: 0 auto; padding: 0 1rem; }

.header {
  text-align: center; margin-bottom: 3rem;
}
.page-title {
  font-size: 2.2rem; font-weight: 700; display: flex; align-items: center; justify-content: center; gap: .8rem;
}
.page-title i { font-size: 2rem; }

.steps-grid {
  display: grid; grid-template-columns: repeat(auto-fit, minmax(280px, 1fr)); gap: 1.8rem;
  margin-bottom: 3rem;
}

.step-card {
  background: rgba(255,255,255,.15); backdrop-filter: blur(12px); border-radius: 20px;
  padding: 2rem 1.5rem; text-align: center; position: relative;
  border: 1px solid rgba(255,255,255,.2); box-shadow: 0 8px 25px rgba(0,0,0,.1);
  transition: all .3s ease;
}
.dark-mode .step-card { background: rgba(30,41,59,.45); border-color: #475569; }
.step-card:hover { transform: translateY(-10px); box-shadow: 0 15px 35px rgba(0,0,0,.15); }

.step-number {
  position: absolute; top: -15px; left: 50%; transform: translateX(-50%);
  background: #10b981; color: white; width: 40px; height: 40px; border-radius: 50%;
  display: flex; align-items: center; justify-content: center; font-weight: 700; font-size: 1.1rem;
  box-shadow: 0 4px 12px rgba(16,185,129,.3);
}

.step-icon {
  font-size: 2.8rem; margin-bottom: 1rem; color: #93c5fd;
}
.dark-mode .step-icon { color: #60a5fa; }

.step-card h3 {
  font-size: 1.3rem; margin-bottom: .8rem; font-weight: 600;
}

.step-card p {
  font-size: .95rem; line-height: 1.6; margin-bottom: 1rem; opacity: .9;
}

.btn-step, .btn-finish {
  background: #10b981; color: white; text-decoration: none; padding: .8rem 1.6rem;
  border-radius: 12px; font-weight: 600; display: inline-flex; align-items: center; gap: .5rem;
  transition: all .3s ease; margin-top: .5rem;
}
.btn-step:hover, .btn-finish:hover {
  background: #059669; transform: translateY(-2px);
}

.tip {
  background: rgba(255,255,255,.1); border-radius: 10px; padding: .7rem; margin-top: 1rem;
  font-size: .85rem; display: flex; align-items: center; gap: .5rem; justify-content: center;
}
.dark-mode .tip { background: rgba(255,255,255,.05); }

.feature-list {
  text-align: left; margin: 1rem 0; padding-left: 1.2rem; font-size: .9rem;
}
.feature-list li {
  margin: .4rem 0; position: relative;
}
.feature-list li::before {
  content: '✓'; color: #34d399; position: absolute; left: -1.2rem; font-weight: bold;
}

.back-action {
  text-align: center; margin-top: 2rem;
}
.btn-back {
  background: rgba(255,255,255,.2); color: white; border: none; padding: .8rem 1.8rem;
  border-radius: 12px; font-weight: 600; cursor: pointer; display: inline-flex; align-items: center; gap: .5rem;
  transition: all .3s ease;
}
.btn-back:hover {
  background: rgba(255,255,255,.3); transform: translateY(-2px);
}

@media (max-width: 768px) {
  .steps-grid { grid-template-columns: 1fr; }
  .page-title { font-size: 1.8rem; flex-direction: column; }
  .page-title i { font-size: 1.8rem; }
}
</style>