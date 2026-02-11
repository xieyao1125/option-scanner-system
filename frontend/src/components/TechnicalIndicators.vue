<template>
  <div class="technical-indicators">
    <div class="indicators-header">
      <h3>技术指标</h3>
      <div class="indicator-selector">
        <el-checkbox-group v-model="selectedIndicators" @change="handleIndicatorChange">
          <el-checkbox label="rsi">RSI</el-checkbox>
          <el-checkbox label="macd">MACD</el-checkbox>
          <el-checkbox label="kdj">KDJ</el-checkbox>
          <el-checkbox label="boll">布林带</el-checkbox>
          <el-checkbox label="ma">均线</el-checkbox>
          <el-checkbox label="volume">成交量</el-checkbox>
        </el-checkbox-group>
      </div>
    </div>
    
    <div class="indicator-charts">
      <!-- RSI -->
      <div v-if="selectedIndicators.includes('rsi')" class="indicator-card">
        <div class="card-header">
          <h4>RSI 相对强弱指标</h4>
          <span class="value" :class="rsiClass">{{ currentRSI }}</span>
          <span class="status">{{ rsiStatus }}</span>
        </div>
        <div ref="rsiChart" class="indicator-chart"></div>
        <div class="indicator-legend">
          <span>超买区 (>70)</span>
          <span>中性区 (30-70)</span>
          <span>超卖区 (<30)</span>
        </div>
      </div>
      
      <!-- MACD -->
      <div v-if="selectedIndicators.includes('macd')" class="indicator-card">
        <div class="card-header">
          <h4>MACD 指标</h4>
          <div class="macd-values">
            <span>DIF: {{ currentMACD.dif }}</span>
            <span>DEA: {{ currentMACD.dea }}</span>
            <span>MACD: {{ currentMACD.macd }}</span>
          </div>
          <span class="status" :class="macdClass">{{ macdStatus }}</span>
        </div>
        <div ref="macdChart" class="indicator-chart"></div>
      </div>
      
      <!-- KDJ -->
      <div v-if="selectedIndicators.includes('kdj')" class="indicator-card">
        <div class="card-header">
          <h4>KDJ 随机指标</h4>
          <div class="kdj-values">
            <span>K: {{ currentKDJ.k }}</span>
            <span>D: {{ currentKDJ.d }}</span>
            <span>J: {{ currentKDJ.j }}</span>
          </div>
        </div>
        <div ref="kdjChart" class="indicator-chart"></div>
      </div>
    </div>
  </div>
</template>

<script>
import * as echarts from 'echarts'
import { formatIndicatorForChart } from '@/utils/indicators'

