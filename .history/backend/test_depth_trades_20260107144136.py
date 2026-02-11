"""
测试盘口和成交明细接口
"""
import asyncio
from app.services.longbridge_client import longbridge_client


async def test_depth():
    """测试获取盘口数据"""
    print("\n" + "="*50)
    print("测试 1: 获取盘口数据")
    print("="*50)
    
    symbols = ["AAPL", "TSLA", "700.HK"]
    
    for symbol in symbols:
        try:
            print(f"\n获取 {symbol} 盘口数据...")
            depth = await longbridge_client.get_depth(symbol)
            
            print(f"✓ {depth['symbol']}")
            print(f"  卖盘档位: {len(depth['ask'])} 档")
            if depth['ask']:
                print(f"  卖一: 价格={depth['ask'][0]['price']}, 量={depth['ask'][0]['volume']}, 单数={depth['ask'][0]['order_num']}")
            
            print(f"  买盘档位: {len(depth['bid'])} 档")
            if depth['bid']:
                print(f"  买一: 价格={depth['bid'][0]['price']}, 量={depth['bid'][0]['volume']}, 单数={depth['bid'][0]['order_num']}")
            
        except Exception as e:
            print(f"✗ {symbol} 失败: {e}")


async def test_trades():
    """测试获取成交明细"""
    print("\n" + "="*50)
    print("测试 2: 获取成交明细")
    print("="*50)
    
    symbols = ["AAPL", "TSLA", "700.HK"]
    
    for symbol in symbols:
        try:
            print(f"\n获取 {symbol} 成交明细 (最近10条)...")
            trades = await longbridge_client.get_trades(symbol, 10)
            
            print(f"✓ {symbol} - 获取到 {len(trades)} 条成交记录")
            
            if trades:
                print("\n  最近3笔成交:")
                for i, trade in enumerate(trades[:3], 1):
                    direction_map = {0: "平", 1: "跌", 2: "涨"}
                    direction = direction_map.get(trade['direction'], "未知")
                    
                    from datetime import datetime
                    time_str = datetime.fromtimestamp(trade['timestamp']).strftime('%H:%M:%S')
                    
                    print(f"  {i}. 时间={time_str}, 价格={trade['price']}, "
                          f"量={trade['volume']}, 方向={direction}, "
                          f"类型={trade['trade_type']}")
            
        except Exception as e:
            print(f"✗ {symbol} 失败: {e}")


async def main():
    """主测试函数"""
    print("\n" + "="*50)
    print("长桥 API 盘口和成交明细测试")
    print("="*50)
    
    try:
        # 测试盘口数据
        await test_depth()
        
        # 测试成交明细
        await test_trades()
        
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
