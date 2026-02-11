"""
长桥 SDK 客户端封装
使用官方 longport Python SDK
文档: https://longportapp.github.io/openapi-sdk/python/
"""
from typing import List, Dict, Optional
from datetime import datetime, timedelta
from longport.openapi import QuoteContext, Config, Period
from app.core.config import settings
from app.core.logger import logger
from app.core.exceptions import LongbridgeAPIException


def safe_float(value, default=0.0) -> float:
    """安全转换为浮点数"""
    if value is None:
        return default
    try:
        return float(value)
    except (ValueError, TypeError):
        return default


def safe_int(value, default=0) -> int:
    """安全转换为整数"""
    if value is None:
        return default
    try:
        return int(value)
    except (ValueError, TypeError):
        return default


class LongbridgeClient:
    """长桥 SDK 客户端"""
    
    def __init__(self):
        self.app_key = settings.LONGBRIDGE_APP_KEY
        self.app_secret = settings.LONGBRIDGE_APP_SECRET
        self.access_token = settings.LONGBRIDGE_ACCESS_TOKEN
        self.quote_ctx: Optional[QuoteContext] = None
    
    async def _get_context(self) -> QuoteContext:
        """获取或创建行情上下文"""
        if self.quote_ctx is None:
            try:
                config = Config(
                    app_key=self.app_key,
                    app_secret=self.app_secret,
                    access_token=self.access_token
                )
                self.quote_ctx = QuoteContext(config)
                logger.info("长桥 SDK 连接成功")
            except Exception as e:
                logger.error(f"长桥 SDK 连接失败: {e}")
                raise LongbridgeAPIException(f"SDK 初始化失败: {e}")
        
        return self.quote_ctx
    
    async def close(self):
        """关闭连接"""
        if self.quote_ctx:
            try:
                # longport SDK 会自动管理连接
                self.quote_ctx = None
                logger.info("长桥 SDK 连接已关闭")
            except Exception as e:
                logger.error(f"关闭连接失败: {e}")
    
    def _format_symbol(self, symbol: str) -> str:
        """格式化股票代码
        
        Args:
            symbol: 股票代码，如 "AAPL" 或 "AAPL.US"
            
        Returns:
            格式化后的代码，如 "AAPL.US"
        """
        if '.' not in symbol:
            # 默认添加 .US 后缀
            return f"{symbol}.US"
        return symbol
    
    def _parse_expiry_date(self, date_str: str) -> str:
        """解析期权到期日格式
        
        Args:
            date_str: YYMMDD 格式，如 "20220422"
            
        Returns:
            YYYY-MM-DD 格式，如 "2022-04-22"
        """
        if len(date_str) == 8:
            # YYMMDD -> YYYY-MM-DD
            year = date_str[:4]
            month = date_str[4:6]
            day = date_str[6:8]
            return f"{year}-{month}-{day}"
        return date_str
    
    def _format_expiry_date(self, date_str: str) -> str:
        """格式化到期日为 YYMMDD 格式
        
        Args:
            date_str: YYYY-MM-DD 格式，如 "2022-04-22"
            
        Returns:
            YYMMDD 格式，如 "20220422"
        """
        if '-' in date_str:
            # YYYY-MM-DD -> YYMMDD
            return date_str.replace('-', '')
        return date_str
    
    async def get_stock_price(self, symbol: str) -> Dict:
        """获取股票实时价格
        
        根据长桥文档: https://open.longportapp.com/zh-CN/docs/quote/pull/quote
        
        Args:
            symbol: 股票代码，如 "AAPL" 或 "AAPL.US"
            
        Returns:
            {
                "symbol": "AAPL.US",
                "last_done": "156.570",          # 最新价
                "prev_close": "156.800",         # 昨收价
                "open": "155.910",               # 开盘价
                "high": "159.790",               # 最高价
                "low": "155.380",                # 最低价
                "timestamp": 1651089600,         # 最新成交时间戳
                "volume": 88063191,              # 成交量
                "turnover": "13865092584.000",   # 成交额
                "trade_status": 1,               # 交易状态
                "pre_market_quote": {...},       # 盘前行情 (可选)
                "post_market_quote": {...}       # 盘后行情 (可选)
            }
        """
        try:
            ctx = await self._get_context()
            formatted_symbol = self._format_symbol(symbol)
            
            logger.info(f"获取 {formatted_symbol} 实时价格")
            
            # 使用 SDK 获取实时报价
            # ctx.quote() 返回 SecurityQuote 对象列表
            quotes = ctx.quote([formatted_symbol])
            
            if not quotes or len(quotes) == 0:
                raise LongbridgeAPIException(f"未找到 {formatted_symbol} 的报价数据")
            
            quote = quotes[0]
            
            # 构建返回数据，保持与长桥 API 一致的字段名
            result = {
                "symbol": quote.symbol,
                "last_done": str(quote.last_done) if quote.last_done else "0",
                "prev_close": str(quote.prev_close) if quote.prev_close else "0",
                "open": str(quote.open) if quote.open else "0",
                "high": str(quote.high) if quote.high else "0",
                "low": str(quote.low) if quote.low else "0",
                "timestamp": int(quote.timestamp.timestamp()) if quote.timestamp else 0,
                "volume": int(quote.volume) if quote.volume else 0,
                "turnover": str(quote.turnover) if quote.turnover else "0",
                "trade_status": int(quote.trade_status) if hasattr(quote, 'trade_status') else 0
            }
            
            # 添加盘前行情 (如果有)
            if hasattr(quote, 'pre_market_quote') and quote.pre_market_quote:
                pre = quote.pre_market_quote
                result["pre_market_quote"] = {
                    "last_done": str(pre.last_done) if pre.last_done else "0",
                    "timestamp": int(pre.timestamp.timestamp()) if pre.timestamp else 0,
                    "volume": int(pre.volume) if pre.volume else 0,
                    "turnover": str(pre.turnover) if pre.turnover else "0",
                    "high": str(pre.high) if pre.high else "0",
                    "low": str(pre.low) if pre.low else "0",
                    "prev_close": str(pre.prev_close) if pre.prev_close else "0"
                }
            
            # 添加盘后行情 (如果有)
            if hasattr(quote, 'post_market_quote') and quote.post_market_quote:
                post = quote.post_market_quote
                result["post_market_quote"] = {
                    "last_done": str(post.last_done) if post.last_done else "0",
                    "timestamp": int(post.timestamp.timestamp()) if post.timestamp else 0,
                    "volume": int(post.volume) if post.volume else 0,
                    "turnover": str(post.turnover) if post.turnover else "0",
                    "high": str(post.high) if post.high else "0",
                    "low": str(post.low) if post.low else "0",
                    "prev_close": str(post.prev_close) if post.prev_close else "0"
                }
            
            # 添加夜盘行情 (如果有且开启了 enable_overnight)
            if hasattr(quote, 'overnight_quote') and quote.overnight_quote:
                overnight = quote.overnight_quote
                result["overnight_quote"] = {
                    "last_done": str(overnight.last_done) if overnight.last_done else "0",
                    "timestamp": int(overnight.timestamp.timestamp()) if overnight.timestamp else 0,
                    "volume": int(overnight.volume) if overnight.volume else 0,
                    "turnover": str(overnight.turnover) if overnight.turnover else "0",
                    "high": str(overnight.high) if overnight.high else "0",
                    "low": str(overnight.low) if overnight.low else "0",
                    "prev_close": str(overnight.prev_close) if overnight.prev_close else "0"
                }
            
            logger.info(f"✓ 成功获取 {formatted_symbol} 价格: {result['last_done']}")
            return result
            
        except Exception as e:
            logger.error(f"获取股票价格失败: {e}")
            raise LongbridgeAPIException(f"获取股票价格失败: {e}")
    
    async def get_stock_history(
        self, 
        symbol: str, 
        start_date: datetime, 
        end_date: datetime,
        period: str = "day",
        adjust_type: str = "no_adjust"
    ) -> List[Dict]:
        """获取股票历史K线数据
        
        根据长桥文档: https://open.longportapp.com/zh-CN/docs/quote/pull/history-candlestick
        
        Args:
            symbol: 股票代码，如 "AAPL" 或 "AAPL.US"
            start_date: 开始日期
            end_date: 结束日期
            period: K线周期 (day/week/month/year/min_1/min_5/min_15/min_30/min_60)
            adjust_type: 复权类型 (no_adjust/forward/backward)
            
        Returns:
            [
                {
                    "close": "362.000",
                    "open": "364.600",
                    "low": "361.600",
                    "high": "368.800",
                    "volume": 10853604,
                    "turnover": "3954556819.000",
                    "timestamp": 1650384000,
                    "trade_session": 0
                },
                ...
            ]
        """
        try:
            ctx = await self._get_context()
            formatted_symbol = self._format_symbol(symbol)
            
            logger.info(f"获取 {formatted_symbol} 历史数据: {start_date.date()} 到 {end_date.date()}")
            
            # 转换周期类型
            period_map = {
                "day": Period.Day,
                "week": Period.Week,
                "month": Period.Month,
                "year": Period.Year,
                "min_1": Period.Min_1,
                "min_5": Period.Min_5,
                "min_15": Period.Min_15,
                "min_30": Period.Min_30,
                "min_60": Period.Min_60
            }
            sdk_period = period_map.get(period.lower(), Period.Day)
            
            # 转换复权类型
            from longport.openapi import AdjustType
            adjust_map = {
                "no_adjust": AdjustType.NoAdjust,
                "forward": AdjustType.ForwardAdjust,
                "backward": AdjustType.BackwardAdjust
            }
            sdk_adjust = adjust_map.get(adjust_type.lower(), AdjustType.NoAdjust)
            
            # 使用 SDK 按日期查询历史数据
            # history_candlesticks_by_date(symbol, period, adjust_type, start_date, end_date)
            candlesticks = ctx.history_candlesticks_by_date(
                symbol=formatted_symbol,
                period=sdk_period,
                adjust_type=sdk_adjust,
                start=start_date.date(),
                end=end_date.date()
            )
            
            if not candlesticks:
                logger.warning(f"未找到 {formatted_symbol} 的历史数据")
                return []
            
            # 转换为标准格式，保持与长桥 API 一致
            result = []
            for candle in candlesticks:
                result.append({
                    "close": str(candle.close),
                    "open": str(candle.open),
                    "low": str(candle.low),
                    "high": str(candle.high),
                    "volume": int(candle.volume),
                    "turnover": str(candle.turnover),
                    "timestamp": int(candle.timestamp.timestamp()) if hasattr(candle.timestamp, 'timestamp') else int(candle.timestamp),
                    "trade_session": int(candle.trade_session) if hasattr(candle, 'trade_session') else 0
                })
            
            logger.info(f"✓ 成功获取 {formatted_symbol} 历史数据: {len(result)} 条")
            return result
            
        except Exception as e:
            logger.error(f"获取历史数据失败: {e}")
            raise LongbridgeAPIException(f"获取历史数据失败: {e}")
    
    async def get_option_chain_dates(self, symbol: str) -> List[str]:
        """获取期权到期日列表
        
        根据长桥文档: https://open.longportapp.com/docs/quote/pull/optionchain-date
        
        Args:
            symbol: 股票代码，如 "AAPL" 或 "AAPL.US"
            
        Returns:
            ["20220422", "20220429", "20220506", ...]
            注意：返回格式为 YYMMDD，例如 "20220422" 表示 2022-04-22
        """
        try:
            ctx = await self._get_context()
            formatted_symbol = self._format_symbol(symbol)
            
            logger.info(f"获取 {formatted_symbol} 期权到期日列表")
            
            # 使用 SDK 获取期权到期日
            # 返回格式：["20220422", "20220429", ...]
            expiry_dates = ctx.option_chain_expiry_date_list(formatted_symbol)
            
            if not expiry_dates:
                logger.warning(f"未找到 {formatted_symbol} 的期权到期日")
                return []
            
            # SDK 返回的就是字符串列表，格式为 YYMMDD
            # 直接返回，保持与长桥 API 一致
            result = expiry_dates
            
            logger.info(f"✓ 成功获取 {formatted_symbol} 期权到期日: {len(result)} 个")
            return result
            
        except Exception as e:
            logger.error(f"获取期权到期日失败: {e}")
            raise LongbridgeAPIException(f"获取期权到期日失败: {e}")
    
    async def get_option_chain(
        self, 
        symbol: str, 
        expiry_date: Optional[str] = None,
        option_type: str = "Call"
    ) -> List[Dict]:
        """获取期权链数据
        
        根据长桥文档:
        - https://open.longportapp.com/docs/quote/pull/optionchain-date-strike (获取期权链)
        - https://open.longportapp.com/docs/quote/pull/option-quote (获取期权报价)
        
        Args:
            symbol: 股票代码，如 "AAPL" 或 "AAPL.US"
            expiry_date: 到期日 (可选，格式: "20220422" 或 "2022-04-22")
            option_type: 期权类型 "Call" 或 "Put"，默认 "Call"
            
        Returns:
            [
                {
                    "symbol": "AAPL220429C162500.US",
                    "type": "Call",
                    "strike_price": "162.50",
                    "expiry_date": "20220429",
                    "last_done": "9.25",
                    "prev_close": "13.87",
                    "open": "13.80",
                    "high": "13.80",
                    "low": "9.15",
                    "volume": 413,
                    "turnover": "436835.00",
                    "timestamp": 1651003200,
                    "trade_status": 1,
                    "implied_volatility": "0.702",
                    "open_interest": 800,
                    "historical_volatility": "0.2750",
                    "contract_multiplier": "100",
                    "contract_size": "100",
                    "underlying_symbol": "AAPL.US"
                },
                ...
            ]
        """
        try:
            ctx = await self._get_context()
            formatted_symbol = self._format_symbol(symbol)
            
            # 如果没有指定到期日，获取所有到期日
            if not expiry_date:
                expiry_dates = await self.get_option_chain_dates(symbol)
                if not expiry_dates:
                    return []
                # 使用第一个到期日
                expiry_date = expiry_dates[0]
            
            # 确保日期格式为 YYMMDD
            formatted_expiry = self._format_expiry_date(expiry_date)
            
            logger.info(f"获取 {formatted_symbol} 期权链: {formatted_expiry} ({option_type})")
            
            # 转换日期格式为 date 对象
            from datetime import datetime
            expiry_dt = datetime.strptime(formatted_expiry, "%Y%m%d").date()
            
            # 步骤1: 使用 SDK 获取期权链行权价列表
            # 返回: [StrikePriceInfo(price, call_symbol, put_symbol, standard), ...]
            strike_info_list = ctx.option_chain_info_by_date(
                symbol=formatted_symbol,
                expiry_date=expiry_dt
            )
            
            if not strike_info_list:
                logger.warning(f"未找到 {formatted_symbol} 在 {formatted_expiry} 的期权数据")
                return []
            
            logger.info(f"找到 {len(strike_info_list)} 个行权价")
            
            # 步骤2: 收集期权代码
            option_symbols = []
            for strike_info in strike_info_list:
                if option_type == "Call":
                    option_symbols.append(strike_info.call_symbol)
                else:
                    option_symbols.append(strike_info.put_symbol)
            
            # 步骤3: 批量获取期权报价 (每次最多500个)
            # 使用 ctx.option_quote() 获取期权扩展行情
            batch_size = 500
            all_quotes = []
            
            for i in range(0, len(option_symbols), batch_size):
                batch = option_symbols[i:i + batch_size]
                try:
                    quotes = ctx.option_quote(batch)
                    all_quotes.extend(quotes)
                    logger.info(f"获取期权报价: {len(quotes)}/{len(batch)}")
                except Exception as e:
                    logger.warning(f"批量获取期权报价失败: {e}")
                    continue
            
            # 步骤4: 构建返回数据
            result = []
            for quote in all_quotes:
                try:
                    # 获取期权扩展数据
                    option_extend = quote.option_extend if hasattr(quote, 'option_extend') else None
                    
                    option_data = {
                        # 基础信息
                        "symbol": quote.symbol,
                        "type": option_type,
                        "strike_price": str(option_extend.strike_price) if option_extend else "0",
                        "expiry_date": formatted_expiry,
                        
                        # 价格数据
                        "last_done": str(quote.last_done) if quote.last_done else "0",
                        "prev_close": str(quote.prev_close) if quote.prev_close else "0",
                        "open": str(quote.open) if quote.open else "0",
                        "high": str(quote.high) if quote.high else "0",
                        "low": str(quote.low) if quote.low else "0",
                        
                        # 成交数据
                        "volume": int(quote.volume) if quote.volume else 0,
                        "turnover": str(quote.turnover) if quote.turnover else "0",
                        "timestamp": int(quote.timestamp.timestamp()) if quote.timestamp and hasattr(quote.timestamp, 'timestamp') else (int(quote.timestamp) if quote.timestamp else 0),
                        "trade_status": int(quote.trade_status) if hasattr(quote, 'trade_status') else 0,
                        
                        # 期权特有数据
                        "implied_volatility": str(option_extend.implied_volatility) if option_extend and option_extend.implied_volatility else "0",
                        "open_interest": int(option_extend.open_interest) if option_extend else 0,
                        "historical_volatility": str(option_extend.historical_volatility) if option_extend and option_extend.historical_volatility else "0",
                        "contract_multiplier": str(option_extend.contract_multiplier) if option_extend else "100",
                        "contract_size": str(option_extend.contract_size) if option_extend else "100",
                        "underlying_symbol": str(option_extend.underlying_symbol) if option_extend else formatted_symbol
                    }
                    
                    result.append(option_data)
                    
                except Exception as e:
                    logger.warning(f"处理期权 {quote.symbol} 数据失败: {e}")
                    continue
            
            logger.info(f"✓ 成功获取 {formatted_symbol} 期权链: {len(result)} 个合约")
            return result
            
        except Exception as e:
            logger.error(f"获取期权链失败: {e}")
            raise LongbridgeAPIException(f"获取期权链失败: {e}")
    
    async def get_option_quote(self, symbols: List[str]) -> List[Dict]:
        """获取期权报价
        
        根据长桥文档: https://open.longportapp.com/docs/quote/pull/option-quote
        
        Args:
            symbols: 期权代码列表，如 ["AAPL230317P160000.US"]
                    最多支持 500 个
            
        Returns:
            [
                {
                    "symbol": "AAPL220429P162500.US",
                    "last_done": "7.78",
                    "prev_close": "4.13",
                    "open": "4.43",
                    "high": "7.80",
                    "low": "4.43",
                    "timestamp": 1651003200,
                    "volume": 3082,
                    "turnover": "1813434.00",
                    "trade_status": 1,
                    "implied_volatility": "0.592",
                    "open_interest": 11463,
                    "expiry_date": "20220429",
                    "strike_price": "162.50",
                    "contract_multiplier": "100",
                    "contract_type": "A",
                    "contract_size": "100",
                    "direction": "P",
                    "historical_volatility": "0.2750",
                    "underlying_symbol": "AAPL.US"
                },
                ...
            ]
        """
        try:
            ctx = await self._get_context()
            
            if not symbols:
                return []
            
            # 限制最多 500 个
            if len(symbols) > 500:
                logger.warning(f"期权代码数量超过 500，只处理前 500 个")
                symbols = symbols[:500]
            
            logger.info(f"获取 {len(symbols)} 个期权报价")
            
            # 使用 SDK 获取期权报价
            quotes = ctx.option_quote(symbols)
            
            if not quotes:
                logger.warning("未获取到期权报价数据")
                return []
            
            result = []
            for quote in quotes:
                try:
                    option_extend = quote.option_extend if hasattr(quote, 'option_extend') else None
                    
                    quote_data = {
                        # 基础信息
                        "symbol": quote.symbol,
                        
                        # 价格数据
                        "last_done": str(quote.last_done) if quote.last_done else "0",
                        "prev_close": str(quote.prev_close) if quote.prev_close else "0",
                        "open": str(quote.open) if quote.open else "0",
                        "high": str(quote.high) if quote.high else "0",
                        "low": str(quote.low) if quote.low else "0",
                        
                        # 成交数据
                        "timestamp": int(quote.timestamp.timestamp()) if quote.timestamp and hasattr(quote.timestamp, 'timestamp') else (int(quote.timestamp) if quote.timestamp else 0),
                        "volume": int(quote.volume) if quote.volume else 0,
                        "turnover": str(quote.turnover) if quote.turnover else "0",
                        "trade_status": int(quote.trade_status) if hasattr(quote, 'trade_status') else 0,
                    }
                    
                    # 添加期权扩展数据
                    if option_extend:
                        quote_data.update({
                            "implied_volatility": str(option_extend.implied_volatility) if option_extend.implied_volatility else "0",
                            "open_interest": int(option_extend.open_interest) if option_extend.open_interest else 0,
                            "expiry_date": str(option_extend.expiry_date) if option_extend.expiry_date else "",
                            "strike_price": str(option_extend.strike_price) if option_extend.strike_price else "0",
                            "contract_multiplier": str(option_extend.contract_multiplier) if option_extend.contract_multiplier else "100",
                            "contract_type": str(option_extend.contract_type) if option_extend.contract_type else "",
                            "contract_size": str(option_extend.contract_size) if option_extend.contract_size else "100",
                            "direction": str(option_extend.direction) if option_extend.direction else "",
                            "historical_volatility": str(option_extend.historical_volatility) if option_extend.historical_volatility else "0",
                            "underlying_symbol": str(option_extend.underlying_symbol) if option_extend.underlying_symbol else ""
                        })
                    
                    result.append(quote_data)
                    
                except Exception as e:
                    logger.warning(f"处理期权 {quote.symbol} 报价失败: {e}")
                    continue
            
            logger.info(f"✓ 成功获取 {len(result)} 个期权报价")
            return result
            
        except Exception as e:
            logger.error(f"获取期权报价失败: {e}")
            raise LongbridgeAPIException(f"获取期权报价失败: {e}")
    
    async def get_depth(self, symbol: str) -> Dict:
        """获取标的盘口
        
        根据长桥文档: https://open.longportapp.com/docs/quote/pull/depth
        
        Args:
            symbol: 标的代码，如 "AAPL" 或 "AAPL.US"
            
        Returns:
            {
                "symbol": "700.HK",
                "ask": [
                    {
                        "position": 1,
                        "price": "335.000",
                        "volume": 500,
                        "order_num": 1
                    },
                    ...
                ],
                "bid": [
                    {
                        "position": 1,
                        "price": "334.800",
                        "volume": 69400,
                        "order_num": 13
                    },
                    ...
                ]
            }
        """
        try:
            ctx = await self._get_context()
            formatted_symbol = self._format_symbol(symbol)
            
            logger.info(f"获取 {formatted_symbol} 盘口数据")
            
            # 使用 SDK 获取盘口数据
            depth = ctx.depth(formatted_symbol)
            
            if not depth:
                raise LongbridgeAPIException(f"未找到 {formatted_symbol} 的盘口数据")
            
            # 构建返回数据
            result = {
                "symbol": formatted_symbol,  # 使用格式化后的代码
                "ask": [],
                "bid": []
            }
            
            # 处理卖盘数据
            if hasattr(depth, 'asks') and depth.asks:
                for ask in depth.asks:
                    result["ask"].append({
                        "position": int(ask.position) if hasattr(ask, 'position') else 0,
                        "price": str(ask.price) if ask.price else "0",
                        "volume": int(ask.volume) if ask.volume else 0,
                        "order_num": int(ask.order_num) if hasattr(ask, 'order_num') else 0
                    })
            
            # 处理买盘数据
            if hasattr(depth, 'bids') and depth.bids:
                for bid in depth.bids:
                    result["bid"].append({
                        "position": int(bid.position) if hasattr(bid, 'position') else 0,
                        "price": str(bid.price) if bid.price else "0",
                        "volume": int(bid.volume) if bid.volume else 0,
                        "order_num": int(bid.order_num) if hasattr(bid, 'order_num') else 0
                    })
            
            logger.info(f"✓ 成功获取 {formatted_symbol} 盘口数据: {len(result['ask'])} 档卖盘, {len(result['bid'])} 档买盘")
            return result
            
        except Exception as e:
            logger.error(f"获取盘口数据失败: {e}")
            raise LongbridgeAPIException(f"获取盘口数据失败: {e}")
    
    async def get_trades(self, symbol: str, count: int = 100) -> List[Dict]:
        """获取标的成交明细
        
        根据长桥文档: https://open.longportapp.com/docs/quote/pull/trade
        
        Args:
            symbol: 标的代码，如 "AAPL" 或 "AAPL.US"
            count: 请求的逐笔明细数量，最大 1000
            
        Returns:
            [
                {
                    "price": "158.760",
                    "volume": 1,
                    "timestamp": 1651103979,
                    "trade_type": "I",
                    "direction": 0,  # 0-neutral, 1-down, 2-up
                    "trade_session": 2
                },
                ...
            ]
        """
        try:
            ctx = await self._get_context()
            formatted_symbol = self._format_symbol(symbol)
            
            # 限制最大数量
            if count > 1000:
                logger.warning(f"请求数量 {count} 超过 1000，限制为 1000")
                count = 1000
            
            logger.info(f"获取 {formatted_symbol} 成交明细: {count} 条")
            
            # 使用 SDK 获取成交明细
            trades = ctx.trades(formatted_symbol, count)
            
            if not trades:
                logger.warning(f"未找到 {formatted_symbol} 的成交明细")
                return []
            
            # 构建返回数据
            result = []
            for trade in trades:
                try:
                    trade_data = {
                        "price": str(trade.price) if trade.price else "0",
                        "volume": int(trade.volume) if trade.volume else 0,
                        "timestamp": int(trade.timestamp.timestamp()) if hasattr(trade.timestamp, 'timestamp') else (int(trade.timestamp) if trade.timestamp else 0),
                        "trade_type": str(trade.trade_type) if hasattr(trade, 'trade_type') else "",
                        "direction": int(trade.direction) if hasattr(trade, 'direction') else 0,
                        "trade_session": int(trade.trade_session) if hasattr(trade, 'trade_session') else 0
                    }
                    result.append(trade_data)
                except Exception as e:
                    logger.warning(f"处理成交明细失败: {e}")
                    continue
            
            logger.info(f"✓ 成功获取 {formatted_symbol} 成交明细: {len(result)} 条")
            return result
            
        except Exception as e:
            logger.error(f"获取成交明细失败: {e}")
            raise LongbridgeAPIException(f"获取成交明细失败: {e}")
    
    async def get_intraday(self, symbol: str) -> Dict:
        """获取标的当日分时数据
        
        根据长桥文档: https://open.longportapp.com/docs/quote/pull/intraday
        
        Args:
            symbol: 标的代码，如 "AAPL" 或 "700.HK"
            
        Returns:
            {
                "symbol": "700.HK",
                "lines": [
                    {
                        "price": "330.400",
                        "timestamp": 1651023000,
                        "volume": 375870,
                        "turnover": "123949699.000",
                        "avg_price": "329.767470"
                    },
                    ...
                ]
            }
        """
        try:
            ctx = await self._get_context()
            formatted_symbol = self._format_symbol(symbol)
            
            logger.info(f"获取 {formatted_symbol} 分时数据")
            
            # 使用 SDK 获取分时数据
            intraday = ctx.intraday(formatted_symbol)
            
            if not intraday:
                raise LongbridgeAPIException(f"未找到 {formatted_symbol} 的分时数据")
            
            # 构建返回数据
            result = {
                "symbol": formatted_symbol,
                "lines": []
            }
            
            # 处理分时数据
            if hasattr(intraday, 'lines') and intraday.lines:
                for line in intraday.lines:
                    result["lines"].append({
                        "price": str(line.price) if line.price else "0",
                        "timestamp": int(line.timestamp.timestamp()) if hasattr(line.timestamp, 'timestamp') else (int(line.timestamp) if line.timestamp else 0),
                        "volume": int(line.volume) if line.volume else 0,
                        "turnover": str(line.turnover) if line.turnover else "0",
                        "avg_price": str(line.avg_price) if hasattr(line, 'avg_price') and line.avg_price else "0"
                    })
            
            logger.info(f"✓ 成功获取 {formatted_symbol} 分时数据: {len(result['lines'])} 个数据点")
            return result
            
        except Exception as e:
            logger.error(f"获取分时数据失败: {e}")
            raise LongbridgeAPIException(f"获取分时数据失败: {e}")
    
    async def get_capital_flow(self, symbol: str) -> Dict:
        """获取标的当日资金流向
        
        根据长桥文档: https://open.longportapp.com/docs/quote/pull/capital-flow
        
        Args:
            symbol: 标的代码，如 "AAPL" 或 "700.HK"
            
        Returns:
            {
                "symbol": "700.HK",
                "capital_flow_lines": [
                    {
                        "inflow": "-310255860.000",
                        "timestamp": 1655106960
                    },
                    ...
                ]
            }
        """
        try:
            ctx = await self._get_context()
            formatted_symbol = self._format_symbol(symbol)
            
            logger.info(f"获取 {formatted_symbol} 资金流向")
            
            # 使用 SDK 获取资金流向
            capital_flow = ctx.capital_flow(formatted_symbol)
            
            if not capital_flow:
                raise LongbridgeAPIException(f"未找到 {formatted_symbol} 的资金流向数据")
            
            # 构建返回数据
            result = {
                "symbol": formatted_symbol,
                "capital_flow_lines": []
            }
            
            # 处理资金流向数据
            if hasattr(capital_flow, 'capital_flow_lines') and capital_flow.capital_flow_lines:
                for line in capital_flow.capital_flow_lines:
                    result["capital_flow_lines"].append({
                        "inflow": str(line.inflow) if line.inflow else "0",
                        "timestamp": int(line.timestamp.timestamp()) if hasattr(line.timestamp, 'timestamp') else (int(line.timestamp) if line.timestamp else 0)
                    })
            
            logger.info(f"✓ 成功获取 {formatted_symbol} 资金流向: {len(result['capital_flow_lines'])} 个数据点")
            return result
            
        except Exception as e:
            logger.error(f"获取资金流向失败: {e}")
            raise LongbridgeAPIException(f"获取资金流向失败: {e}")
    
    async def get_capital_distribution(self, symbol: str) -> Dict:
        """获取标的当日资金分布
        
        根据长桥文档: https://open.longportapp.com/docs/quote/pull/capital-distribution
        
        Args:
            symbol: 标的代码，如 "AAPL" 或 "700.HK"
            
        Returns:
            {
                "symbol": "700.HK",
                "timestamp": 1655107800,
                "capital_in": {
                    "large": "935389700.000",
                    "medium": "2056032380.000",
                    "small": "828715920.000"
                },
                "capital_out": {
                    "large": "1175331560.000",
                    "medium": "2271829740.000",
                    "small": "751648940.000"
                }
            }
        """
        try:
            ctx = await self._get_context()
            formatted_symbol = self._format_symbol(symbol)
            
            logger.info(f"获取 {formatted_symbol} 资金分布")
            
            # 使用 SDK 获取资金分布
            capital_dist = ctx.capital_distribution(formatted_symbol)
            
            if not capital_dist:
                raise LongbridgeAPIException(f"未找到 {formatted_symbol} 的资金分布数据")
            
            # 构建返回数据
            result = {
                "symbol": formatted_symbol,
                "timestamp": int(capital_dist.timestamp.timestamp()) if hasattr(capital_dist.timestamp, 'timestamp') else (int(capital_dist.timestamp) if capital_dist.timestamp else 0),
                "capital_in": {
                    "large": "0",
                    "medium": "0",
                    "small": "0"
                },
                "capital_out": {
                    "large": "0",
                    "medium": "0",
                    "small": "0"
                }
            }
            
            # 处理流入资金
            if hasattr(capital_dist, 'capital_in') and capital_dist.capital_in:
                cap_in = capital_dist.capital_in
                result["capital_in"] = {
                    "large": str(cap_in.large) if cap_in.large else "0",
                    "medium": str(cap_in.medium) if cap_in.medium else "0",
                    "small": str(cap_in.small) if cap_in.small else "0"
                }
            
            # 处理流出资金
            if hasattr(capital_dist, 'capital_out') and capital_dist.capital_out:
                cap_out = capital_dist.capital_out
                result["capital_out"] = {
                    "large": str(cap_out.large) if cap_out.large else "0",
                    "medium": str(cap_out.medium) if cap_out.medium else "0",
                    "small": str(cap_out.small) if cap_out.small else "0"
                }
            
            logger.info(f"✓ 成功获取 {formatted_symbol} 资金分布")
            return result
            
        except Exception as e:
            logger.error(f"获取资金分布失败: {e}")
            raise LongbridgeAPIException(f"获取资金分布失败: {e}")


# 全局客户端实例
longbridge_client = LongbridgeClient()
