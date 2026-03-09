"""
技术指标计算模块
"""
import pandas as pd
import numpy as np
from typing import Dict, Tuple

class Indicators:
    """技术指标计算类"""
    
    @staticmethod
    def calculate_ma(df: pd.DataFrame, periods: list = [5, 10, 20]) -> pd.DataFrame:
        """
        计算移动平均线
        
        Args:
            df: K线数据
            periods: 周期列表
            
        Returns:
            添加了MA列的DataFrame
        """
        df = df.copy()
        for period in periods:
            df[f'MA{period}'] = df['close'].rolling(window=period).mean()
        return df
    
    @staticmethod
    def calculate_boll(df: pd.DataFrame, period: int = 20, std: float = 2) -> pd.DataFrame:
        """
        计算布林带
        
        Args:
            df: K线数据
            period: 周期，默认20
            std: 标准差倍数，默认2
            
        Returns:
            添加了BOLL列的DataFrame
        """
        df = df.copy()
        
        # 中轨（MA）
        df['BOLL_MIDDLE'] = df['close'].rolling(window=period).mean()
        
        # 标准差
        std_dev = df['close'].rolling(window=period).std()
        
        # 上轨
        df['BOLL_UPPER'] = df['BOLL_MIDDLE'] + (std * std_dev)
        
        # 下轨
        df['BOLL_LOWER'] = df['BOLL_MIDDLE'] - (std * std_dev)
        
        return df
    
    @staticmethod
    def calculate_all_indicators(df: pd.DataFrame, ma_periods: list = [5, 10, 20],
                                boll_period: int = 20, boll_std: float = 2) -> pd.DataFrame:
        """
        计算所有指标
        
        Args:
            df: K线数据
            ma_periods: MA周期列表
            boll_period: BOLL周期
            boll_std: BOLL标准差
            
        Returns:
            添加了所有指标的DataFrame
        """
        df = Indicators.calculate_ma(df, ma_periods)
        df = Indicators.calculate_boll(df, boll_period, boll_std)
        return df
    
    @staticmethod
    def get_latest_values(df: pd.DataFrame) -> Dict:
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
        values = {
            'price': float(latest['close']),
            'open': float(latest['open']),
            'high': float(latest['high']),
            'low': float(latest['low']),
            'close': float(latest['close']),
        }
        
        # MA值
        for period in [5, 10, 20]:
            col = f'MA{period}'
            if col in df.columns:
                values[col] = float(latest[col]) if pd.notna(latest[col]) else None
        
        # BOLL值
        for col in ['BOLL_UPPER', 'BOLL_MIDDLE', 'BOLL_LOWER']:
            if col in df.columns:
                values[col] = float(latest[col]) if pd.notna(latest[col]) else None
        
        return values
    
    @staticmethod
    def is_price_near_level(price: float, level: float, threshold: float = 0.003) -> bool:
        """
        判断价格是否接近某个水平
        
        Args:
            price: 当前价格
            level: 目标水平
            threshold: 接近阈值（0.003 = 0.3%）
            
        Returns:
            是否接近
        """
        if level is None or level == 0:
            return False
        
        distance = abs(price - level) / level
        return distance <= threshold
