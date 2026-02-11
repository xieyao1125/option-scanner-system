# 策略模块 - 快速开始指南

## ✅ 已完成的工作

### 后端 (Python/FastAPI)
- ✅ 数据库表 `strategies` 已创建
- ✅ 3个示例策略已插入
- ✅ RESTful API 接口已实现
- ✅ 安全沙箱执行引擎已完成
- ✅ JavaScript 到 Python 代码转换器已实现
- ✅ 所有接口测试通过

### 前端 (Vue3/Element Plus)
- ✅ 策略列表页面已创建 (`/strategy`)
- ✅ 卡片式布局，美观大方
- ✅ 搜索功能已实现
- ✅ 新增/编辑对话框已完成
- ✅ 代码编辑器已集成
- ✅ 路由和菜单已配置

## 🚀 立即使用

### 1. 访问策略页面

打开浏览器访问：**http://localhost:3000/strategy**

你会看到：
- 顶部搜索栏
- 3个预置的示例策略卡片
- 每个卡片显示策略名称、代码、创建时间
- 编辑和删除按钮

### 2. 查看示例策略

系统已预置3个策略：

#### 策略 1: 均线突破策略
```javascript
// 均线突破策略
if (close > ma20 && close > ma5 && volume > avgVolume * 1.2) {
    signal = "BUY";
    msg = "价格突破20日均线，且放量，建议买入";
} else if (close < ma20 && close < ma5) {
    signal = "SELL";
    msg = "价格跌破均线，建议卖出";
} else {
    signal = "HOLD";
    msg = "无明确信号，持有观望";
}
```

#### 策略 2: RSI超买超卖策略
```javascript
// RSI超买超卖策略
if (rsi < 30 && close > ma5) {
    signal = "BUY";
    msg = "RSI超卖区域，且价格在5日均线上方，建议买入";
} else if (rsi > 70) {
    signal = "SELL";
    msg = "RSI超买区域，建议卖出";
} else {
    signal = "HOLD";
    msg = "RSI中性区域，持有观望";
}
```

#### 策略 3: 放量突破策略
```javascript
// 放量突破策略
const volumeRatio = volume / avgVolume;
const priceChange = (close - open) / open * 100;

if (volumeRatio > 2 && priceChange > 3 && close > high * 0.98) {
    signal = "BUY";
    msg = `放量${volumeRatio.toFixed(2)}倍，涨幅${priceChange.toFixed(2)}%，强势突破`;
} else if (volumeRatio > 2 && priceChange < -3) {
    signal = "SELL";
    msg = `放量下跌${Math.abs(priceChange).toFixed(2)}%，建议离场`;
} else {
    signal = "HOLD";
    msg = "无明确信号";
}
```

### 3. 创建新策略

点击右上角"新建策略"按钮：

1. 输入策略名称
2. 输入策略描述（可选）
3. 在代码编辑器中编写策略代码
4. 点击"保存"

**注意事项：**
- 策略代码必须设置 `signal` 变量（"BUY"/"SELL"/"HOLD"）
- 策略代码必须设置 `msg` 变量（说明信息）
- 支持 JavaScript 风格语法，会自动转换为 Python 执行

### 4. 编辑策略

点击策略卡片上的"编辑"按钮，修改后保存。

### 5. 删除策略

点击策略卡片上的"删除"按钮，确认后删除。

### 6. 搜索策略

在顶部搜索框输入关键词，实时过滤策略列表。

## 📝 策略编写指南

### 可用变量

在策略代码中，你可以使用以下变量：

**价格数据：**
- `price` - 当前价格
- `open` - 开盘价
- `close` - 收盘价
- `high` - 最高价
- `low` - 最低价

**成交量：**
- `volume` - 当前成交量
- `avgVolume` - 平均成交量

**均线：**
- `ma5` - 5日均线
- `ma10` - 10日均线
- `ma20` - 20日均线
- `ma60` - 60日均线

**技术指标：**
- `rsi` - RSI指标
- `macd` - MACD值
- `macd_signal` - MACD信号线
- `macd_hist` - MACD柱状图
- `kdj_k` - KDJ-K值
- `kdj_d` - KDJ-D值
- `kdj_j` - KDJ-J值

