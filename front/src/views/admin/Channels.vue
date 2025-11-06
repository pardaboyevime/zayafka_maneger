<template>
  <AdminLayout>
    <div class="channels-to-join-page">
      <div class="page-header">
        <h2>Qo'shilish Uchun Kanallar</h2>
        <div class="header-actions">
          <button @click="showAddModal = true" class="btn-primary">
            <i class="fas fa-plus"></i> Yangi Kanal Qo'shish
          </button>
          <button @click="refreshChannels" class="btn-refresh" :disabled="loading">
            <i class="fas fa-sync-alt" :class="{ 'fa-spin': loading }"></i>
            {{ loading ? 'Yuklanmoqda...' : 'Yangilash' }}
          </button>
        </div>
      </div>

      <!-- Loading state -->
      <div v-if="loading" class="loading-state">
        <i class="fas fa-spinner fa-spin"></i>
        <p>Kanallar yuklanmoqda...</p>
      </div>

      <!-- Error state -->
      <div v-else-if="error" class="error-state">
        <i class="fas fa-exclamation-triangle"></i>
        <p>{{ error }}</p>
        <button @click="fetchChannels" class="btn-retry">Qayta urinish</button>
      </div>

      <!-- Main content -->
      <div v-else>
        <div class="channels-stats">
          <div class="stat-item">
            <div class="stat-value">{{ channels.length }}</div>
            <div class="stat-label">Jami Kanallar</div>
          </div>
          <div class="stat-item">
            <div class="stat-value">{{ channelTypes.channel || 0 }}</div>
            <div class="stat-label">Kanallar</div>
          </div>
          <div class="stat-item">
            <div class="stat-value">{{ channelTypes.group || 0 }}</div>
            <div class="stat-label">Guruhlar</div>
          </div>
          <div class="stat-item">
            <div class="stat-value">{{ channelTypes.supergroup || 0 }}</div>
            <div class="stat-label">Super Guruhlar</div>
          </div>
        </div>

        <div class="channels-table-container">
          <table class="channels-table">
            <thead>
              <tr>
                <th>Chat ID</th>
                <th>Chat Turi</th>
                <th>Chat Nomi</th>
                <th>Status</th>
                <th>Amallar</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="channel in channels" :key="channel.chat_id">
                <td>{{ channel.chat_id }}</td>
                <td>
                  <span :class="['chat-type-badge', channel.chat_type]">
                    {{ getChatTypeText(channel.chat_type) }}
                  </span>
                </td>
                <td>
                  <div class="channel-info">
                    <div class="channel-name">{{ getChannelName(channel.chat_id) }}</div>
                    <div class="channel-id">ID: {{ channel.chat_id }}</div>
                  </div>
                </td>
                <td>
                  <span class="status-badge active">
                    <i class="fas fa-check-circle"></i>
                    Faol
                  </span>
                </td>
                <td>
                  <div class="action-buttons">
                    <button 
                      @click="viewChannelInfo(channel)" 
                      class="btn-view"
                      title="Ma'lumotlarni ko'rish"
                    >
                      <i class="fas fa-eye"></i>
                    </button>
                    <button 
                      @click="refreshChannelInfo(channel)" 
                      class="btn-refresh-small"
                      title="Ma'lumotlarni yangilash"
                      :disabled="refreshingChannel === channel.chat_id"
                    >
                      <i class="fas fa-sync-alt" :class="{ 'fa-spin': refreshingChannel === channel.chat_id }"></i>
                    </button>
                    <button 
                      @click="deleteChannel(channel)" 
                      class="btn-delete"
                      title="O'chirish"
                    >
                      <i class="fas fa-trash"></i>
                    </button>
                  </div>
                </td>
              </tr>
            </tbody>
          </table>

          <!-- Empty state -->
          <div v-if="channels.length === 0" class="empty-state">
            <i class="fas fa-broadcast-tower"></i>
            <p>Hech qanday kanal topilmadi</p>
            <button @click="showAddModal = true" class="btn-primary">
              <i class="fas fa-plus"></i> Birinchi kanalni qo'shing
            </button>
          </div>
        </div>
      </div>

      <!-- Yangi kanal qo'shish modal -->
      <div v-if="showAddModal" class="modal-overlay">
        <div class="modal">
          <div class="modal-header">
            <h3>Yangi Kanal Qo'shish</h3>
            <button @click="closeAddModal" class="btn-close">
              <i class="fas fa-times"></i>
            </button>
          </div>
          <div class="modal-content">
            <form @submit.prevent="addNewChannel" class="add-channel-form">
              <div class="form-group">
                <label for="chatId">Chat ID *</label>
                <input
                  id="chatId"
                  v-model="newChannel.chat_id"
                  type="number"
                  required
                  placeholder="-1001234567890"
                  class="form-input"
                  :class="{ 'error': errors.chat_id }"
                >
                <div v-if="errors.chat_id" class="error-message">{{ errors.chat_id }}</div>
                <div class="input-help">
                  Telegram chat ID raqami (masalan: -1001234567890)
                </div>
              </div>

              <div class="form-group">
                <label for="chatType">Chat Turi *</label>
                <select
                  id="chatType"
                  v-model="newChannel.chat_type"
                  required
                  class="form-select"
                  :class="{ 'error': errors.chat_type }"
                >
                  <option value="">Tanlang</option>
                  <option value="channel">Kanal</option>
                  <option value="zayafka">zayafka</option>
                </select>
                <div v-if="errors.chat_type" class="error-message">{{ errors.chat_type }}</div>
              </div>

              <div class="form-group" v-if="newChannel.chat_id">
                <label>Chat Ma'lumotlari</label>
                <div class="channel-preview">
                  <div v-if="channelPreview.loading" class="preview-loading">
                    <i class="fas fa-spinner fa-spin"></i> Ma'lumotlar yuklanmoqda...
                  </div>
                  <div v-else-if="channelPreview.error" class="preview-error">
                    <i class="fas fa-exclamation-triangle"></i> {{ channelPreview.error }}
                  </div>
                  <div v-else-if="channelPreview.data" class="preview-data">
                    <strong>Nomi:</strong> {{ channelPreview.data.title }}<br>
                    <strong>Tur:</strong> {{ getChatTypeText(channelPreview.data.type) }}<br>
                    <strong>Username:</strong> {{ channelPreview.data.username || 'Yo\'q' }}
                  </div>
                  <div v-else class="preview-placeholder">
                    Chat ID ni kiriting va ma'lumotlar avtomatik yuklanadi
                  </div>
                </div>
              </div>
            </form>
          </div>
          <div class="modal-actions">
            <button @click="closeAddModal" class="btn-secondary">Bekor qilish</button>
            <button 
              @click="addNewChannel" 
              class="btn-primary"
              :disabled="addingChannel || !isFormValid"
            >
              <i class="fas fa-plus" :class="{ 'fa-spin': addingChannel }"></i>
              {{ addingChannel ? 'Qo\'shilmoqda...' : 'Qo\'shish' }}
            </button>
          </div>
        </div>
      </div>

      <!-- Kanal ma'lumotlari modal -->
      <div v-if="showInfoModal" class="modal-overlay">
        <div class="modal">
          <div class="modal-header">
            <h3>Kanal Ma'lumotlari</h3>
            <button @click="closeInfoModal" class="btn-close">
              <i class="fas fa-times"></i>
            </button>
          </div>
          <div class="modal-content">
            <div v-if="selectedChannel" class="channel-details">
              <div class="detail-item">
                <label>Chat ID:</label>
                <span>{{ selectedChannel.chat_id }}</span>
              </div>
              <div class="detail-item">
                <label>Chat Turi:</label>
                <span :class="['chat-type-badge', selectedChannel.chat_type]">
                  {{ getChatTypeText(selectedChannel.chat_type) }}
                </span>
              </div>
              <div class="detail-item">
                <label>Chat Nomi:</label>
                <span>{{ getChannelName(selectedChannel.chat_id) || 'Noma\'lum' }}</span>
              </div>
              <div class="detail-item">
                <label>Status:</label>
                <span class="status-badge active">
                  <i class="fas fa-check-circle"></i>
                  Faol
                </span>
              </div>
              <div class="detail-item">
                <label>Qo'shilgan sana:</label>
                <span>{{ new Date().toLocaleDateString('uz-UZ') }}</span>
              </div>
            </div>
          </div>
          <div class="modal-actions">
            <button @click="closeInfoModal" class="btn-secondary">Yopish</button>
            <button 
              @click="deleteChannel(selectedChannel)" 
              class="btn-danger"
            >
              <i class="fas fa-trash"></i> O'chirish
            </button>
          </div>
        </div>
      </div>
    </div>
  </AdminLayout>
