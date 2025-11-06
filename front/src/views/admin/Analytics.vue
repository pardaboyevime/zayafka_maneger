<template>
  <AdminLayout>
    <div class="analytics-page">
      <div class="page-header">
        <h2>Analitika va Hisobotlar</h2>
        <div class="header-controls">
          <div class="date-filter">
            <label>Vaqt oralig'i:</label>
            <select v-model="timeRange" @change="fetchAnalyticsData" class="filter-select">
              <option value="7">So'nggi 7 kun</option>
              <option value="30">So'nggi 30 kun</option>
              <option value="90">So'nggi 3 oy</option>
              <option value="365">So'nggi 1 yil</option>
            </select>
          </div>
          <button @click="refreshData" class="btn-refresh" :disabled="loading">
            <i class="fas fa-sync-alt" :class="{ 'fa-spin': loading }"></i>
            Yangilash
          </button>
        </div>
      </div>

      <!-- Loading state -->
      <div v-if="loading" class="loading-state">
        <i class="fas fa-spinner fa-spin"></i>
        <p>Analitika ma'lumotlari yuklanmoqda...</p>
      </div>

      <!-- Error state -->
      <div v-else-if="error" class="error-state">
        <i class="fas fa-exclamation-triangle"></i>
        <p>{{ error }}</p>
        <button @click="fetchAnalyticsData" class="btn-retry">Qayta urinish</button>
      </div>

      <!-- Main content -->
      <div v-else>
        <div class="analytics-stats">
          <div class="stat-card">
            <div class="stat-icon users">
              <i class="fas fa-users"></i>
            </div>
            <div class="stat-info">
              <h3>{{ analyticsData.totalUsers?.toLocaleString() || '0' }}</h3>
              <p>Yangi Foydalanuvchilar</p>
              <span class="stat-change" :class="getChangeClass(analyticsData.userGrowth)">
                <i class="fas" :class="analyticsData.userGrowth >= 0 ? 'fa-arrow-up' : 'fa-arrow-down'"></i>
                {{ Math.abs(analyticsData.userGrowth || 0) }}%
              </span>
            </div>
          </div>
          <div class="stat-card">
            <div class="stat-icon channels">
              <i class="fas fa-broadcast-tower"></i>
            </div>
            <div class="stat-info">
              <h3>{{ analyticsData.totalChannels?.toLocaleString() || '0' }}</h3>
              <p>Yangi Kanallar</p>
              <span class="stat-change" :class="getChangeClass(analyticsData.channelGrowth)">
                <i class="fas" :class="analyticsData.channelGrowth >= 0 ? 'fa-arrow-up' : 'fa-arrow-down'"></i>
                {{ Math.abs(analyticsData.channelGrowth || 0) }}%
              </span>
            </div>
          </div>
          <div class="stat-card">
            <div class="stat-icon requests">
              <i class="fas fa-check-circle"></i>
            </div>
            <div class="stat-info">
              <h3>{{ analyticsData.approvedRequests?.toLocaleString() || '0' }}</h3>
              <p>Tasdiqlangan So'rovlar</p>
              <span class="stat-change" :class="getChangeClass(analyticsData.requestGrowth)">
                <i class="fas" :class="analyticsData.requestGrowth >= 0 ? 'fa-arrow-up' : 'fa-arrow-down'"></i>
                {{ Math.abs(analyticsData.requestGrowth || 0) }}%
              </span>
            </div>
          </div>
          <div class="stat-card">
            <div class="stat-icon revenue">
              <i class="fas fa-money-bill-wave"></i>
            </div>
            <div class="stat-info">
              <h3>{{ formatCurrency(analyticsData.revenue) }}</h3>
              <p>Daromad</p>
              <span class="stat-change" :class="getChangeClass(analyticsData.revenueGrowth)">
                <i class="fas" :class="analyticsData.revenueGrowth >= 0 ? 'fa-arrow-up' : 'fa-arrow-down'"></i>
                {{ Math.abs(analyticsData.revenueGrowth || 0) }}%
              </span>
            </div>
          </div>
        </div>

        <div class="charts-grid">
          <div class="chart-card full-width">
            <div class="chart-header">
              <h3>Faollik Trendi</h3>
              <div class="chart-legend">
                <span class="legend-item">
                  <span class="legend-color users"></span>
                  Foydalanuvchilar
                </span>
                <span class="legend-item">
                  <span class="legend-color requests"></span>
                  So'rovlar
                </span>
              </div>
            </div>
            <div class="chart-container">
              <canvas ref="activityChart"></canvas>
            </div>
          </div>
          
          <div class="chart-card">
            <h3>Foydalanuvchi Taqsimoti</h3>
            <div class="chart-container">
              <canvas ref="userDistributionChart"></canvas>
            </div>
          </div>
          
          <div class="chart-card">
            <h3>Kanal Statistikasi</h3>
            <div class="chart-container">
              <canvas ref="channelStatsChart"></canvas>
            </div>
          </div>

          <div class="chart-card full-width">
            <h3>Daromad Oqimi</h3>
            <div class="chart-container">
              <canvas ref="revenueChart"></canvas>
            </div>
          </div>
        </div>

        <div class="reports-section">
          <div class="top-channels">
            <div class="section-header">
              <h3>Eng Faol Kanallar</h3>
              <span class="section-subtitle">So'nggi {{ timeRange }} kun</span>
            </div>
            <div class="channels-list">
              <div v-for="channel in topChannels" :key="channel.channel_id" class="channel-item">
                <div class="channel-rank" :class="getRankClass(channel.rank)">
                  #{{ channel.rank }}
                </div>
                <div class="channel-info">
                  <div class="channel-name">{{ channel.channel_name }}</div>
                  <div class="channel-stats">
                    <span class="stat">
                      <i class="fas fa-user-plus"></i>
                      {{ channel.total_requests }} so'rov
                    </span>
                    <span class="stat">
                      <i class="fas fa-check"></i>
                      {{ channel.approval_rate }}% tasdiq
                    </span>
                  </div>
                </div>
                <div class="channel-score" :class="getScoreClass(channel.score)">
                  {{ channel.score }}
                </div>
              </div>
              <div v-if="topChannels.length === 0" class="empty-channels">
                <i class="fas fa-broadcast-tower"></i>
                <p>Hech qanday kanal topilmadi</p>
              </div>
            </div>
          </div>

          <div class="user-activity">
            <div class="section-header">
              <h3>So'nggi Faollik</h3>
              <button @click="fetchRecentActivity" class="btn-refresh-small">
                <i class="fas fa-sync-alt"></i>
              </button>
            </div>
            <div class="activity-timeline">
              <div v-for="activity in recentActivity" :key="activity.id" class="timeline-item">
                <div class="timeline-marker" :class="activity.type"></div>
                <div class="timeline-content">
                  <div class="activity-message">{{ activity.message }}</div>
                  <div class="activity-time">{{ activity.time }}</div>
                </div>
              </div>
              <div v-if="recentActivity.length === 0" class="empty-activity">
                <i class="fas fa-inbox"></i>
                <p>Hech qanday faollik topilmadi</p>
              </div>
            </div>
          </div>
        </div>

        <div class="export-section">
          <button @click="exportReport" class="btn-export" :disabled="loading">
            <i class="fas fa-download"></i> Hisobotni Yuklab Olish
          </button>
          <span class="export-info">
            So'nggi yangilanish: {{ lastUpdated }}
          </span>
        </div>
      </div>
    </div>
  </AdminLayout>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import { Chart, registerables } from 'chart.js'