**持仓信息：**
- `position` - 当前持仓数量
- `cash` - 可用资金
- `cost` - 持仓成本

### 语法规则

1. **支持 JavaScript 风格：**
   - 使用 `&&` 表示"且"（会自动转换为 `and`）
   - 使用 `||` 表示"或"（会自动转换为 `or`）
   - 使用 `//` 写注释
   - 使用 `{}` 包裹代码块
   - 使用 `;` 结束语句（可选）

2. **必须设置返回值：**
   ```javascript
   signal = "BUY";   // 或 "SELL" 或 "HOLD"
   msg = "买入信号说明";
   ```

3. **可以使用变量：**
   ```javascript
   const ratio = volume / avgVolume;
   const change = (close - open) / open * 100;
   ```

4. **可以使用数学函数：**
   ```javascript
   Math.abs(value)
   Math.max(a, b)
   Math.min(a, b)
   value.toFixed(2)
   ```

### 示例：简单的MACD策略

```javascript
// MACD金叉死叉策略
if (macd > macd_signal && macd_hist > 0) {
    signal = "BUY";
    msg = "MACD金叉，建议买入";
} else if (macd < macd_signal && macd_hist < 0) {
    signal = "SELL";
    msg = "MACD死叉，建议卖出";
} else {
    signal = "HOLD";
    msg = "无明确信号";
}
```

## 🔧 API 测试

### 使用 curl 测试

```bash
# 1. 获取策略列表
curl http://localhost:8000/api/v1/strategies

# 2. 搜索策略
curl "http://localhost:8000/api/v1/strategies?keyword=均线"

# 3. 执行策略
curl -X POST http://localhost:8000/api/v1/strategies/execute \
  -H "Content-Type: application/json" \
  -d '{
    "strategy_id": 1,
    "context": {
      "close": 150.5,
      "ma20": 147.0,
      "ma5": 149.0,
      "volume": 1000000,
      "avgVolume": 800000
    }
  }'

# 4. 获取可用变量
curl http://localhost:8000/api/v1/strategies/variables/available
```

### 使用 Python 测试

```bash
cd backend
python test_strategy.py
```

## 🎯 下一步集成

### 在股票详情页使用策略

你可以在 `StockDetail.vue` 中集成策略执行功能：

```javascript
import { getStrategyList, executeStrategy } from '@/api/strategy'

// 获取策略列表
const strategies = await getStrategyList({ page: 1, page_size: 100 })

// 执行策略
const result = await executeStrategy({
  strategy_id: selectedStrategyId,
  context: {
    close: stockData.close,
    open: stockData.open,
    high: stockData.high,
    low: stockData.low,
    volume: stockData.volume,
    avgVolume: stockData.avgVolume,
    ma5: indicators.ma5,
    ma10: indicators.ma10,
    ma20: indicators.ma20,
    rsi: indicators.rsi,
    // ... 其他指标
  }
})

// 显示信号
console.log(result.signal)  // "BUY" / "SELL" / "HOLD"
console.log(result.msg)     // 信号说明
```

## 🔒 安全特性

- ✅ 代码在沙箱中执行，无法访问系统资源
- ✅ 禁止使用危险关键字（import, eval, exec, open, file等）
- ✅ 只能使用预定义的变量和函数
- ✅ 执行超时自动终止
- ✅ 异常自动捕获和处理

## 📊 当前状态

- **后端服务：** ✅ 运行中 (http://localhost:8000)
- **前端服务：** ✅ 运行中 (http://localhost:3000)
- **数据库：** ✅ 已初始化，包含3个示例策略
- **API接口：** ✅ 全部测试通过
- **前端页面：** ✅ 可直接访问使用

## 🎉 完成！

你现在可以：
1. 访问 http://localhost:3000/strategy 查看策略列表
2. 创建、编辑、删除策略
3. 通过 API 执行策略获取交易信号
4. 在股票详情页集成策略功能

所有代码都是可直接运行的，无需额外配置！
