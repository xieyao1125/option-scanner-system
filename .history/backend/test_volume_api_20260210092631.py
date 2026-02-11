"""
测试放量突破策略的API执行
"""
import requests
import json

BASE_URL = "http://localhost:8000/api/v1"

def test_volume_breakout_strategy():
    """测试放量突破策略（ID: 3）"""
    
    # 测试场景1: 强势突破（应该买入）
    print("\n=== 测试场景1: 强势突破 ===")
    data1 = {
        "strategy_id": 3,
        "context": {
            "close": 105.0,
            "open": 100.0,
            "high": 106.0,
            "low": 99.0,
            "volume": 2000000,
            "avgVolume": 800000,
        }
    }
    response1 = requests.post(f"{BASE_URL}/strategies/execute", json=data1)
    print(f"状态码: {response1.status_code}")
    result1 = response1.json()
    print(f"信号: {result1['signal']}")
    print(f"消息: {result1['msg']}")
    print(f"成功: {result1['success']}")
    if result1.get('error'):
        print(f"错误: {result1['error']}")
    
    # 测试场景2: 放量下跌（应该卖出）
    print("\n=== 测试场景2: 放量下跌 ===")
    data2 = {
        "strategy_id": 3,
        "context": {
            "close": 95.0,
            "open": 100.0,
            "high": 101.0,
            "low": 94.0,
            "volume": 2000000,
            "avgVolume": 800000,
        }
    }
    response2 = requests.post(f"{BASE_URL}/strategies/execute", json=data2)
    print(f"状态码: {response2.status_code}")
    result2 = response2.json()
    print(f"信号: {result2['signal']}")
    print(f"消息: {result2['msg']}")
    print(f"成功: {result2['success']}")
    if result2.get('error'):
        print(f"错误: {result2['error']}")
    
    # 测试场景3: 成交量萎缩（应该持有）
    print("\n=== 测试场景3: 成交量萎缩 ===")
    data3 = {
        "strategy_id": 3,
        "context": {
            "close": 101.0,
            "open": 100.0,
            "high": 102.0,
            "low": 99.0,
            "volume": 300000,
            "avgVolume": 800000,
        }
    }
    response3 = requests.post(f"{BASE_URL}/strategies/execute", json=data3)
    print(f"状态码: {response3.status_code}")
    result3 = response3.json()
    print(f"信号: {result3['signal']}")
    print(f"消息: {result3['msg']}")
    print(f"成功: {result3['success']}")
    if result3.get('error'):
        print(f"错误: {result3['error']}")
    
    print("\n✅ 所有测试完成！")

if __name__ == "__main__":
    test_volume_breakout_strategy()
