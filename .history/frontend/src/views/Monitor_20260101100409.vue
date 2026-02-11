<template>
  <div class="monitor-container">
    <el-card class="filter-card glass-card">
      <template #header>
        <div class="card-header">
          <el-icon class="header-icon"><Filter /></el-icon>
          <span>期权筛选</span>
        </div>
      </template>
      
      <el-form :model="filterForm" label-width="120px">
        <el-form-item label="股票代码">
          <el-select
            v-model="filterForm.symbols"
            multiple
            filterable
            allow-create
            placeholder="输入或选择股票代码"
            style="width: 100%"
          >
            <el-option
              v-for="stock in stocks"
              :key="stock.symbol"
              :label="stock.symbol"
              :value="stock.symbol"
            />
          </el-select>
        </el-form-item>
        
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="DTE 范围">
              <el-input-number v-model="filterForm.min_dte" :min="0" :max="365" />
              -
              <el-input-number v-model="filterForm.max_dte" :min="0" :max="365" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="最小成交量">
              <el-input-number v-model="filterForm.min_volume" :min="0" />
            </el-form-item>
          </el-col>
        </el-row>
        
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="最小持仓量">
              <el-input-number v-model="filterForm.min_open_interest" :min="0" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="IV 范围">
              <el-input-number v-model="filterForm.min_iv" :min="0" :max="2" :step="0.1" />
              -
              <el-input-number v-model="filterForm.max_iv" :min="0" :max="2" :step="0.1" />
            </el-form-item>
          </el-col>
        </el-row>
        
        <el-form-item>
          <el-button type="primary" @click="handleScan" :loading="loading" class="scan-button">
            <el-icon><Search /></el-icon>
            <span>开始扫描</span>
          </el-button>
          <el-button @click="handleReset" class="reset-button">
            <el-icon><RefreshLeft /></el-icon>
            <span>重置</span>
          </el-button>
        </el-form-item>
      </el-form>
    </el-card>
    
    <el-card class="result-card glass-card" style="margin-top: 20px">
      <template #header>
        <div class="card-header">
          <el-icon class="header-icon"><DataAnalysis /></el-icon>
          <span>扫描结果</span>
          <el-tag class="result-count" effect="dark">{{ candidates.length }}</el-tag>
        </div>
      </template>
      
      <!-- 按到期日分组的 Tab -->
      <el-tabs v-model="activeExpiryDate" type="card" class="expiry-tabs" v-if="expiryDates.length > 0">
        <el-tab-pane 
          v-for="date in expiryDates" 
          :key="date" 
          :label="formatExpiryDateLabel(date)" 
          :name="date"
        >
          <template #label>
            <div class="tab-label">
              <span class="date-text">{{ formatExpiryDateLabel(date) }}</span>
              <el-badge :value="getOptionCountByDate(date)" class="date-badge" />
            </div>
          </template>
          
          <el-table :data="getOptionsByDate(date)" stripe class="glass-table">
            <el-table-column prop="symbol" label="期权代码" width="180" />
            <el-table-column prop="underlying_symbol" label="标的" width="100" />
            <el-table-column prop="strike_price" label="行权价" width="100">
              <template #default="{ row }">
                <span class="price-text">${{ row.strike_price }}</span>
              </template>
            </el-table-column>
            <el-table-column prop="last_price" label="最新价" width="100">
              <template #default="{ row }">
                <span class="price-text">${{ row.last_price }}</span>
              </template>
            </el-table-column>
            <el-table-column prop="dte" label="DTE" width="80">
              <template #default="{ row }">
                <el-tag size="small" :type="getDteType(row.dte)">{{ row.dte }}天</el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="implied_volatility" label="IV" width="100">
              <template #default="{ row }">
                <span class="iv-text">{{ (parseFloat(row.implied_volatility) * 100)?.toFixed(2) }}%</span>
              </template>
            </el-table-column>
            <el-table-column prop="historical_volatility" label="历史波动率" width="120">
              <template #default="{ row }">
                <span class="iv-text">{{ (parseFloat(row.historical_volatility) * 100)?.toFixed(2) }}%</span>
              </template>
            </el-table-column>
            <el-table-column prop="volume" label="成交量" width="100">
              <template #default="{ row }">
                <span class="volume-text">{{ formatNumber(row.volume) }}</span>
              </template>
            </el-table-column>
            <el-table-column prop="open_interest" label="持仓量" width="100">
              <template #default="{ row }">
                <span class="volume-text">{{ formatNumber(row.open_interest) }}</span>
              </template>
            </el-table-column>
            <el-table-column prop="score" label="评分" width="120">
              <template #default="{ row }">
                <div class="score-cell">
                  <el-progress 
                    :percentage="row.score" 
                    :color="getScoreColor(row.score)"
                    :stroke-width="8"
                  />
                  <span class="score-value">{{ row.score?.toFixed(0) }}</span>
                </div>
              </template>
            </el-table-column>
            <el-table-column prop="trigger_reason" label="触发原因" min-width="150">
              <template #default="{ row }">
                <el-tag :type="getTriggerType(row.trigger_reason)" effect="light">
                  {{ formatTriggerReason(row.trigger_reason) }}
                </el-tag>
              </template>
            </el-table-column>
          </el-table>
        </el-tab-pane>
      </el-tabs>
      
      <!-- 如果没有数据，显示空状态 -->
      <el-empty v-else description="暂无扫描结果" :image-size="120" />
    </el-card>
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import { ElMessage } from 'element-plus'
import { scanOptions } from '@/api/option'
import { getStocks } from '@/api/stock'

