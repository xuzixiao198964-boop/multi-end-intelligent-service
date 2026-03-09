"""
数据管理模块
"""
from typing import Dict, List, Optional
from datetime import datetime
import json
import os

from bot.config import TIME_FRAMES, CANDLE_LIMIT, TRADING_PAIR
from bot.order import OKXClient
from bot.indicator import Indicators


class DataManager:
    """数据管理器"""
    
    def __init__(self, okx_client: OKXClient):
        self.okx_client = okx_client
        self.cache = {}  # 缓存各周期的K线数据
        self.indicator_cache = {}  # 缓存各周期的指标数据
    
    def fetch_all_timeframes(self) -> Dict[str, List]:
        """
        获取所有周期的K线数据
        
        Returns:
            各周期的K线数据字典
        """
        candles_data = {}
        
        for tf in TIME_FRAMES:
            try:
                candles = self.okx_client.get_candles(
                    inst_id=TRADING_PAIR,
                    bar=tf,
                    limit=CANDLE_LIMIT
                )
                candles_data[tf] = candles
                self.cache[tf] = candles
            except Exception as e:
                print(f"获取 {tf} K线数据失败: {e}")
                # 使用缓存数据
                if tf in self.cache:
                    candles_data[tf] = self.cache[tf]
        
        return candles_data
    
    def calculate_all_indicators(self, candles_data: Dict[str, List]) -> Dict[str, Dict]:
        """
        计算所有周期的指标
        
        Args:
            candles_data: 各周期的K线数据
            
        Returns:
            各周期的指标数据字典
        """
        indicator_data = {}
        
        for tf, candles in candles_data.items():
            try:
                indicators = Indicators.calculate_all_indicators(candles)
                indicator_data[tf] = indicators
                self.indicator_cache[tf] = indicators
            except Exception as e:
                print(f"计算 {tf} 指标失败: {e}")
                # 使用缓存数据
                if tf in self.indicator_cache:
                    indicator_data[tf] = self.indicator_cache[tf]
        
        return indicator_data
    
    def get_latest_price(self, timeframe: str = "5m") -> Optional[float]:
        """获取最新价格"""
        if timeframe in self.indicator_cache:
            return self.indicator_cache[timeframe]["close"][-1]
        return None
