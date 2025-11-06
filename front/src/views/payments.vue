<template>
  <div class="payments-page" :class="{ 'dark-mode': isDark }">
    <div class="container">
      <!-- Header -->
      <div class="header">
        <h1 class="page-title">To'lov Amalga Oshirish</h1>
        <p class="page-subtitle">Kerakli summaga to'lov qiling va xizmatdan foydalaning</p>
      </div>

      <!-- Payment Form -->
      <div class="payment-card">
        <!-- Amount -->
        <div class="amount-section">
          <label for="amount" class="input-label">To'lov summasi (so'm)</label>
          <div class="input-wrapper">
            <input
              id="amount"
              v-model.number="amount"
              type="number"
              placeholder="10000"
              class="amount-input"
              min="1"
              @input="calculateRequired"
            />
            <span class="currency">UZS</span>
          </div>
          <p v-if="amountError" class="error-text">{{ amountError }}</p>
        </div>

        <!-- Payment Method -->
        <div class="method-section">
          <h3 class="section-title">To'lov usuli</h3>
          <div class="radio-group">
            <label class="radio-label" :class="{ active: paymentMethod === 'stars' }">
              <input type="radio" value="stars" v-model="paymentMethod" @change="resetCard" />
              <span class="radio-icon"><i class="fas fa-star"></i></span>
              <span>Telegram Stars</span>
            </label>

            <label class="radio-label" :class="{ active: paymentMethod === 'card' }">
              <input type="radio" value="card" v-model="paymentMethod" @change="resetCard" />
              <span class="radio-icon"><i class="fas fa-credit-card"></i></span>
              <span>Karta orqali</span>
            </label>
          </div>
        </div>

        <!-- Stars Info (Dinamik) -->
        <transition name="fade">
          <div v-if="paymentMethod === 'stars' && requiredStars > 0" class="stars-info">
            <label class="input-label">Kerakli Stars miqdori</label>
            <div class="input-wrapper disabled">
              <input type="text" :value="requiredStars" disabled class="stars-input" />
              <span class="currency"><i class="fas fa-star"></i></span>
            </div>
            <p class="stars-note">
              1 Star = {{ formatPrice(starsPricePerUnit) }} so'm<br />
              <strong>{{ requiredStars }} Stars = {{ formatPrice(amount) }} so'm</strong>
            </p>
            <div class="info-badge">
              <i class="fas fa-calculator"></i>
              {{ formatPrice(amount) }} so'm ÷ {{ formatPrice(starsPricePerUnit) }} so'm = <strong>{{ requiredStars }} Stars</strong>
            </div>
          </div>
        </transition>

        <!-- Pay Button -->
        <button
          class="btn-pay"
          :disabled="amount <= 0 || isLoading"
          @click="proceedPayment"
        >
          <span v-if="isLoading"><i class="fas fa-spinner fa-spin"></i> Yuklanmoqda...</span>
          <span v-else>
            <i :class="paymentMethod === 'stars' ? 'fas fa-star' : 'fas fa-credit-card'"></i>
            To'lov qilish
          </span>
        </button>

        <!-- Card Details (Timer) -->
        <transition name="slide">
          <div v-if="showCardDetails" class="card-details-section">
            <div class="card-info">
              <div class="info-row">
                <label>Karta egasi:</label>
                <div class="copy-field">
                  <span>{{ cardHolder }}</span>
                  <button @click="copy(cardHolder)" class="copy-btn"><i class="fas fa-copy"></i></button>
                </div>
              </div>
              <div class="info-row">
                <label>Karta raqami:</label>
                <div class="copy-field">
                  <span class="card-number">{{ formatCardNumber(cardNumber) }}</span>
                  <button @click="copy(cardNumber)" class="copy-btn"><i class="fas fa-copy"></i></button>
                </div>
              </div>
              <div class="info-row">
                <label>To'lov summasi:</label>
                <span class="amount-highlight">{{ formatPrice(amount) }} so'm</span>
              </div>
            </div>

            <div class="timer-section">
              <div class="timer-display">
                <i class="fas fa-clock"></i> <span>{{ formatTime(timer) }}</span>
              </div>
              <p v-if="timerExpired" class="expired-text">
                <i class="fas fa-exclamation-triangle"></i> To'lov muddati o'tdi!
              </p>
            </div>

            <button class="btn-cancel" @click="cancelCard" :disabled="timerExpired">
              <i class="fas fa-times"></i> Bekor qilish
            </button>
          </div>
        </transition>
      </div>

      <!-- Back -->
      <div class="back-action">
        <button class="btn-back" @click="goBack">
          <i class="fas fa-arrow-left"></i> Orqaga
        </button>
      </div>
    </div>

    <!-- Timer Modal -->
    <transition name="modal">
      <div v-if="showTimerModal" class="modal-overlay" @click.self="cancelCard">
        <div class="modal-content">
          <div class="modal-header">
            <h3>To'lovni amalga oshiring</h3>
            <button class="modal-close" @click="cancelCard"><i class="fas fa-times"></i></button>
          </div>
          <div class="modal-body">
            <div class="card-preview">
              <div class="card-front">
                <div class="card-chip"><i class="fas fa-microchip"></i></div>
                <div class="card-number-display">{{ formatCardNumber(cardNumber) }}</div>
                <div class="card-holder-display">{{ cardHolder }}</div>
              </div>
            </div>
            <div class="timer-large">
              <i class="fas fa-hourglass-half"></i> <span>{{ formatTime(timer) }}</span>
            </div>
            <p class="modal-note">
              Ushbu ma'lumotlar orqali <strong>{{ formatPrice(amount) }} so'm</strong> o'tkazing.<br />
              Vaqt tugasa, to'lov bekor qilinadi.
            </p>
          </div>
          <div class="modal-footer">
            <button class="btn-cancel-modal" @click="cancelCard">Bekor qilish</button>
          </div>
        </div>
      </div>
    </transition>
  </div>
