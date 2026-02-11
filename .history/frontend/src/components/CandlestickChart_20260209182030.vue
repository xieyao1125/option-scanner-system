<template>
  <div class="candlestick-chart">
    <div class="chart-header">
      <div class="stock-info">
        <h2>{{ stockName }} <span class="symbol">({{ symbol }})</span></h2>
        <div class="price-info" v-if="latestPrice">
          <span class="price" :class="priceClass">{{ latestPrice.last_done }}</span>
          <span class="change" :class="priceClass">
            {{ latestPrice.change_val }} ({{ latestPrice.change_rate }}%)
          </span>
        </div>
      </div>
      
      <div class="chart-controls">
        <!-- 周期切换 -->
        <div class="button-group">
          <button
            v-for="p in periodOptions"
            :key="p.value"
            :class="{ active: period === p.value }"
            @click="changePeriod(p.value)"
          >
            {{ p.label }}
          </button>
        </div>
        
        <!-- 交易时段 -->
        <div class="button-group">
          <button
            v-for="s in sessionOptions"
            :key="s.value"
            :class="{ active: tradeSession === s.value }"
            @click="changeSession(s.value)"
          >
            {{ s.label }}
          </button>
        </div>
      </div>
    </div>
    
    <div ref="chartContainer" class="chart-container"></div>
    
    <div class="chart-footer">
      <span>数据点数: {{ candlestickData.length }}</span>
      <span v-if="loading">加载中...</span>
    </div>
  </div>
</template>

<script>
import * as echarts from 'echarts'
import { getCandlesticks, getStockPrice } from '@/api/stock'
import { getDictionaryByCategory } from '@/api/dictionary'

