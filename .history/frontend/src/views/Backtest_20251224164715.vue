<template>
  <div class="backtest-container">
    <el-card class="glass-card">
      <template #header>
        <div class="card-header">
          <el-icon class="header-icon"><TrendCharts /></el-icon>
          <span>回测分析</span>
        </div>
      </template>
      
      <el-form :model="backtestForm" label-width="120px">
        <el-form-item label="股票代码">
          <el-input v-model="backtestForm.symbol" placeholder="例如: AAPL" class="glass-input">
            <template #prefix>
              <el-icon><Search /></el-icon>
            </template>
          </el-input>
        </el-form-item>
        
        <el-form-item label="时间范围">
          <el-date-picker
            v-model="backtestForm.dateRange"
            type="daterange"
            range-separator="至"
            start-placeholder="开始日期"
            end-placeholder="结束日期"
            class="glass-date-picker"
          />
        </el-form-item>
        
        <el-form-item>
          <el-button type="primary" @click="handleBacktest" :loading="loading" class="backtest-button">
            <el-icon><DataAnalysis /></el-icon>
            <span>开始回测</span>
          </el-button>
        </el-form-item>
      </el-form>
      
      <el-divider class="glass-divider" />
      
      <div v-if="results.length > 0" class="results-section">
        <h3 class="section-title">
          <el-icon><PieChart /></el-icon>
          回测结果
        </h3>
        
        <el-row :gutter="20" class="statistics-row">
          <el-col :span="6">
            <div class="stat-card glass-stat">
              <div class="stat-icon total">📊</div>
              <div class="stat-content">
                <div class="stat-label">总交易次数</div>
                <div class="stat-value">{{ statistics.total }}</div>
              </div>
            </div>
          </el-col>
          <el-col :span="6">
            <div class="stat-card glass-stat">
              <div class="stat-icon success">✅</div>
              <div class="stat-content">
                <div class="stat-label">成功次数</div>
                <div class="stat-value success-value">{{ statistics.success }}</div>
              </div>
            </div>
          </el-col>
          <el-col :span="6">
            <div class="stat-card glass-stat">
              <div class="stat-icon rate">📈</div>
              <div class="stat-content">
                <div class="stat-label">成功率</div>
                <div class="stat-value rate-value">{{ statistics.successRate }}%</div>
              </div>
            </div>
          </el-col>
          <el-col :span="6">
            <div class="stat-card glass-stat">
              <div class="stat-icon return">💰</div>
              <div class="stat-content">
                <div class="stat-label">平均收益</div>
                <div class="stat-value" :class="statistics.avgReturn >= 0 ? 'profit' : 'loss'">
                  {{ statistics.avgReturn >= 0 ? '+' : '' }}{{ statistics.avgReturn }}%
                </div>
              </div>
            </div>
          </el-col>
        </el-row>
        
        <el-table :data="results" stripe class="glass-table results-table">
          <el-table-column prop="date" label="日期" width="120" />
          <el-table-column prop="symbol" label="期权代码" width="180" />
          <el-table-column prop="entry_price" label="入场价" width="100">
            <template #default="{ row }">
              <span class="price-text">${{ row.entry_price.toFixed(2) }}</span>
            </template>
          </el-table-column>
          <el-table-column prop="exit_price" label="出场价" width="100">
            <template #default="{ row }">
              <span class="price-text">${{ row.exit_price.toFixed(2) }}</span>
            </template>
          </el-table-column>
          <el-table-column prop="return" label="收益率" width="120">
            <template #default="{ row }">
              <div class="return-cell">
                <el-icon v-if="row.return >= 0" class="return-icon profit"><CaretTop /></el-icon>
                <el-icon v-else class="return-icon loss"><CaretBottom /></el-icon>
                <span :class="['return-value', row.return >= 0 ? 'profit' : 'loss']">
                  {{ row.return >= 0 ? '+' : '' }}{{ row.return.toFixed(2) }}%
                </span>
              </div>
            </template>
          </el-table-column>
          <el-table-column prop="score" label="评分" width="100">
            <template #default="{ row }">
              <el-tag :type="getScoreType(row.score)" effect="dark">
                {{ row.score }}
              </el-tag>
            </template>
          </el-table-column>
          <el-table-column prop="notes" label="备注" min-width="150" />
        </el-table>
      </div>
      
      <el-empty v-else description="暂无回测数据" class="glass-empty">
        <template #image>
          <div class="empty-icon">📊</div>
        </template>
      </el-empty>
    </el-card>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import { ElMessage } from 'element-plus'

const loading = ref(false)
const results = ref([])

const backtestForm = ref({
  symbol: '',
  dateRange: []
})

const statistics = computed(() => {
  if (results.value.length === 0) {
    return {
      total: 0,
      success: 0,
      successRate: 0,
      avgReturn: 0
    }
  }
  
  const total = results.value.length
  const success = results.value.filter(r => r.return > 0).length
  const successRate = ((success / total) * 100).toFixed(2)
  const avgReturn = (results.value.reduce((sum, r) => sum + r.return, 0) / total).toFixed(2)
  
  return {
    total,
    success,
    successRate,
    avgReturn
  }
})