</template>

<script setup>
import { ref, onMounted, watch } from 'vue'
import { useRouter } from 'vue-router'

const API_BASE = 'http://localhost:1234'

const isDark = ref(false)
const router = useRouter()

/* ---------- Form ---------- */
const amount = ref(10000)
const paymentMethod = ref('stars')
const amountError = ref('')
const isLoading = ref(false)

/* ---------- Stars ---------- */
const starsPricePerUnit = ref(0)   // 1 Star = ? so'm (API dan)
const requiredStars = ref(0)       // amount / starsPricePerUnit

/* ---------- Card ---------- */
const showCardDetails = ref(false)
const showTimerModal = ref(false)
const cardHolder = ref('JOHN DOE')
const cardNumber = ref('8600 1234 5678 9012')
const timer = ref(60)
const timerExpired = ref(false)
let timerInterval = null

/* ---------- Watchers ---------- */
watch(amount, () => {
  amountError.value = amount.value <= 0 ? 'Summa 1 so\'mdan yuqori bo\'lishi kerak' : ''
  calculateRequired()
})
watch(paymentMethod, () => calculateRequired())

/* ---------- Helpers ---------- */
const resetCard = () => {
  showCardDetails.value = false
  showTimerModal.value = false
  stopTimer()
}
const formatPrice = v => new Intl.NumberFormat('uz-UZ').format(v)
const formatCardNumber = n => n.replace(/\s/g, '').replace(/(.{4})/g, '$1 ').trim()
const formatTime = s => {
  const m = String(Math.floor(s / 60)).padStart(2, '0')
  const sec = String(s % 60).padStart(2, '0')
  return `${m}:${sec}`
}
const copy = async text => {
  await navigator.clipboard.writeText(text)
  alert(`Nusxalandi: ${text}`)
}

