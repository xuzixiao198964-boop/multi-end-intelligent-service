"""
技术指标计算模块
"""
import pandas as pd
import numpy as np
from typing import Dict, List, Tuple
import logging

logger = logging.getLogger(__name__)


def calculate_ma(prices: pd.Series, period: int) -> pd.Series:
    """
    计算移动平均线
    
    Args:
        prices: 价格序列（通常是收盘价）
        period: 周期
    
    Returns:
        MA值序列
    """
    return prices.rolling(window=period).mean()


def calculate_bollinger_bands(prices: pd.Series, period: int = 20, std: float = 2.0) -> Tuple[pd.Series, pd.Series, pd.Series]:
    """
    计算布林带
    
    Args:
        prices: 价格序列（通常是收盘价）
        period: 周期，默认20
        std: 标准差倍数，默认2.0
    
    Returns:
        (上轨, 中轨, 下轨)
    """
    middle = prices.rolling(window=period).mean()
    std_dev = prices.rolling(window=period).std()
    
    upper = middle + (std_dev * std)
    lower = middle - (std_dev * std)
    
    return upper, middle, lower


def calculate_indicators(df: pd.DataFrame, ma_periods: List[int] = [5, 10, 20], 
                        boll_period: int = 20, boll_std: float = 2.0) -> pd.DataFrame:
    """
    计算所有指标
    
    Args:
        df: K线数据DataFrame，必须包含列: open, high, low, close
        ma_periods: MA周期列表
        boll_period: BOLL周期
        boll_std: BOLL标准差倍数
    
    Returns:
        添加了指标列的DataFrame
    """
    df = df.copy()
    
    # 确保close列存在
    if 'close' not in df.columns:
        raise ValueError("DataFrame must contain 'close' column")
    
    close = df['close'].astype(float)
    
    # 计算MA
    for period in ma_periods:
        df[f'MA{period}'] = calculate_ma(close, period)
    
    # 计算BOLL
    boll_upper, boll_middle, boll_lower = calculate_bollinger_bands(close, boll_period, boll_std)
    df['BOLL_UPPER'] = boll_upper
    df['BOLL_MIDDLE'] = boll_middle
    df['BOLL_LOWER'] = boll_lower
    
    return df


def parse_candle_data(candles: List[List]) -> pd.DataFrame:
    """
    解析OKX K线数据为DataFrame
    
    OKX K线格式: [ts, open, high, low, close, vol, volCcy, volCcyQuote, confirm]
    
    Args:
        candles: K线数据列表
    
    Returns:
        DataFrame with columns: timestamp, open, high, low, close, volume
    """
    if not candles:
        return pd.DataFrame()
    
    data = []
    for candle in candles:
        data.append({
            'timestamp': int(candle[0]),
            'open': float(candle[1]),
            'high': float(candle[2]),
            'low': float(candle[3]),
            'close': float(candle[4]),
            'volume': float(candle[5])
        })
    
    df = pd.DataFrame(data)
    df['datetime'] = pd.to_datetime(df['timestamp'], unit='ms')
    df = df.set_index('datetime')
    
    return df[['open', 'high', 'low', 'close', 'volume']]
