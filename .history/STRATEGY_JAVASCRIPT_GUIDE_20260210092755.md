# 策略代码编写指南 - JavaScript语法支持

## 概述

策略代码支持JavaScript风格语法，系统会自动转换为Python执行。这让前端开发者可以用熟悉的语法编写交易策略。

## 基础语法

### 1. 变量声明

```javascript
// 支持 const, let, var（会自动移除）
const volumeRatio = volume / avgVolume;
let priceChange = (close - open) / open * 100;
var signal = "HOLD";
```

### 2. 条件语句

```javascript
// if/else if/else
if (close > ma20 && volume > avgVolume) {
    signal = "BUY";
    msg = "突破买入";
} else if (close < ma20) {
    signal = "SELL";
    msg = "跌破卖出";
} else {
    signal = "HOLD";
    msg = "持有观望";
}
```

### 3. 逻辑运算符

```javascript
// && (AND) 和 || (OR)
if (rsi < 30 && close > ma5) {
    signal = "BUY";
}

if (rsi > 70 || volume < avgVolume * 0.5) {
    signal = "SELL";
}
```

### 4. 比较运算符

```javascript
// ===, !==, >, <, >=, <=
if (signal === "BUY") { ... }
if (price !== 0) { ... }
if (close > open) { ... }
```

## 字符串功能

### 模板字符串（推荐）

使用反引号和 `${}` 插值：

```javascript
// 基础插值
msg = `当前价格: ${close}`;

// 带计算的插值
msg = `涨幅: ${priceChange.toFixed(2)}%`;

// 多个变量
msg = `放量${volumeRatio.toFixed(2)}倍，涨幅${priceChange.toFixed(2)}%`;
```

### 普通字符串

```javascript
// 双引号或单引号
msg = "买入信号";
msg = '卖出信号';

// 字符串拼接
msg = "价格: " + close + "元";
```

## 数学方法

### Math对象方法

```javascript
// 绝对值
const diff = Math.abs(close - open);

// 向下取整
const intValue = Math.floor(price);

// 向上取整
const ceilValue = Math.ceil(price);

// 四舍五入
const roundValue = Math.round(price);
```

### 数字格式化

```javascript
// .toFixed(n) - 保留n位小数
const ratio = volumeRatio.toFixed(2);  // "2.50"
const percent = priceChange.toFixed(2);  // "5.00"

// 链式调用
const absPercent = Math.abs(priceChange).toFixed(2);
```

## 可用变量

策略执行时，以下变量会自动注入：

### 价格数据
```javascript
price      // 当前价格
open       // 开盘价
close      // 收盘价
high       // 最高价
low        // 最低价
```

### 成交量
```javascript
volume     // 当前成交量
avgVolume  // 平均成交量
```

### 均线指标
```javascript
ma5        // 5日均线
ma10       // 10日均线
ma20       // 20日均线
ma60       // 60日均线
```

### 技术指标
```javascript
rsi        // RSI指标
macd       // MACD值
macd_signal // MACD信号线
macd_hist  // MACD柱状图
kdj_k      // KDJ-K值
kdj_d      // KDJ-D值
kdj_j      // KDJ-J值
```

### 持仓信息
```javascript
position   // 当前持仓数量
cash       // 可用资金
cost       // 持仓成本
```

## 必须返回的变量

每个策略必须设置以下两个变量：

```javascript
signal  // 信号类型: "BUY", "SELL", "HOLD"
msg     // 信号说明: 字符串
```

## 完整示例

### 示例1：均线突破策略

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

### 示例2：RSI超买超卖策略

```javascript
// RSI超买超卖策略
if (rsi < 30 && close > ma5) {
    signal = "BUY";
    msg = "RSI超卖区域，且价格在5日均线上方，建议买入";
} else if (rsi > 70) {
    signal = "SELL";
    msg = "RSI超买区域，建议卖出";
} else if (rsi > 50 && rsi < 70) {
    signal = "HOLD";
    msg = "RSI中性区域，持有观望";
} else {
    signal = "HOLD";
    msg = "等待更好的入场时机";
}
```

