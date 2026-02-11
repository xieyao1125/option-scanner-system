<template>
  <div class="watchlist-container">
    <el-card class="watchlist-card">
      <template #header>
        <div class="card-header">
          <span class="header-title">⭐ 我的关注</span>
          <el-button type="primary" @click="handleRefresh" :loading="loading">
            <el-icon><Refresh /></el-icon>
            <span>刷新</span>
          </el-button>
        </div>
      </template>

      <!-- 加载状态 -->
      <div v-if="loading && watchlist.length === 0" class="loading-container">
        <el-skeleton :rows="5" animated />
      </div>

      <!-- 关注列表 -->
      <div v-else-if="watchlist.length > 0" class="stock-cards">
        <el-card
          v-for="stock in watchlist"
          :key="stock.id"
          class="stock-card"
          shadow="hover"
          @click="goToDetail(stock)"
        >
          <div class="stock-card-content">
            <!-- 股票信息 -->
            <div class="stock-info">
              <div class="stock-header">
                <h3 class="stock-symbol">{{ stock.symbol }}</h3>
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

            <!-- 涨跌幅 -->
            <div v-if="stock.last_price && stock.prev_close" class="change-info">
              <div :class="['change-badge', getChangeClass(stock)]">
                <span class="change-value">{{ calculateChange(stock) }}</span>
                <span class="change-percent">{{ calculateChangePercent(stock) }}</span>
              </div>
            </div>

            <!-- 操作按钮 -->
            <div class="stock-actions">
              <el-popconfirm
                title="确定取消关注吗？"
                confirm-button-text="确定"
                cancel-button-text="取消"
                @confirm="handleUnwatch(stock)"
              >
                <template #reference>
                  <el-button
                    type="danger"
                    plain
                    :loading="unwatchingId === stock.id"
                  >
                    <el-icon><Delete /></el-icon>
                    <span>取消关注</span>
                  </el-button>
                </template>
              </el-popconfirm>
            </div>
          </div>
        </el-card>
      </div>

      <!-- 空状态 -->
      <el-empty
        v-else
        description="还没有关注任何股票"
        :image-size="200"
      >
        <el-button type="primary" @click="goToSearch">
          <el-icon><Search /></el-icon>
          <span>去搜索股票</span>
        </el-button>
      </el-empty>
    </el-card>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { getWatchlistWithPrices, removeFromWatchlist } from '@/api/watchlist'

const router = useRouter()
const watchlist = ref([])
const loading = ref(false)
const unwatchingId = ref(null)

// 加载关注列表
const loadWatchlist = async () => {
  loading.value = true
  
  try {
    const response = await getWatchlistWithPrices()
    watchlist.value = response
  } catch (error) {
    console.error('加载关注列表失败:', error)
    ElMessage.error(error.response?.data?.detail || '加载失败')
  } finally {
    loading.value = false
  }
}

// 刷新
const handleRefresh = () => {
  loadWatchlist()
}

// 取消关注
const handleUnwatch = async (stock) => {
  unwatchingId.value = stock.id
  
  try {
    await removeFromWatchlist(stock.id)
    
    // 从列表中移除
    watchlist.value = watchlist.value.filter(item => item.id !== stock.id)
    ElMessage.success(`已取消关注 ${stock.symbol}`)
  } catch (error) {
    console.error('取消关注失败:', error)
    ElMessage.error(error.response?.data?.detail || '取消关注失败')
  } finally {
    unwatchingId.value = null
  }
}

// 跳转到搜索页面
const goToSearch = () => {
  router.push('/search')
}

// 跳转到股票详情页
const goToDetail = (stock) => {
  router.push({
    name: 'StockDetail',
    params: { symbol: stock.symbol },
    query: { name: stock.name_cn || stock.name_en || stock.symbol }
  })
}

// 格式化价格
const formatPrice = (price) => {
  const num = parseFloat(price)
  if (isNaN(num) || num === 0) return '-'
  return `$${num.toFixed(2)}`
}

// 计算涨跌额
const calculateChange = (stock) => {
  const last = parseFloat(stock.last_price)
  const prev = parseFloat(stock.prev_close)
  
  if (isNaN(last) || isNaN(prev) || prev === 0) return '-'
  
  const change = last - prev
  return change >= 0 ? `+$${change.toFixed(2)}` : `-$${Math.abs(change).toFixed(2)}`
}

// 计算涨跌幅
const calculateChangePercent = (stock) => {
  const last = parseFloat(stock.last_price)
  const prev = parseFloat(stock.prev_close)
  
  if (isNaN(last) || isNaN(prev) || prev === 0) return '-'
  
  const changePercent = ((last - prev) / prev) * 100
  return changePercent >= 0 ? `+${changePercent.toFixed(2)}%` : `${changePercent.toFixed(2)}%`
}

// 获取涨跌样式类
const getChangeClass = (stock) => {
  const last = parseFloat(stock.last_price)
  const prev = parseFloat(stock.prev_close)
  
  if (isNaN(last) || isNaN(prev)) return 'neutral'
  
  if (last > prev) return 'up'
  if (last < prev) return 'down'
  return 'neutral'
}

onMounted(() => {
  loadWatchlist()
})
</script>

<style scoped>
.watchlist-container {
  width: 100%;
}

.watchlist-card {
  min-height: 400px;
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

.loading-container {
  padding: 20px;
}

.stock-cards {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(400px, 1fr));
  gap: 20px;
}

.stock-card {
  transition: all 0.3s ease;
  cursor: pointer;
}

.stock-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 8px 16px rgba(0, 0, 0, 0.1);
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

.change-info {
  display: flex;
  justify-content: center;
  padding: 10px 0;
}

.change-badge {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 4px;
  padding: 10px 20px;
  border-radius: 12px;
  font-weight: 600;
}

.change-badge.up {
  background: rgba(103, 194, 58, 0.15);
  color: #67C23A;
}

.change-badge.down {
  background: rgba(245, 108, 108, 0.15);
  color: #F56C6C;
}

.change-badge.neutral {
  background: rgba(144, 147, 153, 0.15);
  color: #909399;
}

.change-value {
  font-size: 18px;
}

.change-percent {
  font-size: 14px;
}

.stock-actions {
  display: flex;
  justify-content: flex-end;
}

.stock-actions .el-button {
  min-width: 120px;
}
</style>