export default {
  name: 'TechnicalIndicators',
  props: {
    candlestickData: {
      type: Array,
      required: true
    }
  },
  data() {
    return {
      selectedIndicators: ['rsi', 'macd'],
      charts: {},
      indicatorData: {}
    }
  },
  computed: {
    currentRSI() {
      if (!this.indicatorData.rsi) return '--'
      const data = this.indicatorData.rsi.data
      const last = data[data.length - 1]
      return last ? last.toFixed(2) : '--'
    },
    
    rsiClass() {
      const rsi = parseFloat(this.currentRSI)
      if (rsi > 70) return 'overbought'
      if (rsi < 30) return 'oversold'
      return 'neutral'
    },
    
    rsiStatus() {
      const rsi = parseFloat(this.currentRSI)
      if (rsi > 70) return '超买'
      if (rsi < 30) return '超卖'
      return '中性'
    },
    
    currentMACD() {
      if (!this.indicatorData.macd) {
        return { dif: '--', dea: '--', macd: '--' }
      }
      const { dif, dea, macd } = this.indicatorData.macd
      return {
        dif: dif[dif.length - 1]?.toFixed(2) || '--',
        dea: dea[dea.length - 1]?.toFixed(2) || '--',
        macd: macd[macd.length - 1]?.toFixed(2) || '--'
      }
    },
    
    macdClass() {
      const macd = parseFloat(this.currentMACD.macd)
      return macd > 0 ? 'bullish' : 'bearish'
    },
    
    macdStatus() {
      const macd = parseFloat(this.currentMACD.macd)
      return macd > 0 ? '看涨' : '看跌'
    },
    
    currentKDJ() {
      if (!this.indicatorData.kdj) {
        return { k: '--', d: '--', j: '--' }
      }
      const { k, d, j } = this.indicatorData.kdj
      return {
        k: k[k.length - 1]?.toFixed(2) || '--',
        d: d[d.length - 1]?.toFixed(2) || '--',
        j: j[j.length - 1]?.toFixed(2) || '--'
      }
    }
  },
  watch: {
    candlestickData: {
      handler() {
        this.calculateIndicators()
        this.renderCharts()
      },
      deep: true
    }
  },
  mounted() {
    this.calculateIndicators()
    this.initCharts()
    window.addEventListener('resize', this.handleResize)
  },
  beforeUnmount() {
    Object.values(this.charts).forEach(chart => chart.dispose())
    window.removeEventListener('resize', this.handleResize)
  },
  methods: {
    calculateIndicators() {
      if (!this.candlestickData.length) return
      
      this.selectedIndicators.forEach(indicator => {
        this.indicatorData[indicator] = formatIndicatorForChart(
          indicator,
          this.candlestickData
        )
      })
    },
    
    initCharts() {
      this.$nextTick(() => {
        if (this.selectedIndicators.includes('rsi') && this.$refs.rsiChart) {
          this.charts.rsi = echarts.init(this.$refs.rsiChart, 'dark')
          this.renderRSIChart()
        }
        
        if (this.selectedIndicators.includes('macd') && this.$refs.macdChart) {
          this.charts.macd = echarts.init(this.$refs.macdChart, 'dark')
          this.renderMACDChart()
        }
        
        if (this.selectedIndicators.includes('kdj') && this.$refs.kdjChart) {
          this.charts.kdj = echarts.init(this.$refs.kdjChart, 'dark')
          this.renderKDJChart()
        }
      })
    },
    
    renderCharts() {
      if (this.charts.rsi) this.renderRSIChart()
      if (this.charts.macd) this.renderMACDChart()
      if (this.charts.kdj) this.renderKDJChart()
    },
    
    renderRSIChart() {
      if (!this.indicatorData.rsi) return
      
      const dates = this.candlestickData.map((item, index) => index)
      const rsiData = this.indicatorData.rsi.data
      
      const option = {
        backgroundColor: '#1a1d29',
        grid: {
          left: '10%',
          right: '10%',
          top: '15%',
          bottom: '15%'
        },
        xAxis: {
          type: 'category',
          data: dates,
          axisLine: { lineStyle: { color: '#8392A5' } },
          axisLabel: { show: false }
        },
        yAxis: {
          type: 'value',
          min: 0,
          max: 100,
          axisLine: { lineStyle: { color: '#8392A5' } },
          splitLine: { lineStyle: { color: '#2c2f3a' } }
        },
        series: [
          {
            name: 'RSI',
            type: 'line',
            data: rsiData,
            smooth: true,
            lineStyle: { color: '#3b82f6', width: 2 },
            areaStyle: {
              color: {
                type: 'linear',
                x: 0,
                y: 0,
                x2: 0,
                y2: 1,
                colorStops: [
                  { offset: 0, color: 'rgba(59, 130, 246, 0.3)' },
                  { offset: 1, color: 'rgba(59, 130, 246, 0.05)' }
                ]
              }
            }
          }
        ],
        visualMap: {
          show: false,
          pieces: [
            { gt: 70, lte: 100, color: '#ef5350' },
            { gt: 30, lte: 70, color: '#3b82f6' },
            { gt: 0, lte: 30, color: '#26a69a' }
          ],
          outOfRange: { color: '#8392A5' }
        }
      }
      
      this.charts.rsi.setOption(option, true)
    },
    
    renderMACDChart() {
      if (!this.indicatorData.macd) return
      
      const dates = this.candlestickData.map((item, index) => index)
      const { dif, dea, macd } = this.indicatorData.macd
      
      const option = {
        backgroundColor: '#1a1d29',
        legend: {
          data: ['DIF', 'DEA', 'MACD'],
          textStyle: { color: '#8392A5' }
        },
        grid: {
          left: '10%',
          right: '10%',
          top: '20%',
          bottom: '15%'
        },
        xAxis: {
          type: 'category',
          data: dates,
          axisLine: { lineStyle: { color: '#8392A5' } },
          axisLabel: { show: false }
        },
        yAxis: {
          type: 'value',
          axisLine: { lineStyle: { color: '#8392A5' } },
          splitLine: { lineStyle: { color: '#2c2f3a' } }
        },
        series: [
          {
            name: 'DIF',
            type: 'line',
            data: dif,
            smooth: true,
            lineStyle: { color: '#3b82f6', width: 2 }
          },
          {
            name: 'DEA',
            type: 'line',
            data: dea,
            smooth: true,
            lineStyle: { color: '#f59e0b', width: 2 }
          },
          {
            name: 'MACD',
            type: 'bar',
            data: macd,
            itemStyle: {
              color: (params) => {
                return params.value > 0 ? '#ef5350' : '#26a69a'
              }
            }
          }
        ]
      }
      
      this.charts.macd.setOption(option, true)
    },
    
    renderKDJChart() {
      if (!this.indicatorData.kdj) return
      
      const dates = this.candlestickData.map((item, index) => index)
      const { k, d, j } = this.indicatorData.kdj
      
      const option = {
        backgroundColor: '#1a1d29',
        legend: {
          data: ['K', 'D', 'J'],
          textStyle: { color: '#8392A5' }
        },
        grid: {
          left: '10%',
          right: '10%',
          top: '20%',
          bottom: '15%'
        },
        xAxis: {
          type: 'category',
          data: dates,
          axisLine: { lineStyle: { color: '#8392A5' } },
          axisLabel: { show: false }
        },
        yAxis: {
          type: 'value',
          min: 0,
          max: 100,
          axisLine: { lineStyle: { color: '#8392A5' } },
          splitLine: { lineStyle: { color: '#2c2f3a' } }
        },
        series: [
          {
            name: 'K',
            type: 'line',
            data: k,
            smooth: true,
            lineStyle: { color: '#3b82f6', width: 2 }
          },
          {
            name: 'D',
            type: 'line',
            data: d,
            smooth: true,
            lineStyle: { color: '#f59e0b', width: 2 }
          },
          {
            name: 'J',
            type: 'line',
            data: j,
            smooth: true,
            lineStyle: { color: '#ef5350', width: 2 }
          }
        ]
      }
      
      this.charts.kdj.setOption(option, true)
    },
    
    handleIndicatorChange() {
      // 重新计算指标数据
      this.calculateIndicators()
      
      // 销毁不再需要的图表
      Object.keys(this.charts).forEach(key => {
        if (!this.selectedIndicators.includes(key)) {
          this.charts[key].dispose()
          delete this.charts[key]
        }
      })
      
      // 初始化新选择的图表
      this.$nextTick(() => {
        this.initCharts()
      })
    },
    
    handleResize() {
      Object.values(this.charts).forEach(chart => chart.resize())
    }
  }
}
</script>

