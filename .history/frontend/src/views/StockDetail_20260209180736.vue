<template>
  <div class="stock-detail">
    <div class="detail-container">
      <!-- 第一部分：K线图 -->
      <section class="section">
        <candlestick-chart
          :symbol="symbol"
          :stock-name="stockName"
        />
      </section>
      
      <!-- 第二部分：策略分析 -->
      <section class="section">
        <div class="strategy-section">
          <div class="strategy-header">
            <h3>策略分析</h3>
            <div class="strategy-controls">
              <el-select
                v-model="selectedStrategyId"
                placeholder="选择策略"
                style="width: 200px"
                @change="handleStrategyChange"
              >
                <el-option
                  v-for="strategy in strategies"
                  :key="strategy.id"
                  :label="strategy.name"
                  :value="strategy.id"
                />
              </el-select>
              <el-button
                type="primary"
                :loading="executingStrategy"
                :disabled="!selectedStrategyId || !candlestickData.length"
                @click="executeStrategy"
              >
                <el-icon><TrendCharts /></el-icon>
                执行策略
              </el-button>
            </div>
          </div>
          
          <!-- 策略执行结果 -->
          <div v-if="strategyResult" class="strategy-result">
            <div class="result-card" :class="signalClass">
              <div class="signal-badge">
                <el-icon v-if="strategyResult.signal === 'BUY'"><CaretTop /></el-icon>
                <el-icon v-else-if="strategyResult.signal === 'SELL'"><CaretBottom /></el-icon>
                <el-icon v-else><Minus /></el-icon>
                <span>{{ signalText }}</span>
              </div>
              <div class="signal-message">{{ strategyResult.msg }}</div>
              <div class="strategy-info">
                <span>策略：{{ selectedStrategyName }}</span>
                <span>时间：{{ formatTime(strategyResult.timestamp) }}</span>
              </div>
            </div>
          </div>
          
          <!-- 策略说明 -->
          <div v-if="selectedStrategy" class="strategy-description">
            <h4>策略说明</h4>
            <p>{{ selectedStrategy.description || '暂无说明' }}</p>
            <div class="strategy-code">
              <h5>策略代码</h5>
              <pre><code>{{ selectedStrategy.code }}</code></pre>
            </div>
          </div>
        </div>
      </section>
      
      <!-- 第三部分：技术指标 -->
      <section class="section">
        <technical-indicators
          :candlestick-data="candlestickData"
          :symbol="symbol"
        />
      </section>
    </div>
  </div>
</template>

<script>
import { ArrowLeft } from '@element-plus/icons-vue'
import CandlestickChart from '@/components/CandlestickChart.vue'
import TechnicalIndicators from '@/components/TechnicalIndicators.vue'
import { getCandlesticks } from '@/api/stock'

export default {
  name: 'StockDetail',
  components: {
    CandlestickChart,
    TechnicalIndicators,
    ArrowLeft
  },
  data() {
    return {
      symbol: '',
      stockName: '',
      candlestickData: []
    }
  },
  async mounted() {
    this.symbol = this.$route.params.symbol
    this.stockName = this.$route.query.name || this.symbol
    await this.loadCandlestickData()
  },
  methods: {
    async loadCandlestickData() {
      try {
        const response = await getCandlesticks(this.symbol, {
          period: 'day',
          count: 200,
          adjust_type: 'no_adjust',
          trade_session: 0
        })
        this.candlestickData = response.candlesticks || []
      } catch (error) {
        console.error('加载K线数据失败:', error)
        this.$message.error('加载K线数据失败')
      }
    },
    
    goBack() {
      this.$router.back()
    }
  }
}
</script>

<style scoped lang="scss">
.stock-detail {
  height: calc(100vh - 100px);
  overflow-y: auto;
  &::-webkit-scrollbar{
    display: none;
  }
}

.detail-container {
  width: 100%;
  margin: 0 auto;
}

.back-button {
  margin-bottom: 20px;
}

.section {
  margin-bottom: 20px;
}
</style>
