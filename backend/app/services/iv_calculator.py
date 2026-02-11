from typing import List, Dict, Optional
import numpy as np
from scipy.stats import norm
from datetime import datetime
from app.core.logger import logger


class IVCalculator:
    """隐含波动率计算模块"""
    
    def black_scholes_call(
        self, 
        S: float, 
        K: float, 
        T: float, 
        r: float, 
        sigma: float
    ) -> float:
        """Black-Scholes Call 期权定价"""
        d1 = (np.log(S / K) + (r + 0.5 * sigma ** 2) * T) / (sigma * np.sqrt(T))
        d2 = d1 - sigma * np.sqrt(T)
        call_price = S * norm.cdf(d1) - K * np.exp(-r * T) * norm.cdf(d2)
        return call_price
    
    def implied_volatility(
        self, 
        option_price: float, 
        S: float, 
        K: float, 
        T: float, 
        r: float = 0.05,
        option_type: str = "Call"
    ) -> Optional[float]:
        """使用牛顿法计算隐含波动率"""
        if T <= 0 or option_price <= 0:
            return None
        
        # 初始猜测
        sigma = 0.3
        max_iterations = 100
        tolerance = 1e-5
        
        for i in range(max_iterations):
            if option_type == "Call":
                price = self.black_scholes_call(S, K, T, r, sigma)
            else:
                # Put 期权可以用 Put-Call Parity
                price = self.black_scholes_call(S, K, T, r, sigma) - S + K * np.exp(-r * T)
            
            diff = option_price - price
            
            if abs(diff) < tolerance:
                return sigma
            
            # Vega (期权价格对波动率的导数)
            d1 = (np.log(S / K) + (r + 0.5 * sigma ** 2) * T) / (sigma * np.sqrt(T))
            vega = S * norm.pdf(d1) * np.sqrt(T)
            
            if vega < 1e-10:
                break
            
            # 牛顿法更新
            sigma = sigma + diff / vega
            
            if sigma <= 0:
                sigma = 0.01
        
        return sigma if sigma > 0 else None
    
    def calculate_iv_percentile(self, current_iv: float, historical_ivs: List[float]) -> float:
        """计算 IV 百分位"""
        if not historical_ivs:
            return 50.0
        
        sorted_ivs = sorted(historical_ivs)
        position = sum(1 for iv in sorted_ivs if iv < current_iv)
        percentile = (position / len(sorted_ivs)) * 100
        
        return percentile
    
    def is_iv_cheap(self, current_iv: float, historical_ivs: List[float], threshold: float = 30.0) -> bool:
        """判断 IV 是否便宜（低于历史均值）"""
        if not historical_ivs:
            return False
        
        percentile = self.calculate_iv_percentile(current_iv, historical_ivs)
        return percentile < threshold
    
    def enrich_option_with_iv(self, option: Dict, stock_price: float) -> Dict:
        """为期权数据添加 IV 信息"""
        try:
            # 长桥 API 返回字符串格式，需要转换
            strike = float(option.get('strike_price', 0))
            option_price = float(option.get('last_done', 0))  # 改为 last_done
            
            # 解析到期日（YYMMDD 格式）
            expiry_str = option.get('expiry_date', '')
            if len(expiry_str) == 8:
                expiry = datetime.strptime(expiry_str, "%Y%m%d")
            else:
                expiry = datetime.fromisoformat(expiry_str)
            
            dte = (expiry - datetime.now()).days
            T = dte / 365.0
            
            if T > 0 and option_price > 0:
                iv = self.implied_volatility(
                    option_price, 
                    stock_price, 
                    strike, 
                    T,
                    option_type=option.get('type', 'Call')
                )
                
                if iv:
                    option['calculated_iv'] = iv
                    logger.debug(f"Calculated IV for {option.get('symbol')}: {iv:.4f}")
        
        except Exception as e:
            logger.error(f"Error calculating IV: {e}")
        
        return option


iv_calculator = IVCalculator()