const handleBacktest = async () => {
  if (!backtestForm.value.symbol) {
    ElMessage.warning('请输入股票代码')
    return
  }
  
  if (!backtestForm.value.dateRange || backtestForm.value.dateRange.length !== 2) {
    ElMessage.warning('请选择时间范围')
    return
  }
  
  loading.value = true
  
  // 模拟回测数据
  setTimeout(() => {
    results.value = [
      {
        date: '2024-01-15',
        symbol: 'AAPL240215C00180000',
        entry_price: 5.20,
        exit_price: 7.80,
        return: 50.00,
        score: 85,
        notes: '回调后反弹'
      },
      {
        date: '2024-01-22',
        symbol: 'AAPL240222C00185000',
        entry_price: 4.50,
        exit_price: 3.20,
        return: -28.89,
        score: 72,
        notes: '继续下跌'
      },
      {
        date: '2024-02-05',
        symbol: 'AAPL240305C00175000',
        entry_price: 6.10,
        exit_price: 9.50,
        return: 55.74,
        score: 88,
        notes: '强势反弹'
      },
      {
        date: '2024-02-18',
        symbol: 'AAPL240318C00182000',
        entry_price: 5.80,
        exit_price: 8.20,
        return: 41.38,
        score: 79,
        notes: '稳步上涨'
      },
      {
        date: '2024-03-05',
        symbol: 'AAPL240405C00178000',
        entry_price: 7.20,
        exit_price: 5.90,
        return: -18.06,
        score: 68,
        notes: '市场回调'
      }
    ]
    
    loading.value = false
    ElMessage.success('回测完成')
  }, 1500)
}

const getScoreType = (score) => {
  if (score >= 80) return 'success'
  if (score >= 70) return 'warning'
  return 'info'
}
</script>

<style scoped>
.backtest-container {
  max-width: 1400px;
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

.glass-divider {
  border-color: rgba(100, 100, 100, 0.15);
  margin: 30px 0;
}

.section-title {
  display: flex;
  align-items: center;
  gap: 10px;
  color: #2d3748;
  font-size: 18px;
  font-weight: 600;
  margin-bottom: 20px;
}

.results-section {
  animation: fadeIn 0.6s ease;
}

.statistics-row {
  margin-bottom: 30px;
}

.stat-card {
  background: rgba(255, 255, 255, 0.6);
  backdrop-filter: blur(10px);
  border: 1px solid rgba(100, 100, 100, 0.15);
  border-radius: 16px;
  padding: 20px;
  display: flex;
  align-items: center;
  gap: 15px;
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
  animation: scaleIn 0.5s cubic-bezier(0.4, 0, 0.2, 1);
}

@keyframes scaleIn {
  from {
    opacity: 0;
    transform: scale(0.9);
  }
  to {
    opacity: 1;
    transform: scale(1);
  }
}

.stat-card:hover {
  transform: translateY(-5px);
  box-shadow: 0 12px 40px rgba(102, 126, 234, 0.2);
  background: rgba(255, 255, 255, 0.8);
}

.stat-icon {
  font-size: 36px;
  width: 60px;
  height: 60px;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 12px;
  background: rgba(102, 126, 234, 0.1);
}

.stat-content {
  flex: 1;
}

.stat-label {
  font-size: 13px;
  color: #718096;
  margin-bottom: 5px;
  font-weight: 500;
}

.stat-value {
  font-size: 28px;
  font-weight: 700;
  color: #2d3748;
  font-family: 'Monaco', 'Courier New', monospace;
}

.stat-value.success-value {
  color: #67C23A;
}

.stat-value.rate-value {
  color: #409EFF;
}

.stat-value.profit {
  color: #67C23A;
}

.stat-value.loss {
  color: #F56C6C;
}

.backtest-button {
  min-width: 140px;
  height: 42px;
  font-size: 15px;
  font-weight: 600;
  border-radius: 12px;
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
}

.backtest-button:hover {
  transform: translateY(-2px) scale(1.02);
}

.results-table {
  margin-top: 20px;
}

.price-text {
  font-weight: 600;
  color: #67C23A;
  font-family: 'Monaco', 'Courier New', monospace;
}

.return-cell {
  display: flex;
  align-items: center;
  gap: 5px;
}

.return-icon {
  font-size: 18px;
  font-weight: bold;
}

.return-icon.profit {
  color: #67C23A;
}

.return-icon.loss {
  color: #F56C6C;
}

.return-value {
  font-weight: 700;
  font-size: 15px;
  font-family: 'Monaco', 'Courier New', monospace;
}

.return-value.profit {
  color: #67C23A;
}

.return-value.loss {
  color: #F56C6C;
}

.glass-empty {
  padding: 60px 0;
}

.empty-icon {
  font-size: 80px;
  margin-bottom: 20px;
  animation: float 3s ease-in-out infinite;
}

@keyframes float {
  0%, 100% { transform: translateY(0px); }
  50% { transform: translateY(-15px); }
}

:deep(.el-empty__description) {
  color: #718096;
  font-size: 16px;
}
</style>