/* ---------- API ---------- */
const fetchStarsPrice = async () => {
  try {
    const r = await fetch(`${API_BASE}/api/stars`)
    const d = await r.json()
    starsPricePerUnit.value = d.price || 200
  } catch (e) {
    console.error('Stars narx olishda xato:', e)
    starsPricePerUnit.value = 200 // default
  }
}

/* ---------- Hisoblash ---------- */
const calculateRequired = async () => {
  if (amount.value <= 0) {
    requiredStars.value = 0
    return
  }

  if (!starsPricePerUnit.value) await fetchStarsPrice()

  // Dinamik: summa / narx = Stars
  requiredStars.value = Math.ceil(amount.value / starsPricePerUnit.value)
}

/* ---------- Payment ---------- */
const proceedPayment = async () => {
  if (amount.value <= 0) return

  if (paymentMethod.value === 'stars') {
    const botUsername = 'yunka_zayafka_bot'
    const link = `https://t.me/${botUsername}?start=pay_${amount.value}`
    window.open(link, '_blank')
  } else {
    startCardPayment()
  }
}

import Cookies from 'js-cookie'
import axios from 'axios'

/* ---------- Card Timer ---------- */
const startCardPayment = () => {
  showCardDetails.value = true
  showTimerModal.value = true
  timer.value = 60
  timerExpired.value = false
  console.log(amount.value)
  const user_id = Cookies.get("user_id")
  axios.post(`${API_BASE}/payment/new`,{user_id: user_id, amount: amount.value})

  timerInterval = setInterval(() => {
    timer.value--
    if (timer.value <= 0) {
      clearInterval(timerInterval)
      timerExpired.value = true
      setTimeout(cancelCard, 2000)
    }
  }, 1000)
}
const stopTimer = () => {
  if (timerInterval) clearInterval(timerInterval)
  timerInterval = null
}
const cancelCard = () => {
  stopTimer()
  showCardDetails.value = false
  showTimerModal.value = false
  timerExpired.value = false
}

/* ---------- Lifecycle ---------- */
onMounted(() => {
  const saved = localStorage.getItem('theme')
  if (saved === 'dark' || (!saved && window.matchMedia('(prefers-color-scheme: dark)').matches)) {
    isDark.value = true
    document.documentElement.classList.add('dark-mode')
  }
  fetchStarsPrice().then(() => calculateRequired())
})

const goBack = () => router.back()
</script>

<style scoped>
/* Oldingi stil to'liq saqlangan (kiritilgan) */
* { margin:0; padding:0; box-sizing:border-box; }