### 示例3：放量突破策略（使用模板字符串）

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
} else if (volumeRatio < 0.5) {
    signal = "HOLD";
    msg = "成交量萎缩，观望为主";
} else {
    signal = "HOLD";
    msg = "无明确信号";
}
```

### 示例4：多指标综合策略

```javascript
// 多指标综合策略
const isUptrend = close > ma20 && ma5 > ma20;
const isOversold = rsi < 30;
const isHighVolume = volume > avgVolume * 1.5;
const priceNearHigh = close > high * 0.95;

if (isUptrend && isOversold && isHighVolume) {
    signal = "BUY";
    msg = `多指标共振买入信号：上升趋势 + RSI超卖(${rsi.toFixed(1)}) + 放量`;
} else if (!isUptrend && rsi > 70) {
    signal = "SELL";
    msg = `趋势转弱且RSI超买(${rsi.toFixed(1)})，建议卖出`;
} else if (isUptrend && priceNearHigh) {
    signal = "HOLD";
    msg = "上升趋势中，持有观望";
} else {
    signal = "HOLD";
    msg = "无明确信号";
}
```

## 注意事项

### ✅ 支持的特性

- `const/let/var` 变量声明
- `if/else if/else` 条件语句
- `&&` / `||` 逻辑运算符
- `===` / `!==` / `>` / `<` / `>=` / `<=` 比较运算符
- 模板字符串：`` `文本${变量}` ``
- `Math.abs()`, `Math.floor()`, `Math.ceil()`, `Math.round()`
- `.toFixed(n)` 数字格式化
- `//` 单行注释

### ❌ 不支持的特性

- 循环语句：`for`, `while`, `do-while`
- 函数定义：`function`, 箭头函数
- 数组操作：`map`, `filter`, `reduce`
- 对象操作：解构、展开运算符
- 异步操作：`async/await`, `Promise`
- 导入模块：`import`, `require`

### 🔒 安全限制

为了安全，以下操作被禁止：

- 文件操作：`open()`, `file()`
- 系统操作：`os`, `sys`, `subprocess`
- 代码执行：`eval()`, `exec()`, `compile()`
- 反射操作：`getattr()`, `setattr()`, `__import__`

## 调试技巧

### 1. 使用详细的消息

```javascript
// 不好：消息不够详细
msg = "买入";

// 好：包含关键信息
msg = `RSI=${rsi.toFixed(1)}, 成交量=${volumeRatio.toFixed(2)}倍, 建议买入`;
```

### 2. 分步计算

```javascript
// 将复杂计算分解为多个步骤
const volumeRatio = volume / avgVolume;
const priceChange = (close - open) / open * 100;
const isStrongBuy = volumeRatio > 2 && priceChange > 3;

if (isStrongBuy) {
    signal = "BUY";
    msg = `强势突破：放量${volumeRatio.toFixed(2)}倍，涨幅${priceChange.toFixed(2)}%`;
}
```

### 3. 添加注释

```javascript
// 计算成交量比率
const volumeRatio = volume / avgVolume;

// 计算价格变化百分比
const priceChange = (close - open) / open * 100;

// 判断是否为强势突破
if (volumeRatio > 2 && priceChange > 3) {
    signal = "BUY";
    msg = "强势突破信号";
}
```

## 常见错误

### 错误1：忘记设置必需变量

```javascript
// ❌ 错误：没有设置 signal 和 msg
if (close > ma20) {
    // 忘记设置变量
}

// ✅ 正确
if (close > ma20) {
    signal = "BUY";
    msg = "突破买入";
} else {
    signal = "HOLD";
    msg = "观望";
}
```

### 错误2：信号值不正确

```javascript
// ❌ 错误：信号值必须是大写
signal = "buy";  // 应该是 "BUY"

// ✅ 正确
signal = "BUY";  // 或 "SELL", "HOLD"
```

### 错误3：使用未注入的变量

```javascript
// ❌ 错误：price_data 未定义
if (price_data.close > 100) { ... }

// ✅ 正确：直接使用注入的变量
if (close > 100) { ... }
```

## 性能建议

1. **避免重复计算**：将计算结果保存到变量中
2. **简化条件**：使用中间变量提高可读性
3. **合理使用格式化**：只在需要显示时使用 `.toFixed()`

## 相关文档

- [策略执行引擎修复说明](STRATEGY_EXECUTOR_FIX.md)
- [策略配置模块使用指南](STRATEGY_DEMO_GUIDE.md)
- [策略快速开始](STRATEGY_QUICK_START.md)