const loading = ref(false)
const stocks = ref([])
const candidates = ref([])
const activeExpiryDate = ref('')

const filterForm = ref({
  symbols: ['AAPL', 'TSLA'],
  min_dte: 45,
  max_dte: 75,
  min_volume: 100,
  min_open_interest: 500,
  min_iv: 0.0,
  max_iv: 2.0,
  option_type: 'Call'
})

// 计算所有唯一的到期日
const expiryDates = computed(() => {
  const dates = [...new Set(candidates.value.map(c => c.expiry_date))]
  return dates.sort()
})

// 根据到期日获取期权列表
const getOptionsByDate = (date) => {
  return candidates.value.filter(c => c.expiry_date === date)
}

// 获取指定日期的期权数量
const getOptionCountByDate = (date) => {
  return getOptionsByDate(date).length
}

// 格式化到期日显示 (YYMMDD -> YYYY-MM-DD)
const formatExpiryDateLabel = (dateStr) => {
  if (!dateStr || dateStr.length !== 8) return dateStr
  
  const year = dateStr.substring(0, 4)
  const month = dateStr.substring(4, 6)
  const day = dateStr.substring(6, 8)
  
  // 计算 DTE
  const expiryDate = new Date(`${year}-${month}-${day}`)
  const today = new Date()
  const dte = Math.ceil((expiryDate - today) / (1000 * 60 * 60 * 24))
  
  return `${year}-${month}-${day} (${dte}天)`
}

const handleScan = async () => {
  if (!filterForm.value.symbols.length) {
    ElMessage.warning('请选择至少一个股票代码')
    return
  }
  
  loading.value = true
  try {
    const res = await scanOptions(filterForm.value)
    candidates.value = res.candidates || []
    
    // 自动选择第一个到期日
    if (expiryDates.value.length > 0) {
      activeExpiryDate.value = expiryDates.value[0]
    }
    
    ElMessage.success(`扫描完成，找到 ${res.count} 个候选期权`)
  } catch (error) {
    console.error(error)
  } finally {
    loading.value = false
  }
}

const handleReset = () => {
  filterForm.value = {
    symbols: [],
    min_dte: 45,
    max_dte: 75,
    min_volume: 100,
    min_open_interest: 500,
    min_iv: 0.0,
    max_iv: 2.0,
    option_type: 'Call'
  }
  candidates.value = []
  activeExpiryDate.value = ''
}

const getScoreColor = (score) => {
  if (score >= 80) return '#67C23A'
  if (score >= 60) return '#E6A23C'
  return '#909399'
}

const getDteType = (dte) => {
  if (dte >= 60) return 'success'
  if (dte >= 45) return 'warning'
  return 'info'
}

const getTriggerType = (reason) => {
  const typeMap = {
    'single_day_drop': 'danger',
    'three_day_drop': 'warning',
    'below_ema_20': 'info',
    'below_ema_30': 'info'
  }
  return typeMap[reason] || 'info'
}

const formatTriggerReason = (reason) => {
  const reasonMap = {
    'single_day_drop': '单日大跌',
    'three_day_drop': '三日累跌',
    'below_ema_20': '跌破EMA20',
    'below_ema_30': '跌破EMA30'
  }
  return reasonMap[reason] || reason
}

const formatNumber = (num) => {
  if (!num) return '0'
  return num.toLocaleString()
}

onMounted(async () => {
  try {
    const res = await getStocks()
    stocks.value = res
  } catch (error) {
    console.error(error)
  }
})
</script>

<style scoped>
.monitor-container {
  max-width: 1600px;
  margin: 0 auto;
  animation: fadeIn 0.5s ease;
}

