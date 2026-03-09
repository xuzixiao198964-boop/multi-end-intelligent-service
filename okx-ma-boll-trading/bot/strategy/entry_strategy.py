from typing import Dict, Optional, Literal
from bot.config.settings import Settings
from bot.indicator.calculator import IndicatorCalculator

SignalType = Literal['LONG', 'SHORT', 'NONE']


class EntryStrategy:
    """入场策略"""
    
    @staticmethod
    def check_long_entry(indicators: Dict, trend: str) -> bool:
        """
        检查做多入场条件
        
        Args:
            indicators: 指标字典
            trend: 当前趋势
            
        Returns:
            是否满足做多条件
        """
        if trend != 'LONG_ONLY':
            return False
        
        price = indicators.get('price', 0)
        open_price = indicators.get('open', 0)
        ma20 = indicators.get('MA20', 0)
        ma10 = indicators.get('MA10', 0)
        boll_lower = indicators.get('BOLL_LOWER', 0)
        
        # K线反弹：close > open
        if price <= open_price:
            return False
        
        # 价格接近 MA20 / MA10 / BOLL_LOWER
        near_ma20 = IndicatorCalculator.is_price_near_level(price, ma20)
        near_ma10 = IndicatorCalculator.is_price_near_level(price, ma10)
        near_boll_lower = IndicatorCalculator.is_price_near_level(price, boll_lower)
        
        return near_ma20 or near_ma10 or near_boll_lower
    
    @staticmethod
    def check_short_entry(indicators: Dict, trend: str) -> bool:
        """
        检查做空入场条件
        
        Args:
            indicators: 指标字典
            trend: 当前趋势
            
        Returns:
            是否满足做空条件
        """
        if trend != 'SHORT_ONLY':
            return False
        
        price = indicators.get('price', 0)
        open_price = indicators.get('open', 0)
        ma20 = indicators.get('MA20', 0)
        ma10 = indicators.get('MA10', 0)
        boll_upper = indicators.get('BOLL_UPPER', 0)
        
        # K线：close < open
        if price >= open_price:
            return False
        
        # 价格接近 MA20 / MA10 / BOLL_UPPER
        near_ma20 = IndicatorCalculator.is_price_near_level(price, ma20)
        near_ma10 = IndicatorCalculator.is_price_near_level(price, ma10)
        near_boll_upper = IndicatorCalculator.is_price_near_level(price, boll_upper)
        
        return near_ma20 or near_ma10 or near_boll_upper
    
    @staticmethod
    def get_entry_signal(indicators: Dict, trend: str) -> SignalType:
        """
        获取入场信号
        
        Args:
            indicators: 指标字典
            trend: 当前趋势
            
        Returns:
            'LONG', 'SHORT', 或 'NONE'
        """
        if EntryStrategy.check_long_entry(indicators, trend):
            return 'LONG'
        
        if EntryStrategy.check_short_entry(indicators, trend):
            return 'SHORT'
        
        return 'NONE'
    
    @staticmethod
    def calculate_stop_loss(entry_price: float, side: str, 
                           structure_level: Optional[float] = None) -> float:
        """
        计算止损价格
        
        Args:
            entry_price: 入场价格
            side: 'LONG' 或 'SHORT'
            structure_level: 结构低点/高点
            
        Returns:
            止损价格
        """
        if side == 'LONG':
            if structure_level and structure_level < entry_price:
                return structure_level
            return entry_price * (1 - Settings.DEFAULT_STOP_LOSS_PCT)
        else:  # SHORT
            if structure_level and structure_level > entry_price:
                return structure_level
            return entry_price * (1 + Settings.DEFAULT_STOP_LOSS_PCT)
    
    @staticmethod
    def calculate_take_profits(indicators: Dict, side: str) -> list:
        """
        计算止盈价格
        
        Args:
            indicators: 指标字典
            side: 'LONG' 或 'SHORT'
            
        Returns:
            止盈价格列表 [TP1, TP2, TP3, ...]
        """
        ma5 = indicators.get('MA5', 0)
        ma10 = indicators.get('MA10', 0)
        ma20 = indicators.get('MA20', 0)
        boll_middle = indicators.get('BOLL_MIDDLE', 0)
        boll_upper = indicators.get('BOLL_UPPER', 0)
        boll_lower = indicators.get('BOLL_LOWER', 0)
        
        if side == 'LONG':
            # 做多止盈：MA5, MA10, MA20, BOLL_MIDDLE, BOLL_UPPER
            tps = [ma5, ma10, ma20, boll_middle, boll_upper]
            # 过滤掉无效值并排序
            tps = sorted([tp for tp in tps if tp > 0])
            return tps
        else:  # SHORT
            # 做空止盈：MA5, MA10, MA20, BOLL_MIDDLE, BOLL_LOWER（价格下跌，止盈在下方）
            tps = [ma5, ma10, ma20, boll_middle, boll_lower]
            # 过滤掉无效值并排序（降序）
            tps = sorted([tp for tp in tps if tp > 0], reverse=True)
            return tps
