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
      
      <!-- 第二部分：技术指标 -->
      <section class="section">
        <technical-indicators
          :candlestick-data="candlestickData"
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
