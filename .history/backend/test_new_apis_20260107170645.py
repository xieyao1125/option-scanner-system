"""
测试新增的三个 Longbridge API 接口
1. 获取标的计算指标
2. 获取标的 K 线
3. 获取标的当日资金分布
"""
import asyncio
from app.services.longbridge_client import longbridge_client
from app.core.logger import logger


async def test_calc_indicators():
    """测试获取标的计算指标"""
    print("\n" + "="*60)
    print("测试 1: 获取标的计算指标")
    print("="*60)
    
    try:
        # 测试多个标的
        symbols = ["700.HK", "AAPL.US", "TSLA.US"]
        # 计算指标: 1-最新价, 2-昨收价, 3-涨跌额, 4-涨跌幅, 5-成交量, 6-成交额
        calc_index = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]
        
        print(f"请求标的: {symbols}")
        print(f"计算指标: {calc_index}")
        
        result = await longbridge_client.get_calc_indicators(symbols, calc_index)
        
        print(f"\n✓ 成功获取 {len(result)} 个标的的计算指标")
        
        for item in result:
            print(f"\n标的: {item.get('symbol')}")
            print(f"  最新价: {item.get('last_done')}")
            print(f"  涨跌额: {item.get('change_val')}")
            print(f"  涨跌幅: {item.get('change_rate')}%")
            print(f"  成交量: {item.get('volume')}")
            print(f"  成交额: {item.get('turnover')}")
            print(f"  总市值: {item.get('total_market_value')}")
            print(f"  市盈率(TTM): {item.get('pe_ttm_ratio')}")
            print(f"  市净率: {item.get('pb_ratio')}")
        
        return True
        
    except Exception as e:
        print(f"\n✗ 测试失败: {e}")
        logger.error(f"测试计算指标失败: {e}", exc_info=True)
        return False


async def test_candlesticks():
    """测试获取标的 K 线"""
    print("\n" + "="*60)
    print("测试 2: 获取标的 K 线")
    print("="*60)
    
    try:
        symbol = "700.HK"
        period = "day"
        count = 10
        adjust_type = "no_adjust"
        
        print(f"请求标的: {symbol}")
        print(f"K线周期: {period}")
        print(f"数据数量: {count}")
        print(f"复权类型: {adjust_type}")
        
        result = await longbridge_client.get_candlesticks(
            symbol=symbol,
            period=period,
            count=count,
            adjust_type=adjust_type
        )
        
        print(f"\n✓ 成功获取 {symbol} 的 K 线数据")
        print(f"  标的: {result.get('symbol')}")
        print(f"  K线数量: {len(result.get('candlesticks', []))}")
        
        # 显示最近 3 条 K 线
        candlesticks = result.get('candlesticks', [])
        if candlesticks:
            print(f"\n最近 {min(3, len(candlesticks))} 条 K 线:")
            for i, candle in enumerate(candlesticks[:3]):
                from datetime import datetime
                timestamp = candle.get('timestamp', 0)
                date_str = datetime.fromtimestamp(timestamp).strftime('%Y-%m-%d %H:%M:%S') if timestamp else 'N/A'
                
                print(f"\n  [{i+1}] 时间: {date_str}")
                print(f"      开盘: {candle.get('open')}")
                print(f"      最高: {candle.get('high')}")
                print(f"      最低: {candle.get('low')}")
                print(f"      收盘: {candle.get('close')}")
                print(f"      成交量: {candle.get('volume')}")
                print(f"      成交额: {candle.get('turnover')}")
        
        return True
        
    except Exception as e:
        print(f"\n✗ 测试失败: {e}")
        logger.error(f"测试 K 线失败: {e}", exc_info=True)
        return False


async def test_capital_distribution():
    """测试获取标的当日资金分布"""
    print("\n" + "="*60)
    print("测试 3: 获取标的当日资金分布")
    print("="*60)
    
    try:
        symbol = "700.HK"
        
        print(f"请求标的: {symbol}")
        
        result = await longbridge_client.get_capital_distribution(symbol)
        
        print(f"\n✓ 成功获取 {symbol} 的资金分布数据")
        print(f"  标的: {result.get('symbol')}")
        
        from datetime import datetime
        timestamp = result.get('timestamp', 0)
        date_str = datetime.fromtimestamp(timestamp).strftime('%Y-%m-%d %H:%M:%S') if timestamp else 'N/A'
        print(f"  更新时间: {date_str}")
        
        capital_in = result.get('capital_in', {})
        print(f"\n  流入资金:")
        print(f"    大单: {capital_in.get('large')}")
        print(f"    中单: {capital_in.get('medium')}")
        print(f"    小单: {capital_in.get('small')}")
        
        capital_out = result.get('capital_out', {})
        print(f"\n  流出资金:")
        print(f"    大单: {capital_out.get('large')}")
        print(f"    中单: {capital_out.get('medium')}")
        print(f"    小单: {capital_out.get('small')}")
        
        # 计算净流入
        try:
            total_in = float(capital_in.get('large', 0)) + float(capital_in.get('medium', 0)) + float(capital_in.get('small', 0))
            total_out = float(capital_out.get('large', 0)) + float(capital_out.get('medium', 0)) + float(capital_out.get('small', 0))
            net_flow = total_in - total_out
            print(f"\n  净流入: {net_flow:,.2f}")
        except:
            pass
        
        return True
        
    except Exception as e:
        print(f"\n✗ 测试失败: {e}")
        logger.error(f"测试资金分布失败: {e}", exc_info=True)
        return False


async def main():
    """主测试函数"""
    print("\n" + "="*60)
    print("开始测试新增的 Longbridge API 接口")
    print("="*60)
    
    results = []
    
    # 测试 1: 获取标的计算指标
    results.append(("获取标的计算指标", await test_calc_indicators()))
    
    # 测试 2: 获取标的 K 线
    results.append(("获取标的 K 线", await test_candlesticks()))
    
    # 测试 3: 获取标的当日资金分布
    results.append(("获取标的当日资金分布", await test_capital_distribution()))
    
    # 关闭连接
    await longbridge_client.close()
    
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
    asyncio.run(main())