</template>

<script setup>
import { ref, computed, onMounted, watch } from 'vue'
import AdminLayout from '@/components/admin/AdminLayout.vue'

const channels = ref([])
const loading = ref(false)
const error = ref('')
const showAddModal = ref(false)
const showInfoModal = ref(false)
const selectedChannel = ref(null)
const addingChannel = ref(false)
const refreshingChannel = ref(null)

const newChannel = ref({
  chat_id: '',
  chat_type: ''
})

const errors = ref({})
const channelPreview = ref({
  loading: false,
  data: null,
  error: ''
})

const channelTypes = computed(() => {
  const types = {}
  channels.value.forEach(channel => {
    types[channel.chat_type] = (types[channel.chat_type] || 0) + 1
  })
  return types
})

const isFormValid = computed(() => {
  return newChannel.value.chat_id && newChannel.value.chat_type
})

onMounted(async () => {
  await fetchChannels()
})

// Chat ID o'zgarganda avtomatik ma'lumotlarni yuklash
watch(() => newChannel.value.chat_id, async (newChatId) => {
  if (newChatId && newChatId.length > 5) {
    await fetchChannelPreview(newChatId)
  } else {
    channelPreview.value = { loading: false, data: null, error: '' }
  }
})

const fetchChannels = async () => {
  loading.value = true
  error.value = ''
  try {
    const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:1234'
    const response = await fetch(`${API_URL}/channelsToJoin`)
    
    if (!response.ok) {
      throw new Error(`Server xatosi: ${response.status}`)
    }
    
    const data = await response.json()
    channels.value = data.data
  } catch (err) {
    console.error('Kanallarni yuklashda xato:', err)
    error.value = err.message || 'Tarmoq xatosi. Internet aloqasini tekshiring.'
  } finally {
    loading.value = false
  }
}

