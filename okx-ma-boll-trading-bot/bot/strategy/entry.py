"""
入场条件判断模块
"""
from typing import Dict, Optional, Tuple
from bot.config.config import TRIGGER_TIMEFRAMES, PRICE_PROXIMITY_THRESHOLD
from bot.indicator.indicators import Indicators


class EntrySignal:
    """入场信号判断"""
    
    @staticmethod
    def check_long_entry(trend: str, indicators_data: Dict[str, Dict]) -> Tuple[bool, Optional[str], Optional[Dict]]:
        """
        检查做多入场条件
        
        Args:
            trend: 当前趋势 'LONG_ONLY', 'SHORT_ONLY', 'RANGE'
            indicators_data: 各周期的指标数据
            
        Returns:
            (是否满足条件, 触发周期, 入场信息)
        """
        # 只允许在LONG_ONLY或RANGE时做多
        if trend == 'SHORT_ONLY':
            return False, None, None
        
        # 检查触发周期
        for timeframe in TRIGGER_TIMEFRAMES:
            if timeframe not in indicators_data:
                continue
            
            data = indicators_data[timeframe]
            
            if not all(key in data for key in ['ma5', 'ma10', 'ma20', 'boll_lower', 'current_price', 'open', 'close']):
                continue
            
            price = data['current_price']
            ma20 = data['ma20']
            ma10 = data['ma10']
            boll_lower = data['boll_lower']
            open_price = data['open']
            close_price = data['close']
            
            if price is None:
                continue
            
            # K线反弹判断
            is_bullish = close_price > open_price
            
            if not is_bullish:
                continue
            
            # 检查价格是否接近支撑位
            entry_reason = None
            entry_price = price
            
            # 检查接近MA20
            if ma20 is not None and Indicators.is_price_near_level(price, ma20, PRICE_PROXIMITY_THRESHOLD):
                entry_reason = 'MA20'
                return True, timeframe, {
                    'side': 'long',
                    'entry_price': entry_price,
                    'trigger_timeframe': timeframe,
                    'reason': entry_reason,
                    'ma20': ma20,
                }
            
            # 检查接近MA10
            if ma10 is not None and Indicators.is_price_near_level(price, ma10, PRICE_PROXIMITY_THRESHOLD):
                entry_reason = 'MA10'
                return True, timeframe, {
                    'side': 'long',
                    'entry_price': entry_price,
                    'trigger_timeframe': timeframe,
                    'reason': entry_reason,
                    'ma10': ma10,
                }
            
            # 检查接近BOLL下轨
            if boll_lower is not None and Indicators.is_price_near_level(price, boll_lower, PRICE_PROXIMITY_THRESHOLD):
                entry_reason = 'BOLL_LOWER'
                return True, timeframe, {
                    'side': 'long',
                    'entry_price': entry_price,
                    'trigger_timeframe': timeframe,
                    'reason': entry_reason,
                    'boll_lower': boll_lower,
                }
        
        return False, None, None
    
    @staticmethod
    def check_short_entry(trend: str, indicators_data: Dict[str, Dict]) -> Tuple[bool, Optional[str], Optional[Dict]]:
        """
        检查做空入场条件
        
        Args:
            trend: 当前趋势 'LONG_ONLY', 'SHORT_ONLY', 'RANGE'
            indicators_data: 各周期的指标数据
            
        Returns:
            (是否满足条件, 触发周期, 入场信息)
        """
        # 只允许在SHORT_ONLY或RANGE时做空
        if trend == 'LONG_ONLY':
            return False, None, None
        
        # 检查触发周期
        for timeframe in TRIGGER_TIMEFRAMES:
            if timeframe not in indicators_data:
                continue
            
            data = indicators_data[timeframe]
            
            if not all(key in data for key in ['ma5', 'ma10', 'ma20', 'boll_upper', 'current_price', 'open', 'close']):
                continue
            
            price = data['current_price']
            ma20 = data['ma20']
            ma10 = data['ma10']
            boll_upper = data['boll_upper']
            open_price = data['open']
            close_price = data['close']
            
            if price is None:
                continue
            
            # K线下跌判断
            is_bearish = close_price < open_price
            
            if not is_bearish:
                continue
            
            # 检查价格是否接近压力位
            entry_reason = None
            entry_price = price
            
            # 检查接近MA20
            if ma20 is not None and Indicators.is_price_near_level(price, ma20, PRICE_PROXIMITY_THRESHOLD):
                entry_reason = 'MA20'
                return True, timeframe, {
                    'side': 'short',
                    'entry_price': entry_price,
                    'trigger_timeframe': timeframe,
                    'reason': entry_reason,
                    'ma20': ma20,
                }
            
            # 检查接近MA10
            if ma10 is not None and Indicators.is_price_near_level(price, ma10, PRICE_PROXIMITY_THRESHOLD):
                entry_reason = 'MA10'
                return True, timeframe, {
                    'side': 'short',
                    'entry_price': entry_price,
                    'trigger_timeframe': timeframe,
                    'reason': entry_reason,
                    'ma10': ma10,
                }
            
            # 检查接近BOLL上轨
            if boll_upper is not None and Indicators.is_price_near_level(price, boll_upper, PRICE_PROXIMITY_THRESHOLD):
                entry_reason = 'BOLL_UPPER'
                return True, timeframe, {
                    'side': 'short',
                    'entry_price': entry_price,
                    'trigger_timeframe': timeframe,
                    'reason': entry_reason,
                    'boll_upper': boll_upper,
                }
        
        return False, None, None
