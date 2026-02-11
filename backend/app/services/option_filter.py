from typing import List, Dict
from datetime import datetime
from app.core.logger import logger
from app.services.longbridge_client import longbridge_client


class OptionFilter:
    """期权硬条件过滤模块"""
    
    def __init__(self):
        self.default_criteria = {
            "option_type": "Call",
            "min_dte": 45,
            "max_dte": 75,
            "min_volume": 100,
            "min_open_interest": 500,
            "min_iv": 0.0,  # 最小 IV（可选）
            "max_iv": 2.0   # 最大 IV（可选）
        }
    
    def _calculate_dte(self, expiry_date_str: str) -> int:
        """计算距到期天数
        
        Args:
            expiry_date_str: YYMMDD 格式，如 "20220429"
        """
        if len(expiry_date_str) == 8:
            expiry = datetime.strptime(expiry_date_str, "%Y%m%d")
        else:
            expiry = datetime.fromisoformat(expiry_date_str)
        
        return (expiry - datetime.now()).days
    
    def filter_options(self, options: List[Dict], criteria: Dict = None) -> List[Dict]:
        """根据硬条件过滤期权
        
        注意：长桥 API 不提供 Delta，已移除 Delta 筛选条件
        """
        if criteria is None:
            criteria = self.default_criteria
        
        filtered = []
        
        for option in options:
            try:
                # 期权类型
                if option.get('type') != criteria.get('option_type', 'Call'):
                    continue
                
                # DTE 范围
                expiry_str = option.get('expiry_date', '')
                dte = self._calculate_dte(expiry_str)
                if not (criteria.get('min_dte', 0) <= dte <= criteria.get('max_dte', 365)):
                    continue
                
                # 成交量（长桥返回整数）
                volume = int(option.get('volume', 0))
                if volume < criteria.get('min_volume', 0):
                    continue
                
                # 持仓量（长桥返回整数）
                open_interest = int(option.get('open_interest', 0))
                if open_interest < criteria.get('min_open_interest', 0):
                    continue
                
                # IV 范围（可选，长桥返回字符串）
                if 'implied_volatility' in option:
                    iv = float(option.get('implied_volatility', 0))
                    min_iv = criteria.get('min_iv', 0)
                    max_iv = criteria.get('max_iv', 2.0)
                    if not (min_iv <= iv <= max_iv):
                        continue
                
                # 添加 DTE 到结果
                option['dte'] = dte
                filtered.append(option)
                
            except Exception as e:
                logger.warning(f"Error filtering option {option.get('symbol')}: {e}")
                continue
        
        logger.info(f"Filtered {len(filtered)} options from {len(options)} total")
        return filtered
    
    async def get_filtered_options(self, symbol: str, criteria: Dict = None) -> List[Dict]:
        """获取并过滤期权"""
        # 获取期权到期日列表
        expiry_dates = await longbridge_client.get_option_chain_dates(symbol)
        
        if not expiry_dates:
            logger.warning(f"No expiry dates found for {symbol}")
            return []
        
        # 获取所有符合 DTE 范围的期权链
        all_options = []
        min_dte = criteria.get('min_dte', 45) if criteria else 45
        max_dte = criteria.get('max_dte', 75) if criteria else 75
        
        for expiry_date in expiry_dates:
            try:
                dte = self._calculate_dte(expiry_date)
                
                # 只获取符合 DTE 范围的到期日
                if min_dte <= dte <= max_dte:
                    option_type = criteria.get('option_type', 'Call') if criteria else 'Call'
                    options = await longbridge_client.get_option_chain(
                        symbol, 
                        expiry_date,
                        option_type=option_type
                    )
                    all_options.extend(options)
                    logger.info(f"Got {len(options)} options for {symbol} expiry {expiry_date} (DTE: {dte})")
                    
            except Exception as e:
                logger.error(f"Error getting options for {symbol} expiry {expiry_date}: {e}")
                continue
        
        # 应用其他过滤条件
        filtered = self.filter_options(all_options, criteria)
        
        return filtered


option_filter = OptionFilter()
