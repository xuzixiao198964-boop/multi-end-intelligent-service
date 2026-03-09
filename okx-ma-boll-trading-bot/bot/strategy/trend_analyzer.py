"""
趋势分析模块
"""
from typing import Dict, List, Optional
from enum import Enum

from bot.config import TREND_TIMEFRAMES
from bot.indicator import Indicators


class TrendDirection(Enum):
    """趋势方向"""
    LONG_ONLY = "LONG_ONLY"  # 只做多
    SHORT_ONLY = "SHORT_ONLY"  # 只做空
    RANGE = "RANGE"  # 震荡，多空都可以


class TrendAnalyzer:
    """趋势分析器"""
    
    def __init__(self):
        self.trend_data = {}  # 存储各周期的趋势数据
    
    def analyze_trend(self, indicator_data: Dict) -> TrendDirection:
        """
        分析趋势
        
        Args:
            indicator_data: 指标数据字典
            
        Returns:
            趋势方向
        """
        price = indicator_data["close"][-1]
        ma5 = indicator_data["ma"]["MA5"][-1]
        ma10 = indicator_data["ma"]["MA10"][-1]
        ma20 = indicator_data["ma"]["MA20"][-1]
        
        # 检查是否有足够的MA数据
        if ma5 is None or ma10 is None or ma20 is None:
            return TrendDirection.RANGE
        
        # 多头趋势判断
        # 价格 > MA20 且 MA5 > MA10 > MA20
        if price > ma20 and ma5 > ma10 > ma20:
            return TrendDirection.LONG_ONLY
        
        # 空头趋势判断
        # 价格 < MA20 且 MA5 < MA10 < MA20
        if price < ma20 and ma5 < ma10 < ma20:
            return TrendDirection.SHORT_ONLY
        
        # 否则为震荡
        return TrendDirection.RANGE
    
    def get_multi_timeframe_trend(
        self,
        timeframe_data: Dict[str, Dict]
    ) -> TrendDirection:
        """
        获取多周期趋势（优先级：月线 > 周线 > 日线）
        
        Args:
            timeframe_data: 各周期的指标数据字典
                格式: {"1M": indicator_data, "1W": indicator_data, "1D": indicator_data}
                
        Returns:
            综合趋势方向
        """
        # 按优先级检查趋势
        for tf in TREND_TIMEFRAMES:
            if tf in timeframe_data:
                trend = self.analyze_trend(timeframe_data[tf])
                # 如果明确是多头或空头，直接返回
                if trend != TrendDirection.RANGE:
                    return trend
        
        # 如果所有周期都是震荡，返回RANGE
        return TrendDirection.RANGE
    
    def is_long_allowed(self, trend: TrendDirection) -> bool:
        """判断是否允许做多"""
        return trend in [TrendDirection.LONG_ONLY, TrendDirection.RANGE]
    
    def is_short_allowed(self, trend: TrendDirection) -> bool:
        """判断是否允许做空"""
        return trend in [TrendDirection.SHORT_ONLY, TrendDirection.RANGE]
