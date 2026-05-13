<template>
  <div class="container">
    <header class="header">
      <div class="header-content">
        <h1>🌿 温室环境监控系统</h1>
        <button class="refresh-btn" @click="fetchData" :disabled="loading">
          {{ loading ? '刷新中...' : '🔄 刷新数据' }}
        </button>
      </div>
      <div v-if="error" class="error-message">{{ error }}</div>
    </header>

    <div v-if="loading" class="loading">
      加载中...
    </div>

    <div v-else>
      <div class="dashboard-grid">
        <div class="card">
          <div class="card-header">
            <span class="card-title">温度</span>
            <div class="card-icon temperature-icon">🌡️</div>
          </div>
          <div class="card-value">{{ formatValue(sensorData.temperature?.value) }}</div>
          <span class="card-unit">°C</span>
          <div class="card-info">
            传感器: {{ sensorData.temperature?.sensor_id || '--' }}<br>
            更新时间: {{ formatTime(sensorData.temperature?.timestamp) }}
          </div>
        </div>

        <div class="card">
          <div class="card-header">
            <span class="card-title">湿度</span>
            <div class="card-icon humidity-icon">💧</div>
          </div>
          <div class="card-value">{{ formatValue(sensorData.humidity?.value) }}</div>
          <span class="card-unit">%</span>
          <div class="card-info">
            传感器: {{ sensorData.humidity?.sensor_id || '--' }}<br>
            更新时间: {{ formatTime(sensorData.humidity?.timestamp) }}
          </div>
        </div>

        <div class="card">
          <div class="card-header">
            <span class="card-title">光照强度</span>
            <div class="card-icon light-icon">☀️</div>
          </div>
          <div class="card-value">{{ formatValue(sensorData.light?.value) }}</div>
          <span class="card-unit">Lux</span>
          <div class="card-info">
            传感器: {{ sensorData.light?.sensor_id || '--' }}<br>
            更新时间: {{ formatTime(sensorData.light?.timestamp) }}
          </div>
        </div>
      </div>

      <div class="history-section">
        <div class="history-header">
          <h2>📊 历史数据分析</h2>
          <div class="time-range-selector">
            <select v-model="selectedTimeRange" @change="fetchHistoryData" class="select-input">
              <option value="24h">最近 24 小时</option>
              <option value="7d">最近 7 天</option>
              <option value="30d">最近 30 天</option>
            </select>
            <select v-model="selectedDataType" @change="fetchHistoryData" class="select-input">
              <option value="all">全部数据</option>
              <option value="temperature">温度</option>
              <option value="humidity">湿度</option>
              <option value="light">光照强度</option>
            </select>
          </div>
        </div>
        
        <div v-if="historyLoading" class="loading-small">
          加载历史数据中...
        </div>
        
        <div v-else class="charts-grid">
          <div v-if="selectedDataType === 'all' || selectedDataType === 'temperature'" class="chart-card">
            <h3>温度变化趋势</h3>
            <div class="chart-container">
              <Line v-if="temperatureChartData" :data="temperatureChartData" :options="chartOptions" />
            </div>
          </div>
          
          <div v-if="selectedDataType === 'all' || selectedDataType === 'humidity'" class="chart-card">
            <h3>湿度变化趋势</h3>
            <div class="chart-container">
              <Line v-if="humidityChartData" :data="humidityChartData" :options="chartOptions" />
            </div>
          </div>
          
          <div v-if="selectedDataType === 'all' || selectedDataType === 'light'" class="chart-card">
            <h3>光照强度变化趋势</h3>
            <div class="chart-container">
              <Line v-if="lightChartData" :data="lightChartData" :options="chartOptions" />
            </div>
          </div>
        </div>
        
        <div class="data-summary">
          <div class="summary-item">
            <span class="summary-label">数据点数:</span>
            <span class="summary-value">{{ historyData.count || 0 }}</span>
          </div>
          <div class="summary-item">
            <span class="summary-label">时间范围:</span>
            <span class="summary-value">{{ getTimeRangeLabel(selectedTimeRange) }}</span>
          </div>
        </div>
      </div>

      <div class="device-section">
        <h2>📡 设备状态</h2>
        <div class="device-list">
          <div v-for="gateway in gateways" :key="gateway.gateway_id" class="device-item gateway-item">
            <div class="device-status" :class="gateway.is_online ? 'status-online' : 'status-offline'"></div>
            <div class="device-info">
              <div class="device-name">LoRa 网关</div>
              <div class="device-id">{{ gateway.gateway_id }}</div>
            </div>
            <div class="device-detail">
              <div>{{ gateway.is_online ? '在线' : '离线' }}</div>
              <div>传感器: {{ gateway.sensors_count }}</div>
              <div>最后: {{ formatTime(gateway.last_seen) }}</div>
            </div>
          </div>

          <div v-for="sensor in sensors" :key="sensor.id" class="device-item">
            <div class="device-status status-online"></div>
            <div class="device-info">
              <div class="device-name">{{ sensor.name }}</div>
              <div class="device-id">{{ sensor.id }}</div>
            </div>
            <div class="device-detail">
              <div>{{ getSensorTypeName(sensor.type) }}</div>
              <div>在线</div>
            </div>
          </div>
        </div>
      </div>

      <div class="config-section">
        <h2>⚙️ 网关配置</h2>
        <div class="config-form">
          <div class="form-group">
            <label>传感器上报间隔</label>
            <select v-model="configForm.sensor_interval" class="select-input" :disabled="configLoading">
              <option :value="60">1 分钟</option>
              <option :value="300">5 分钟</option>
              <option :value="600">10 分钟</option>
              <option :value="1800">30 分钟</option>
              <option :value="3600">1 小时</option>
            </select>
            <span class="form-hint">传感器数据上报频率</span>
          </div>
          
          <div class="form-group">
            <label>网关心跳间隔</label>
            <select v-model="configForm.report_interval" class="select-input" :disabled="configLoading">
              <option :value="30">30 秒</option>
              <option :value="60">1 分钟</option>
              <option :value="300">5 分钟</option>
              <option :value="600">10 分钟</option>
            </select>
            <span class="form-hint">网关状态上报频率</span>
          </div>
          
          <div class="form-actions">
            <button class="save-btn" @click="saveGatewayConfig" :disabled="configLoading">
              {{ configLoading ? '保存中...' : '💾 保存配置' }}
            </button>
          </div>
        </div>
        
        <div v-if="configMessage" class="config-message" :class="configMessageType">
          {{ configMessage }}
        </div>
        
        <div class="current-config">
          <h4>当前配置</h4>
          <div class="config-info">
            <div class="config-item">
              <span class="config-label">传感器上报间隔:</span>
              <span class="config-value">{{ formatInterval(gatewayConfig.sensor_interval) }}</span>
            </div>
            <div class="config-item">
              <span class="config-label">网关心跳间隔:</span>
              <span class="config-value">{{ formatInterval(gatewayConfig.report_interval) }}</span>
            </div>
            <div class="config-item">
              <span class="config-label">最后更新:</span>
              <span class="config-value">{{ formatTime(gatewayConfig.updated_at) }}</span>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted, computed } from 'vue'