<style scoped lang="scss">
.technical-indicators {
  background: #252836;
  border-radius: 12px;
  padding: 20px;
  margin-bottom: 20px;
}

.indicators-header {
  margin-bottom: 20px;
  
  h3 {
    margin: 0 0 15px 0;
    color: #fff;
    font-size: 20px;
  }
}

.indicator-selector {
  :deep(.el-checkbox-group) {
    display: flex;
    flex-wrap: wrap;
    gap: 15px;
  }
  
  :deep(.el-checkbox) {
    color: #8392A5;
    
    &.is-checked {
      .el-checkbox__label {
        color: #3b82f6;
      }
    }
  }
}

.indicator-charts {
  display: grid;
  gap: 20px;
}

.indicator-card {
  background: #1a1d29;
  border-radius: 8px;
  padding: 15px;
}

.card-header {
  display: flex;
  align-items: center;
  gap: 15px;
  margin-bottom: 15px;
  flex-wrap: wrap;
  
  h4 {
    margin: 0;
    color: #fff;
    font-size: 16px;
  }
  
  .value {
    font-size: 24px;
    font-weight: bold;
    
    &.overbought { color: #ef5350; }
    &.oversold { color: #26a69a; }
    &.neutral { color: #3b82f6; }
    &.bullish { color: #ef5350; }
    &.bearish { color: #26a69a; }
  }
  
  .status {
    padding: 4px 12px;
    border-radius: 4px;
    font-size: 14px;
    background: rgba(59, 130, 246, 0.1);
    color: #3b82f6;
    
    &.bullish {
      background: rgba(239, 83, 80, 0.1);
      color: #ef5350;
    }
    
    &.bearish {
      background: rgba(38, 166, 154, 0.1);
      color: #26a69a;
    }
  }
  
  .macd-values,
  .kdj-values {
    display: flex;
    gap: 15px;
    color: #8392A5;
    font-size: 14px;
  }
}

.indicator-chart {
  height: 200px;
}

.indicator-legend {
  display: flex;
  justify-content: space-around;
  margin-top: 10px;
  padding-top: 10px;
  border-top: 1px solid #2c2f3a;
  color: #8392A5;
  font-size: 12px;
}
</style>