const fetchChannelPreview = async (chatId) => {
  channelPreview.value.loading = true
  channelPreview.value.error = ''
  
  try {
    // Bu yerda Telegram API orqali chat ma'lumotlarini olish kerak
    // Hozircha simulyatsiya qilamiz
    await new Promise(resolve => setTimeout(resolve, 1000))
    
    // Simulyatsiya qilingan ma'lumotlar
    channelPreview.value.data = {
      title: `Kanal ${chatId}`,
      type: newChannel.value.chat_type || 'channel',
      username: `channel_${chatId}`
    }
  } catch (err) {
    channelPreview.value.error = 'Chat ma\'lumotlarini olishda xatolik'
  } finally {
    channelPreview.value.loading = false
  }
}

const addNewChannel = async () => {
  // Validatsiya
  errors.value = {}
  if (!newChannel.value.chat_id) {
    errors.value.chat_id = 'Chat ID kiritilishi shart'
  }
  if (!newChannel.value.chat_type) {
    errors.value.chat_type = 'Chat turi tanlanishi shart'
  }
  
  if (Object.keys(errors.value).length > 0) return

  addingChannel.value = true
  try {
    const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:1234'
    const response = await fetch(`${API_URL}/channelToJoin`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        chat_id: parseInt(newChannel.value.chat_id),
        chat_type: newChannel.value.chat_type
      })
    })

    if (!response.ok) {
      throw new Error('Kanal qo\'shib bo\'lmadi')
    }

    // Yangilangan ro'yxatni olish
    await fetchChannels()
    closeAddModal()
  } catch (err) {
    console.error('Kanal qo\'shishda xato:', err)
  } finally {
    addingChannel.value = false
  }
}

