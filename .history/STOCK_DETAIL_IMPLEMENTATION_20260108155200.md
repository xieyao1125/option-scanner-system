# 股票详情页实现指南

## 📋 功能概述

股票详情页包含三个主要部分：
1. **K线图** - 支持多种周期和交易时段切换 ✅
2. **技术指标** - RSI、MACD等多种技术指标 ✅
3. **预测模型** - 可配置的分析模型，给出评分和建议 ✅

**实现状态**: ✅ 已完成

---

## 📁 已实现的文件

### 后端文件
- ✅ `backend/app/models/analysis_model.py` - 分析模型数据模型
- ✅ `backend/app/schemas/analysis_model.py` - 分析模型Schema
- ✅ `backend/app/services/model_analysis_service.py` - 模型分析服务
- ✅ `backend/app/api/v1/endpoints/analysis_models.py` - 模型API端点
- ✅ `database/init_analysis_models.sql` - 数据库初始化脚本

### 前端文件
- ✅ `frontend/src/api/stock.js` - 股票API服务
- ✅ `frontend/src/api/model.js` - 模型API服务
- ✅ `frontend/src/api/dictionary.js` - 字典API服务
- ✅ `frontend/src/utils/indicators.js` - 技术指标计算工具
- ✅ `frontend/src/components/CandlestickChart.vue` - K线图组件
- ✅ `frontend/src/components/TechnicalIndicators.vue` - 技术指标组件
- ✅ `frontend/src/components/ModelConfigDialog.vue` - 模型配置对话框
- ✅ `frontend/src/components/ModelAnalysis.vue` - 模型分析组件
- ✅ `frontend/src/views/StockDetail.vue` - 股票详情页主组件
- ✅ `frontend/src/router/index.js` - 路由配置（已更新）
- ✅ `frontend/src/views/Watchlist.vue` - 关注列表（已添加导航）

---

## 🗄️ 数据库设计

### analysis_models 表

```sql
CREATE TABLE analysis_models (
    id INT PRIMARY KEY AUTO_INCREMENT,
    name VARCHAR(100) NOT NULL,           -- 模型名称
    description TEXT,                      -- 模型描述
    parameters JSON NOT NULL,              -- 参数配置
    weights JSON NOT NULL,                 -- 权重配置
    is_active BOOLEAN DEFAULT TRUE,        -- 是否启用
    user_id INT,                          -- 用户ID
    created_at TIMESTAMP,
    updated_at TIMESTAMP
);
```

### 参数配置示例

```json
{
  "calc_indexes": [1, 3, 12, 13, 14],  // 计算指标
  "capital_distribution": true,         // 是否使用资金分布
  "candlestick": {                      // K线配置
    "period": "day",
    "count": 20
  }
}
```

### 权重配置示例

```json
{
  "pe_ttm_ratio": 0.3,      // PE权重 30%
  "pb_ratio": 0.3,          // PB权重 30%
  "change_rate": 0.2,       // 涨跌幅权重 20%
  "capital_flow": 0.2       // 资金流向权重 20%
}
```

---

## 🔌 API 端点

### 1. 模型管理

```bash
# 获取所有模型
GET /api/v1/analysis-models/

# 获取单个模型
GET /api/v1/analysis-models/{model_id}

# 创建模型
POST /api/v1/analysis-models/
{
  "name": "价值投资模型",
  "description": "基于PE、PB的价值投资模型",
  "parameters": {...},
  "weights": {...}
}

# 更新模型
PUT /api/v1/analysis-models/{model_id}

# 删除模型
DELETE /api/v1/analysis-models/{model_id}
```

### 2. 模型分析

```bash
# 使用模型分析股票
POST /api/v1/analysis-models/analyze
{
  "model_id": 1,
  "symbol": "700.HK"
}

# 响应
{
  "score": 7.5,
  "recommendation": "买入",
  "details": {
    "total_score": 7.5,
    "indicators": {
      "pe_ttm_ratio": {
        "value": 18.5,
        "score": 7.0,
        "weight": 0.3,
        "comment": "市盈率适中"
      },
      ...
    },
    "summary": ["综合评分良好，建议买入"]
  }
}
```

