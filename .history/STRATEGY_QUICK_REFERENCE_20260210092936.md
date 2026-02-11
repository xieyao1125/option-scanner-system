# 策略代码快速参考卡

## 基础模板

```javascript
// 策略名称
if (条件1) {
    signal = "BUY";
    msg = "买入原因";
} else if (条件2) {
    signal = "SELL";
    msg = "卖出原因";
} else {
    signal = "HOLD";
    msg = "持有原因";
}
```

## 常用变量

| 变量 | 说明 | 示例值 |
|-----|------|--------|
| `close` | 收盘价 | 105.0 |
| `open` | 开盘价 | 100.0 |
| `high` | 最高价 | 106.0 |
| `low` | 最低价 | 99.0 |
| `volume` | 成交量 | 2000000 |
| `avgVolume` | 平均成交量 | 800000 |
| `ma5` | 5日均线 | 102.0 |
| `ma20` | 20日均线 | 98.0 |
| `rsi` | RSI指标 | 65.5 |

## 常用条件

### 价格突破
```javascript
// 突破均线
if (close > ma20) { ... }

// 突破前高
if (close > high) { ... }

// 涨幅超过3%
if ((close - open) / open > 0.03) { ... }
```

### 成交量
```javascript
// 放量（超过平均2倍）
if (volume > avgVolume * 2) { ... }

// 缩量（低于平均50%）
if (volume < avgVolume * 0.5) { ... }
```

### RSI指标
```javascript
// 超卖
if (rsi < 30) { ... }

// 超买
if (rsi > 70) { ... }

// 中性
if (rsi > 40 && rsi < 60) { ... }
```

### 均线趋势
```javascript
// 多头排列
if (ma5 > ma20 && ma20 > ma60) { ... }

// 空头排列
if (ma5 < ma20 && ma20 < ma60) { ... }

// 金叉
if (ma5 > ma20 && close > ma5) { ... }
```

## 常用计算

### 涨跌幅
```javascript
const priceChange = (close - open) / open * 100;
// 结果：5.0 表示涨5%
```

### 成交量比率
```javascript
const volumeRatio = volume / avgVolume;
// 结果：2.5 表示成交量是平均的2.5倍
```

### 价格位置
```javascript
const pricePosition = (close - low) / (high - low);
// 结果：0.8 表示价格在当日区间的80%位置
```

### 均线距离
```javascript
const maDistance = (close - ma20) / ma20 * 100;
// 结果：5.0 表示价格在均线上方5%
```

## 格式化输出

### 保留小数
```javascript
// 保留2位小数
volumeRatio.toFixed(2)  // "2.50"
priceChange.toFixed(2)  // "5.00"
```

### 模板字符串
```javascript
// 基础用法
msg = `当前价格: ${close}`;

// 带格式化
msg = `放量${volumeRatio.toFixed(2)}倍，涨幅${priceChange.toFixed(2)}%`;

// 多行
msg = `
  价格: ${close}
  成交量: ${volume}
  信号: 买入
`;
```

## 逻辑运算

### AND（且）
```javascript
// 多个条件同时满足
if (close > ma20 && volume > avgVolume && rsi < 70) {
    signal = "BUY";
}
```

### OR（或）
```javascript
// 任一条件满足
if (rsi < 30 || rsi > 70) {
    signal = "SELL";
}
```

### NOT（非）
```javascript
// 条件不满足
if (!(close > ma20)) {
    signal = "SELL";
}
```

### 组合
```javascript
// 复杂条件
if ((close > ma20 && volume > avgVolume) || rsi < 30) {
    signal = "BUY";
}
```

## 数学函数

```javascript
Math.abs(-5)      // 5 (绝对值)
Math.floor(5.8)   // 5 (向下取整)
Math.ceil(5.2)    // 6 (向上取整)
Math.round(5.5)   // 6 (四舍五入)
```

## 完整示例

### 简单策略
```javascript
// 均线突破
if (close > ma20) {
    signal = "BUY";
    msg = "突破20日均线";
} else {
    signal = "HOLD";
    msg = "观望";
}
```

### 中等策略
```javascript
// RSI + 均线
if (rsi < 30 && close > ma5) {
    signal = "BUY";
    msg = `RSI超卖(${rsi.toFixed(1)})且价格在均线上方`;
} else if (rsi > 70) {
    signal = "SELL";
    msg = `RSI超买(${rsi.toFixed(1)})`;
} else {
    signal = "HOLD";
    msg = "观望";
}
```

### 复杂策略
```javascript
// 多指标综合
const volumeRatio = volume / avgVolume;
const priceChange = (close - open) / open * 100;
const isUptrend = close > ma20 && ma5 > ma20;

if (isUptrend && volumeRatio > 2 && priceChange > 3) {
    signal = "BUY";
    msg = `强势突破：放量${volumeRatio.toFixed(2)}倍，涨幅${priceChange.toFixed(2)}%`;
} else if (!isUptrend && rsi > 70) {
    signal = "SELL";
    msg = `趋势转弱且RSI超买(${rsi.toFixed(1)})`;
} else {
    signal = "HOLD";
    msg = "无明确信号";
}
```

## 注意事项

### ✅ 必须做
- 设置 `signal` 变量（"BUY", "SELL", "HOLD"）
- 设置 `msg` 变量（字符串）
- 使用注入的变量（close, volume等）

### ❌ 不要做
- 使用未定义的变量
- 忘记设置signal或msg
- 使用错误的信号值（如"buy"应为"BUY"）
- 使用不支持的语法（如循环、函数定义）

## 调试技巧

### 1. 详细的消息
```javascript
// 不好
msg = "买入";

// 好
msg = `RSI=${rsi.toFixed(1)}, 成交量=${volumeRatio.toFixed(2)}倍, 建议买入`;
```

### 2. 分步计算
```javascript
// 将复杂计算分解
const volumeRatio = volume / avgVolume;
const priceChange = (close - open) / open * 100;
const isStrongBuy = volumeRatio > 2 && priceChange > 3;
```

### 3. 添加注释
```javascript
// 计算成交量比率
const volumeRatio = volume / avgVolume;

// 判断是否放量
if (volumeRatio > 2) {
    signal = "BUY";
}
```

## 快速检查清单

- [ ] 是否设置了 `signal` 变量？
- [ ] 是否设置了 `msg` 变量？
- [ ] signal 的值是否为 "BUY", "SELL", "HOLD" 之一？
- [ ] 是否使用了正确的变量名（如 `close` 而不是 `price_close`）？
- [ ] 是否所有条件分支都设置了 signal 和 msg？
- [ ] 消息是否包含足够的信息？

## 获取帮助

- 查看 [JavaScript语法支持指南](STRATEGY_JAVASCRIPT_GUIDE.md)
- 查看 [策略配置模块使用指南](STRATEGY_DEMO_GUIDE.md)
- 查看数据库中的示例策略
- 在策略页面点击"获取可用变量"查看所有可用变量
