from typing import List, Dict
from sqlalchemy.orm import Session
from app.core.logger import logger
from app.models.stock import Stock
from app.models.option import OptionCandidate
from app.services.stock_trigger import stock_trigger
from app.services.option_filter import option_filter
from app.services.option_scoring import option_scoring
from app.services.iv_calculator import iv_calculator
from app.services.notification_service import notification_service
from app.services.longbridge_client import longbridge_client


class ScannerService:
    """期权扫描服务"""
    
    async def scan_options(
        self, 
        symbols: List[str],
        filter_criteria: Dict = None
    ) -> List[Dict]:
        """扫描期权"""
        all_candidates = []
        
        for symbol in symbols:
            try:
                # 1. 检查股票是否回调
                pullback_result = await stock_trigger.check_pullback(symbol)
                
                if not pullback_result['is_pullback']:
                    logger.info(f"{symbol} not in pullback, skipping")
                    continue
                
                logger.info(f"{symbol} triggered pullback: {pullback_result['trigger_type']}")
                
                # 2. 获取并过滤期权
                filtered_options = await option_filter.get_filtered_options(
                    symbol, 
                    filter_criteria
                )
                
                if not filtered_options:
                    logger.info(f"No options passed filter for {symbol}")
                    continue
                
                # 3. 获取股票当前价格
                stock_data = await longbridge_client.get_stock_price(symbol)
                stock_price = float(stock_data.get('last_done', 0))  # 改为 last_done
                
                # 4. 计算 IV 并评分
                for option in filtered_options:
                    # 添加 IV 信息
                    option = iv_calculator.enrich_option_with_iv(option, stock_price)
                    
                    # 添加触发原因
                    option['trigger_reason'] = pullback_result['trigger_type']
                    option['underlying_symbol'] = symbol
                
                # 5. 评分和排序
                ranked_options = option_scoring.rank_options(filtered_options, top_n=5)
                
                all_candidates.extend(ranked_options)
                
            except Exception as e:
                logger.error(f"Error scanning {symbol}: {e}", exc_info=True)
        
        return all_candidates
    
    async def scan_and_notify(self, db: Session, symbols: List[str] = None) -> Dict:
        """扫描并发送通知"""
        # 如果没有指定股票，从数据库获取
        if not symbols:
            active_stocks = db.query(Stock).filter(Stock.is_active == True).all()
            symbols = [stock.symbol for stock in active_stocks]
        
        if not symbols:
            logger.warning("No symbols to scan")
            return {"candidates": [], "notifications": {}}
        
        # 扫描期权
        candidates = await self.scan_options(symbols)
        
        # 保存到数据库
        for candidate in candidates:
            db_candidate = OptionCandidate(**candidate)
            db.add(db_candidate)
        
        db.commit()
        
        # 发送通知
        notification_result = await notification_service.send_notifications(
            candidates, 
            db
        )
        
        return {
            "candidates": candidates,
            "notifications": notification_result
        }


scanner_service = ScannerService()