const deleteChannel = async (channel) => {
  if (confirm(`Haqiqatan ham "${channel.chat_id}" kanalini ro'yxatdan o'chirmoqchimisiz?`)) {
    try {
      const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:1234'
      const response = await fetch(`${API_URL}/channelToJoin`, {
        method: 'DELETE',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          chat_id: channel.chat_id,
          chat_type: channel.chat_type
        })
      })

      if (!response.ok) {
        throw new Error('Kanal o\'chirib bo\'lmadi')
      }

      // Local yangilash
      channels.value = channels.value.filter(ch => ch.chat_id !== channel.chat_id)
    } catch (err) {
      console.error('Kanalni o\'chirishda xato:', err)
    }
  }
}

const viewChannelInfo = (channel) => {
  selectedChannel.value = channel
  showInfoModal.value = true
}

const refreshChannelInfo = async (channel) => {
  refreshingChannel.value = channel.chat_id
  try {
    // Bu yerda kanal ma'lumotlarini yangilash logikasi
    await new Promise(resolve => setTimeout(resolve, 1000))
  } catch (err) {
    console.error('Kanal ma\'lumotlarini yangilashda xato:', err)
  } finally {
    refreshingChannel.value = null
  }
}

const refreshChannels = () => {
  fetchChannels()
}

const closeAddModal = () => {
  showAddModal.value = false
  newChannel.value = { chat_id: '', chat_type: '' }
  errors.value = {}
  channelPreview.value = { loading: false, data: null, error: '' }
}

const closeInfoModal = () => {
  showInfoModal.value = false
  selectedChannel.value = null
}

const getChatTypeText = (type) => {
  const typeMap = {
    'channel': 'Kanal',
    'request': 'zayafka',
  }
  return typeMap[type] || type
}

const getChannelName = (chatId) => {
  // Bu yerda haqiqiy kanal nomini olish kerak
  // Hozircha simulyatsiya
  return `Kanal ${chatId}`
}
</script>

<style scoped>
.channels-to-join-page {
  display: flex;
  flex-direction: column;
  gap: 1.5rem;
}

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.header-actions {
  display: flex;
  gap: 1rem;
  align-items: center;
}

.btn-primary {
  background: #667eea;
  color: white;
  padding: 0.75rem 1.5rem;
  border: none;
  border-radius: 5px;
  cursor: pointer;
  display: flex;
  align-items: center;
  gap: 0.5rem;
}

.btn-refresh {
  background: #f59e0b;
  color: white;
  padding: 0.75rem 1.5rem;
  border: none;
  border-radius: 5px;
  cursor: pointer;
  display: flex;
  align-items: center;
  gap: 0.5rem;
}

.channels-stats {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 1rem;
}

.stat-item {
  background: white;
  padding: 1.5rem;
  border-radius: 10px;
  text-align: center;
  box-shadow: 0 2px 10px rgba(0,0,0,0.1);
}

.stat-value {
  font-size: 2rem;
  font-weight: bold;
  color: #667eea;
  margin-bottom: 0.5rem;
}

.stat-label {
  color: #718096;
  font-size: 0.875rem;
}

.channels-table-container {
  background: white;
  border-radius: 10px;
  overflow: hidden;
  box-shadow: 0 2px 10px rgba(0,0,0,0.1);
}

.channels-table {
  width: 100%;
  border-collapse: collapse;
}

.channels-table th,
.channels-table td {
  padding: 1rem;
  text-align: left;
  border-bottom: 1px solid #e2e8f0;
}

.channels-table th {
  background: #f7fafc;
  font-weight: 600;
  color: #4a5568;
}

.chat-type-badge {
  padding: 0.25rem 0.75rem;
  border-radius: 20px;
  font-size: 0.75rem;
  font-weight: 500;
}

.chat-type-badge.channel {
  background: #bee3f8;
  color: #2b6cb0;
}

.chat-type-badge.group {
  background: #c6f6d5;
  color: #22543d;
}

.chat-type-badge.supergroup {
  background: #fef3c7;
  color: #92400e;
}

.chat-type-badge.private {
  background: #e9d8fd;
  color: #553c9a;
}

