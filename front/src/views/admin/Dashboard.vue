<template>
  <AdminLayout>
    <div class="dashboard">
      <div class="stats-grid">
        <div class="stat-card">
          <div class="stat-icon users">
            <i class="fas fa-users"></i>
          </div>
          <div class="stat-info">
            <h3>{{ stats.totalUsers }}</h3>
            <p>Jami Foydalanuvchilar</p>
          </div>
        </div>
        <div class="stat-card">
          <div class="stat-icon channels">
            <i class="fas fa-broadcast-tower"></i>
          </div>
          <div class="stat-info">
            <h3>{{ stats.totalChannels }}</h3>
            <p>Jami Kanallar</p>
          </div>
        </div>
        <div class="stat-card">
          <div class="stat-icon requests">
            <i class="fas fa-user-plus"></i>
          </div>
          <div class="stat-info">
            <h3>{{ stats.pendingRequests }}</h3>
            <p>Kutilayotgan So'rovlar</p>
          </div>
        </div>
        <div class="stat-card">
          <div class="stat-icon revenue">
            <i class="fas fa-money-bill-wave"></i>
          </div>
          <div class="stat-info">
            <h3>{{ stats.totalRevenue }}</h3>
            <p>Umumiy Daromad</p>
          </div>
        </div>
      </div>

      <div class="charts-section">
        <div class="chart-card">
          <h3>Foydalanuvchi Faolligi</h3>
          <div class="chart-container">
            <canvas ref="activityChart"></canvas>
          </div>
        </div>
        <div class="chart-card">
          <h3>Kanal Statistikasi</h3>
          <div class="chart-container">
            <canvas ref="channelChart"></canvas>
          </div>
        </div>
      </div>

      <div class="recent-activity">
        <h3>So'nggi Faollik</h3>
        <div class="activity-list">
          <div v-for="activity in recentActivities" :key="activity.id" class="activity-item">
            <div class="activity-icon">
              <i :class="activity.icon"></i>
            </div>
            <div class="activity-content">
              <p>{{ activity.message }}</p>
              <span class="activity-time">{{ activity.time }}</span>
            </div>
          </div>
        </div>
      </div>
    </div>
  </AdminLayout>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { Chart, registerables } from 'chart.js'
import AdminLayout from '@/components/admin/AdminLayout.vue'

Chart.register(...registerables)

const stats = ref({
  totalUsers: 0,
  totalChannels: 0,
  pendingRequests: 0,
  totalRevenue: 0
})

const recentActivities = ref([
  {
    id: 1,
    icon: 'fas fa-user-plus',
    message: 'Yangi foydalanuvchi ro\'yxatdan o\'tdi',
    time: '5 daqiqa oldin'
  },
  {
    id: 2,
    icon: 'fas fa-broadcast-tower',
    message: 'Yangi kanal qo\'shildi',
    time: '1 soat oldin'
  },
  {
    id: 3,
    icon: 'fas fa-check-circle',
    message: '50 ta so\'rov tasdiqlandi',
    time: '2 soat oldin'
  }
])

const activityChart = ref(null)
const channelChart = ref(null)

onMounted(async () => {
  await fetchStats()
  createCharts()
})

const ApprovedRequests = ref(0)
const BannedRequests = ref(0)
const pendingRequests = ref(0)
const usersDt = ref([])

const fetchStats = async () => {
  try {
    const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:1234'
    
    const [usersRes, channelsRes, requestsRes] = await Promise.all([
      fetch(`${API_URL}/users`),
      fetch(`${API_URL}/channels`),
      fetch(`${API_URL}/join_requests`)
    ])
    const users = await usersRes.json()
    const channels = await channelsRes.json()
    const requests = await requestsRes.json()
    usersDt.value = users

    ApprovedRequests.value = requests.data.filter(r => r.status === 'approved').length
    BannedRequests.value = requests.data.filter(r => r.status === 'banned').length
    pendingRequests.value = requests.data.filter(r => r.status === 'pending').length

    stats.value = {
      totalUsers: users.data?.length || 0,
      totalChannels: channels.result?.length || 0,
      pendingRequests: requests.total_requests || 0,
      totalRevenue: (users.data?.reduce((sum, user) => sum + (user[5] || 0), 0) || 0)
    }
  } catch (error) {
    console.error('Statistikalarni yuklashda xato:', error)
  }
}

