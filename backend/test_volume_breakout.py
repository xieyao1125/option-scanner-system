"""
测试放量突破策略的JavaScript到Python转换
"""
from app.services.strategy_executor import StrategyExecutor

# 放量突破策略的原始JavaScript代码
js_code = """// 放量突破策略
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
}"""

print("=== 原始JavaScript代码 ===")
print(js_code)
print("\n" + "="*60 + "\n")

# 转换为Python代码
python_code = StrategyExecutor._convert_js_to_python(js_code)
print("=== 转换后的Python代码 ===")
print(python_code)
print("\n" + "="*60 + "\n")

# 测试场景1: 强势突破（应该买入）
print("=== 测试场景1: 强势突破 ===")
context1 = {
    "close": 105.0,
    "open": 100.0,
    "high": 106.0,
    "low": 99.0,
    "volume": 2000000,
    "avgVolume": 800000,
}
result1 = StrategyExecutor.execute(js_code, context1)
print(f"信号: {result1['signal']}")
print(f"消息: {result1['msg']}")
print(f"成功: {result1['success']}")
if result1.get('error'):
    print(f"错误: {result1['error']}")
print()

# 测试场景2: 放量下跌（应该卖出）
print("=== 测试场景2: 放量下跌 ===")
context2 = {
    "close": 95.0,
    "open": 100.0,
    "high": 101.0,
    "low": 94.0,
    "volume": 2000000,
    "avgVolume": 800000,
}
result2 = StrategyExecutor.execute(js_code, context2)
print(f"信号: {result2['signal']}")
print(f"消息: {result2['msg']}")
print(f"成功: {result2['success']}")
if result2.get('error'):
    print(f"错误: {result2['error']}")
print()

# 测试场景3: 成交量萎缩（应该持有）
print("=== 测试场景3: 成交量萎缩 ===")
context3 = {
    "close": 101.0,
    "open": 100.0,
    "high": 102.0,
    "low": 99.0,
    "volume": 300000,
    "avgVolume": 800000,
}
result3 = StrategyExecutor.execute(js_code, context3)
print(f"信号: {result3['signal']}")
print(f"消息: {result3['msg']}")
print(f"成功: {result3['success']}")
if result3.get('error'):
    print(f"错误: {result3['error']}")
print()

# 测试场景4: 无明确信号
print("=== 测试场景4: 无明确信号 ===")
context4 = {
    "close": 101.5,
    "open": 100.0,
    "high": 102.0,
    "low": 99.5,
    "volume": 1000000,
    "avgVolume": 800000,
}
result4 = StrategyExecutor.execute(js_code, context4)
print(f"信号: {result4['signal']}")
print(f"消息: {result4['msg']}")
print(f"成功: {result4['success']}")
if result4.get('error'):
    print(f"错误: {result4['error']}")
print()

print("✅ 测试完成！")
