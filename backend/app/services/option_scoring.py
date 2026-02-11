from typing import List, Dict
import numpy as np
from app.core.logger import logger


class OptionScoring:
    """期权评分模块
    
    注意：长桥 API 不提供 Delta，评分基于 DTE、IV、成交量、历史波动率
    """
    
    def __init__(self):
        self.weights = {
            "dte": 0.30,           # DTE 权重
            "iv": 0.30,            # IV 权重
            "volume": 0.25,        # 成交量权重
            "hist_vol": 0.15       # 历史波动率权重
        }
        
        self.ideal_values = {
            "dte": 60
        }
    
    def _score_dte(self, dte: int) -> float:
        """DTE 评分 (越接近 60 天越好)"""
        if dte is None:
            return 0.0
        
        ideal = self.ideal_values["dte"]
        diff = abs(dte - ideal)
        
        # 线性衰减
        score = max(0, 100 - diff * 2)
        return score
    
    def _score_iv(self, iv: float, hist_vol: float = None) -> float:
        """IV 评分 (相对历史波动率越低越好)"""
        if iv is None or iv <= 0:
            return 0.0
        
        # 如果有历史波动率，比较 IV 和历史波动率
        if hist_vol and hist_vol > 0:
            ratio = iv / hist_vol
            # ratio < 1 表示 IV 低于历史波动率（便宜）
            if ratio < 0.8:
                score = 100
            elif ratio < 1.0:
                score = 80
            elif ratio < 1.2:
                score = 60
            else:
                score = 40
        else:
            # 没有历史波动率，IV 越低越好
            # 假设合理 IV 范围 0.2-0.8
            if iv < 0.3:
                score = 100
            elif iv < 0.5:
                score = 80
            elif iv < 0.7:
                score = 60
            else:
                score = 40
        
        return score
    
    def _score_volume(self, volume: int, open_interest: int) -> float:
        """成交量评分"""
        if volume is None or open_interest is None:
            return 0.0
        
        # 成交量和持仓量的综合评分
        volume_score = min(100, (volume / 1000) * 50)
        oi_score = min(100, (open_interest / 5000) * 50)
        
        return (volume_score + oi_score) / 2
    
    def _score_hist_vol(self, hist_vol: float) -> float:
        """历史波动率评分 (适中最好)"""
        if hist_vol is None or hist_vol <= 0:
            return 50.0
        
        # 历史波动率在 0.2-0.4 之间最理想
        if 0.2 <= hist_vol <= 0.4:
            score = 100
        elif 0.15 <= hist_vol < 0.2 or 0.4 < hist_vol <= 0.5:
            score = 80
        elif 0.1 <= hist_vol < 0.15 or 0.5 < hist_vol <= 0.6:
            score = 60
        else:
            score = 40
        
        return score
    
    def calculate_score(self, option: Dict) -> float:
        """计算期权综合评分"""
        # 转换数据类型（长桥 API 返回字符串）
        try:
            iv = float(option.get('implied_volatility', 0))
            hist_vol = float(option.get('historical_volatility', 0))
            volume = int(option.get('volume', 0))
            open_interest = int(option.get('open_interest', 0))
            dte = int(option.get('dte', 0))
        except (ValueError, TypeError):
            logger.warning(f"Error converting option data for {option.get('symbol')}")
            return 0.0
        
        scores = {
            "dte": self._score_dte(dte),
            "iv": self._score_iv(iv, hist_vol),
            "volume": self._score_volume(volume, open_interest),
            "hist_vol": self._score_hist_vol(hist_vol)
        }
        
        # 加权平均
        total_score = sum(
            scores[key] * self.weights[key] 
            for key in scores
        )
        
        logger.debug(f"Option {option.get('symbol')} scores: {scores}, total: {total_score:.2f}")
        
        return round(total_score, 2)
    
    def rank_options(self, options: List[Dict], top_n: int = 5) -> List[Dict]:
        """对期权进行评分和排序"""
        for option in options:
            option['score'] = self.calculate_score(option)
        
        # 按评分降序排序
        ranked = sorted(options, key=lambda x: x.get('score', 0), reverse=True)
        
        logger.info(f"Ranked {len(ranked)} options, returning top {top_n}")
        
        return ranked[:top_n]


option_scoring = OptionScoring()
