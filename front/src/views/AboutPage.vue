<template>
  <div class="channels-page" :class="{ 'dark-mode': isDark }">
    <div class="container">
      <!-- Header -->
      <div class="header">
        <h1 class="page-title">
          <i class="fas fa-broadcast-tower"></i>
          Kanallar Ro'yxati
        </h1>
        <div class="header-actions">
          <button class="btn-add-channel" @click="openAddChannelModal">
            <i class="fas fa-plus"></i> Kanal Qo'shish
          </button>
          <button class="btn-refresh" @click="fetchChannels" :disabled="loading">
            <i class="fas fa-sync-alt" :class="{ 'spin': loading }"></i>
            Yangilash
          </button>
        </div>
      </div>

      <!-- Loading / Error -->
      <div v-if="loading" class="loading"><i class="fas fa-spinner fa-spin"></i> Yuklanmoqda...</div>
      <div v-else-if="error" class="error"><i class="fas fa-exclamation-triangle"></i> {{ error }}</div>

      <!-- Channels List -->
      <div v-else class="channels-grid">
        <section v-for="channel in channels" :key="channel.channel_id" class="channel-section">
          <div class="channel-card">
            <!-- Card Header -->
            <div class="card-header">
              <h3>{{ channel.channel_name }}</h3>
              <span class="status off">OFF</span>
            </div>

            <!-- Card Body -->
            <div class="card-body">
              <p><strong>Jami So'rovlar:</strong> {{ joinRequests[channel.channel_id] ?? channel.total_requests ?? 0 }}</p>
              <p><strong>Kanal ID:</strong> {{ channel.channel_id }}</p>
              <!-- Qo'shimcha ma'lumotlar backendda yo'q → fallback -->
              <p v-if="channel.created_at"><strong>Yaratilgan:</strong> {{ formatDate(channel.created_at) }}</p>
              <p v-if="channel.updated_at"><strong>Yangilangan:</strong> {{ formatDate(channel.updated_at) }}</p>
              <a 
                v-if="channel.invite_link" 
                :href="channel.invite_link" 
                target="_blank" 
                class="invite-link"
              >
                <i class="fas fa-external-link-alt"></i> Taklif Havolasi
              </a>
            </div>

            <!-- Tugmalar -->
            <div class="card-actions">
              <button class="btn-approve-all" @click="openModal(channel, 'approve-all')">
                <i class="fas fa-check-circle"></i> Hammasini Tasdiqlash
              </button>
              <button class="btn-custom-approve" @click="openModal(channel, 'custom-approve')">
                <i class="fas fa-cog"></i> Maxsus Tasdiqlash
              </button>
              <button class="btn-cancel-all" @click="openModal(channel, 'cancel-all')">
                <i class="fas fa-times-circle"></i> Hammasini Bekor Qilish
              </button>
              <button class="btn-custom-cancel" @click="openModal(channel, 'custom-cancel')">
                <i class="fas fa-ban"></i> Maxsus Bekor Qilish
              </button>
              <button class="btn-edit-message" @click="openEditModal(channel)">
                <i class="fas fa-edit"></i> Habar Tahrirlash
              </button>
            </div>
          </div>
        </section>
      </div>
    </div>

    <!-- Action Modal -->
    <teleport to="body">
      <div v-if="showActionModal" class="modal-overlay" @click="closeActionModal">
        <div class="modal" @click.stop>
          <div class="modal-header">
            <h3>{{ actionModalTitle }}</h3>
            <button class="close-btn" @click="closeActionModal">×</button>
          </div>
          <div class="modal-body">
            <p v-if="['approve-all', 'cancel-all'].includes(modalType)">
              Haqiqatan ham ushbu kanal uchun <strong>
                {{ modalType === 'approve-all' ? 'hammasini tasdiqlamoqchimisiz' : 'hammasini bekor qilmoqchimisiz' }}
              </strong>?
            </p>
            <div v-if="modalType.includes('custom')">
              <div class="radio-group">
                <label><input type="radio" v-model="customMode" value="time" /> Vaqt bo'yicha</label>
                <label><input type="radio" v-model="customMode" value="count" /> Miqdor bo'yicha</label>
              </div>
              <div v-if="customMode === 'time'" class="time-inputs">
                <input type="datetime-local" v-model="startTime" />
                <input type="datetime-local" v-model="endTime" />
              </div>
              <div v-if="customMode === 'count'" class="count-input">
                <input type="number" v-model.number="countValue" min="1" placeholder="Miqdor" />
              </div>
            </div>
          </div>
          <div class="modal-footer">
            <button class="btn-cancel" @click="closeActionModal">Bekor qilish</button>
            <button class="btn-confirm" @click="confirmAction">Tasdiqlash</button>
          </div>
        </div>
      </div>
    </teleport>

    <!-- Edit Modal -->
    <teleport to="body">
      <div v-if="showEditModal" class="modal-overlay" @click="closeEditModal">
        <div class="modal" @click.stop>
          <div class="modal-header">
            <h3>Habar Tahrirlash</h3>
            <button class="close-btn" @click="closeEditModal">×</button>
          </div>
          <div class="modal-body">
            <div class="toggle-group">
              <span>Habar Jo'natish Tasdiqlash:</span>
              <button class="toggle-btn" :class="{ 'on': editAutoApprove }" @click="editAutoApprove = !editAutoApprove">
                {{ editAutoApprove ? 'ON' : 'OFF' }}
              </button>
            </div>
            <div class="message-group">
              <label for="message">Habar Matni:</label>
              <textarea id="message" v-model="editMessage" rows="5" placeholder="Bu yerda yangi habar yozing..."></textarea>
            </div>
          </div>
          <div class="modal-footer">
            <button class="btn-cancel" @click="closeEditModal">Bekor qilish</button>
            <button class="btn-save" @click="saveMessage">Saqlash</button>
          </div>
        </div>
      </div>
    </teleport>

    <!-- Add Channel Modal -->
    <teleport to="body">
      <div v-if="showAddChannelModal" class="modal-overlay" @click="closeAddChannelModal">
        <div class="modal add-channel-modal" @click.stop>
          <div class="modal-header">
            <h3><i class="fas fa-info-circle"></i> Kanal Qo'shish Yo'riqnomasi</h3>
            <button class="close-btn" @click="closeAddChannelModal">×</button>
          </div>
          <div class="modal-body">
            <p class="instruction-text">
              <strong>Kanal Qo'shish uchun birinchi @TGzayfka bot ga kiring.</strong><br><br>
              Botni Kanalingizga <strong>Admin sifatida qo'shing</strong> va botga kanalni boshqarish uchun <strong>hamma huquqlarni bering</strong>.
            </p>
            <div class="bot-link">
              <a href="https://t.me/TGzayfka" target="_blank" class="btn-bot">
                <i class="fab fa-telegram-plane"></i> @TGzayfka Botga o'tish
              </a>
            </div>
          </div>
          <div class="modal-footer">
            <button class="btn-close" @click="closeAddChannelModal">Yopish</button>
          </div>
        </div>
      </div>
    </teleport>
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import axios from 'axios'
import Cookies from 'js-cookie'