export default {
  name: 'CandlestickChart',
  props: {
    symbol: {
      type: String,
      required: true
    },
    stockName: {
      type: String,
      default: ''
    }
  },
  data() {
    return {
      chart: null,
      candlestickData: [],
      latestPrice: null,
      period: 'day',
      tradeSession: 0,
      loading: false,
      periodOptions: [],
      sessionOptions: [
        { value: 0, label: '盘中' },
        { value: 1, label: '盘前' },
        { value: 2, label: '盘后' },
        { value: 3, label: '夜盘' }
      ]
    }
  },
  computed: {
    priceClass() {
      if (!this.latestPrice) return ''
      const lastDone = parseFloat(this.latestPrice.last_done)
      const prevClose = parseFloat(this.latestPrice.prev_close)
      const change = lastDone - prevClose
      return change > 0 ? 'up' : change < 0 ? 'down' : ''
    }
  },
  async mounted() {
    await this.loadPeriodOptions()
    await this.loadData()
    await this.loadLatestPrice()
    this.initChart()
    window.addEventListener('resize', this.handleResize)
  },
  beforeUnmount() {
    if (this.chart) {
      this.chart.dispose()
    }
    window.removeEventListener('resize', this.handleResize)
  },
  methods: {
    async loadPeriodOptions() {
      try {
        const response = await getDictionaryByCategory('Period')
        const periods = response
        
        // 映射为前端使用的格式
        const mapping = {
          1: { value: 'min_1', label: '1分' },
          5: { value: 'min_5', label: '5分' },
          15: { value: 'min_15', label: '15分' },
          30: { value: 'min_30', label: '30分' },
          60: { value: 'min_60', label: '60分' },
          1000: { value: 'day', label: '日K' },
          2000: { value: 'week', label: '周K' },
          3000: { value: 'month', label: '月K' },
          4000: { value: 'year', label: '年K' }
        }
        
        this.periodOptions = periods
          .filter(p => mapping[p.code])
          .map(p => mapping[p.code])
      } catch (error) {
        console.error('加载周期选项失败:', error)
        // 使用默认选项
        this.periodOptions = [
          { value: 'min_5', label: '5分' },
          { value: 'min_15', label: '15分' },
          { value: 'min_30', label: '30分' },
          { value: 'day', label: '日K' },
          { value: 'week', label: '周K' },
          { value: 'month', label: '月K' }
        ]
      }
    },
    
    async loadData() {
      this.loading = true
      try {
        const response = await getCandlesticks(this.symbol, {
          period: this.period,
          count: 200,
          adjust_type: 'no_adjust',
          trade_session: this.tradeSession
        })
        
        this.candlestickData = response.candlesticks || []
        this.renderChart()
      } catch (error) {
        console.error('加载K线数据失败:', error)
        this.$message.error('加载K线数据失败')
      } finally {
        this.loading = false
      }
    },
    
    async loadLatestPrice() {
      try {
        const response = await getStockPrice(this.symbol)
        
        // 计算涨跌额和涨跌幅
        const lastDone = parseFloat(response.last_done)
        const prevClose = parseFloat(response.prev_close)
        const changeVal = lastDone - prevClose
        const changeRate = prevClose > 0 ? ((changeVal / prevClose) * 100) : 0
        
        this.latestPrice = {
          ...response,
          change_val: changeVal >= 0 ? `+${changeVal.toFixed(2)}` : changeVal.toFixed(2),
          change_rate: changeRate >= 0 ? `+${changeRate.toFixed(2)}` : changeRate.toFixed(2)
        }
      } catch (error) {
        console.error('加载最新价格失败:', error)
      }
    },
    
    initChart() {
      if (!this.$refs.chartContainer) return
      
      this.chart = echarts.init(this.$refs.chartContainer, 'dark')
      this.renderChart()
    },
    
    renderChart() {
      if (!this.chart || !this.candlestickData.length) return
      
      const dates = this.candlestickData.map(item => 
        this.formatDate(item.timestamp)
      )
      
      const values = this.candlestickData.map(item => [
        parseFloat(item.open),
        parseFloat(item.close),
        parseFloat(item.low),
        parseFloat(item.high)
      ])
      
      const volumes = this.candlestickData.map(item => item.volume)
      
      const option = {
        backgroundColor: '#1a1d29',
        animation: true,
        legend: {
          data: ['K线', '成交量'],
          textStyle: { color: '#8392A5' }
        },
        tooltip: {
          trigger: 'axis',
          axisPointer: { type: 'cross' },
          backgroundColor: 'rgba(26, 29, 41, 0.9)',
          borderColor: '#404040',
          textStyle: { color: '#fff' },
          formatter: (params) => {
            const dataIndex = params[0].dataIndex
            const data = this.candlestickData[dataIndex]
            return `
              <div style="padding: 8px;">
                <div style="margin-bottom: 8px; font-weight: bold;">${dates[dataIndex]}</div>
                <div>开盘: ${data.open}</div>
                <div>收盘: ${data.close}</div>
                <div>最高: ${data.high}</div>
                <div>最低: ${data.low}</div>
                <div>成交量: ${this.formatVolume(data.volume)}</div>
                <div>成交额: ${this.formatAmount(data.turnover)}</div>
              </div>
            `
          }
        },
        grid: [
          {
            left: '10%',
            right: '8%',
            top: '10%',
            height: '50%'
          },
          {
            left: '10%',
            right: '8%',
            top: '65%',
            height: '20%'
          }
        ],
        xAxis: [
          {
            type: 'category',
            data: dates,
            scale: true,
            boundaryGap: false,
            axisLine: { lineStyle: { color: '#8392A5' } },
            splitLine: { show: false },
            axisLabel: { color: '#8392A5' },
            min: 'dataMin',
            max: 'dataMax'
          },
          {
            type: 'category',
            gridIndex: 1,
            data: dates,
            scale: true,
            boundaryGap: false,
            axisLine: { lineStyle: { color: '#8392A5' } },
            splitLine: { show: false },
            axisLabel: { show: false },
            axisTick: { show: false },
            min: 'dataMin',
            max: 'dataMax'
          }
        ],
        yAxis: [
          {
            scale: true,
            splitArea: { show: false },
            axisLine: { lineStyle: { color: '#8392A5' } },
            splitLine: { lineStyle: { color: '#2c2f3a' } },
            axisLabel: { color: '#8392A5' }
          },
          {
            scale: true,
            gridIndex: 1,
            splitNumber: 2,
            axisLabel: { show: false },
            axisLine: { show: false },
            axisTick: { show: false },
            splitLine: { show: false }
          }
        ],
        dataZoom: [
          {
            type: 'inside',
            xAxisIndex: [0, 1],
            start: 50,
            end: 100
          },
          {
            show: true,
            xAxisIndex: [0, 1],
            type: 'slider',
            bottom: '5%',
            start: 50,
            end: 100,
            textStyle: { color: '#8392A5' }
          }
        ],
        series: [
          {
            name: 'K线',
            type: 'candlestick',
            data: values,
            itemStyle: {
              color: '#ef5350',
              color0: '#26a69a',
              borderColor: '#ef5350',
              borderColor0: '#26a69a'
            }
          },
          {
            name: '成交量',
            type: 'bar',
            xAxisIndex: 1,
            yAxisIndex: 1,
            data: volumes,
            itemStyle: {
              color: (params) => {
                const dataIndex = params.dataIndex
                const item = this.candlestickData[dataIndex]
                return parseFloat(item.close) >= parseFloat(item.open)
                  ? '#ef5350'
                  : '#26a69a'
              }
            }
          }
        ]
      }
      
      this.chart.setOption(option, true)
    },
    
    changePeriod(period) {
      this.period = period
      this.loadData()
    },
    
    changeSession(session) {
      this.tradeSession = session
      this.loadData()
    },
    
    handleResize() {
      if (this.chart) {
        this.chart.resize()
      }
    },
    
    formatDate(timestamp) {
      const date = new Date(timestamp * 1000)
      const year = date.getFullYear()
      const month = String(date.getMonth() + 1).padStart(2, '0')
      const day = String(date.getDate()).padStart(2, '0')
      const hours = String(date.getHours()).padStart(2, '0')
      const minutes = String(date.getMinutes()).padStart(2, '0')
      
      if (this.period.startsWith('min_')) {
        return `${month}-${day} ${hours}:${minutes}`
      } else {
        return `${year}-${month}-${day}`
      }
    },
    
    formatVolume(volume) {
      if (volume >= 100000000) {
        return (volume / 100000000).toFixed(2) + '亿'
      } else if (volume >= 10000) {
        return (volume / 10000).toFixed(2) + '万'
      } else {
        return volume
      }
    },
    
    formatAmount(amount) {
      const num = parseFloat(amount)
      if (num >= 100000000) {
        return (num / 100000000).toFixed(2) + '亿'
      } else if (num >= 10000) {
        return (num / 10000).toFixed(2) + '万'
      } else {
        return num.toFixed(2)
      }
    }
  }
}
</script>

