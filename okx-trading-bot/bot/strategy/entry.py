"""
入场条件判断模块
"""
from typing import Dict, Optional, Tuple
from bot.indicator.indicators import Indicators
from bot.strategy.trend import TrendAnalyzer

class EntrySignal:
    """入场信号"""
    
    SIGNAL_LONG = "LONG"
    SIGNAL_SHORT = "SHORT"
    SIGNAL_NONE = "NONE"
    
    @staticmethod
    def check_entry(trend: str, data_dict: Dict[str, Dict], 
                   entry_timeframes: list = ['4H', '1H', '30m', '15m', '5m'],
                   threshold: float = 0.003) -> Tuple[str, Optional[str], Optional[Dict]]:
        """
        检查入场条件
        
        Args:
            trend: 当前趋势
            data_dict: 各周期的指标数据
            entry_timeframes: 入场触发周期
            threshold: 价格接近阈值
            
        Returns:
            (信号类型, 触发周期, 触发数据)
        """
        # 检查做多条件
        if TrendAnalyzer.can_trade_long(trend):
            signal, timeframe, data = EntrySignal._check_long_entry(
                trend, data_dict, entry_timeframes, threshold
            )
            if signal != EntrySignal.SIGNAL_NONE:
                return signal, timeframe, data
        
        # 检查做空条件
        if TrendAnalyzer.can_trade_short(trend):
            signal, timeframe, data = EntrySignal._check_short_entry(
                trend, data_dict, entry_timeframes, threshold
            )
            if signal != EntrySignal.SIGNAL_NONE:
                return signal, timeframe, data
        
        return EntrySignal.SIGNAL_NONE, None, None
    
    @staticmethod
    def _check_long_entry(trend: str, data_dict: Dict[str, Dict],
                         entry_timeframes: list, threshold: float) -> Tuple[str, Optional[str], Optional[Dict]]:
        """检查做多入场条件"""
        for timeframe in entry_timeframes:
            if timeframe not in data_dict:
                continue
            
            data = data_dict[timeframe]
            price = data.get('price')
            ma20 = data.get('MA20')
            ma10 = data.get('MA10')
            boll_lower = data.get('BOLL_LOWER')
            close = data.get('close')
            open_price = data.get('open')
            
            if None in [price, close, open_price]:
                continue
            
            # 价格接近支撑位
            near_ma20 = Indicators.is_price_near_level(price, ma20, threshold) if ma20 else False
            near_ma10 = Indicators.is_price_near_level(price, ma10, threshold) if ma10 else False
            near_boll_lower = Indicators.is_price_near_level(price, boll_lower, threshold) if boll_lower else False
            
            # K线反弹
            is_bullish = close > open_price
            
            # 满足条件：价格接近支撑 + K线反弹
            if (near_ma20 or near_ma10 or near_boll_lower) and is_bullish:
                return EntrySignal.SIGNAL_LONG, timeframe, data
        
        return EntrySignal.SIGNAL_NONE, None, None
    
    @staticmethod
    def _check_short_entry(trend: str, data_dict: Dict[str, Dict],
                          entry_timeframes: list, threshold: float) -> Tuple[str, Optional[str], Optional[Dict]]:
        """检查做空入场条件"""
        for timeframe in entry_timeframes:
            if timeframe not in data_dict:
                continue
            
            data = data_dict[timeframe]
            price = data.get('price')
            ma20 = data.get('MA20')
            ma10 = data.get('MA10')
            boll_upper = data.get('BOLL_UPPER')
            close = data.get('close')
            open_price = data.get('open')
            
            if None in [price, close, open_price]:
                continue
            
            # 价格接近压力位
            near_ma20 = Indicators.is_price_near_level(price, ma20, threshold) if ma20 else False
            near_ma10 = Indicators.is_price_near_level(price, ma10, threshold) if ma10 else False
            near_boll_upper = Indicators.is_price_near_level(price, boll_upper, threshold) if boll_upper else False
            
            # K线下跌
            is_bearish = close < open_price
            
            # 满足条件：价格接近压力 + K线下跌
            if (near_ma20 or near_ma10 or near_boll_upper) and is_bearish:
                return EntrySignal.SIGNAL_SHORT, timeframe, data
        
        return EntrySignal.SIGNAL_NONE, None, None