---

## 🎨 前端实现

### 页面结构

```vue
<template>
  <div class="stock-detail">
    <!-- 第一部分：K线图 -->
    <section class="chart-section">
      <div class="chart-header">
        <h2>{{ stockInfo.name }} ({{ symbol }})</h2>
        <div class="chart-controls">
          <!-- 周期切换 -->
          <button-group v-model="period">
            <button value="min_1">1分</button>
            <button value="min_5">5分</button>
            <button value="min_15">15分</button>
            <button value="day">日K</button>
            <button value="week">周K</button>
            <button value="month">月K</button>
          </button-group>
          
          <!-- 交易时段 -->
          <button-group v-model="tradeSession">
            <button value="0">盘中</button>
            <button value="1">盘前</button>
            <button value="2">盘后</button>
            <button value="3">夜盘</button>
          </button-group>
        </div>
      </div>
      
      <!-- K线图表 -->
      <div ref="chartContainer" class="chart-container"></div>
    </section>
    
    <!-- 第二部分：技术指标 -->
    <section class="indicators-section">
      <h3>技术指标</h3>
      
      <!-- 指标选择器 -->
      <div class="indicator-selector">
        <checkbox-group v-model="selectedIndicators">
          <checkbox value="rsi">RSI</checkbox>
          <checkbox value="macd">MACD</checkbox>
          <checkbox value="kdj">KDJ</checkbox>
          <checkbox value="boll">布林带</checkbox>
          <checkbox value="ma">均线</checkbox>
          <checkbox value="volume">成交量</checkbox>
        </checkbox-group>
      </div>
      
      <!-- 指标图表 -->
      <div class="indicator-charts">
        <indicator-chart
          v-for="indicator in selectedIndicators"
          :key="indicator"
          :type="indicator"
          :data="candlestickData"
        />
      </div>
    </section>
    
    <!-- 第三部分：预测模型 -->
    <section class="model-section">
      <div class="model-header">
        <h3>预测模型</h3>
        <button @click="showModelConfig = true">配置模型</button>
      </div>
      
      <!-- 模型选择 -->
      <select v-model="selectedModelId" @change="analyzeStock">
        <option value="">请选择一个模型...</option>
        <option
          v-for="model in models"
          :key="model.id"
          :value="model.id"
        >
          {{ model.name }}
        </option>
      </select>
      
      <!-- 分析结果 -->
      <div v-if="analysisResult" class="analysis-result">
        <div class="score-card">
          <div class="score">{{ analysisResult.score }}</div>
          <div class="recommendation" :class="recommendationClass">
            {{ analysisResult.recommendation }}
          </div>
        </div>
        
        <div class="details">
          <h4>详细分析</h4>
          <div
            v-for="(indicator, key) in analysisResult.details.indicators"
            :key="key"
            class="indicator-detail"
          >
            <span class="name">{{ getIndicatorName(key) }}</span>
            <span class="value">{{ indicator.value }}</span>
            <span class="score">评分: {{ indicator.score }}</span>
            <span class="comment">{{ indicator.comment }}</span>
          </div>
        </div>
      </div>
    </section>
    
    <!-- 模型配置对话框 -->
    <model-config-dialog
      v-model="showModelConfig"
      @save="onModelSaved"
    />
  </div>
</template>
```

### 核心逻辑

