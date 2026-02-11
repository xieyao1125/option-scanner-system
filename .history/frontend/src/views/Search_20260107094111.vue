<template>
  <div class="search-container">
    <el-card class="search-card">
      <template #header>
        <div class="card-header">
          <span class="header-title">🔍 股票搜索</span>
        </div>
      </template>

      <!-- 搜索输入 -->
      <div class="search-input-section">
        <el-select
          v-model="selectedSymbols"
          multiple
          filterable
          allow-create
          default-first-option
          :reserve-keyword="false"
          placeholder="输入股票代码（如 AAPL, TSLA），支持多选"
          class="search-select"
          size="large"
        >
          <el-option
            v-for="item in commonStocks"
            :key="item.value"
            :label="`${item.value} - ${item.label}`"
            :value="item.value"
          />
        </el-select>
        
        <el-button
          type="primary"
          size="large"
          :loading="searching"
          :disabled="selectedSymbols.length === 0"
          @click="handleSearch"
          class="search-button"
        >
          <el-icon><Search /></el-icon>
          <span>搜索</span>
        </el-button>
      </div>

      <!-- 搜索提示 -->
      <div class="search-tips">
        <el-icon><InfoFilled /></el-icon>
        <span>支持输入多个股票代码，按回车添加，常见股票可直接选择</span>
      </div>
    </el-card>

    <!-- 搜索结果 -->
    <div v-if="searchResults.length > 0" class="results-section">
      <div class="results-header">
        <h3>搜索结果 ({{ searchResults.length }})</h3>
      </div>
      
      <div class="stock-cards">
        <el-card
          v-for="stock in searchResults"
          :key="stock.symbol"
          class="stock-card"
          shadow="hover"
        >
          <div class="stock-card-content">
            <!-- 股票信息 -->
            <div class="stock-info">
              <div class="stock-header">
                <h3 class="stock-symbol">{{ stock.symbol }}</h3>
                <el-tag v-if="stock.is_watched" type="success" size="small" style="display: flex;">
                  <el-icon><Star /></el-icon>
                  已关注
                </el-tag>
              </div>
              
              <div class="stock-names">
                <p v-if="stock.name_en" class="name-en">{{ stock.name_en }}</p>
                <p v-if="stock.name_cn" class="name-cn">{{ stock.name_cn }}</p>
              </div>
            </div>

            <!-- 价格信息 -->
            <div class="price-grid">
              <div class="price-item">
                <span class="price-label">最新价</span>
                <span class="price-value primary">{{ formatPrice(stock.last_price) }}</span>
              </div>
              <div class="price-item">
                <span class="price-label">昨收价</span>
                <span class="price-value">{{ formatPrice(stock.prev_close) }}</span>
              </div>
              <div class="price-item">
                <span class="price-label">开盘价</span>
                <span class="price-value">{{ formatPrice(stock.open) }}</span>
              </div>
              <div class="price-item">
                <span class="price-label">夜盘价格</span>
                <span class="price-value">{{ formatPrice(stock.overnight_price) }}</span>
              </div>
            </div>

            <!-- 操作按钮 -->
            <div class="stock-actions">
              <el-button
                v-if="!stock.is_watched"
                type="primary"
                :loading="watchingSymbol === stock.symbol"
                @click="handleWatch(stock)"
              >
                <el-icon><Star /></el-icon>
                <span>关注</span>
              </el-button>
              <el-button v-else type="info" disabled>
                <el-icon><Check /></el-icon>
                <span>已关注</span>
              </el-button>
            </div>
          </div>
        </el-card>
      </div>
    </div>

    <!-- 空状态 -->
    <el-empty
      v-if="!searching && searchResults.length === 0 && hasSearched"
      description="未找到相关股票"
      :image-size="200"
    />
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { ElMessage } from 'element-plus'
import { searchStocks, addToWatchlist } from '@/api/watchlist'

