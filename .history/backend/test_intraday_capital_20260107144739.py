"""
测试分时、资金流向和资金分布接口
"""
import asyncio
from datetime import datetime
from app.services.longbridge_client import longbridge_client


async def test_intraday():
    """测试获取分时数据"""
    print("\n" + "="*50)
    print("测试 1: 获取分时数据")
    print("="*50)
    
    symbols = ["AAPL", "TSLA", "700.HK"]
    
    for symbol in symbols:
        try:
            print(f"\n获取 {symbol} 分时数据...")
            intraday = await longbridge_client.get_intraday(symbol)
            
            print(f"✓ {intraday['symbol']}")
            print(f"  数据点数: {len(intraday['lines'])} 个")
            
            if intraday['lines']:
                # 显示前3个数据点
                print(f"\n  前3个数据点:")
                for i, line in enumerate(intraday['lines'][:3], 1):
                    time_str = datetime.fromtimestamp(line['timestamp']).strftime('%H:%M:%S')
                    print(f"  {i}. 时间={time_str}, 价格={line['price']}, "
                          f"量={line['volume']}, 均价={line['avg_price']}")
            
        except Exception as e:
            print(f"✗ {symbol} 失败: {e}")


async def test_capital_flow():
    """测试获取资金流向"""
    print("\n" + "="*50)
    print("测试 2: 获取资金流向")
    print("="*50)
    
    symbols = ["AAPL", "TSLA", "700.HK"]
    
    for symbol in symbols:
        try:
            print(f"\n获取 {symbol} 资金流向...")
            capital_flow = await longbridge_client.get_capital_flow(symbol)
            
            print(f"✓ {capital_flow['symbol']}")
            print(f"  数据点数: {len(capital_flow['capital_flow_lines'])} 个")
            
            if capital_flow['capital_flow_lines']:
                # 显示前3个数据点
                print(f"\n  前3个数据点:")
                for i, line in enumerate(capital_flow['capital_flow_lines'][:3], 1):
                    time_str = datetime.fromtimestamp(line['timestamp']).strftime('%H:%M:%S')
                    inflow = float(line['inflow'])
                    flow_type = "流入" if inflow > 0 else "流出"
                    print(f"  {i}. 时间={time_str}, {flow_type}={abs(inflow):,.0f}")
            
        except Exception as e:
            print(f"✗ {symbol} 失败: {e}")


async def test_capital_distribution():
    """测试获取资金分布"""
    print("\n" + "="*50)
    print("测试 3: 获取资金分布")
    print("="*50)
    
    symbols = ["AAPL", "TSLA", "700.HK"]
    
    for symbol in symbols:
        try:
            print(f"\n获取 {symbol} 资金分布...")
            capital_dist = await longbridge_client.get_capital_distribution(symbol)
            
            print(f"✓ {capital_dist['symbol']}")
            
            time_str = datetime.fromtimestamp(capital_dist['timestamp']).strftime('%Y-%m-%d %H:%M:%S')
            print(f"  更新时间: {time_str}")
            
            print(f"\n  流入资金:")
            print(f"    大单: {float(capital_dist['capital_in']['large']):,.0f}")
            print(f"    中单: {float(capital_dist['capital_in']['medium']):,.0f}")
            print(f"    小单: {float(capital_dist['capital_in']['small']):,.0f}")
            
            print(f"\n  流出资金:")
            print(f"    大单: {float(capital_dist['capital_out']['large']):,.0f}")
            print(f"    中单: {float(capital_dist['capital_out']['medium']):,.0f}")
            print(f"    小单: {float(capital_dist['capital_out']['small']):,.0f}")
            
            # 计算净流入
            total_in = (float(capital_dist['capital_in']['large']) + 
                       float(capital_dist['capital_in']['medium']) + 
                       float(capital_dist['capital_in']['small']))
            total_out = (float(capital_dist['capital_out']['large']) + 
                        float(capital_dist['capital_out']['medium']) + 
                        float(capital_dist['capital_out']['small']))
            net_flow = total_in - total_out
            
            print(f"\n  净流入: {net_flow:,.0f}")
            
        except Exception as e:
            print(f"✗ {symbol} 失败: {e}")


async def main():
    """主测试函数"""
    print("\n" + "="*50)
    print("长桥 API 分时和资金数据测试")
    print("="*50)
    
    try:
        # 测试分时数据
        await test_intraday()
        
        # 测试资金流向
        await test_capital_flow()
        
        # 测试资金分布
        await test_capital_distribution()
        
        print("\n" + "="*50)
        print("✓ 所有测试完成")
        print("="*50)
        
    except Exception as e:
        print(f"\n✗ 测试失败: {e}")
    finally:
        # 关闭连接
        await longbridge_client.close()


if __name__ == "__main__":
    asyncio.run(main())