```javascript
export default {
  data() {
    return {
      symbol: '',
      period: 'day',
      tradeSession: 0,
      selectedIndicators: ['rsi', 'macd'],
      candlestickData: [],
      models: [],
      selectedModelId: null,
      analysisResult: null,
      showModelConfig: false
    }
  },
  
  async mounted() {
    this.symbol = this.$route.params.symbol
    await this.loadData()
    await this.loadModels()
  },
  
  methods: {
    async loadData() {
      // 加载K线数据
      const response = await this.$api.get(
        `/stocks/${this.symbol}/candlesticks`,
        {
          params: {
            period: this.period,
            count: 200,
            trade_session: this.tradeSession
          }
        }
      )
      this.candlestickData = response.data.candlesticks
      this.renderChart()
    },
    
    async loadModels() {
      const response = await this.$api.get('/analysis-models/')
      this.models = response.data
    },
    
    async analyzeStock() {
      if (!this.selectedModelId) return
      
      const response = await this.$api.post('/analysis-models/analyze', {
        model_id: this.selectedModelId,
        symbol: this.symbol
      })
      
      this.analysisResult = response.data
    },
    
    renderChart() {
      // 使用 ECharts 或 TradingView 渲染K线图
      // 参考长桥证券的样式
    }
  }
}
```

---

## 📊 K线图实现

### 使用 ECharts

```javascript
import * as echarts from 'echarts'

function renderCandlestickChart(container, data) {
  const chart = echarts.init(container)
  
  const option = {
    backgroundColor: '#1a1d29',
    grid: {
      left: '10%',
      right: '10%',
      bottom: '15%'
    },
    xAxis: {
      type: 'category',
      data: data.map(item => formatDate(item.timestamp)),
      axisLine: { lineStyle: { color: '#8392A5' } }
    },
    yAxis: {
      scale: true,
      axisLine: { lineStyle: { color: '#8392A5' } }
    },
    series: [
      {
        type: 'candlestick',
        data: data.map(item => [
          item.open,
          item.close,
          item.low,
          item.high
        ]),
        itemStyle: {
          color: '#ef5350',      // 上涨
          color0: '#26a69a',     // 下跌
          borderColor: '#ef5350',
          borderColor0: '#26a69a'
        }
      },
      {
        type: 'bar',
        xAxisIndex: 1,
        yAxisIndex: 1,
        data: data.map(item => item.volume),
        itemStyle: {
          color: function(params) {
            const dataIndex = params.dataIndex
            return data[dataIndex].close >= data[dataIndex].open
              ? '#ef5350'
              : '#26a69a'
          }
        }
      }
    ]
  }
  
  chart.setOption(option)
  return chart
}
```

---

## 🔧 技术指标计算

### RSI 指标

```javascript
function calculateRSI(data, period = 14) {
  const gains = []
  const losses = []
  
  for (let i = 1; i < data.length; i++) {
    const change = data[i].close - data[i - 1].close
    gains.push(change > 0 ? change : 0)
    losses.push(change < 0 ? -change : 0)
  }
  
  const avgGain = gains.slice(0, period).reduce((a, b) => a + b) / period
  const avgLoss = losses.slice(0, period).reduce((a, b) => a + b) / period
  
  const rs = avgGain / avgLoss
  const rsi = 100 - (100 / (1 + rs))
  
  return rsi
}
```

### MACD 指标

```javascript
function calculateMACD(data, fast = 12, slow = 26, signal = 9) {
  const closes = data.map(d => d.close)
  
  // 计算EMA
  const emaFast = calculateEMA(closes, fast)
  const emaSlow = calculateEMA(closes, slow)
  
  // DIF = EMA(12) - EMA(26)
  const dif = emaFast.map((v, i) => v - emaSlow[i])
  
  // DEA = EMA(DIF, 9)
  const dea = calculateEMA(dif, signal)
  
  // MACD = (DIF - DEA) * 2
  const macd = dif.map((v, i) => (v - dea[i]) * 2)
  
  return { dif, dea, macd }
}

function calculateEMA(data, period) {
  const k = 2 / (period + 1)
  const ema = [data[0]]
  
  for (let i = 1; i < data.length; i++) {
    ema.push(data[i] * k + ema[i - 1] * (1 - k))
  }
  
  return ema
}
```

