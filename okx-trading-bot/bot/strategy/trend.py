"""
趋势判断模块
"""
from typing import Dict, List
from bot.indicator.indicators import Indicators

class TrendAnalyzer:
    """趋势分析器"""
    
    TREND_LONG = "LONG_ONLY"
    TREND_SHORT = "SHORT_ONLY"
    TREND_RANGE = "RANGE"
    
    @staticmethod
    def analyze_trend(data_dict: Dict[str, Dict]) -> str:
        """
        分析大周期趋势
        
        Args:
            data_dict: 各周期的指标数据字典
                {timeframe: {price, MA5, MA10, MA20, ...}}
        
        Returns:
            趋势方向: LONG_ONLY, SHORT_ONLY, RANGE
        """
        # 优先级：月线 > 周线 > 日线
        trend_timeframes = ['1M', '1W', '1D']
        
        for timeframe in trend_timeframes:
            if timeframe not in data_dict:
                continue
            
            data = data_dict[timeframe]
            price = data.get('price')
            ma5 = data.get('MA5')
            ma10 = data.get('MA10')
            ma20 = data.get('MA20')
            
            if None in [price, ma5, ma10, ma20]:
                continue
            
            # 多头趋势判断
            if price > ma20 and ma5 > ma10 > ma20:
                return TrendAnalyzer.TREND_LONG
            
            # 空头趋势判断
            if price < ma20 and ma5 < ma10 < ma20:
                return TrendAnalyzer.TREND_SHORT
        
        # 默认震荡
        return TrendAnalyzer.TREND_RANGE
    
    @staticmethod
    def can_trade_long(trend: str) -> bool:
        """是否可以做多"""
        return trend in [TrendAnalyzer.TREND_LONG, TrendAnalyzer.TREND_RANGE]
    
    @staticmethod
    def can_trade_short(trend: str) -> bool:
        """是否可以做空"""
        return trend in [TrendAnalyzer.TREND_SHORT, TrendAnalyzer.TREND_RANGE]