import axios from 'axios'
import { Line } from 'vue-chartjs'
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  Title,
  Tooltip,
  Legend,
  Filler
} from 'chart.js'

ChartJS.register(
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  Title,
  Tooltip,
  Legend,
  Filler
)

const loading = ref(true)
const historyLoading = ref(true)
const error = ref(null)
const sensorData = ref({
  temperature: { value: null, sensor_id: null, timestamp: null },
  humidity: { value: null, sensor_id: null, timestamp: null },
  light: { value: null, sensor_id: null, timestamp: null }
})
const gateways = ref([])
const historyData = ref({ data: [], aggregated: {}, count: 0 })

const selectedTimeRange = ref('24h')
const selectedDataType = ref('all')

const gatewayConfig = ref({
  gateway_id: 'lora-gateway-001',
  report_interval: 60,
  sensor_interval: 60,
  updated_at: null
})

const configForm = ref({
  report_interval: 60,
  sensor_interval: 60
})

const configLoading = ref(false)
const configMessage = ref('')
const configMessageType = ref('success')

let refreshInterval = null

const sensors = [
  { id: 'sensor-001', type: 'temperature', name: '温度传感器 1' },
  { id: 'sensor-002', type: 'temperature', name: '温度传感器 2' },
  { id: 'sensor-003', type: 'humidity', name: '湿度传感器 1' },
  { id: 'sensor-004', type: 'humidity', name: '湿度传感器 2' },
  { id: 'sensor-005', type: 'light', name: '光照传感器 1' },
]

const getSensorTypeName = (type) => {
  const types = {
    temperature: '温度',
    humidity: '湿度',
    light: '光照'
  }
  return types[type] || type
}

const formatValue = (value) => {
  if (value === null || value === undefined || value === '--') {
    return '--'
  }
  return Number(value).toFixed(1)
}

const formatTime = (timestamp) => {
  if (!timestamp) return '--'
  try {
    const date = new Date(timestamp)
    if (isNaN(date.getTime())) return '--'
    return date.toLocaleString('zh-CN', {
      hour: '2-digit',
      minute: '2-digit',
      second: '2-digit'
    })
  } catch {
    return '--'
  }
}

const formatInterval = (seconds) => {
  if (!seconds) return '--'
  if (seconds < 60) return `${seconds} 秒`
  if (seconds < 3600) return `${Math.floor(seconds / 60)} 分钟`
  return `${Math.floor(seconds / 3600)} 小时`
}