<style scoped lang="scss">
.candlestick-chart {
  background: #252836;
  border-radius: 12px;
  padding: 20px;
  margin-bottom: 20px;
}

.chart-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 20px;
  flex-wrap: wrap;
  gap: 20px;
}

.stock-info {
  h2 {
    margin: 0 0 10px 0;
    color: #fff;
    font-size: 24px;
    
    .symbol {
      color: #8392A5;
      font-size: 18px;
    }
  }
  
  .price-info {
    display: flex;
    align-items: center;
    gap: 15px;
    
    .price {
      font-size: 32px;
      font-weight: bold;
      color: #fff;
      &.up { color: #ef5350; }  // 红色 - 上涨
      &.down { color: #26a69a; }  // 绿色 - 下跌
    }
    
    .change {
      font-size: 18px;
      color: #fff;
      &.up { color: #ef5350; }  // 红色 - 上涨
      &.down { color: #26a69a; }  // 绿色 - 下跌
    }
  }
}

.chart-controls {
  display: flex;
  gap: 15px;
  flex-wrap: wrap;
}

.button-group {
  display: flex;
  gap: 5px;
  background: #1a1d29;
  border-radius: 8px;
  padding: 4px;
  
  button {
    padding: 8px 16px;
    border: none;
    background: transparent;
    color: #8392A5;
    border-radius: 6px;
    cursor: pointer;
    transition: all 0.3s;
    font-size: 14px;
    
    &:hover {
      background: rgba(59, 130, 246, 0.1);
      color: #3b82f6;
    }
    
    &.active {
      background: #3b82f6;
      color: #fff;
    }
  }
}

.chart-container {
  height: 500px;
  background: #1a1d29;
  border-radius: 8px;
}

.chart-footer {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-top: 15px;
  padding-top: 15px;
  border-top: 1px solid #2c2f3a;
  color: #8392A5;
  font-size: 14px;
}
</style>