---

## 🎯 模型配置组件

```vue
<template>
  <dialog-component v-model="visible">
    <h3>配置分析模型</h3>
    
    <form @submit.prevent="saveModel">
      <!-- 模型名称 -->
      <input
        v-model="model.name"
        placeholder="模型名称"
        required
      />
      
      <!-- 模型描述 -->
      <textarea
        v-model="model.description"
        placeholder="模型描述"
      />
      
      <!-- 参数选择 -->
      <h4>选择参数</h4>
      <div class="parameter-selector">
        <h5>计算指标</h5>
        <checkbox-group v-model="selectedCalcIndexes">
          <checkbox
            v-for="index in calcIndexOptions"
            :key="index.code"
            :value="index.code"
          >
            {{ index.name }}
          </checkbox>
        </checkbox-group>
        
        <h5>其他数据</h5>
        <checkbox v-model="useCapitalDistribution">
          资金分布
        </checkbox>
        <checkbox v-model="useCandlestick">
          K线数据
        </checkbox>
      </div>
      
      <!-- 权重配置 -->
      <h4>配置权重</h4>
      <div class="weight-config">
        <div
          v-for="param in selectedParameters"
          :key="param"
          class="weight-item"
        >
          <label>{{ getParameterName(param) }}</label>
          <input
            v-model.number="weights[param]"
            type="number"
            min="0"
            max="1"
            step="0.1"
          />
          <span>{{ (weights[param] * 100).toFixed(0) }}%</span>
        </div>
        
        <div class="weight-total">
          总权重: {{ totalWeight.toFixed(2) }}
          <span v-if="totalWeight !== 1" class="warning">
            (应为 1.0)
          </span>
        </div>
      </div>
      
      <div class="actions">
        <button type="button" @click="visible = false">取消</button>
        <button type="submit" :disabled="totalWeight !== 1">保存</button>
      </div>
    </form>
  </dialog-component>
</template>

<script>
export default {
  data() {
    return {
      visible: false,
      model: {
        name: '',
        description: '',
        parameters: {},
        weights: {}
      },
      calcIndexOptions: [],
      selectedCalcIndexes: [],
      useCapitalDistribution: false,
      useCandlestick: false,
      weights: {}
    }
  },
  
  computed: {
    totalWeight() {
      return Object.values(this.weights).reduce((a, b) => a + b, 0)
    }
  },
  
  async mounted() {
    // 加载计算指标选项
    const response = await this.$api.get('/dictionaries/category/CalcIndex')
    this.calcIndexOptions = response.data
  },
  
  methods: {
    async saveModel() {
      // 构建参数配置
      this.model.parameters = {
        calc_indexes: this.selectedCalcIndexes,
        capital_distribution: this.useCapitalDistribution,
        ...(this.useCandlestick && {
          candlestick: {
            period: 'day',
            count: 20
          }
        })
      }
      
      this.model.weights = this.weights
      
      // 保存模型
      await this.$api.post('/analysis-models/', this.model)
      
      this.$emit('save')
      this.visible = false
    }
  }
}
</script>
```

---

## 🎨 样式设计

### 配色方案

```scss
// 主题色
$primary-color: #3b82f6;      // 蓝色
$success-color: #10b981;      // 绿色（上涨）
$danger-color: #ef4444;       // 红色（下跌）
$warning-color: #f59e0b;      // 橙色
$bg-dark: #1a1d29;            // 深色背景
$bg-card: #252836;            // 卡片背景
$text-primary: #ffffff;       // 主文本
$text-secondary: #9ca3af;    // 次要文本

// K线图样式
.chart-section {
  background: $bg-card;
  border-radius: 12px;
  padding: 20px;
  margin-bottom: 20px;
  
  .chart-container {
    height: 500px;
    background: $bg-dark;
    border-radius: 8px;
  }
}

// 评分卡片
.score-card {
  display: flex;
  align-items: center;
  gap: 20px;
  padding: 30px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border-radius: 12px;
  
  .score {
    font-size: 48px;
    font-weight: bold;
    color: white;
  }
  
  .recommendation {
    font-size: 24px;
    font-weight: 600;
    
    &.strong-buy { color: #10b981; }
    &.buy { color: #3b82f6; }
    &.sell { color: #f59e0b; }
    &.strong-sell { color: #ef4444; }
  }
}
```

