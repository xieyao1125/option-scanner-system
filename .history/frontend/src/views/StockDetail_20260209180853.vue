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
import { TrendCharts, CaretTop, CaretBottom, Minus } from '@element-plus/icons-vue'
import CandlestickChart from '@/components/CandlestickChart.vue'
import TechnicalIndicators from '@/components/TechnicalIndicators.vue'
import { getCandlesticks } from '@/api/stock'
import { getStrategyList, executeStrategy as executeStrategyAPI } from '@/api/strategy'
import { calculateSMA, calculateRSI, calculateMACD, calculateKDJ } from '@/utils/indicators'

export default {
  name: 'StockDetail',
  components: {
    CandlestickChart,
    TechnicalIndicators,
    TrendCharts,
    CaretTop,
    CaretBottom,
    Minus
  },
  data() {
    return {
      symbol: '',
      stockName: '',
      candlestickData: [],
      strategies: [],
      selectedStrategyId: null,
      executingStrategy: false,
      strategyResult: null
    }
  },
  computed: {
    selectedStrategy() {
      return this.strategies.find(s => s.id === this.selectedStrategyId)
    },
    
    selectedStrategyName() {
      return this.selectedStrategy?.name || ''
    },
    
    signalClass() {
      if (!this.strategyResult) return ''
      const signal = this.strategyResult.signal
      return {
        'signal-buy': signal === 'BUY',
        'signal-sell': signal === 'SELL',
        'signal-hold': signal === 'HOLD'
      }
    },
    
    signalText() {
      if (!this.strategyResult) return ''
      const signals = {
        'BUY': '买入信号',
        'SELL': '卖出信号',
        'HOLD': '持有观望'
      }
      return signals[this.strategyResult.signal] || this.strategyResult.signal
    }
  },
  async mounted() {
    this.symbol = this.$route.params.symbol
    this.stockName = this.$route.query.name || this.symbol
    await Promise.all([
      this.loadCandlestickData(),
      this.loadStrategies()
    ])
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
    
    async loadStrategies() {
      try {
        const response = await getStrategyList({ page: 1, page_size: 100 })
        this.strategies = response.items || []
      } catch (error) {
        console.error('加载策略列表失败:', error)
        this.$message.error('加载策略列表失败')
      }
    },
    
    handleStrategyChange() {
      // 清空之前的结果
      this.strategyResult = null
    },
    
    async executeStrategy() {
      if (!this.selectedStrategyId || !this.candlestickData.length) {
        this.$message.warning('请选择策略并确保有K线数据')
        return
      }
      
      try {
        this.executingStrategy = true
        
        // 构建策略执行上下文
        const context = this.buildStrategyContext()
        
        // 执行策略
        const response = await executeStrategyAPI({
          strategy_id: this.selectedStrategyId,
          context
        })
        
        // 保存结果
        this.strategyResult = {
          ...response,
          timestamp: new Date()
        }
        
        // 显示结果
        const signalTypes = {
          'BUY': 'success',
          'SELL': 'error',
          'HOLD': 'info'
        }
        this.$message({
          type: signalTypes[response.signal] || 'info',
          message: `${this.signalText}: ${response.msg}`,
          duration: 5000
        })
        
      } catch (error) {
        console.error('执行策略失败:', error)
        this.$message.error('执行策略失败: ' + (error.message || '未知错误'))
      } finally {
        this.executingStrategy = false
      }
    },
    
    buildStrategyContext() {
      if (!this.candlestickData.length) return {}
      
      // 获取最新数据
      const latest = this.candlestickData[this.candlestickData.length - 1]
      const closes = this.candlestickData.map(c => parseFloat(c.close))
      const highs = this.candlestickData.map(c => parseFloat(c.high))
      const lows = this.candlestickData.map(c => parseFloat(c.low))
      const volumes = this.candlestickData.map(c => c.volume)
      
      // 计算技术指标
      const ma5 = calculateSMA(closes, 5)
      const ma10 = calculateSMA(closes, 10)
      const ma20 = calculateSMA(closes, 20)
      const ma60 = calculateSMA(closes, 60)
      const rsi = calculateRSI(closes, 14)
      const macd = calculateMACD(closes)
      
      // 为KDJ准备数据
      const kdjData = this.candlestickData.map(c => ({
        close: parseFloat(c.close),
        high: parseFloat(c.high),
        low: parseFloat(c.low)
      }))
      const kdj = calculateKDJ(kdjData, 9, 3, 3)
      
      // 计算平均成交量
      const avgVolume = volumes.reduce((a, b) => a + b, 0) / volumes.length
      
      return {
        // 价格数据
        price: parseFloat(latest.close),
        open: parseFloat(latest.open),
        close: parseFloat(latest.close),
        high: parseFloat(latest.high),
        low: parseFloat(latest.low),
        
        // 成交量
        volume: latest.volume,
        avgVolume: avgVolume,
        
        // 均线
        ma5: ma5[ma5.length - 1] || 0,
        ma10: ma10[ma10.length - 1] || 0,
        ma20: ma20[ma20.length - 1] || 0,
        ma60: ma60[ma60.length - 1] || 0,
        
        // 技术指标
        rsi: rsi[rsi.length - 1] || 50,
        macd: macd.macd[macd.macd.length - 1] || 0,
        macd_signal: macd.dea[macd.dea.length - 1] || 0,
        macd_hist: macd.macd[macd.macd.length - 1] || 0,
        kdj_k: kdj.k[kdj.k.length - 1] || 50,
        kdj_d: kdj.d[kdj.d.length - 1] || 50,
        kdj_j: kdj.j[kdj.j.length - 1] || 50,
        
        // 持仓信息（默认值）
        position: 0,
        cash: 100000,
        cost: 0
      }
    },
    
    formatTime(date) {
      if (!date) return ''
      return new Date(date).toLocaleString('zh-CN', {
        month: '2-digit',
        day: '2-digit',
        hour: '2-digit',
        minute: '2-digit'
      })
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

// 策略分析样式
.strategy-section {
  background: #252836;
  border-radius: 12px;
  padding: 20px;
}

.strategy-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
  flex-wrap: wrap;
  gap: 15px;
  
  h3 {
    margin: 0;
    color: #fff;
    font-size: 20px;
  }
}

.strategy-controls {
  display: flex;
  gap: 12px;
  align-items: center;
}

.strategy-result {
  margin-bottom: 20px;
}

.result-card {
  background: #1a1d29;
  border-radius: 8px;
  padding: 20px;
  border-left: 4px solid;
  
  &.signal-buy {
    border-left-color: #26a69a;
    background: linear-gradient(90deg, rgba(38, 166, 154, 0.1) 0%, #1a1d29 100%);
  }
  
  &.signal-sell {
    border-left-color: #ef5350;
    background: linear-gradient(90deg, rgba(239, 83, 80, 0.1) 0%, #1a1d29 100%);
  }
  
  &.signal-hold {
    border-left-color: #3b82f6;
    background: linear-gradient(90deg, rgba(59, 130, 246, 0.1) 0%, #1a1d29 100%);
  }
}

.signal-badge {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 24px;
  font-weight: bold;
  margin-bottom: 12px;
  
  .signal-buy & {
    color: #26a69a;
  }
  
  .signal-sell & {
    color: #ef5350;
  }
  
  .signal-hold & {
    color: #3b82f6;
  }
  
  .el-icon {
    font-size: 28px;
  }
}

.signal-message {
  color: #fff;
  font-size: 16px;
  margin-bottom: 12px;
  line-height: 1.6;
}

.strategy-info {
  display: flex;
  gap: 20px;
  color: #8392A5;
  font-size: 14px;
  padding-top: 12px;
  border-top: 1px solid #2c2f3a;
}

.strategy-description {
  background: #1a1d29;
  border-radius: 8px;
  padding: 15px;
  
  h4 {
    margin: 0 0 10px 0;
    color: #fff;
    font-size: 16px;
  }
  
  p {
    margin: 0 0 15px 0;
    color: #8392A5;
    line-height: 1.6;
  }
}

.strategy-code {
  h5 {
    margin: 0 0 10px 0;
    color: #fff;
    font-size: 14px;
  }
  
  pre {
    margin: 0;
    padding: 12px;
    background: #0d0f14;
    border-radius: 6px;
    overflow-x: auto;
    
    code {
      color: #8392A5;
      font-family: 'Monaco', 'Menlo', 'Consolas', monospace;
      font-size: 13px;
      line-height: 1.6;
    }
  }
}
</style>