.channel-info {
  display: flex;
  flex-direction: column;
  gap: 0.25rem;
}

.channel-name {
  font-weight: 500;
}

.channel-id {
  font-size: 0.875rem;
  color: #718096;
}

.status-badge {
  padding: 0.25rem 0.75rem;
  border-radius: 20px;
  font-size: 0.75rem;
  font-weight: 500;
  display: flex;
  align-items: center;
  gap: 0.25rem;
}

.status-badge.active {
  background: #c6f6d5;
  color: #22543d;
}

.action-buttons {
  display: flex;
  gap: 0.5rem;
}

.btn-view, .btn-refresh-small, .btn-delete {
  padding: 0.5rem;
  border: none;
  border-radius: 5px;
  cursor: pointer;
  transition: background 0.3s;
}

.btn-view {
  background: #c6f6d5;
  color: #22543d;
}

.btn-refresh-small {
  background: #fef3c7;
  color: #92400e;
}

.btn-delete {
  background: #fed7d7;
  color: #742a2a;
}

/* Modal styles */
.modal-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0,0,0,0.5);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1000;
}

.modal {
  background: white;
  padding: 2rem;
  border-radius: 10px;
  width: 100%;
  max-width: 500px;
  max-height: 80vh;
  overflow-y: auto;
}

.modal-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 1.5rem;
}

.btn-close {
  background: none;
  border: none;
  font-size: 1.25rem;
  cursor: pointer;
  color: #718096;
}

.add-channel-form {
  display: flex;
  flex-direction: column;
  gap: 1.5rem;
}

.form-group {
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
}

.form-group label {
  font-weight: 500;
  color: #4a5568;
}

.form-input, .form-select {
  padding: 0.75rem;
  border: 1px solid #cbd5e0;
  border-radius: 5px;
  font-size: 1rem;
}

.form-input.error, .form-select.error {
  border-color: #e53e3e;
}

.error-message {
  color: #e53e3e;
  font-size: 0.875rem;
}

.input-help {
  color: #718096;
  font-size: 0.875rem;
}

.channel-preview {
  padding: 1rem;
  background: #f7fafc;
  border-radius: 8px;
  border: 1px solid #e2e8f0;
}

.preview-loading, .preview-error, .preview-placeholder {
  text-align: center;
  padding: 1rem;
  color: #718096;
}

.preview-error {
  color: #e53e3e;
}

.preview-data {
  line-height: 1.6;
}

.modal-actions {
  display: flex;
  gap: 1rem;
  justify-content: flex-end;
  margin-top: 2rem;
}

.btn-secondary {
  background: #a0aec0;
  color: white;
  padding: 0.75rem 1.5rem;
  border: none;
  border-radius: 5px;
  cursor: pointer;
}

.btn-danger {
  background: #e53e3e;
  color: white;
  padding: 0.75rem 1.5rem;
  border: none;
  border-radius: 5px;
  cursor: pointer;
  display: flex;
  align-items: center;
  gap: 0.5rem;
}

/* Loading and empty states */
.loading-state, .error-state, .empty-state {
  text-align: center;
  padding: 3rem;
  background: white;
  border-radius: 10px;
  box-shadow: 0 2px 10px rgba(0,0,0,0.1);
}

.loading-state i, .error-state i, .empty-state i {
  font-size: 3rem;
  margin-bottom: 1rem;
}

.error-state {
  color: #e53e3e;
}

.empty-state {
  color: #718096;
}

.btn-retry {
  background: #667eea;
  color: white;
  padding: 0.75rem 1.5rem;
  border: none;
  border-radius: 5px;
  cursor: pointer;
  margin-top: 1rem;
}

/* Responsive design */
@media (max-width: 768px) {
  .page-header {
    flex-direction: column;
    gap: 1rem;
    align-items: flex-start;
  }
  
  .header-actions {
    width: 100%;
    justify-content: space-between;
  }
  
  .channels-stats {
    grid-template-columns: repeat(2, 1fr);
  }
  
  .channels-table {
    font-size: 0.875rem;
  }
  
  .action-buttons {
    flex-direction: column;
  }
}
</style>