// State
const channels = ref([])
const loading = ref(false)
const error = ref(null)
const isDark = ref(false)
const joinRequests = ref({})

// Action Modal
const showActionModal = ref(false)
const modalType = ref('')
const selectedChannel = ref(null)
const customMode = ref('time')
const startTime = ref('')
const endTime = ref('')
const countValue = ref(1)

// Edit Modal
const showEditModal = ref(false)
const editChannel = ref(null)
const editAutoApprove = ref(false)
const editMessage = ref('')

// Add Channel Modal
const showAddChannelModal = ref(false)

// API
const API_URL = 'http://localhost:1234'
const adminId = Cookies.get('user_id')

// === API ===
const fetchChannels = async () => {
  loading.value = true
  error.value = null
  try {
    const res = await axios.get(`${API_URL}/channels/${adminId}`)
    
    // Backend to'g'ridan-to'g'ri array qaytaradi
    channels.value = (res.data || []).map(ch => ({
      ...ch,
      admin_id: adminId,
      auto_approve: ch.auto_approve ?? false,
      message: ch.message ?? '',
      invite_link: ch.invite_link ?? null,
      created_at: ch.created_at ?? null,
      updated_at: ch.updated_at ?? null
    }))
    
    await loadJoinRequests()
  } catch (err) {
    error.value = 'Xato: ' + err.message
  } finally {
    loading.value = false
  }
}

