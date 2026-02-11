# 股票价格显示修复

## 🐛 问题描述

1. 股票价格没有根据涨跌变换颜色
2. 涨跌幅百分比没有显示

## 🔍 问题原因

### 1. 后端数据缺失

后端 `/api/v1/stocks/{symbol}/price` 接口返回的数据中没有 `change_val`（涨跌额）和 `change_rate`（涨跌幅）字段。

**后端返回数据：**
```json
{
  "symbol": "700.HK",
  "last_done": "560.000",
  "prev_close": "547.500",
  "open": "550.000",
  "high": "562.500",
  "low": "550.000",
  "timestamp": 1770624510,
  "volume": 26375723,
  "turnover": "14680203940.000",
  "trade_status": 0
}
```

**缺失字段：**
- `change_val` - 涨跌额
- `change_rate` - 涨跌幅

### 2. 前端未计算涨跌数据

前端直接使用后端返回的数据，没有计算涨跌额和涨跌幅。

## ✅ 解决方案

### 1. 前端计算涨跌数据

在 `loadLatestPrice()` 方法中添加计算逻辑：

```javascript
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
}
```

### 2. 修复颜色判断逻辑

更新 `priceClass` 计算属性，使用实际价格差值判断涨跌：

```javascript
computed: {
  priceClass() {
    if (!this.latestPrice) return ''
    const lastDone = parseFloat(this.latestPrice.last_done)
    const prevClose = parseFloat(this.latestPrice.prev_close)
    const change = lastDone - prevClose
    return change > 0 ? 'up' : change < 0 ? 'down' : ''
  }
}
```

### 3. 颜色方案

**中国市场习惯：**
- 🔴 红色 (#ef5350) - 上涨
- 🟢 绿色 (#26a69a) - 下跌

**CSS 样式：**
```scss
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
```

## 📊 显示效果

### 上涨情况

```
腾讯控股 (700.HK)
560.00          +12.50 (+2.28%)
  🔴              🔴
```

### 下跌情况

```
腾讯控股 (700.HK)
535.00          -12.50 (-2.28%)
  🟢              🟢
```

### 平盘情况

```
腾讯控股 (700.HK)
547.50          0.00 (0.00%)
  ⚪              ⚪
```

## 🧪 测试验证

### 测试步骤

1. **访问股票详情页**
   ```
   http://localhost:3000/stock/700.HK?name=腾讯控股
   ```

2. **检查价格显示**
   - 当前价格显示正确
   - 涨跌额显示（带正负号）
   - 涨跌幅显示（带正负号和百分号）

3. **检查颜色**
   - 上涨时价格和涨跌幅显示为红色
   - 下跌时价格和涨跌幅显示为绿色
   - 平盘时显示为白色

### 测试用例

#### 用例1：上涨股票

**数据：**
- 当前价：560.00
- 昨收价：547.50
- 涨跌额：+12.50
- 涨跌幅：+2.28%

**预期结果：**
- ✅ 价格显示为红色
- ✅ 涨跌额显示 "+12.50"
- ✅ 涨跌幅显示 "+2.28%"
- ✅ 涨跌数据显示为红色

#### 用例2：下跌股票

**数据：**
- 当前价：535.00
- 昨收价：547.50
- 涨跌额：-12.50
- 涨跌幅：-2.28%

**预期结果：**
- ✅ 价格显示为绿色
- ✅ 涨跌额显示 "-12.50"
- ✅ 涨跌幅显示 "-2.28%"
- ✅ 涨跌数据显示为绿色

#### 用例3：平盘股票

**数据：**
- 当前价：547.50
- 昨收价：547.50
- 涨跌额：0.00
- 涨跌幅：0.00%

**预期结果：**
- ✅ 价格显示为白色
- ✅ 涨跌额显示 "0.00"
- ✅ 涨跌幅显示 "0.00%"
- ✅ 涨跌数据显示为白色

## 📝 计算公式

### 涨跌额
```
涨跌额 = 当前价 - 昨收价
```

### 涨跌幅
```
涨跌幅 = (涨跌额 / 昨收价) × 100%
```

### 示例计算

**已知：**
- 当前价：560.00
- 昨收价：547.50

**计算：**
```
涨跌额 = 560.00 - 547.50 = 12.50
涨跌幅 = (12.50 / 547.50) × 100% = 2.28%
```

## 🎨 界面布局

```
┌─────────────────────────────────────────┐
│ 腾讯控股 (700.HK)                        │
│                                          │
│ 560.00    +12.50 (+2.28%)               │
│   🔴         🔴                          │
│                                          │
│ [日K] [周K] [月K]  [盘中] [盘前] [盘后] │
└─────────────────────────────────────────┘
```

## 🔧 修改的文件

- `frontend/src/components/CandlestickChart.vue`
  - 修改 `loadLatestPrice()` 方法，添加涨跌计算
  - 修改 `priceClass` 计算属性，使用价格差值判断
  - 样式已存在，无需修改

## ✅ 修复完成

股票价格显示功能已完善：
- ✅ 显示当前价格
- ✅ 显示涨跌额（带正负号）
- ✅ 显示涨跌幅（带正负号和百分号）
- ✅ 根据涨跌变换颜色（红涨绿跌）
- ✅ 平盘时显示白色

用户现在可以清晰地看到股票的实时价格和涨跌情况！🎉

## 📌 注意事项

### 1. 数据更新频率

当前实现在页面加载时获取一次价格数据。如需实时更新，可以：
- 添加定时刷新（setInterval）
- 使用 WebSocket 推送
- 添加手动刷新按钮

### 2. 颜色方案

当前使用中国市场习惯（红涨绿跌）。如需切换到国际市场习惯（绿涨红跌），只需交换颜色值：

```scss
&.up { color: #26a69a; }  // 绿色 - 上涨
&.down { color: #ef5350; }  // 红色 - 下跌
```

### 3. 精度控制

当前涨跌额和涨跌幅保留2位小数。如需调整精度，修改 `toFixed()` 参数：

```javascript
change_val: changeVal.toFixed(3)  // 3位小数
change_rate: changeRate.toFixed(3)  // 3位小数
```

### 4. 特殊情况处理

- 昨收价为0时，涨跌幅显示为0%
- 停牌股票可能需要特殊标识
- 新股上市首日可能没有昨收价