const createCharts = () => {
  const dayNames = ['Yak', 'Dush', 'Sesh', 'Chor', 'Pay', 'Jum', 'Shan']
  const today = new Date() // bugungi sana
  const last7days = []

  // bugungi kundan boshlab 7 kun orqaga
  for (let i = 6; i >= 0; i--) {
    const d = new Date(today)
    d.setDate(today.getDate() - i)
    last7days.push(d)
  }
  console.log(usersDt.value)
  // har kun uchun foydalanuvchilarni sanash
  const dailyCounts = last7days.map(day => {
    const dayStr = day.toISOString().slice(0, 10) // YYYY-MM-DD
    return usersDt.value.data.filter(u => u[7].slice(0, 10) === dayStr).length
  })

  // haftalik label (kun nomlari)
  const labels = last7days.map(day => dayNames[day.getDay()])

  // Chart yaratish
  new Chart(activityChart.value, {
    type: 'line',
    data: {
      labels,
      datasets: [{
        label: 'Oxirgi 7 kunlik faol foydalanuvchilar',
        data: dailyCounts,
        borderColor: '#667eea',
        backgroundColor: '#667eea33',
        tension: 0.3,
        fill: true
      }]
    },
    options: {
      responsive: true,
      scales: {
        y: { beginAtZero: true, ticks: { stepSize: 1 } }
      },
      plugins: {
        legend: { display: true },
        tooltip: { mode: 'index', intersect: false }
      }
    }
  })

  // Kanal grafigi
  new Chart(channelChart.value, {
    type: 'doughnut',
    data: {
      labels: ['Tasdiqlangan', 'Jarayonda', 'Rad Etilgan'],
      datasets: [{
        data: [ApprovedRequests.value, pendingRequests.value, BannedRequests.value],
        backgroundColor: ['#10B981', '#F59E0B', '#EF4444']
      }]
    }
  })
}
</script>

<style scoped>
.dashboard {
  display: flex;
  flex-direction: column;
  gap: 2rem;
}

.stats-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
  gap: 1.5rem;
}

.stat-card {
  background: white;
  padding: 1.5rem;
  border-radius: 10px;
  box-shadow: 0 2px 10px rgba(0,0,0,0.1);
  display: flex;
  align-items: center;
  gap: 1rem;
}

.stat-icon {
  width: 60px;
  height: 60px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  color: white;
  font-size: 1.5rem;
}

.stat-icon.users { background: #667eea; }
.stat-icon.channels { background: #f093fb; }
.stat-icon.requests { background: #4fd1c7; }
.stat-icon.revenue { background: #f6ad55; }

.stat-info h3 {
  margin: 0;
  font-size: 1.5rem;
  color: #2d3748;
}

.stat-info p {
  margin: 0;
  color: #718096;
}

.charts-section {
  display: grid;
  grid-template-columns: 2fr 1fr;
  gap: 1.5rem;
}

.chart-card {
  background: white;
  padding: 1.5rem;
  border-radius: 10px;
  box-shadow: 0 2px 10px rgba(0,0,0,0.1);
}

.chart-card h3 {
  margin: 0 0 1rem 0;
  color: #2d3748;
}

.chart-container {
  height: 300px;
}

.recent-activity {
  background: white;
  padding: 1.5rem;
  border-radius: 10px;
  box-shadow: 0 2px 10px rgba(0,0,0,0.1);
}

.activity-list {
  display: flex;
  flex-direction: column;
  gap: 1rem;
}

.activity-item {
  display: flex;
  align-items: center;
  gap: 1rem;
  padding: 1rem;
  border-radius: 8px;
  background: #f7fafc;
}

.activity-icon {
  width: 40px;
  height: 40px;
  border-radius: 50%;
  background: #667eea;
  color: white;
  display: flex;
  align-items: center;
  justify-content: center;
}

.activity-content p {
  margin: 0;
  color: #2d3748;
}

.activity-time {
  font-size: 0.875rem;
  color: #718096;
}
</style>