@keyframes fadeIn {
  from {
    opacity: 0;
    transform: translateY(20px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

.glass-card {
  animation: slideUp 0.6s cubic-bezier(0.4, 0, 0.2, 1);
}

@keyframes slideUp {
  from {
    opacity: 0;
    transform: translateY(30px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

.card-header {
  display: flex;
  align-items: center;
  gap: 10px;
  font-weight: 600;
  font-size: 16px;
  color: #2d3748;
}

.header-icon {
  font-size: 20px;
  color: #667eea;
}

.result-count {
  margin-left: auto;
  background: rgba(102, 126, 234, 0.15) !important;
  border: 1px solid rgba(102, 126, 234, 0.3);
  backdrop-filter: blur(10px);
  font-weight: 600;
  padding: 4px 12px;
  border-radius: 20px;
  color: #667eea !important;
}

.scan-button {
  min-width: 140px;
  height: 42px;
  font-size: 15px;
  font-weight: 600;
  border-radius: 12px;
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
}

.scan-button:hover {
  transform: translateY(-2px) scale(1.02);
}

.scan-button:active {
  transform: translateY(0) scale(0.98);
}

.reset-button {
  background: rgba(255, 255, 255, 0.7) !important;
  backdrop-filter: blur(10px);
  border: 1px solid rgba(100, 100, 100, 0.2) !important;
  color: #4a5568 !important;
  height: 42px;
  border-radius: 12px;
  transition: all 0.3s ease;
}

.reset-button:hover {
  background: rgba(255, 255, 255, 0.9) !important;
  border-color: rgba(102, 126, 234, 0.3) !important;
  color: #667eea !important;
  transform: translateY(-2px);
}

.glass-table {
  border-radius: 12px;
  overflow: hidden;
}

.price-text {
  font-weight: 600;
  color: #67C23A;
  font-family: 'Monaco', 'Courier New', monospace;
}

.delta-text {
  font-weight: 600;
  color: #409EFF;
  font-family: 'Monaco', 'Courier New', monospace;
}

.iv-text {
  font-weight: 600;
  color: #E6A23C;
  font-family: 'Monaco', 'Courier New', monospace;
}

.volume-text {
  font-weight: 500;
  color: #4a5568;
  font-family: 'Monaco', 'Courier New', monospace;
}

.score-cell {
  display: flex;
  align-items: center;
  gap: 10px;
}

.score-value {
  font-weight: 700;
  font-size: 16px;
  color: #2d3748;
  min-width: 30px;
}

:deep(.el-progress__text) {
  display: none;
}

:deep(.el-progress-bar__outer) {
  background: rgba(100, 100, 100, 0.1) !important;
  border-radius: 10px;
}

:deep(.el-progress-bar__inner) {
  border-radius: 10px;
  transition: all 0.6s cubic-bezier(0.4, 0, 0.2, 1);
}

:deep(.el-form-item__label) {
  font-weight: 500;
}

:deep(.el-input-number) {
  width: 120px;
}

:deep(.el-select) {
  width: 100%;
}

/* 到期日 Tab 样式 */
.expiry-tabs {
  margin-bottom: 20px;
}

:deep(.expiry-tabs .el-tabs__header) {
  background: rgba(255, 255, 255, 0.6);
  backdrop-filter: blur(10px);
  border-radius: 12px;
  padding: 10px;
  margin-bottom: 20px;
  border: 1px solid rgba(100, 100, 100, 0.1);
}

:deep(.expiry-tabs .el-tabs__nav) {
  border: none;
}

:deep(.expiry-tabs .el-tabs__item) {
  background: rgba(255, 255, 255, 0.5);
  border: 1px solid rgba(100, 100, 100, 0.15) !important;
  border-radius: 10px;
  margin-right: 10px;
  padding: 12px 20px;
  color: #4a5568;
  font-weight: 500;
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
}

:deep(.expiry-tabs .el-tabs__item:hover) {
  background: rgba(102, 126, 234, 0.1);
  border-color: rgba(102, 126, 234, 0.3) !important;
  color: #667eea;
  transform: translateY(-2px);
}

:deep(.expiry-tabs .el-tabs__item.is-active) {
  background: linear-gradient(135deg, rgba(102, 126, 234, 0.15), rgba(118, 75, 162, 0.15));
  border-color: rgba(102, 126, 234, 0.4) !important;
  color: #667eea;
  font-weight: 600;
  box-shadow: 0 4px 12px rgba(102, 126, 234, 0.2);
}

.tab-label {
  display: flex;
  align-items: center;
  gap: 10px;
}

.date-text {
  font-size: 14px;
}

.date-badge {
  margin-left: 5px;
}

:deep(.date-badge .el-badge__content) {
  background: linear-gradient(135deg, #667eea, #764ba2);
  border: none;
  font-weight: 600;
  padding: 2px 6px;
  height: 18px;
  line-height: 18px;
  border-radius: 10px;
}

:deep(.el-empty) {
  padding: 60px 0;
}

:deep(.el-empty__description) {
  color: #909399;
  font-size: 14px;
}
</style>
