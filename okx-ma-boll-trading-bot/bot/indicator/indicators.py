"""
技术指标计算模块
"""
import pandas as pd
import numpy as np
from typing import Dict, List, Optional


class Indicators:
    """技术指标计算类"""
    
    @staticmethod
    def calculate_ma(df: pd.DataFrame, period: int) -> pd.Series:
        """
        计算移动平均线
        
        Args:
            df: 包含'close'列的DataFrame
            period: 周期
            
        Returns:
            MA序列
        """
        return df['close'].rolling(window=period).mean()
    
    @staticmethod
    def calculate_boll(df: pd.DataFrame, period: int = 20, std: float = 2) -> Dict[str, pd.Series]:
        """
        计算布林带
        
        Args:
            df: 包含'close'列的DataFrame
            period: 周期，默认20
            std: 标准差倍数，默认2
            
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
            'lower': lower
        }
    
    @staticmethod
    def calculate_all_indicators(ohlcv: List[List]) -> Dict:
        """
        计算所有指标
        
        Args:
            ohlcv: K线数据 [[timestamp, open, high, low, close, volume], ...]
            
        Returns:
            包含所有指标的字典
        """
        if not ohlcv or len(ohlcv) < 20:
            return {}
        
        # 转换为DataFrame
        df = pd.DataFrame(ohlcv, columns=['timestamp', 'open', 'high', 'low', 'close', 'volume'])
        
        # 计算MA
        ma5 = Indicators.calculate_ma(df, 5)
        ma10 = Indicators.calculate_ma(df, 10)
        ma20 = Indicators.calculate_ma(df, 20)
        
        # 计算BOLL
        boll = Indicators.calculate_boll(df, period=20, std=2)
        
        # 获取最新值
        latest_idx = len(df) - 1
        
        return {
            'ma5': ma5.iloc[latest_idx] if not pd.isna(ma5.iloc[latest_idx]) else None,
            'ma10': ma10.iloc[latest_idx] if not pd.isna(ma10.iloc[latest_idx]) else None,
            'ma20': ma20.iloc[latest_idx] if not pd.isna(ma20.iloc[latest_idx]) else None,
            'boll_upper': boll['upper'].iloc[latest_idx] if not pd.isna(boll['upper'].iloc[latest_idx]) else None,
            'boll_middle': boll['middle'].iloc[latest_idx] if not pd.isna(boll['middle'].iloc[latest_idx]) else None,
            'boll_lower': boll['lower'].iloc[latest_idx] if not pd.isna(boll['lower'].iloc[latest_idx]) else None,
            'current_price': df['close'].iloc[latest_idx],
            'open': df['open'].iloc[latest_idx],
            'high': df['high'].iloc[latest_idx],
            'low': df['low'].iloc[latest_idx],
            'close': df['close'].iloc[latest_idx],
            'df': df,  # 保留完整DataFrame用于后续分析
        }
    
    @staticmethod
    def is_price_near_level(price: float, level: float, threshold: float = 0.003) -> bool:
        """
        判断价格是否接近某个水平
        
        Args:
            price: 当前价格
            level: 目标水平
            threshold: 阈值（默认0.3%）
            
        Returns:
            是否接近
        """
        if level is None or price is None:
            return False
        
        distance = abs(price - level) / level
        return distance <= threshold
    
    @staticmethod
    def get_structure_levels(df: pd.DataFrame, lookback: int = 50) -> Dict[str, float]:
        """
        获取结构高低点（用于止损）
        
        Args:
            df: K线DataFrame
            lookback: 回看周期
            
        Returns:
            {'high': 高点, 'low': 低点}
        """
        if len(df) < lookback:
            lookback = len(df)
        
        recent_df = df.tail(lookback)
        
        structure_high = recent_df['high'].max()
        structure_low = recent_df['low'].min()
        
        return {
            'high': structure_high,
            'low': structure_low
        }
