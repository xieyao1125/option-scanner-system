from typing import List, Dict, Optional
from datetime import datetime, timedelta
import pandas as pd
from app.core.logger import logger
from app.services.longbridge_client import longbridge_client


class StockTrigger:
    """股票回调判断模块"""
    
    async def check_pullback(self, symbol: str) -> Dict:
        """检查股票是否回调"""
        result = {
            "symbol": symbol,
            "is_pullback": False,
            "trigger_type": None,
            "details": {}
        }
        
        # 获取历史数据
        end_date = datetime.now()
        start_date = end_date - timedelta(days=60)
        history = await longbridge_client.get_stock_history(symbol, start_date, end_date)
        
        if not history or len(history) < 30:
            logger.warning(f"Insufficient data for {symbol}")
            return result
        
        df = pd.DataFrame(history)
        df['date'] = pd.to_datetime(df['timestamp'], unit='s')
        
        # 转换价格字段为 float（长桥 API 返回字符串）
        df['close'] = df['close'].astype(float)
        df['open'] = df['open'].astype(float)
        df['high'] = df['high'].astype(float)
        df['low'] = df['low'].astype(float)
        
        df = df.sort_values('date')
        
        # 计算 EMA
        df['ema_20'] = df['close'].ewm(span=20, adjust=False).mean()
        df['ema_30'] = df['close'].ewm(span=30, adjust=False).mean()
        
        # 检查单日跌幅
        if len(df) >= 2:
            latest = df.iloc[-1]
            previous = df.iloc[-2]
            daily_change = (latest['close'] - previous['close']) / previous['close']
            
            if daily_change <= -0.04:
                result['is_pullback'] = True
                result['trigger_type'] = 'single_day_drop'
                result['details']['daily_change'] = daily_change
                logger.info(f"{symbol} triggered: single day drop {daily_change:.2%}")
        
        # 检查 3 日累计跌幅
        if len(df) >= 4:
            latest = df.iloc[-1]
            three_days_ago = df.iloc[-4]
            three_day_change = (latest['close'] - three_days_ago['close']) / three_days_ago['close']
            
            if three_day_change <= -0.08:
                result['is_pullback'] = True
                result['trigger_type'] = 'three_day_drop'
                result['details']['three_day_change'] = three_day_change
                logger.info(f"{symbol} triggered: 3-day drop {three_day_change:.2%}")
        
        # 检查是否跌破 EMA
        latest = df.iloc[-1]
        if latest['close'] < latest['ema_20']:
            result['is_pullback'] = True
            result['trigger_type'] = 'below_ema_20'
            result['details']['close'] = latest['close']
            result['details']['ema_20'] = latest['ema_20']
            logger.info(f"{symbol} triggered: below EMA20")
        
        if latest['close'] < latest['ema_30']:
            result['is_pullback'] = True
            result['trigger_type'] = 'below_ema_30'
            result['details']['close'] = latest['close']
            result['details']['ema_30'] = latest['ema_30']
            logger.info(f"{symbol} triggered: below EMA30")
        
        return result
    
    async def batch_check_pullback(self, symbols: List[str]) -> List[Dict]:
        """批量检查股票回调"""
        results = []
        for symbol in symbols:
            try:
                result = await self.check_pullback(symbol)
                if result['is_pullback']:
                    results.append(result)
            except Exception as e:
                logger.error(f"Error checking {symbol}: {e}")
        
        return results


stock_trigger = StockTrigger()