.payments-page {
  background: linear-gradient(135deg, #6ee7b7 0%, #3b82f6 100%);
  color: #fff;
  min-height: 100vh;
  padding: 2rem 0 100px;
  position: relative;
  overflow: hidden;
}
.payments-page.dark-mode {
  background: linear-gradient(135deg, #1e293b 0%, #0f172a 100%);
  color: #e2e8f0;
}

.container { max-width: 800px; margin:0 auto; padding:0 1rem; }

.header { text-align:center; margin-bottom:2.5rem; }
.page-title { font-size:2.3rem; font-weight:700; display:flex; align-items:center; justify-content:center; gap:.8rem; }
.page-subtitle { font-size:1rem; opacity:.9; margin-top:.5rem; }

.payment-card {
  background:rgba(255,255,255,.15); backdrop-filter:blur(14px); border-radius:24px;
  padding:2.5rem 2rem; text-align:center; border:1px solid rgba(255,255,255,.25);
  box-shadow:0 12px 35px rgba(0,0,0,.15); transition:all .3s ease;
}
.dark-mode .payment-card { background:rgba(30,41,59,.5); border-color:#475569; }

.amount-section { margin-bottom:2rem; }
.input-label { display:block; text-align:left; margin-bottom:.6rem; font-weight:600; font-size:.95rem; }
.input-wrapper { position:relative; display:flex; align-items:center; }
.amount-input, .stars-input {
  width:100%; padding:1rem 1rem 1rem 3.5rem; border-radius:16px;
  border:2px solid rgba(255,255,255,.3); background:rgba(255,255,255,.1);
  color:#fff; font-size:1.1rem; font-weight:600; transition:all .3s ease;
}
.amount-input:focus, .stars-input:focus { outline:none; border-color:#10b981; box-shadow:0 0 0 4px rgba(16,185,129,.2); }
.dark-mode .amount-input, .dark-mode .stars-input { background:rgba(15,23,42,.6); border-color:#475569; }
.currency { position:absolute; left:1rem; font-weight:700; color:#93c5fd; }
.input-wrapper.disabled .currency { color:#60a5fa; }

.error-text { color:#fca5a5; font-size:.85rem; margin-top:.5rem; text-align:left; }

.section-title { font-size:1.1rem; margin:1.8rem 0 1rem; text-align:left; font-weight:600; }

.radio-group { display:flex; gap:1rem; justify-content:center; flex-wrap:wrap; }
.radio-label {
  flex:1; min-width:140px; background:rgba(255,255,255,.1); border-radius:16px;
  padding:1rem; display:flex; align-items:center; gap:.8rem; cursor:pointer;
  transition:all .3s ease; border:2px solid transparent;
}
.radio-label.active { background:rgba(16,185,129,.2); border-color:#10b981; }
.dark-mode .radio-label { background:rgba(255,255,255,.05); }
.dark-mode .radio-label.active { background:rgba(16,185,129,.3); }
.radio-label input { display:none; }
.radio-icon { font-size:1.4rem; color:#93c5fd; }
.radio-label.active .radio-icon { color:#10b981; }

.stars-info { margin:1.5rem 0; text-align:left; }
.stars-note { font-size:.85rem; opacity:.9; margin-top:.5rem; color:#a5f3fc; }
.info-badge {
  background:rgba(16,185,129,.15); border:1px solid #10b981; color:#d1fae5;
  padding:.8rem 1rem; border-radius:14px; font-size:.9rem; margin-top:1rem;
  text-align:center; backdrop-filter:blur(8px);
}
.dark-mode .info-badge { background:rgba(16,185,129,.1); color:#a7f3d0; }

.btn-pay {
  background:#10b981; color:white; border:none; padding:1rem 2rem;
  border-radius:16px; font-weight:600; font-size:1.1rem; cursor:pointer;
  width:100%; margin-top:1.5rem; display:flex; align-items:center; justify-content:center; gap:.6rem;
  transition:all .3s ease; box-shadow:0 6px 20px rgba(16,185,129,.3);
}
.btn-pay:hover:not(:disabled) { background:#059669; transform:translateY(-3px); box-shadow:0 10px 25px rgba(16,185,129,.4); }
.btn-pay:disabled { opacity:.6; cursor:not-allowed; }

.card-details-section { margin-top:2rem; padding-top:2rem; border-top:1px dashed rgba(255,255,255,.3); text-align:left; }
.info-row { display:flex; justify-content:space-between; align-items:center; margin:.8rem 0; font-size:.95rem; }
.copy-field {
  display:flex; align-items:center; gap:.5rem; background:rgba(255,255,255,.1);
  padding:.4rem .8rem; border-radius:10px; flex:1; margin-left:1rem;
}
.copy-btn {
  background:rgba(255,255,255,.2); border:none; color:white; width:32px; height:32px;
  border-radius:8px; cursor:pointer; display:flex; align-items:center; justify-content:center;
  transition:all .2s ease;
}
.copy-btn:hover { background:rgba(255,255,255,.3); }

.card-number { font-family:monospace; letter-spacing:1px; }
.amount-highlight { font-weight:700; color:#34d399; }

.timer-section { text-align:center; margin:1.5rem 0; }
.timer-display { font-size:1.8rem; font-weight:700; display:flex; align-items:center; justify-content:center; gap:.5rem; color:#fcd34d; }
.expired-text { color:#fca5a5; margin-top:.5rem; font-size:.9rem; }

.btn-cancel {
  background:rgba(239,68,68,.2); color:#fca5a5; border:1px solid #ef4444;
  padding:.7rem 1.5rem; border-radius:12px; cursor:pointer; width:100%;
  font-weight:600; margin-top:1rem; transition:all .3s ease;
}
.btn-cancel:hover { background:rgba(239,68,68,.3); transform:translateY(-2px); }
.btn-cancel:disabled { opacity:.5; cursor:not-allowed; }

.back-action { text-align:center; margin-top:2rem; }
.btn-back {
  background:rgba(255,255,255,.2); color:white; border:none; padding:.8rem 1.8rem;
  border-radius:12px; font-weight:600; cursor:pointer; display:inline-flex; align-items:center; gap:.5rem;
  transition:all .3s ease;
}
.btn-back:hover { background:rgba(255,255,255,.3); transform:translateY(-2px); }

.modal-overlay {
  position:fixed; top:0; left:0; width:100%; height:100%; background:rgba(0,0,0,.7);
  display:flex; align-items:center; justify-content:center; z-index:1000; backdrop-filter:blur(8px);
}
.modal-content {
  background:white; color:#1e293b; border-radius:24px; width:90%; max-width:420px;
  overflow:hidden; box-shadow:0 20px 50px rgba(0,0,0,.3); animation:modalPop .3s ease;
}
.modal-header {
  padding:1.5rem 1.5rem 1rem; display:flex; justify-content:space-between; align-items:center;
  border-bottom:1px solid #e2e8f0;
}
.modal-header h3 { font-size:1.3rem; font-weight:600; }
.modal-close { background:none; border:none; font-size:1.4rem; cursor:pointer; color:#94a3b8; }
.modal-body { padding:1.5rem; text-align:center; }
.card-preview { perspective:1000px; margin-bottom:1.5rem; }
.card-front {
  background:linear-gradient(135deg,#667eea 0%,#764ba2 100%); color:white;
  padding:1.5rem; border-radius:16px; box-shadow:0 8px 25px rgba(0,0,0,.2);
}
.card-chip { font-size:1.8rem; margin-bottom:1rem; }
.card-number-display { font-family:monospace; font-size:1.1rem; letter-spacing:2px; margin:1rem 0; }
.card-holder-display { font-size:.9rem; opacity:.9; text-align:left; }
.timer-large { font-size:2.5rem; font-weight:700; color:#f59e0b; margin:1rem 0; display:flex; align-items:center; justify-content:center; gap:.5rem; }
.modal-note { font-size:.9rem; color:#64748b; line-height:1.5; }
.modal-footer { padding:0 1.5rem 1.5rem; }
.btn-cancel-modal {
  background:#ef4444; color:white; border:none; padding:.8rem 1.5rem;
  border-radius:12px; width:100%; font-weight:600; cursor:pointer;
}

.fade-enter-active, .fade-leave-active { transition:opacity .3s ease; }
.fade-enter-from, .fade-leave-to { opacity:0; }

.slide-enter-active, .slide-leave-active { transition:all .4s ease; }
.slide-enter-from, .slide-leave-to { opacity:0; transform:translateY(-20px); }

.modal-enter-active, .modal-leave-active { transition:all .3s ease; }
.modal-enter-from, .modal-leave-to { opacity:0; transform:scale(.9); }

@keyframes modalPop { from{transform:scale(.8);opacity:0} to{transform:scale(1);opacity:1} }

@media (max-width:768px) {
  .page-title { font-size:1.9rem; flex-direction:column; }
  .payment-card { padding:2rem 1.5rem; }
  .radio-group { flex-direction:column; }
  .info-row { flex-direction:column; align-items:flex-start; gap:.5rem; }
  .copy-field { margin-left:0; width:100%; }
}
</style>