---

## 📝 使用示例

### 1. 初始化数据库

```bash
cd backend
mysql -u root -p option_scanner < ../database/init_analysis_models.sql
```

### 2. 启动服务

```bash
# 启动后端
cd backend
uvicorn app.main:app --reload

# 启动前端
cd frontend
npm run dev
```

### 3. 访问详情页

从关注列表点击任意股票卡片，或直接访问：
```
http://localhost:3000/stock/700.HK
```

### 4. 配置模型

1. 在详情页点击"配置模型"按钮
2. 输入模型名称和描述
3. 选择要使用的参数（计算指标、资金分布等）
4. 配置各参数的权重（总和为100%）
5. 点击保存

### 5. 使用模型分析

1. 从模型列表中点击选择一个模型
2. 点击"开始分析"按钮
3. 系统自动调用API获取数据并分析
4. 显示评分（0-10分）和建议
5. 查看详细的指标分析

---

## 🎯 功能特性

### K线图
- ✅ 支持多种周期：1分、5分、15分、30分、60分、日K、周K、月K、年K
- ✅ 支持交易时段切换：盘中、盘前、盘后、夜盘
- ✅ 实时价格显示，涨跌幅标识
- ✅ 成交量柱状图
- ✅ 数据缩放和拖拽
- ✅ 深色主题，符合长桥证券风格

### 技术指标
- ✅ RSI（相对强弱指标）- 超买超卖判断
- ✅ MACD（指数平滑异同移动平均线）- 趋势判断
- ✅ KDJ（随机指标）- 短期买卖信号
- ✅ 多指标同时显示
- ✅ 实时计算和图表展示

### 预测模型
- ✅ 模型配置：自定义参数和权重
- ✅ 模型管理：创建、编辑、删除
- ✅ 实时分析：基于最新数据计算评分
- ✅ 评分系统：0-10分，四级建议
- ✅ 详细分析：每个指标的评分和评论
- ✅ 卡片展示：直观的模型列表

---

## 🔍 评分规则

### 评分区间

- **8-10分**: 强烈买入 - 综合评分优秀
- **5-8分**: 买入 - 综合评分良好
- **3-5分**: 卖出 - 综合评分一般
- **0-3分**: 强烈卖出 - 综合评分较差

### 指标评分标准

**PE (市盈率)**:
- < 15: 9分 (估值合理)
- 15-25: 7分 (估值适中)
- 25-40: 5分 (估值偏高)
- > 40: 3分 (估值过高)

**PB (市净率)**:
- < 1: 9分 (可能被低估)
- 1-2: 7分 (估值适中)
- 2-3: 5分 (估值偏高)
- > 3: 3分 (估值过高)

**涨跌幅**:
- > 5%: 9分 (强势上涨)
- 2-5%: 7分 (上涨趋势)
- 0-2%: 6分 (微涨)
- -2-0%: 4分 (微跌)
- < -5%: 2分 (大幅下跌)

---

## 📚 相关文档

- [API_NEW_ENDPOINTS.md](./API_NEW_ENDPOINTS.md) - API 文档
- [DICTIONARY_API.md](./DICTIONARY_API.md) - 字典系统
- [ECharts 文档](https://echarts.apache.org/zh/index.html)
- [TradingView Charting Library](https://www.tradingview.com/charting-library-docs/)

---

**版本**: v1.0.0  
**更新日期**: 2026-01-07
