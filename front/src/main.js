// main.js
import { createApp } from 'vue'
import App from './App.vue'
import router from './router'   

const app = createApp(App)

// Dark mode holatini tiklash
const savedTheme = localStorage.getItem('theme')
if (savedTheme === 'dark' || 
   (!savedTheme && window.matchMedia('(prefers-color-scheme: dark)').matches)) {
  document.documentElement.classList.add('dark-mode')
} else {
  document.documentElement.classList.remove('dark-mode')
}

app.use(router)
app.mount('#app')