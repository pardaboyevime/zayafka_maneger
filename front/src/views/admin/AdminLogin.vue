<template>
  <div class="admin-login">
    <div class="login-container">
      <h2>Admin Kirish</h2>
      <form @submit.prevent="login" class="login-form">
        <div class="form-group">
          <label>Login</label>
          <input v-model="credentials.username" type="text" required>
        </div>
        <div class="form-group">
          <label>Parol</label>
          <input v-model="credentials.password" type="password" required>
        </div>
        <button type="submit" class="login-btn">Kirish</button>
      </form>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'

const router = useRouter()
const credentials = ref({
  username: '',
  password: ''
})

const login = () => {
  // Bu yerda haqiqiy autentifikatsiya qo'shishingiz kerak
  if (credentials.value.username === 'admin' && credentials.value.password === 'admin123') {
    localStorage.setItem('isAdmin', 'true')
    router.push('/admin')
  } else {
    alert('Noto‘g‘ri login yoki parol!')
  }
}
</script>

<style scoped>
.admin-login {
  display: flex;
  justify-content: center;
  align-items: center;
  min-height: 100vh;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
}

.login-container {
  background: white;
  padding: 2rem;
  border-radius: 10px;
  box-shadow: 0 10px 25px rgba(0,0,0,0.2);
  width: 100%;
  max-width: 400px;
}

.login-container h2 {
  text-align: center;
  margin-bottom: 2rem;
  color: #2d3748;
}

.form-group {
  margin-bottom: 1rem;
}

.form-group label {
  display: block;
  margin-bottom: 0.5rem;
  color: #4a5568;
}

.form-group input {
  width: 100%;
  padding: 0.75rem;
  border: 1px solid #cbd5e0;
  border-radius: 5px;
  font-size: 1rem;
}

.login-btn {
  width: 100%;
  padding: 0.75rem;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  border: none;
  border-radius: 5px;
  font-size: 1rem;
  cursor: pointer;
  transition: opacity 0.3s;
}

.login-btn:hover {
  opacity: 0.9;
}
</style>