import AdminLayout from '@/components/admin/AdminLayout.vue'

Chart.register(...registerables)

const timeRange = ref('30')
const loading = ref(false)
const error = ref('')
const lastUpdated = ref('')

const analyticsData = ref({
  totalUsers: 0,
  totalChannels: 0,
  approvedRequests: 0,
  revenue: 0,
  userGrowth: 0,
  channelGrowth: 0,
  requestGrowth: 0,
  revenueGrowth: 0
})

const topChannels = ref([])
const recentActivity = ref([])

const activityChart = ref(null)
const userDistributionChart = ref(null)
const channelStatsChart = ref(null)
const revenueChart = ref(null)

onMounted(async () => {
  await fetchAnalyticsData()
})

const fetchAnalyticsData = async () => {
  loading.value = true
  error.value = ''
  try {
    const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:1234'
    
    // Analytics ma'lumotlarini olish
    const analyticsResponse = await fetch(`${API_URL}/analytics?days=${timeRange.value}`)
    if (!analyticsResponse.ok) throw new Error('Analitika ma\'lumotlarini olishda xato')
    
    const data = await analyticsResponse.json()
    
    // Sizning API strukturaingizga moslashtirish
    analyticsData.value = {
      totalUsers: data.analytics?.totalUsers || 0,
      totalChannels: data.analytics?.totalChannels || 0,
      approvedRequests: data.analytics?.approvedRequests || 0,
      revenue: data.analytics?.revenue || 0,
      userGrowth: data.analytics?.userGrowth || 0,
      channelGrowth: data.analytics?.channelGrowth || 0,
      requestGrowth: data.analytics?.requestGrowth || 0,
      revenueGrowth: data.analytics?.revenueGrowth || 0
    }

    topChannels.value = data.topChannels || []
    
    // Chartlarni yangilash
    createCharts()
    
    lastUpdated.value = new Date().toLocaleTimeString('uz-UZ')
    
  } catch (err) {
    console.error('Analitika ma\'lumotlarini yuklashda xato:', err)
    error.value = err.message || 'Ma\'lumotlarni yuklab bo\'lmadi'
    
    // Fallback ma'lumotlar
    analyticsData.value = {
      totalUsers: 245,
      totalChannels: 89,
      approvedRequests: 1250,
      revenue: 625000,
      userGrowth: 12.5,
      channelGrowth: 8.3,
      requestGrowth: 25.7,
      revenueGrowth: 18.2
    }

    topChannels.value = [
      {
        rank: 1,
        channel_id: 1,
        channel_name: "Asosiy Kanal",
        total_requests: 450,
        approval_rate: 95,
        score: 98
      },
      {
        rank: 2,
        channel_id: 2,
        channel_name: "Yangi Kanal", 
        total_requests: 320,
        approval_rate: 88,
        score: 92
      },
      {
        rank: 3,
        channel_id: 3,
        channel_name: "Test Kanal",
        total_requests: 280,
        approval_rate: 82,
        score: 85
      }
    ]

    recentActivity.value = [
      { id: 1, type: 'user', message: 'Yangi foydalanuvchi ro\'yxatdan o\'tdi', time: '5 daqiqa oldin' },
      { id: 2, type: 'channel', message: 'Kanal yangi so\'rov qabul qildi', time: '12 daqiqa oldin' },
      { id: 3, type: 'approval', message: '50 ta so\'rov avtomatik tasdiqlandi', time: '1 soat oldin' },
      { id: 4, type: 'channel', message: 'Yangi kanal qo\'shildi', time: '2 soat oldin' },
      { id: 5, type: 'payment', message: 'To\'lov muvaffaqiyatli amalga oshirildi', time: '3 soat oldin' }
    ]
    
    createCharts()
    
  } finally {
    loading.value = false
  }
}

