"""
入场信号模块
"""
from typing import Dict, Optional, Tuple
from bot.config import ENTRY_TIMEFRAMES, PRICE_PROXIMITY_THRESHOLD
from bot.indicator import Indicators
from bot.strategy.trend_analyzer import TrendDirection


class EntrySignals:
    """入场信号生成器"""
    
    @staticmethod
    def check_long_entry(
        indicator_data: Dict,
        trend: TrendDirection
    ) -> Tuple[bool, Optional[str], Optional[float]]:
        """
        检查做多入场条件
        
        Args:
            indicator_data: 指标数据字典
            trend: 趋势方向
            
        Returns:
            (是否满足条件, 触发原因, 入场价格)
        """
        if not (trend == TrendDirection.LONG_ONLY or trend == TrendDirection.RANGE):
            return False, None, None
        
        latest = Indicators.get_latest_values(indicator_data)
        price = latest["price"]
        open_price = latest["open"]
        
        # 检查K线是否反弹（收盘价 > 开盘价）
        if price <= open_price:
            return False, None, None
        
        # 检查价格是否接近支撑位
        ma20 = latest["ma"]["MA20"]
        ma10 = latest["ma"]["MA10"]
        boll_lower = latest["boll"]["BOLL_LOWER"]
        
        # 检查是否接近 MA20
        if Indicators.is_price_near_level(price, ma20, PRICE_PROXIMITY_THRESHOLD):
            return True, "价格接近MA20", price
        
        # 检查是否接近 MA10
        if Indicators.is_price_near_level(price, ma10, PRICE_PROXIMITY_THRESHOLD):
            return True, "价格接近MA10", price
        
        # 检查是否接近 BOLL下轨
        if Indicators.is_price_near_level(price, boll_lower, PRICE_PROXIMITY_THRESHOLD):
            return True, "价格接近BOLL下轨", price
        
        return False, None, None
    
    @staticmethod
    def check_short_entry(
        indicator_data: Dict,
        trend: TrendDirection
    ) -> Tuple[bool, Optional[str], Optional[float]]:
        """
        检查做空入场条件
        
        Args:
            indicator_data: 指标数据字典
            trend: 趋势方向
            
        Returns:
            (是否满足条件, 触发原因, 入场价格)
        """
        if not (trend == TrendDirection.SHORT_ONLY or trend == TrendDirection.RANGE):
            return False, None, None
        
        latest = Indicators.get_latest_values(indicator_data)
        price = latest["price"]
        open_price = latest["open"]
        
        # 检查K线是否下跌（收盘价 < 开盘价）
        if price >= open_price:
            return False, None, None
        
        # 检查价格是否接近压力位
        ma20 = latest["ma"]["MA20"]
        ma10 = latest["ma"]["MA10"]
        boll_upper = latest["boll"]["BOLL_UPPER"]
        
        # 检查是否接近 MA20
        if Indicators.is_price_near_level(price, ma20, PRICE_PROXIMITY_THRESHOLD):
            return True, "价格接近MA20", price
        
        # 检查是否接近 MA10
        if Indicators.is_price_near_level(price, ma10, PRICE_PROXIMITY_THRESHOLD):
            return True, "价格接近MA10", price
        
        # 检查是否接近 BOLL上轨
        if Indicators.is_price_near_level(price, boll_upper, PRICE_PROXIMITY_THRESHOLD):
            return True, "价格接近BOLL上轨", price
        
        return False, None, None
    
    @staticmethod
    def scan_entry_timeframes(
        timeframe_data: Dict[str, Dict],
        trend: TrendDirection
    ) -> Tuple[Optional[str], Optional[str], Optional[float]]:
        """
        扫描所有入场周期，寻找入场信号
        
        Args:
            timeframe_data: 各周期的指标数据字典
            trend: 趋势方向
            
        Returns:
            (方向, 触发周期, 入场价格)
        """
        from bot.config import ENTRY_TIMEFRAMES
        
        # 先检查做多
        for tf in ENTRY_TIMEFRAMES:
            if tf in timeframe_data:
                can_entry, reason, entry_price = EntrySignals.check_long_entry(
                    timeframe_data[tf], trend
                )
                if can_entry:
                    return "LONG", tf, entry_price
        
        # 再检查做空
        for tf in ENTRY_TIMEFRAMES:
            if tf in timeframe_data:
                can_entry, reason, entry_price = EntrySignals.check_short_entry(
                    timeframe_data[tf], trend
                )
                if can_entry:
                    return "SHORT", tf, entry_price
        
        return None, None, None
