"""
入场条件判断模块
"""
from typing import Dict, Optional, Tuple
import pandas as pd
import numpy as np
import logging

logger = logging.getLogger(__name__)


class EntryConditionChecker:
    """入场条件检查器"""
    
    def __init__(self, price_proximity_threshold: float = 0.003):
        """
        Args:
            price_proximity_threshold: 价格接近阈值，默认0.3%
        """
        self.price_proximity_threshold = price_proximity_threshold
    
    def is_price_near_level(self, price: float, level: float) -> bool:
        """
        判断价格是否接近某个水平
        
        Args:
            price: 当前价格
            level: 目标水平
        
        Returns:
            是否接近（距离 <= threshold）
        """
        if pd.isna(level) or level == 0:
            return False
        
        distance = abs(price - level) / level
        return distance <= self.price_proximity_threshold
    
    def check_long_entry(self, df: pd.DataFrame, trend: str) -> Tuple[bool, Optional[str]]:
        """
        检查做多入场条件
        
        条件:
        1. 趋势 = LONG_ONLY 或 RANGE
        2. 价格接近: MA20 / MA10 / BOLL_LOWER
        3. K线反弹: close > open
        
        Args:
            df: 包含指标的DataFrame
            trend: 趋势类型
        
        Returns:
            (是否满足条件, 接近的水平名称)
        """
        if trend not in ["LONG_ONLY", "RANGE"]:
            return False, None
        
        if df.empty or len(df) < 1:
            return False, None
        
        latest = df.iloc[-1]
        current_price = latest['close']
        open_price = latest['open']
        
        # 检查K线是否反弹
        if current_price <= open_price:
            return False, None
        
        # 检查价格是否接近支撑位
        levels = {
            'MA20': latest.get('MA20'),
            'MA10': latest.get('MA10'),
            'BOLL_LOWER': latest.get('BOLL_LOWER')
        }
        
        for level_name, level_value in levels.items():
            if level_value and self.is_price_near_level(current_price, level_value):
                logger.info(f"Long entry condition met: price near {level_name}")
                return True, level_name
        
        return False, None
    
    def check_short_entry(self, df: pd.DataFrame, trend: str) -> Tuple[bool, Optional[str]]:
        """
        检查做空入场条件
        
        条件:
        1. 趋势 = SHORT_ONLY 或 RANGE
        2. 价格接近: MA20 / MA10 / BOLL_UPPER
        3. K线: close < open
        
        Args:
            df: 包含指标的DataFrame
            trend: 趋势类型
        
        Returns:
            (是否满足条件, 接近的水平名称)
        """
        if trend not in ["SHORT_ONLY", "RANGE"]:
            return False, None
        
        if df.empty or len(df) < 1:
            return False, None
        
        latest = df.iloc[-1]
        current_price = latest['close']
        open_price = latest['open']
        
        # 检查K线
        if current_price >= open_price:
            return False, None
        
        # 检查价格是否接近压力位
        levels = {
            'MA20': latest.get('MA20'),
            'MA10': latest.get('MA10'),
            'BOLL_UPPER': latest.get('BOLL_UPPER')
        }
        
        for level_name, level_value in levels.items():
            if level_value and self.is_price_near_level(current_price, level_value):
                logger.info(f"Short entry condition met: price near {level_name}")
                return True, level_name
        
        return False, None
    
    def check_entry_conditions(self, timeframe_data: Dict[str, pd.DataFrame], 
                              trend: str, entry_timeframes: list) -> Tuple[bool, str, Optional[str]]:
        """
        检查所有入场周期的入场条件
        
        Args:
            timeframe_data: {timeframe: DataFrame} 字典
            trend: 趋势类型
            entry_timeframes: 入场周期列表
        
        Returns:
            (是否满足条件, 方向, 触发周期)
        """
        for tf in entry_timeframes:
            if tf not in timeframe_data:
                continue
            
            df = timeframe_data[tf]
            
            # 检查做多
            if trend == "LONG_ONLY":
                can_long, level = self.check_long_entry(df, trend)
                if can_long:
                    return True, "buy", tf
            
            # 检查做空
            elif trend == "SHORT_ONLY":
                can_short, level = self.check_short_entry(df, trend)
                if can_short:
                    return True, "sell", tf
            
            # RANGE趋势：多空都可以
            elif trend == "RANGE":
                # 优先检查做多
                can_long, level = self.check_long_entry(df, "LONG_ONLY")
                if can_long:
                    return True, "buy", tf
                
                # 再检查做空
                can_short, level = self.check_short_entry(df, "SHORT_ONLY")
                if can_short:
                    return True, "sell", tf
        
        return False, "", None
