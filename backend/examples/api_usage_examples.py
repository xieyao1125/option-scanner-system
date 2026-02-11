"""
新增 API 接口使用示例
演示如何调用三个新增的 Longbridge API 接口
"""
import requests
import json

# API 基础 URL
BASE_URL = "http://localhost:8000/api/v1/stocks"


def example_1_calc_indicators():
    """示例 1: 获取标的计算指标"""
    print("\n" + "="*60)
    print("示例 1: 获取标的计算指标")
    print("="*60)
    
    url = f"{BASE_URL}/calc-indicators"
    
    # 请求数据
    payload = {
        "symbols": ["700.HK", "AAPL.US", "TSLA.US"],
        "calc_index": [1, 2, 3, 4, 5, 6, 13, 14, 15]  # 最新价、涨跌幅、成交量、PE、PB等
    }
    
    print(f"\nPOST {url}")
    print(f"请求数据: {json.dumps(payload, indent=2)}")
    
    try:
        response = requests.post(url, json=payload)
        response.raise_for_status()
        
        data = response.json()
        print(f"\n✓ 成功获取 {len(data)} 个标的的计算指标")
        
        for item in data:
            print(f"\n标的: {item.get('symbol')}")
            print(f"  最新价: {item.get('last_done')}")
            print(f"  涨跌幅: {item.get('change_rate')}%")
            print(f"  成交量: {item.get('volume')}")
            print(f"  市盈率: {item.get('pe_ttm_ratio')}")
            print(f"  市净率: {item.get('pb_ratio')}")
        
    except requests.exceptions.RequestException as e:
        print(f"\n✗ 请求失败: {e}")


def example_2_candlesticks():
    """示例 2: 获取标的 K 线"""
    print("\n" + "="*60)
    print("示例 2: 获取标的 K 线")
    print("="*60)
    
    symbol = "700.HK"
    url = f"{BASE_URL}/{symbol}/candlesticks"
    
    # 查询参数
    params = {
        "period": "day",
        "count": 10,
        "adjust_type": "no_adjust"
    }
    
    print(f"\nGET {url}")
    print(f"查询参数: {json.dumps(params, indent=2)}")
    
    try:
        response = requests.get(url, params=params)
        response.raise_for_status()
        
        data = response.json()
        candlesticks = data.get('candlesticks', [])
        
        print(f"\n✓ 成功获取 {data.get('symbol')} 的 K 线数据")
        print(f"  K线数量: {len(candlesticks)}")
        
        if candlesticks:
            print(f"\n最近 3 条 K 线:")
            for i, candle in enumerate(candlesticks[:3]):
                from datetime import datetime
                timestamp = candle.get('timestamp', 0)
                date_str = datetime.fromtimestamp(timestamp).strftime('%Y-%m-%d')
                
                print(f"\n  [{i+1}] {date_str}")
                print(f"      开: {candle.get('open')}")
                print(f"      高: {candle.get('high')}")
                print(f"      低: {candle.get('low')}")
                print(f"      收: {candle.get('close')}")
                print(f"      量: {candle.get('volume')}")
        
    except requests.exceptions.RequestException as e:
        print(f"\n✗ 请求失败: {e}")


def example_3_capital_distribution():
    """示例 3: 获取标的当日资金分布"""
    print("\n" + "="*60)
    print("示例 3: 获取标的当日资金分布")
    print("="*60)
    
    symbol = "700.HK"
    url = f"{BASE_URL}/{symbol}/capital-distribution"
    
    print(f"\nGET {url}")
    
    try:
        response = requests.get(url)
        response.raise_for_status()
        
        data = response.json()
        
        print(f"\n✓ 成功获取 {data.get('symbol')} 的资金分布数据")
        
        from datetime import datetime
        timestamp = data.get('timestamp', 0)
        date_str = datetime.fromtimestamp(timestamp).strftime('%Y-%m-%d %H:%M:%S')
        print(f"  更新时间: {date_str}")
        
        capital_in = data.get('capital_in', {})
        print(f"\n  流入资金:")
        print(f"    大单: {capital_in.get('large')}")
        print(f"    中单: {capital_in.get('medium')}")
        print(f"    小单: {capital_in.get('small')}")
        
        capital_out = data.get('capital_out', {})
        print(f"\n  流出资金:")
        print(f"    大单: {capital_out.get('large')}")
        print(f"    中单: {capital_out.get('medium')}")
        print(f"    小单: {capital_out.get('small')}")
        
        # 计算净流入
        try:
            total_in = sum(float(v) for v in capital_in.values())
            total_out = sum(float(v) for v in capital_out.values())
            net_flow = total_in - total_out
            print(f"\n  净流入: {net_flow:,.2f}")
        except:
            pass
        
    except requests.exceptions.RequestException as e:
        print(f"\n✗ 请求失败: {e}")