const get_join_request = async (channel_id) => {
  try {
    const { data } = await axios.get(`${API_URL}/join_request/${channel_id}`)
    return String(data.total_requests ?? 0)
  } catch (err) {
    console.error('Join request xatosi:', err.message)
    return '0'
  }
}

const loadJoinRequests = async () => {
  joinRequests.value = {}
  for (const ch of channels.value) {
    joinRequests.value[ch.channel_id] = await get_join_request(ch.channel_id)
  }
}

// === MODALS ===
const openModal = (channel, type) => {
  selectedChannel.value = channel
  modalType.value = type
  customMode.value = 'time'
  startTime.value = endTime.value = ''
  countValue.value = 1
  showActionModal.value = true
}

const closeActionModal = () => {
  showActionModal.value = false
  selectedChannel.value = null
}

const actionModalTitle = computed(() => {
  const map = {
    'approve-all': 'Hammasini Tasdiqlash',
    'custom-approve': 'Maxsus Tasdiqlash',
    'cancel-all': 'Hammasini Bekor Qilish',
    'custom-cancel': 'Maxsus Bekor Qilish'
  }
  return map[modalType.value] || 'Amal'
})

const confirmAction = async () => {
  if (!selectedChannel.value) return

  const payload = {
    channel_id: selectedChannel.value.channel_id,
    user_id: adminId
  }

  let endpoint = ''
  if (modalType.value === 'approve-all') endpoint = '/approve-all'
  else if (modalType.value === 'cancel-all') endpoint = '/cancel-all'
  else if (modalType.value === 'custom-approve') {
    endpoint = '/custom-approve'
    if (customMode.value === 'time') {
      payload.start_time = startTime.value
      payload.end_time = endTime.value
    } else payload.count = countValue.value
  } else if (modalType.value === 'custom-cancel') {
    endpoint = '/custom-cancel'
    if (customMode.value === 'time') {
      payload.start_time = startTime.value
      payload.end_time = endTime.value
    } else payload.count = countValue.value
  }

  try {
    await axios.post(`${API_URL}${endpoint}`, payload)
    await loadJoinRequests()
  } catch (err) {
    console.error('Action xatosi:', err)
  } finally {
    closeActionModal()
  }
}

const openEditModal = (channel) => {
  editChannel.value = channel
  editAutoApprove.value = channel.auto_approve
  editMessage.value = channel.message || ''
  showEditModal.value = true
}

const closeEditModal = () => {
  showEditModal.value = false
  editChannel.value = null
}

const saveMessage = async () => {
  if (!editChannel.value) return

  const payload = {
    channel_id: editChannel.value.channel_id,
    user_id: adminId,
    auto_approve: editAutoApprove.value,
    message: editMessage.value.trim()
  }

  try {
    await axios.post(`${API_URL}/update_message`, payload)
    // Local yangilash
    const idx = channels.value.findIndex(c => c.channel_id === editChannel.value.channel_id)
    if (idx !== -1) {
      channels.value[idx].auto_approve = editAutoApprove.value
      channels.value[idx].message = editMessage.value.trim()
    }
  } catch (err) {
    console.error('Saqlash xatosi:', err)
  } finally {
    closeEditModal()
  }
}

