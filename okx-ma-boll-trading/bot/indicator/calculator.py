import pandas as pd
import numpy as np
from typing import Dict
from bot.config.settings import Settings


class IndicatorCalculator:
    """指标计算器"""
    
    @staticmethod
    def calculate_ma(df: pd.DataFrame, period: int) -> pd.Series:
        """
        计算移动平均线
        
        Args:
            df: K线数据
            period: 周期
            
        Returns:
            MA值序列
        """
        return df['close'].rolling(window=period).mean()
    
    @staticmethod
    def calculate_boll(df: pd.DataFrame, period: int = 20, std: int = 2) -> Dict[str, pd.Series]:
        """
        计算布林带
        
        Args:
            df: K线数据
            period: 周期
            std: 标准差倍数
            
        Returns:
            {'upper': 上轨, 'middle': 中轨, 'lower': 下轨}
        """
        middle = df['close'].rolling(window=period).mean()
        std_dev = df['close'].rolling(window=period).std()
        
        upper = middle + (std_dev * std)
        lower = middle - (std_dev * std)
        
        return {
            'upper': upper,
            'middle': middle,
            'lower': lower,
        }
    
    @staticmethod
    def calculate_all_indicators(df: pd.DataFrame) -> pd.DataFrame:
        """
        计算所有指标
        
        Args:
            df: K线数据
            
        Returns:
            包含所有指标的DataFrame
        """
        result_df = df.copy()
        
        # 计算MA
        for period in Settings.MA_PERIODS:
            result_df[f'MA{period}'] = IndicatorCalculator.calculate_ma(df, period)
        
        # 计算BOLL
        boll = IndicatorCalculator.calculate_boll(df, Settings.BOLL_PERIOD, Settings.BOLL_STD)
        result_df['BOLL_UPPER'] = boll['upper']
        result_df['BOLL_MIDDLE'] = boll['middle']
        result_df['BOLL_LOWER'] = boll['lower']
        
        return result_df
    
    @staticmethod
    def get_latest_indicators(df: pd.DataFrame) -> Dict:
        """
        获取最新的指标值
        
        Args:
            df: 包含指标的DataFrame
            
        Returns:
            最新指标值字典
        """
        if df.empty:
            return {}
        
        latest = df.iloc[-1]
        return {
            'price': float(latest['close']),
            'open': float(latest['open']),
            'high': float(latest['high']),
            'low': float(latest['low']),
            'MA5': float(latest.get('MA5', 0)),
            'MA10': float(latest.get('MA10', 0)),
            'MA20': float(latest.get('MA20', 0)),
            'BOLL_UPPER': float(latest.get('BOLL_UPPER', 0)),
            'BOLL_MIDDLE': float(latest.get('BOLL_MIDDLE', 0)),
            'BOLL_LOWER': float(latest.get('BOLL_LOWER', 0)),
        }
    
    @staticmethod
    def is_price_near_level(price: float, level: float, threshold: float = None) -> bool:
        """
        判断价格是否接近某个水平
        
        Args:
            price: 当前价格
            level: 目标水平
            threshold: 接近阈值（百分比）
            
        Returns:
            是否接近
        """
        if threshold is None:
            threshold = Settings.PRICE_PROXIMITY_THRESHOLD
        
        if level == 0:
            return False
        
        distance = abs(price - level) / level
        return distance <= threshold
