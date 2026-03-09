"""
大周期趋势判断模块
"""
from typing import Dict, Optional
from bot.config.config import MAJOR_TIMEFRAMES
from bot.indicator.indicators import Indicators


class TrendAnalyzer:
    """趋势分析器"""
    
    @staticmethod
    def analyze_trend(indicators_data: Dict[str, Dict]) -> str:
        """
        分析大周期趋势
        
        Args:
            indicators_data: 各周期的指标数据
                {timeframe: {ma5, ma10, ma20, current_price, ...}, ...}
            
        Returns:
            'LONG_ONLY', 'SHORT_ONLY', 或 'RANGE'
        """
        # 按优先级检查大周期
        for timeframe in MAJOR_TIMEFRAMES:
            if timeframe not in indicators_data:
                continue
            
            data = indicators_data[timeframe]
            
            # 检查数据完整性
            if not all(key in data for key in ['ma5', 'ma10', 'ma20', 'current_price']):
                continue
            
            ma5 = data['ma5']
            ma10 = data['ma10']
            ma20 = data['ma20']
            price = data['current_price']
            
            if ma5 is None or ma10 is None or ma20 is None or price is None:
                continue
            
            # 多头趋势判断
            if (price > ma20 and 
                ma5 > ma10 and 
                ma10 > ma20):
                return 'LONG_ONLY'
            
            # 空头趋势判断
            if (price < ma20 and 
                ma5 < ma10 and 
                ma10 < ma20):
                return 'SHORT_ONLY'
        
        # 如果所有大周期都不明确，返回震荡
        return 'RANGE'
    
    @staticmethod
    def get_trend_strength(indicators_data: Dict[str, Dict]) -> Dict[str, int]:
        """
        获取趋势强度（各周期投票）
        
        Args:
            indicators_data: 各周期的指标数据
            
        Returns:
            {'LONG_ONLY': 票数, 'SHORT_ONLY': 票数, 'RANGE': 票数}
        """
        votes = {'LONG_ONLY': 0, 'SHORT_ONLY': 0, 'RANGE': 0}
        
        for timeframe in MAJOR_TIMEFRAMES:
            if timeframe not in indicators_data:
                continue
            
            data = indicators_data[timeframe]
            
            if not all(key in data for key in ['ma5', 'ma10', 'ma20', 'current_price']):
                continue
            
            ma5 = data['ma5']
            ma10 = data['ma10']
            ma20 = data['ma20']
            price = data['current_price']
            
            if ma5 is None or ma10 is None or ma20 is None or price is None:
                continue
            
            # 多头
            if price > ma20 and ma5 > ma10 > ma20:
                votes['LONG_ONLY'] += 1
            # 空头
            elif price < ma20 and ma5 < ma10 < ma20:
                votes['SHORT_ONLY'] += 1
            else:
                votes['RANGE'] += 1
        
        return votes