const getTimeRangeLabel = (range) => {
  const labels = {
    '24h': '最近 24 小时',
    '7d': '最近 7 天',
    '30d': '最近 30 天'
  }
  return labels[range] || range
}

const chartOptions = {
  responsive: true,
  maintainAspectRatio: false,
  plugins: {
    legend: {
      display: false
    },
    tooltip: {
      mode: 'index',
      intersect: false
    }
  },
  scales: {
    x: {
      display: true,
      grid: {
        display: false
      }
    },
    y: {
      display: true,
      grid: {
        color: 'rgba(0, 0, 0, 0.05)'
      }
    }
  },
  elements: {
    point: {
      radius: 2,
      hoverRadius: 4
    },
    line: {
      tension: 0.4
    }
  }
}

const processChartData = (data, label, color) => {
  if (!data || data.length === 0) return null
  
  const labels = data.map(d => {
    const date = new Date(d.timestamp)
    return date.toLocaleString('zh-CN', {
      month: '2-digit',
      day: '2-digit',
      hour: '2-digit',
      minute: '2-digit'
    })
  })
  
  const values = data.map(d => d.value)
  
  return {
    labels,
    datasets: [
      {
        label,
        data: values,
        borderColor: color,
        backgroundColor: color.replace(')', ', 0.1)').replace('rgb', 'rgba'),
        fill: true,
        borderWidth: 2
      }
    ]
  }
}

const temperatureChartData = computed(() => {
  if (historyData.value.aggregated?.temperature) {
    return processChartData(
      historyData.value.aggregated.temperature,
      '温度 (°C)',
      'rgb(255, 99, 132)'
    )
  }
  return null
})

const humidityChartData = computed(() => {
  if (historyData.value.aggregated?.humidity) {
    return processChartData(
      historyData.value.aggregated.humidity,
      '湿度 (%)',
      'rgb(54, 162, 235)'
    )
  }
  return null
})

const lightChartData = computed(() => {
  if (historyData.value.aggregated?.light) {
    return processChartData(
      historyData.value.aggregated.light,
      '光照强度 (Lux)',
      'rgb(255, 206, 86)'
    )
  }
  return null
})

const fetchData = async () => {
  loading.value = true
  error.value = null
  
  try {
    console.log('正在获取传感器数据...')
    const sensorRes = await axios.get('/api/v1/sensor/latest', { timeout: 5000 })
    console.log('传感器数据:', sensorRes.data)
    sensorData.value = sensorRes.data
  } catch (err) {
    console.error('获取传感器数据失败:', err)
    error.value = '获取传感器数据失败，请检查后端服务'
  }
  
  try {
    console.log('正在获取网关状态...')
    const gatewayRes = await axios.get('/api/v1/gateway/status', { timeout: 5000 })
    console.log('网关状态:', gatewayRes.data)
    gateways.value = gatewayRes.data
  } catch (err) {
    console.error('获取网关状态失败:', err)
    error.value = error.value || '获取网关状态失败，请检查后端服务'
  }
  
  await fetchHistoryData()
  await fetchGatewayConfig()
  
  loading.value = false
}

const fetchHistoryData = async () => {
  historyLoading.value = true
  try {
    const params = {
      time_range: selectedTimeRange.value
    }
    
    if (selectedDataType.value !== 'all') {
      params.data_type = selectedDataType.value
    }
    
    const res = await axios.get('/api/v1/sensor/history', { params, timeout: 10000 })
    historyData.value = res.data
    console.log('历史数据:', res.data)
  } catch (err) {
    console.error('获取历史数据失败:', err)
  } finally {
    historyLoading.value = false
  }
}

const fetchGatewayConfig = async () => {
  try {
    const res = await axios.get('/api/v1/gateway/config', { timeout: 5000 })
    gatewayConfig.value = res.data
    configForm.value.report_interval = res.data.report_interval
    configForm.value.sensor_interval = res.data.sensor_interval
  } catch (err) {
    console.error('获取网关配置失败:', err)
  }
}

const saveGatewayConfig = async () => {
  configLoading.value = true
  configMessage.value = ''
  
  try {
    const res = await axios.post('/api/v1/gateway/config', {
      gateway_id: 'lora-gateway-001',
      report_interval: configForm.value.report_interval,
      sensor_interval: configForm.value.sensor_interval
    }, { timeout: 5000 })
    
    gatewayConfig.value = res.data.config
    configMessage.value = '✅ 网关配置保存成功！传感器将在10秒内应用新配置'
    configMessageType.value = 'success'
  } catch (err) {
    console.error('保存网关配置失败:', err)
    configMessage.value = '❌ 保存失败，请重试'
    configMessageType.value = 'error'
  } finally {
    configLoading.value = false
    setTimeout(() => {
      configMessage.value = ''
    }, 5000)
  }
}