const refreshData = () => {
  fetchAnalyticsData()
}

const fetchRecentActivity = async () => {
  // Bu yerda so'nggi faollikni yangilash logikasini qo'shishingiz kerak
  // Hozircha simulyatsiya
  await new Promise(resolve => setTimeout(resolve, 1000))
  lastUpdated.value = new Date().toLocaleTimeString('uz-UZ')
}

const createCharts = () => {
  // Faollik grafigi
  if (activityChart.value) {
    new Chart(activityChart.value, {
      type: 'line',
      data: {
        labels: ['1', '2', '3', '4', '5', '6', '7', '8', '9', '10', '11', '12', '13', '14', '15'],
        datasets: [
          {
            label: 'Foydalanuvchilar',
            data: [65, 59, 80, 81, 56, 55, 40, 45, 60, 70, 75, 80, 85, 90, 95],
            borderColor: '#667eea',
            backgroundColor: 'rgba(102, 126, 234, 0.1)',
            tension: 0.4,
            fill: true
          },
          {
            label: 'So\'rovlar',
            data: [28, 48, 40, 19, 86, 27, 90, 45, 60, 75, 80, 85, 70, 65, 80],
            borderColor: '#f093fb',
            backgroundColor: 'rgba(240, 147, 251, 0.1)',
            tension: 0.4,
            fill: true
          }
        ]
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
          legend: {
            position: 'top',
          }
        }
      }
    })
  }

  // Foydalanuvchi taqsimoti
  if (userDistributionChart.value) {
    new Chart(userDistributionChart.value, {
      type: 'doughnut',
      data: {
        labels: ['Aktiv', 'Noaktiv', 'Yangi'],
        datasets: [{
          data: [70, 20, 10],
          backgroundColor: ['#10B981', '#EF4444', '#F59E0B'],
          borderWidth: 2,
          borderColor: '#fff'
        }]
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
          legend: {
            position: 'bottom'
          }
        }
      }
    })
  }

  // Kanal statistikasi
  if (channelStatsChart.value) {
    new Chart(channelStatsChart.value, {
      type: 'bar',
      data: {
        labels: ['Avto Tasdiq', 'Qo\'lda', 'Aralash'],
        datasets: [{
          label: 'Kanallar Soni',
          data: [45, 25, 19],
          backgroundColor: ['#667eea', '#f093fb', '#4fd1c7']
        }]
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
          legend: {
            display: false
          }
        }
      }
    })
  }

  // Daromad grafigi
  if (revenueChart.value) {
    new Chart(revenueChart.value, {
      type: 'line',
      data: {
        labels: ['Yan', 'Fev', 'Mar', 'Apr', 'May', 'Iyn', 'Iyl', 'Avg', 'Sen', 'Okt', 'Noy', 'Dek'],
        datasets: [{
          label: 'Daromad (ming so\'m)',
          data: [120, 190, 300, 500, 200, 300, 450, 600, 550, 700, 800, 900],
          borderColor: '#10B981',
          backgroundColor: 'rgba(16, 185, 129, 0.1)',
          tension: 0.4,
          fill: true
        }]
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
          legend: {
            position: 'top'
          }
        }
      }
    })
  }
}

