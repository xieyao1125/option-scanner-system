"""
测试字典数据 API
"""
import asyncio
import requests
from app.core.logger import logger

BASE_URL = "http://localhost:8000/api/v1/dictionaries"


def test_get_categories():
    """测试获取所有字典类别"""
    print("\n" + "="*60)
    print("测试 1: 获取所有字典类别")
    print("="*60)
    
    try:
        response = requests.get(f"{BASE_URL}/categories")
        response.raise_for_status()
        
        categories = response.json()
        print(f"\n✓ 成功获取 {len(categories)} 个字典类别:")
        for category in categories:
            print(f"  - {category}")
        
        return True
    except Exception as e:
        print(f"\n✗ 测试失败: {e}")
        return False


def test_get_trade_status():
    """测试获取交易状态字典"""
    print("\n" + "="*60)
    print("测试 2: 获取交易状态字典")
    print("="*60)
    
    try:
        response = requests.get(f"{BASE_URL}/category/TradeStatus")
        response.raise_for_status()
        
        data = response.json()
        print(f"\n✓ 成功获取 {len(data)} 条交易状态数据:")
        for item in data[:5]:  # 只显示前5条
            print(f"  [{item['code']}] {item['name']}: {item['description']}")
        
        return True
    except Exception as e:
        print(f"\n✗ 测试失败: {e}")
        return False


def test_get_calc_index():
    """测试获取计算指标字典"""
    print("\n" + "="*60)
    print("测试 3: 获取计算指标字典")
    print("="*60)
    
    try:
        response = requests.get(f"{BASE_URL}/category/CalcIndex")
        response.raise_for_status()
        
        data = response.json()
        print(f"\n✓ 成功获取 {len(data)} 条计算指标数据:")
        
        # 显示股票相关指标
        print("\n  股票指标:")
        for item in data[:10]:
            if item['applicable_types'] == '所有类型' or item['applicable_types'] == '股票':
                print(f"    [{item['code']}] {item['name']}: {item['description']}")
        
        # 显示期权相关指标
        print("\n  期权指标:")
        for item in data:
            if '期权' in (item['applicable_types'] or ''):
                print(f"    [{item['code']}] {item['name']}: {item['description']}")
                if item['code'] >= 40:  # 只显示到 Rho
                    break
        
        return True
    except Exception as e:
        print(f"\n✗ 测试失败: {e}")
        return False


def test_get_period():
    """测试获取 K 线周期字典"""
    print("\n" + "="*60)
    print("测试 4: 获取 K 线周期字典")
    print("="*60)
    
    try:
        response = requests.get(f"{BASE_URL}/category/Period")
        response.raise_for_status()
        
        data = response.json()
        print(f"\n✓ 成功获取 {len(data)} 条 K 线周期数据:")
        
        # 按类型分组显示
        minute_periods = [item for item in data if item['code'] < 1000]
        day_periods = [item for item in data if item['code'] >= 1000]
        
        print("\n  分钟级周期:")
        for item in minute_periods:
            print(f"    [{item['code']}] {item['name']}")
        
        print("\n  日级周期:")
        for item in day_periods:
            print(f"    [{item['code']}] {item['name']}")
        
        return True
    except Exception as e:
        print(f"\n✗ 测试失败: {e}")
        return False


def test_lookup_name():
    """测试快速查询名称"""
    print("\n" + "="*60)
    print("测试 5: 快速查询名称")
    print("="*60)
    
    try:
        # 查询交易状态
        response = requests.get(f"{BASE_URL}/lookup/TradeStatus/0/name")
        response.raise_for_status()
        data = response.json()
        print(f"\n✓ TradeStatus[0]: {data['name']} - {data['description']}")
        
        # 查询 K 线周期
        response = requests.get(f"{BASE_URL}/lookup/Period/1000/name")
        response.raise_for_status()
        data = response.json()
        print(f"✓ Period[1000]: {data['name']} - {data['description']}")
        
        # 查询计算指标
        response = requests.get(f"{BASE_URL}/lookup/CalcIndex/13/name")
        response.raise_for_status()
        data = response.json()
        print(f"✓ CalcIndex[13]: {data['name']} - {data['description']}")
        
        return True
    except Exception as e:
        print(f"\n✗ 测试失败: {e}")
        return False


def test_batch_lookup():
    """测试批量查询"""
    print("\n" + "="*60)
    print("测试 6: 批量查询")
    print("="*60)
    
    try:
        lookups = [
            {"category": "TradeStatus", "code": 0},
            {"category": "TradeStatus", "code": 1},
            {"category": "Period", "code": 1000},
            {"category": "CalcIndex", "code": 1},
            {"category": "CalcIndex", "code": 13}
        ]
        
        response = requests.post(f"{BASE_URL}/batch-lookup", json=lookups)
        response.raise_for_status()
        
        results = response.json()
        print(f"\n✓ 成功批量查询 {len(results)} 条数据:")
        for result in results:
            if result:
                print(f"  {result['category']}[{result['code']}]: {result['name']}")
        
        return True
    except Exception as e:
        print(f"\n✗ 测试失败: {e}")
        return False


def test_get_board():
    """测试获取板块字典"""
    print("\n" + "="*60)
    print("测试 7: 获取板块字典")
    print("="*60)
    
    try:
        response = requests.get(f"{BASE_URL}/category/Board")
        response.raise_for_status()
        
        data = response.json()
        print(f"\n✓ 成功获取 {len(data)} 条板块数据:")
        
        # 按市场分组
        us_boards = [item for item in data if item['name'].startswith('US')]
        hk_boards = [item for item in data if item['name'].startswith('HK')]
        cn_boards = [item for item in data if item['name'].startswith('SH') or item['name'].startswith('SZ') or item['name'].startswith('CN')]
        
        print("\n  美股板块:")
        for item in us_boards:
            print(f"    {item['name']}: {item['description']}")
        
        print("\n  港股板块:")
        for item in hk_boards:
            print(f"    {item['name']}: {item['description']}")
        
        print("\n  A股板块:")
        for item in cn_boards:
            print(f"    {item['name']}: {item['description']}")
        
        return True
    except Exception as e:
        print(f"\n✗ 测试失败: {e}")
        return False


def main():
    """主测试函数"""
    print("\n" + "="*60)
    print("开始测试字典数据 API")
    print("="*60)
    print("\n请确保:")
    print("1. 后端服务已启动")
    print("2. 已运行 init_dictionaries.py 初始化数据")
    print("\n按 Enter 继续...")
    input()
    
    results = []
    
    # 运行测试
    results.append(("获取所有字典类别", test_get_categories()))
    results.append(("获取交易状态字典", test_get_trade_status()))
    results.append(("获取计算指标字典", test_get_calc_index()))
    results.append(("获取 K 线周期字典", test_get_period()))
    results.append(("快速查询名称", test_lookup_name()))
    results.append(("批量查询", test_batch_lookup()))
    results.append(("获取板块字典", test_get_board()))
    
    # 输出测试结果
    print("\n" + "="*60)
    print("测试结果汇总")
    print("="*60)
    
    for name, success in results:
        status = "✓ 通过" if success else "✗ 失败"
        print(f"{status} - {name}")
    
    total = len(results)
    passed = sum(1 for _, success in results if success)
    print(f"\n总计: {passed}/{total} 个测试通过")
    
    if passed == total:
        print("\n🎉 所有测试通过!")
    else:
        print(f"\n⚠️  有 {total - passed} 个测试失败")


if __name__ == "__main__":
    main()
