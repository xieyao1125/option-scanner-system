"""
模型分析服务
"""
from typing import Dict, Any, List
from app.core.logger import logger
from app.services.longbridge_client import longbridge_client


class ModelAnalysisService:
    """模型分析服务类"""
    
    async def analyze(
        self, 
        symbol: str, 
        parameters: Dict[str, Any], 
        weights: Dict[str, float]
    ) -> Dict[str, Any]:
        """执行模型分析
        
        Args:
            symbol: 股票代码
            parameters: 模型参数配置
            weights: 参数权重配置
            
        Returns:
            分析结果
        """
        try:
            # 1. 获取所需数据
            data = await self._fetch_data(symbol, parameters)
            
            # 2. 计算评分
            score = self._calculate_score(data, parameters, weights)
            
            # 3. 生成建议
            recommendation = self._generate_recommendation(score)
            
            # 4. 生成详细分析
            details = self._generate_details(data, parameters, weights, score)
            
            return {
                "score": round(score, 2),
                "recommendation": recommendation,
                "details": details
            }
            
        except Exception as e:
            logger.error(f"模型分析失败: {e}", exc_info=True)
            raise
    
    async def _fetch_data(self, symbol: str, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """获取分析所需数据
        
        Args:
            symbol: 股票代码
            parameters: 参数配置
            
        Returns:
            数据字典
        """
        data = {}
        
        # 获取计算指标数据
        if "calc_indexes" in parameters:
            calc_indexes = parameters["calc_indexes"]
            try:
                calc_data = await longbridge_client.get_calc_indicators([symbol], calc_indexes)
                if calc_data:
                    data["calc_indexes"] = calc_data[0]
            except Exception as e:
                logger.error(f"获取计算指标失败: {e}")
        
        # 获取 K 线数据
        if "candlestick" in parameters:
            candle_config = parameters["candlestick"]
            try:
                candle_data = await longbridge_client.get_candlesticks(
                    symbol=symbol,
                    period=candle_config.get("period", "day"),
                    count=candle_config.get("count", 20),
                    adjust_type=candle_config.get("adjust_type", "no_adjust")
                )
                data["candlesticks"] = candle_data
            except Exception as e:
                logger.error(f"获取K线数据失败: {e}")
        
        # 获取资金分布
        if "capital_distribution" in parameters and parameters["capital_distribution"]:
            try:
                capital_data = await longbridge_client.get_capital_distribution(symbol)
                data["capital_distribution"] = capital_data
            except Exception as e:
                logger.error(f"获取资金分布失败: {e}")
        
        return data
    
    def _calculate_score(
        self, 
        data: Dict[str, Any], 
        parameters: Dict[str, Any], 
        weights: Dict[str, float]
    ) -> float:
        """计算评分
        
        Args:
            data: 数据
            parameters: 参数配置
            weights: 权重配置
            
        Returns:
            评分 (0-10)
        """
        total_score = 0.0
        total_weight = 0.0
        
        # 计算指标评分
        if "calc_indexes" in data:
            calc_data = data["calc_indexes"]
            
            # PE 评分 (市盈率)
            if "pe_ttm_ratio" in weights and calc_data.get("pe_ttm_ratio"):
                pe = float(calc_data["pe_ttm_ratio"])
                pe_score = self._score_pe(pe)
                total_score += pe_score * weights["pe_ttm_ratio"]
                total_weight += weights["pe_ttm_ratio"]
            
            # PB 评分 (市净率)
            if "pb_ratio" in weights and calc_data.get("pb_ratio"):
                pb = float(calc_data["pb_ratio"])
                pb_score = self._score_pb(pb)
                total_score += pb_score * weights["pb_ratio"]
                total_weight += weights["pb_ratio"]
            
            # 涨跌幅评分
            if "change_rate" in weights and calc_data.get("change_rate"):
                change_rate = float(calc_data["change_rate"])
                change_score = self._score_change_rate(change_rate)
                total_score += change_score * weights["change_rate"]
                total_weight += weights["change_rate"]
            
            # 成交量评分
            if "volume_ratio" in weights and calc_data.get("volume_ratio"):
                volume_ratio = float(calc_data["volume_ratio"])
                volume_score = self._score_volume_ratio(volume_ratio)
                total_score += volume_score * weights["volume_ratio"]
                total_weight += weights["volume_ratio"]
        
        # 资金流向评分
        if "capital_distribution" in data:
            capital_data = data["capital_distribution"]
            if "capital_flow" in weights:
                flow_score = self._score_capital_flow(capital_data)
                total_score += flow_score * weights["capital_flow"]
                total_weight += weights["capital_flow"]
        
        # 计算加权平均分
        if total_weight > 0:
            return (total_score / total_weight) * 10
        else:
            return 5.0  # 默认中性评分
    
    def _score_pe(self, pe: float) -> float:
        """PE 评分 (0-1)"""
        if pe <= 0:
            return 0.3
        elif pe < 15:
            return 0.9
        elif pe < 25:
            return 0.7
        elif pe < 40:
            return 0.5
        else:
            return 0.3
    
    def _score_pb(self, pb: float) -> float:
        """PB 评分 (0-1)"""
        if pb <= 0:
            return 0.3
        elif pb < 1:
            return 0.9
        elif pb < 2:
            return 0.7
        elif pb < 3:
            return 0.5
        else:
            return 0.3
    
    def _score_change_rate(self, change_rate: float) -> float:
        """涨跌幅评分 (0-1)"""
        if change_rate > 5:
            return 0.9
        elif change_rate > 2:
            return 0.7
        elif change_rate > 0:
            return 0.6
        elif change_rate > -2:
            return 0.4
        elif change_rate > -5:
            return 0.3
        else:
            return 0.2
    
    def _score_volume_ratio(self, volume_ratio: float) -> float:
        """量比评分 (0-1)"""
        if volume_ratio > 2:
            return 0.9
        elif volume_ratio > 1.5:
            return 0.8
        elif volume_ratio > 1:
            return 0.6
        elif volume_ratio > 0.5:
            return 0.4
        else:
            return 0.3
    
    def _score_capital_flow(self, capital_data: Dict[str, Any]) -> float:
        """资金流向评分 (0-1)"""
        try:
            capital_in = capital_data.get("capital_in", {})
            capital_out = capital_data.get("capital_out", {})
            
            total_in = sum(float(v) for v in capital_in.values())
            total_out = sum(float(v) for v in capital_out.values())
            
            net_flow = total_in - total_out
            
            # 大单流入占比
            large_in = float(capital_in.get("large", 0))
            large_ratio = large_in / total_in if total_in > 0 else 0
            
            if net_flow > 0 and large_ratio > 0.4:
                return 0.9
            elif net_flow > 0:
                return 0.7
            elif net_flow > -total_out * 0.1:
                return 0.5
            else:
                return 0.3
        except:
            return 0.5
    
    def _generate_recommendation(self, score: float) -> str:
        """生成建议
        
        Args:
            score: 评分 (0-10)
            
        Returns:
            建议文本
        """
        if score >= 8:
            return "强烈买入"
        elif score >= 5:
            return "买入"
        elif score >= 3:
            return "卖出"
        else:
            return "强烈卖出"
    
    def _generate_details(
        self, 
        data: Dict[str, Any], 
        parameters: Dict[str, Any], 
        weights: Dict[str, float],
        score: float
    ) -> Dict[str, Any]:
        """生成详细分析
        
        Args:
            data: 数据
            parameters: 参数配置
            weights: 权重配置
            score: 总评分
            
        Returns:
            详细分析结果
        """
        details = {
            "total_score": score,
            "indicators": {},
            "summary": []
        }
        
        # 计算指标详情
        if "calc_indexes" in data:
            calc_data = data["calc_indexes"]
            
            if "pe_ttm_ratio" in weights and calc_data.get("pe_ttm_ratio"):
                pe = float(calc_data["pe_ttm_ratio"])
                details["indicators"]["pe_ttm_ratio"] = {
                    "value": pe,
                    "score": self._score_pe(pe) * 10,
                    "weight": weights["pe_ttm_ratio"],
                    "comment": self._comment_pe(pe)
                }
            
            if "pb_ratio" in weights and calc_data.get("pb_ratio"):
                pb = float(calc_data["pb_ratio"])
                details["indicators"]["pb_ratio"] = {
                    "value": pb,
                    "score": self._score_pb(pb) * 10,
                    "weight": weights["pb_ratio"],
                    "comment": self._comment_pb(pb)
                }
            
            if "change_rate" in weights and calc_data.get("change_rate"):
                change_rate = float(calc_data["change_rate"])
                details["indicators"]["change_rate"] = {
                    "value": change_rate,
                    "score": self._score_change_rate(change_rate) * 10,
                    "weight": weights["change_rate"],
                    "comment": self._comment_change_rate(change_rate)
                }
        
        # 生成总结
        if score >= 8:
            details["summary"].append("综合评分优秀，建议强烈买入")
        elif score >= 5:
            details["summary"].append("综合评分良好，建议买入")
        elif score >= 3:
            details["summary"].append("综合评分一般，建议卖出")
        else:
            details["summary"].append("综合评分较差，建议强烈卖出")
        
        return details
    
    def _comment_pe(self, pe: float) -> str:
        """PE 评论"""
        if pe < 15:
            return "市盈率较低，估值合理"
        elif pe < 25:
            return "市盈率适中"
        else:
            return "市盈率较高，估值偏贵"
    
    def _comment_pb(self, pb: float) -> str:
        """PB 评论"""
        if pb < 1:
            return "市净率低于1，可能被低估"
        elif pb < 2:
            return "市净率适中"
        else:
            return "市净率较高"
    
    def _comment_change_rate(self, change_rate: float) -> str:
        """涨跌幅评论"""
        if change_rate > 5:
            return "涨幅较大，动能强劲"
        elif change_rate > 0:
            return "上涨趋势"
        elif change_rate > -5:
            return "下跌趋势"
        else:
            return "跌幅较大，需谨慎"


# 全局服务实例
model_analysis_service = ModelAnalysisService()