const getChangeClass = (change) => {
  return change >= 0 ? 'positive' : 'negative'
}

const getRankClass = (rank) => {
  if (rank === 1) return 'rank-1'
  if (rank === 2) return 'rank-2'
  if (rank === 3) return 'rank-3'
  return 'rank-other'
}

const getScoreClass = (score) => {
  if (score >= 90) return 'score-high'
  if (score >= 80) return 'score-medium'
  return 'score-low'
}

const formatCurrency = (amount) => {
  return new Intl.NumberFormat('uz-UZ').format(amount) + ' so\'m'
}

const exportReport = () => {
  const data = {
    analytics: analyticsData.value,
    topChannels: topChannels.value,
    exportDate: new Date().toLocaleDateString('uz-UZ'),
    timeRange: `${timeRange.value} kun`
  }
  
  const blob = new Blob([JSON.stringify(data, null, 2)], { type: 'application/json' })
  const url = URL.createObjectURL(blob)
  const a = document.createElement('a')
  a.href = url
  a.download = `analytics-report-${new Date().toISOString().split('T')[0]}.json`
  document.body.appendChild(a)
  a.click()
  document.body.removeChild(a)
  URL.revokeObjectURL(url)
}
</script>

<style scoped>
/* Existing styles... */

.header-controls {
  display: flex;
  gap: 1rem;
  align-items: center;
}

.date-filter {
  display: flex;
  align-items: center;
  gap: 0.5rem;
}

.date-filter label {
  color: #718096;
  font-size: 0.875rem;
}

.btn-refresh {
  background: #667eea;
  color: white;
  padding: 0.5rem 1rem;
  border: none;
  border-radius: 5px;
  cursor: pointer;
  display: flex;
  align-items: center;
  gap: 0.5rem;
}

.loading-state, .error-state {
  text-align: center;
  padding: 3rem;
  background: white;
  border-radius: 10px;
  box-shadow: 0 2px 10px rgba(0,0,0,0.1);
}

.loading-state i, .error-state i {
  font-size: 3rem;
  margin-bottom: 1rem;
}

.error-state {
  color: #e53e3e;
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

.chart-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 1rem;
}

.chart-legend {
  display: flex;
  gap: 1rem;
  font-size: 0.875rem;
}

.legend-item {
  display: flex;
  align-items: center;
  gap: 0.5rem;
}

.legend-color {
  width: 12px;
  height: 12px;
  border-radius: 2px;
}

.legend-color.users {
  background: #667eea;
}

.legend-color.requests {
  background: #f093fb;
}

.section-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 1rem;
}

.section-subtitle {
  color: #718096;
  font-size: 0.875rem;
}

.btn-refresh-small {
  background: none;
  border: none;
  color: #667eea;
  cursor: pointer;
  padding: 0.5rem;
}

.rank-1 {
  background: linear-gradient(135deg, #f6e05e, #d69e2e);
}

.rank-2 {
  background: linear-gradient(135deg, #e2e8f0, #a0aec0);
}

.rank-3 {
  background: linear-gradient(135deg, #ed8936, #c05621);
}

.rank-other {
  background: #667eea;
}

.score-high {
  background: #10b981;
  color: white;
}

.score-medium {
  background: #f59e0b;
  color: white;
}

.score-low {
  background: #ef4444;
  color: white;
}

.empty-channels, .empty-activity {
  text-align: center;
  padding: 2rem;
  color: #718096;
}

.empty-channels i, .empty-activity i {
  font-size: 2rem;
  margin-bottom: 1rem;
}

.timeline-marker.user { background: #667eea; }
.timeline-marker.channel { background: #f093fb; }
.timeline-marker.approval { background: #10b981; }
.timeline-marker.payment { background: #f59e0b; }

.export-info {
  color: #718096;
  font-size: 0.875rem;
  margin-left: 1rem;
}
</style>