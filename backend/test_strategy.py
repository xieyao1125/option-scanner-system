"""
策略模块测试脚本
"""
import requests
import json

BASE_URL = "http://localhost:8000/api/v1"

def test_get_strategies():
    """测试获取策略列表"""
    print("\n=== 测试获取策略列表 ===")
    response = requests.get(f"{BASE_URL}/strategies")
    print(f"状态码: {response.status_code}")
    print(f"响应: {json.dumps(response.json(), indent=2, ensure_ascii=False)}")
    return response.json()

def test_create_strategy():
    """测试创建策略"""
    print("\n=== 测试创建策略 ===")
    data = {
        "name": "测试策略",
        "code": """# 测试策略
if close > ma20:
    signal = "BUY"
    msg = "价格突破20日均线"
else:
    signal = "HOLD"
    msg = "观望"
""",
        "description": "这是一个测试策略"
    }
    response = requests.post(f"{BASE_URL}/strategies", json=data)
    print(f"状态码: {response.status_code}")
    print(f"响应: {json.dumps(response.json(), indent=2, ensure_ascii=False)}")
    return response.json()

def test_execute_strategy(strategy_id):
    """测试执行策略"""
    print(f"\n=== 测试执行策略 (ID: {strategy_id}) ===")
    data = {
        "strategy_id": strategy_id,
        "context": {
            "close": 150.5,
            "open": 148.0,
            "high": 151.0,
            "low": 147.5,
            "volume": 1000000,
            "avgVolume": 800000,
            "ma5": 149.0,
            "ma10": 148.5,
            "ma20": 147.0,
            "ma60": 145.0,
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
    }
    response = requests.post(f"{BASE_URL}/strategies/execute", json=data)
    print(f"状态码: {response.status_code}")
    print(f"响应: {json.dumps(response.json(), indent=2, ensure_ascii=False)}")
    return response.json()

def test_search_strategies():
    """测试搜索策略"""
    print("\n=== 测试搜索策略 ===")
    response = requests.get(f"{BASE_URL}/strategies", params={"keyword": "均线"})
    print(f"状态码: {response.status_code}")
    print(f"响应: {json.dumps(response.json(), indent=2, ensure_ascii=False)}")
    return response.json()

def test_get_available_variables():
    """测试获取可用变量"""
    print("\n=== 测试获取可用变量 ===")
    response = requests.get(f"{BASE_URL}/strategies/variables/available")
    print(f"状态码: {response.status_code}")
    print(f"响应: {json.dumps(response.json(), indent=2, ensure_ascii=False)}")
    return response.json()

def main():
    """主测试流程"""
    try:
        # 1. 获取策略列表
        strategies = test_get_strategies()
        
        # 2. 获取可用变量
        test_get_available_variables()
        
        # 3. 如果有策略，测试执行第一个
        if strategies['items']:
            first_strategy = strategies['items'][0]
            test_execute_strategy(first_strategy['id'])
        
        # 4. 测试搜索
        test_search_strategies()
        
        # 5. 测试创建策略（可选，会创建新数据）
        # new_strategy = test_create_strategy()
        # if new_strategy:
        #     test_execute_strategy(new_strategy['id'])
        
        print("\n✅ 所有测试完成！")
        
    except Exception as e:
        print(f"\n❌ 测试失败: {str(e)}")

if __name__ == "__main__":
    main()