onMounted(() => {
  console.log('组件已挂载，开始获取数据...')
  fetchData()
  refreshInterval = setInterval(fetchData, 30000)
})

onUnmounted(() => {
  if (refreshInterval) {
    clearInterval(refreshInterval)
  }
})
</script>

<style scoped>
.history-section {
  background: rgba(255, 255, 255, 0.95);
  border-radius: 15px;
  padding: 25px;
  margin-bottom: 30px;
  box-shadow: 0 4px 15px rgba(0, 0, 0, 0.1);
}

.history-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 20px;
  padding-bottom: 15px;
  border-bottom: 2px solid #eee;
  flex-wrap: wrap;
  gap: 15px;
}

.history-header h2 {
  color: #333;
  font-size: 22px;
  margin: 0;
}

.time-range-selector {
  display: flex;
  gap: 10px;
  flex-wrap: wrap;
}

.select-input {
  padding: 8px 16px;
  border: 2px solid #e0e0e0;
  border-radius: 8px;
  background: white;
  font-size: 14px;
  cursor: pointer;
  transition: border-color 0.3s;
}

.select-input:hover {
  border-color: #6c5ce7;
}

.select-input:focus {
  outline: none;
  border-color: #6c5ce7;
}

.charts-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(350px, 1fr));
  gap: 20px;
  margin-bottom: 20px;
}

.chart-card {
  background: #f8f9fa;
  border-radius: 10px;
  padding: 20px;
}

.chart-card h3 {
  color: #555;
  font-size: 16px;
  margin-bottom: 15px;
  font-weight: 600;
}

.chart-container {
  height: 250px;
  width: 100%;
}

.loading-small {
  text-align: center;
  padding: 40px;
  color: #666;
  font-size: 16px;
}

.data-summary {
  display: flex;
  gap: 30px;
  padding: 15px 20px;
  background: linear-gradient(135deg, #6c5ce7, #a29bfe);
  border-radius: 10px;
  color: white;
}

.summary-item {
  display: flex;
  align-items: center;
  gap: 10px;
}

.summary-label {
  font-size: 14px;
  opacity: 0.9;
}

.summary-value {
  font-size: 18px;
  font-weight: 600;
}

.config-section {
  background: rgba(255, 255, 255, 0.95);
  border-radius: 15px;
  padding: 25px;
  margin-bottom: 30px;
  box-shadow: 0 4px 15px rgba(0, 0, 0, 0.1);
}

.config-section h2 {
  color: #333;
  font-size: 22px;
  margin-bottom: 20px;
  padding-bottom: 15px;
  border-bottom: 2px solid #eee;
}

.config-form {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
  gap: 20px;
  margin-bottom: 20px;
}

.form-group {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.form-group label {
  font-weight: 600;
  color: #555;
  font-size: 14px;
}

.form-hint {
  font-size: 12px;
  color: #999;
}

.form-actions {
  display: flex;
  align-items: flex-end;
}

.save-btn {
  background: linear-gradient(135deg, #6c5ce7, #a29bfe);
  color: white;
  border: none;
  padding: 12px 24px;
  border-radius: 8px;
  cursor: pointer;
  font-size: 14px;
  font-weight: 600;
  transition: transform 0.2s, box-shadow 0.2s;
}

.save-btn:hover:not(:disabled) {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(108, 92, 231, 0.3);
}

.save-btn:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

.config-message {
  padding: 12px 20px;
  border-radius: 8px;
  margin-bottom: 20px;
  font-size: 14px;
  font-weight: 500;
}

.config-message.success {
  background: #d4edda;
  color: #155724;
  border: 1px solid #c3e6cb;
}

.config-message.error {
  background: #f8d7da;
  color: #721c24;
  border: 1px solid #f5c6cb;
}

.current-config {
  background: #f8f9fa;
  border-radius: 10px;
  padding: 20px;
}

.current-config h4 {
  color: #555;
  font-size: 16px;
  margin-bottom: 15px;
  font-weight: 600;
}

.config-info {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 15px;
}

.config-item {
  display: flex;
  flex-direction: column;
  gap: 5px;
}

.config-label {
  font-size: 13px;
  color: #888;
}

.config-value {
  font-size: 15px;
  font-weight: 600;
  color: #333;
}

@media (max-width: 768px) {
  .history-header {
    flex-direction: column;
    align-items: flex-start;
  }
  
  .time-range-selector {
    width: 100%;
    justify-content: center;
  }
  
  .charts-grid {
    grid-template-columns: 1fr;
  }
  
  .data-summary {
    flex-direction: column;
    gap: 10px;
  }
  
  .config-form {
    grid-template-columns: 1fr;
  }
  
  .form-actions {
    justify-content: center;
  }
  
  .config-info {
    grid-template-columns: 1fr;
  }
}
</style>