def example_4_combined_analysis():
    """示例 4: 综合分析 - 结合多个接口"""
    print("\n" + "="*60)
    print("示例 4: 综合分析 - 股票全景视图")
    print("="*60)
    
    symbol = "700.HK"
    
    print(f"\n分析标的: {symbol}")
    print("-" * 60)
    
    # 1. 获取计算指标
    print("\n[1] 获取基本面数据...")
    try:
        response = requests.post(
            f"{BASE_URL}/calc-indicators",
            json={"symbols": [symbol], "calc_index": [1, 2, 3, 4, 5, 6, 13, 14, 15]}
        )
        response.raise_for_status()
        calc_data = response.json()[0] if response.json() else {}
        
        print(f"  最新价: {calc_data.get('last_done')}")
        print(f"  涨跌幅: {calc_data.get('change_rate')}%")
        print(f"  市盈率: {calc_data.get('pe_ttm_ratio')}")
        print(f"  市净率: {calc_data.get('pb_ratio')}")
        print(f"  股息率: {calc_data.get('dividend_ratio_ttm')}%")
    except Exception as e:
        print(f"  ✗ 获取失败: {e}")
    
    # 2. 获取 K 线数据
    print("\n[2] 获取技术面数据...")
    try:
        response = requests.get(
            f"{BASE_URL}/{symbol}/candlesticks",
            params={"period": "day", "count": 5}
        )
        response.raise_for_status()
        candle_data = response.json()
        candlesticks = candle_data.get('candlesticks', [])
        
        if candlesticks:
            latest = candlesticks[0]
            print(f"  最新收盘: {latest.get('close')}")
            print(f"  5日均价: {sum(float(c.get('close', 0)) for c in candlesticks) / len(candlesticks):.2f}")
    except Exception as e:
        print(f"  ✗ 获取失败: {e}")
    
    # 3. 获取资金流向
    print("\n[3] 获取资金面数据...")
    try:
        response = requests.get(f"{BASE_URL}/{symbol}/capital-distribution")
        response.raise_for_status()
        capital_data = response.json()
        
        capital_in = capital_data.get('capital_in', {})
        capital_out = capital_data.get('capital_out', {})
        
        total_in = sum(float(v) for v in capital_in.values())
        total_out = sum(float(v) for v in capital_out.values())
        net_flow = total_in - total_out
        
        print(f"  总流入: {total_in:,.0f}")
        print(f"  总流出: {total_out:,.0f}")
        print(f"  净流入: {net_flow:,.0f}")
        print(f"  资金态势: {'流入' if net_flow > 0 else '流出'}")
    except Exception as e:
        print(f"  ✗ 获取失败: {e}")
    
    print("\n" + "-" * 60)
    print("分析完成")


if __name__ == "__main__":
    print("\n" + "="*60)
    print("新增 API 接口使用示例")
    print("="*60)
    print("\n请确保后端服务已启动: python -m uvicorn app.main:app --reload")
    print("按 Enter 继续...")
    input()
    
    # 运行示例
    example_1_calc_indicators()
    example_2_candlesticks()
    example_3_capital_distribution()
    example_4_combined_analysis()
    
    print("\n" + "="*60)
    print("所有示例运行完成")
    print("="*60)