const openAddChannelModal = () => { showAddChannelModal.value = true }
const closeAddChannelModal = () => { showAddChannelModal.value = false }

// Utils
const formatDate = (date) => date ? new Date(date).toLocaleString('uz-UZ') : '—'

// Theme
onMounted(() => {
  const saved = localStorage.getItem('theme')
  if (saved === 'dark' || (!saved && window.matchMedia('(prefers-color-scheme: dark)').matches)) {
    isDark.value = true
    document.documentElement.classList.add('dark-mode')
  }
  fetchChannels()
})
</script>

<style scoped>
/* Sizning asl CSS'ingiz to'liq saqlangan — hech narsa o'zgarmadi */
* { margin:0; padding:0; box-sizing:border-box; }
html, body, #app, .channels-page { height:100%; width:100%; overflow-x:hidden; }

.channels-page {
  background: linear-gradient(135deg, #6ee7b7 0%, #3b82f6 100%);
  color: #fff;
  min-height: 100vh;
  padding: 2rem 0 120px;
}
.channels-page.dark-mode {
  background: linear-gradient(135deg, #1e293b 0%, #0f172a 100%);
  color: #e2e8f0;
}

.container { max-width: 1200px; margin: 0 auto; padding: 0 1rem; }

.header {
  display: flex; justify-content: space-between; align-items: center; margin-bottom: 2rem; flex-wrap: wrap; gap: 1rem;
}
.header-actions { display: flex; gap: 1rem; }
.btn-add-channel {
  background: #10b981; color: white; border: none; padding: .8rem 1.4rem;
  border-radius: 12px; font-weight: 600; cursor: pointer; display: flex; align-items: center; gap: .6rem;
  transition: all .3s ease;
}
.btn-add-channel:hover { background: #059669; transform: translateY(-2px); }
.btn-refresh {
  background: rgba(255,255,255,.2); color: white; border: none; padding: .7rem 1.2rem;
  border-radius: 12px; cursor: pointer; display: flex; align-items: center; gap: .5rem;
}
.btn-refresh:hover { background: rgba(255,255,255,.3); }

.channel-section { margin-bottom: 2rem; }
.channel-card {
  background: rgba(255,255,255,.15); backdrop-filter: blur(12px); border-radius: 20px;
  padding: 1.5rem; border: 1px solid rgba(255,255,255,.2); box-shadow: 0 8px 25px rgba(0,0,0,.1);
  transition: all .3s ease;
}
.dark-mode .channel-card { background: rgba(30,41,59,.45); border-color: #475569; }
.channel-card:hover { transform: translateY(-8px); }

.card-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 1rem; }
.card-header h3 { font-size: 1.1rem; font-weight: 600; }
.status { padding: .3rem .6rem; border-radius: 8px; font-size: .8rem; font-weight: 700; }
.status.on { background: #34d399; color: white; }
.status.off { background: #f87171; color: white; }

.card-body p { margin: .4rem 0; font-size: .95rem; }
.invite-link { color: #93c5fd; text-decoration: none; font-weight: 500; }
.invite-link:hover { text-decoration: underline; }

.card-actions {
  display: grid; grid-template-columns: 1fr 1fr; gap: .8rem; margin-top: 1.5rem;
}
.card-actions button {
  padding: .7rem; border: none; border-radius: 10px; font-weight: 600;
  cursor: pointer; display: flex; align-items: center; justify-content: center; gap: .4rem;
  color: white; font-size: .85rem;
}
.btn-approve-all { background: #34d399; }
.btn-custom-approve { background: #60a5fa; }
.btn-cancel-all { background: #f87171; }
.btn-custom-cancel { background: #a78bfa; }
.btn-edit-message { background: #fbbf24; grid-column: span 2; }
.card-actions button:hover { transform: translateY(-2px); }

.modal-overlay {
  position: fixed; inset: 0; background: rgba(0,0,0,.6); backdrop-filter: blur(8px);
  display: flex; align-items: center; justify-content: center; z-index: 1000;
}
.modal {
  background: white; border-radius: 20px; width: 90%; max-width: 500px; box-shadow: 0 20px 50px rgba(0,0,0,.3);
}
.dark-mode .modal { background: #1e293b; color: #e2e8f0; }

.modal-header {
  padding: 1.5rem; border-bottom: 1px solid #e5e7eb; display: flex; justify-content: space-between;
}
.dark-mode .modal-header { border-color: #475569; }
.modal-header h3 { margin: 0; font-size: 1.3rem; }
.close-btn { background: none; border: none; font-size: 1.5rem; cursor: pointer; color: #9ca3af; }

.modal-body { padding: 1.5rem; }
.radio-group { display: flex; gap: 1rem; margin-bottom: 1rem; flex-wrap: wrap; }
.time-inputs, .count-input { display: flex; flex-direction: column; gap: .8rem; }
.time-inputs input, .count-input input {
  padding: .6rem; border: 1px solid #d1d5db; border-radius: 8px;
}
.dark-mode input { background: #334155; border-color: #475569; color: white; }

.toggle-group {
  display: flex; align-items: center; gap: 1rem; margin-bottom: 1.5rem;
}
.toggle-btn {
  padding: .5rem 1rem; border: none; border-radius: 8px; font-weight: 600; cursor: pointer;
}
.toggle-btn.on { background: #34d399; color: white; }
.toggle-btn.off { background: #e5e7eb; color: #1f2937; }

.message-group label { display: block; margin-bottom: .5rem; font-weight: 600; }
.message-group textarea {
  width: 100%; padding: .8rem; border: 1px solid #d1d5db; border-radius: 8px; resize: vertical; font-size: 1rem;
}
.dark-mode textarea { background: #334155; border-color: #475569; color: white; }

.modal-footer {
  padding: 1rem 1.5rem; border-top: 1px solid #e5e7eb; display: flex; justify-content: flex-end; gap: 1rem;
}
.dark-mode .modal-footer { border-color: #475569; }
.btn-confirm, .btn-save { background: #34d399; color: white; padding: .6rem 1.2rem; border: none; border-radius: 8px; }
.btn-cancel { background: #e5e7eb; color: #1f2937; padding: .6rem 1.2rem; border: none; border-radius: 8px; }

.add-channel-modal { max-width: 520px; }
.modal-body { padding: 1.8rem; text-align: center; line-height: 1.7; }
.instruction-text { font-size: 1.05rem; color: #4b5563; margin-bottom: 1.5rem; }
.dark-mode .instruction-text { color: #cbd5e1; }

.bot-link { margin-top: 1rem; }
.btn-bot {
  background: #0088cc; color: white; text-decoration: none; padding: .9rem 1.8rem;
  border-radius: 12px; font-weight: 600; font-size: 1.1rem; display: inline-flex; align-items: center; gap: .7rem;
  transition: all .3s ease;
}
.btn-bot:hover { background: #006ba6; transform: translateY(-3px); }

.btn-close { background: #e5e7eb; color: #1f2937; padding: .6rem 1.2rem; border: none; border-radius: 8px; cursor: pointer; }
.dark-mode .btn-close { background: #475569; color: #e2e8f0; }

.loading, .error { text-align: center; padding: 2rem; font-size: 1.1rem; }
.error { color: #f87171; }
.spin { animation: spin 1s linear infinite; }
@keyframes spin { to { transform: rotate(360deg); } }

@media (max-width: 480px) {
  .header { flex-direction: column; text-align: center; }
  .header-actions { justify-content: center; width: 100%; }
  .card-actions { grid-template-columns: 1fr; }
  .btn-add-channel, .btn-refresh { width: 100%; justify-content: center; }
}
</style>