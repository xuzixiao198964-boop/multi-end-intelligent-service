from typing import Dict, Literal
from bot.config.settings import Settings
from bot.indicator.calculator import IndicatorCalculator

TrendType = Literal['LONG_ONLY', 'SHORT_ONLY', 'RANGE']


class TrendAnalyzer:
    """大周期趋势分析器"""
    
    @staticmethod
    def analyze_trend(indicators: Dict) -> TrendType:
        """
        分析大周期趋势
        
        Args:
            indicators: 指标字典，包含 price, MA5, MA10, MA20
            
        Returns:
            'LONG_ONLY', 'SHORT_ONLY', 或 'RANGE'
        """
        price = indicators.get('price', 0)
        ma5 = indicators.get('MA5', 0)
        ma10 = indicators.get('MA10', 0)
        ma20 = indicators.get('MA20', 0)
        
        if price == 0 or ma5 == 0 or ma10 == 0 or ma20 == 0:
            return 'RANGE'
        
        # 多头趋势：价格 > MA20 且 MA5 > MA10 > MA20
        if price > ma20 and ma5 > ma10 > ma20:
            return 'LONG_ONLY'
        
        # 空头趋势：价格 < MA20 且 MA5 < MA10 < MA20
        if price < ma20 and ma5 < ma10 < ma20:
            return 'SHORT_ONLY'
        
        return 'RANGE'
    
    @staticmethod
    def get_trend_from_timeframes(timeframe_data: Dict[str, Dict]) -> TrendType:
        """
        从多个时间周期判断趋势
        
        Args:
            timeframe_data: {timeframe: indicators_dict}
            
        Returns:
            综合趋势判断
        """
        # 按优先级判断：月线 > 周线 > 日线
        for tf in Settings.TREND_TIMEFRAMES:
            if tf in timeframe_data:
                indicators = timeframe_data[tf]
                trend = TrendAnalyzer.analyze_trend(indicators)
                if trend != 'RANGE':
                    return trend
        
        return 'RANGE'