// 常见股票列表
const commonStocks = ref([
  { value: 'AAPL', label: 'Apple' },
  { value: 'TSLA', label: 'Tesla' },
  { value: 'NVDA', label: 'NVIDIA' },
  { value: 'MSFT', label: 'Microsoft' },
  { value: 'GOOGL', label: 'Google' },
  { value: 'AMZN', label: 'Amazon' },
  { value: 'META', label: 'Meta' },
  { value: 'AMD', label: 'AMD' },
  { value: 'NFLX', label: 'Netflix' },
  { value: 'DIS', label: 'Disney' }
])

const selectedSymbols = ref([])
const searchResults = ref([])
const searching = ref(false)
const watchingSymbol = ref(null)
const hasSearched = ref(false)

// 搜索股票
const handleSearch = async () => {
  if (selectedSymbols.value.length === 0) {
    ElMessage.warning('请输入至少一个股票代码')
    return
  }

  searching.value = true
  hasSearched.value = true
  
  try {
    const response = await searchStocks(selectedSymbols.value)
    searchResults.value = response
    
    if (response.length === 0) {
      ElMessage.info('未找到相关股票')
    } else {
      ElMessage.success(`找到 ${response.length} 只股票`)
    }
  } catch (error) {
    console.error('搜索失败:', error)
    ElMessage.error(error.response?.data?.detail || '搜索失败')
  } finally {
    searching.value = false
  }
}

// 关注股票
const handleWatch = async (stock) => {
  watchingSymbol.value = stock.symbol
  
  try {
    await addToWatchlist({
      symbol: stock.symbol,
      name_en: stock.name_en,
      name_cn: stock.name_cn
    })
    
    // 更新状态
    stock.is_watched = true
    ElMessage.success(`已关注 ${stock.symbol}`)
  } catch (error) {
    console.error('关注失败:', error)
    ElMessage.error(error.response?.data?.detail || '关注失败')
  } finally {
    watchingSymbol.value = null
  }
}

// 格式化价格
const formatPrice = (price) => {
  const num = parseFloat(price)
  if (isNaN(num) || num === 0) return '-'
  return `$${num.toFixed(2)}`
}
</script>

<style scoped>
.search-container {
  width: 100%;
}

.search-card {
  margin-bottom: 30px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.header-title {
  font-size: 20px;
  font-weight: 600;
  color: #2d3748;
}

.search-input-section {
  display: flex;
  gap: 15px;
  margin-bottom: 15px;
}

.search-select {
  flex: 1;
}

.search-button {
  min-width: 120px;
}

.search-tips {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 12px;
  background: rgba(102, 126, 234, 0.08);
  border-radius: 8px;
  color: #667eea;
  font-size: 14px;
}

.results-section {
  margin-top: 30px;
}

.results-header {
  margin-bottom: 20px;
}

.results-header h3 {
  font-size: 18px;
  font-weight: 600;
  color: #2d3748;
  margin: 0;
}

.stock-cards {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(400px, 1fr));
  gap: 20px;
}

.stock-card {
  transition: all 0.3s ease;
}

.stock-card:hover {
  transform: translateY(-4px);
}

.stock-card-content {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.stock-info {
  border-bottom: 1px solid rgba(100, 100, 100, 0.1);
  padding-bottom: 15px;
}

.stock-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 10px;
}

.stock-symbol {
  font-size: 24px;
  font-weight: 700;
  color: #667eea;
  margin: 0;
}

.stock-names {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.name-en {
  font-size: 16px;
  font-weight: 500;
  color: #2d3748;
  margin: 0;
}

.name-cn {
  font-size: 14px;
  color: #718096;
  margin: 0;
}

.price-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 15px;
}

.price-item {
  display: flex;
  flex-direction: column;
  gap: 5px;
}

.price-label {
  font-size: 13px;
  color: #718096;
}

.price-value {
  font-size: 18px;
  font-weight: 600;
  color: #2d3748;
}

.price-value.primary {
  font-size: 22px;
  color: #667eea;
}

.stock-actions {
  display: flex;
  justify-content: flex-end;
}

.stock-actions .el-button {
  min-width: 100px;
}
</style>
