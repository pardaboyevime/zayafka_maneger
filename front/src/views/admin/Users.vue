<template>
  <AdminLayout>
    <div class="users-page">
      <div class="page-header">
        <h2>Foydalanuvchilar Boshqaruvi</h2>
        <div class="header-actions">
          <input 
            v-model="searchQuery" 
            placeholder="Foydalanuvchi qidirish..." 
            class="search-input"
          >
        </div>
      </div>

      <div class="users-table-container">
        <table class="users-table">
          <thead>
            <tr>
              <th>ID</th>
              <th>Ism</th>
              <th>Username</th>
              <th>Balans</th>
              <th>Kanallar</th>
              <th>Status</th>
              <th>Amallar</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="user in filteredUsers" :key="user.user_id">
              <td>{{ user[1] }}</td>
              <td>{{ user[2] }} {{ user[3] }}</td>
              <td>@{{ user[4] }}</td>
              <td>{{ user[5] }} so'm</td>
              <td>{{ user[6] }}</td>
              <td>
                <span :class="['status', user[5] > 0 ? 'active' : 'inactive']">
                  {{ user[5] > 0 ? 'Aktiv' : 'Noaktiv' }}
                </span>
              </td>
              <td>
                <div class="action-buttons">
                  <button @click="editUserBalance(user)" class="btn-edit">
                    <i class="fas fa-edit"></i>
                  </button>
                  <button @click="viewUserDetails(user)" class="btn-view">
                    <i class="fas fa-eye"></i>
                  </button>
                </div>
              </td>
            </tr>
          </tbody>
        </table>
      </div>

      <!-- Balans tahrirlash modal -->
      <div v-if="showEditModal" class="modal-overlay">
        <div class="modal">
          <h3>Balansni tahrirlash</h3>
          <div class="modal-content">
            <div class="form-group">
              <label>Joriy balans: {{ selectedUser?.amount }} so'm</label>
              <input 
                v-model="newBalance" 
                type="number" 
                placeholder="Yangi balans"
                class="form-input"
              >
            </div>
          </div>
          <div class="modal-actions">
            <button @click="saveBalance" class="btn-primary">Saqlash</button>
            <button @click="closeModal" class="btn-secondary">Bekor qilish</button>
          </div>
        </div>
      </div>
    </div>
  </AdminLayout>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import AdminLayout from '@/components/admin/AdminLayout.vue'

const users = ref([])
const searchQuery = ref('')
const showEditModal = ref(false)
const selectedUser = ref(null)
const newBalance = ref(0)

const filteredUsers = computed(() => {
  if (!searchQuery.value) return users.value
  return users.value.filter(user => 
    user[1].toLowerCase().includes(searchQuery.value.toLowerCase()) ||
    user[2].toLowerCase().includes(searchQuery.value.toLowerCase()) ||
    user[3].toLowerCase().includes(searchQuery.value.toLowerCase())
  )
})

onMounted(async () => {
  await fetchUsers()
})

const fetchUsers = async () => {
  try {
    const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:1234'
    const response = await fetch(`${API_URL}/users`)
    const data = await response.json()
    users.value = data.data || []
    console.log(data.data)
  } catch (error) {
    console.error('Foydalanuvchilarni yuklashda xato:', error)
  }
}

const editUserBalance = (user) => {
  selectedUser.value = user
  newBalance.value = user.amount
  showEditModal.value = true
}

const viewUserDetails = (user) => {
  // Foydalanuvchi tafsilotlarini ko'rsatish
  alert(`Foydalanuvchi tafsilotlari:\nID: ${user[1]}\nIsm: ${user[2]}\nBalans: ${user[5]}`)
}

const saveBalance = async () => {
  try {
    const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:1234'
    console.log(`sellected user`)
    console.log(selectedUser.value[1])
    console.log(newBalance.value)
    const response = await fetch(`${API_URL}/user/${selectedUser.value[1]}/${newBalance.value}`, {
      method: 'POST'
    })
    
    if (response.ok) {
      await fetchUsers() // Yangilangan ro'yxatni olish
      closeModal()
    }
  } catch (error) {
    console.error('Balansni yangilashda xato:', error)
    alert('Xatolik yuz berdi!')
  }
}

const closeModal = () => {
  showEditModal.value = false
  selectedUser.value = null
  newBalance.value = 0
}
</script>

<style scoped>
.users-page {
  display: flex;
  flex-direction: column;
  gap: 1.5rem;
}

.page-header {
  display: flex;
  justify-content: between;
  align-items: center;
}

.search-input {
  padding: 0.5rem 1rem;
  border: 1px solid #cbd5e0;
  border-radius: 5px;
  width: 300px;
}

.users-table-container {
  background: white;
  border-radius: 10px;
  overflow: hidden;
  box-shadow: 0 2px 10px rgba(0,0,0,0.1);
}

.users-table {
  width: 100%;
  border-collapse: collapse;
}

.users-table th,
.users-table td {
  padding: 1rem;
  text-align: left;
  border-bottom: 1px solid #e2e8f0;
}

.users-table th {
  background: #f7fafc;
  font-weight: 600;
  color: #4a5568;
}

.status {
  padding: 0.25rem 0.75rem;
  border-radius: 20px;
  font-size: 0.875rem;
  font-weight: 500;
}

.status.active {
  background: #c6f6d5;
  color: #22543d;
}

.status.inactive {
  background: #fed7d7;
  color: #742a2a;
}

.action-buttons {
  display: flex;
  gap: 0.5rem;
}

.btn-edit, .btn-view {
  padding: 0.5rem;
  border: none;
  border-radius: 5px;
  cursor: pointer;
  transition: background 0.3s;
}

.btn-edit {
  background: #bee3f8;
  color: #2b6cb0;
}

.btn-view {
  background: #c6f6d5;
  color: #22543d;
}

.btn-edit:hover, .btn-view:hover {
  opacity: 0.8;
}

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
  max-width: 400px;
}

.modal-content {
  margin: 1.5rem 0;
}

.form-input {
  width: 100%;
  padding: 0.75rem;
  border: 1px solid #cbd5e0;
  border-radius: 5px;
  margin-top: 0.5rem;
}

.modal-actions {
  display: flex;
  gap: 1rem;
  justify-content: flex-end;
}

.btn-primary {
  background: #667eea;
  color: white;
  padding: 0.75rem 1.5rem;
  border: none;
  border-radius: 5px;
  cursor: pointer;
}

.btn-secondary {
  background: #a0aec0;
  color: white;
  padding: 0.75rem 1.5rem;
  border: none;
  border-radius: 5px;
  cursor: pointer;
}
</style>