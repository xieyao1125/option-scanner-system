"""
测试所有策略的完整功能
"""
import requests
import json

BASE_URL = "http://localhost:8000/api/v1"

def test_all_strategies():
    """测试所有三个策略"""
    
    # 获取所有策略
    print("=== 获取策略列表 ===")
    response = requests.get(f"{BASE_URL}/strategies")
    strategies = response.json()['items']
    print(f"共有 {len(strategies)} 个策略\n")
    
    # 测试上下文
    context = {
        "close": 105.0,
        "open": 100.0,
        "high": 106.0,
        "low": 99.0,
        "volume": 2000000,
        "avgVolume": 800000,
        "ma5": 102.0,
        "ma10": 100.0,
        "ma20": 98.0,
        "ma60": 95.0,
        "rsi": 65.5,
        "macd": 0.5,
        "macd_signal": 0.3,
        "macd_hist": 0.2,
        "kdj_k": 70,
        "kdj_d": 65,
        "kdj_j": 75,
        "position": 0,
        "cash": 100000,
        "cost": 0
    }
    
    # 测试每个策略
    for strategy in strategies:
        print(f"=== 测试策略: {strategy['name']} ===")
        print(f"描述: {strategy['description']}")
        
        data = {
            "strategy_id": strategy['id'],
            "context": context
        }
        
        response = requests.post(f"{BASE_URL}/strategies/execute", json=data)
        result = response.json()
        
        print(f"状态码: {response.status_code}")
        print(f"信号: {result['signal']}")
        print(f"消息: {result['msg']}")
        print(f"成功: {result['success']}")
        
        if result.get('error'):
            print(f"❌ 错误: {result['error']}")
        else:
            print(f"✅ 执行成功")
        
        print()
    
    print("=" * 60)
    print("✅ 所有策略测试完成！")

if __name__ == "__main__":
    test_all_strategies()
