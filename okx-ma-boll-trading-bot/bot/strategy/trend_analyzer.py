"""
趋势分析模块
"""
from typing import Dict, Literal
import pandas as pd
import numpy as np
import logging

logger = logging.getLogger(__name__)

TrendType = Literal["LONG_ONLY", "SHORT_ONLY", "RANGE"]


class TrendAnalyzer:
    """趋势分析器"""
    
    def __init__(self, ma_periods: list = None):
        if ma_periods is None:
            ma_periods = [5, 10, 20]
        self.ma_periods = ma_periods
    
    def analyze_trend(self, df: pd.DataFrame) -> TrendType:
        """
        分析趋势
        
        多头趋势:
        - 价格 > MA20
        - MA5 > MA10 > MA20
        
        空头趋势:
        - 价格 < MA20
        - MA5 < MA10 < MA20
        
        否则: RANGE
        
        Args:
            df: 包含MA指标的DataFrame
        
        Returns:
            趋势类型: LONG_ONLY, SHORT_ONLY, RANGE
        """
        if df.empty or len(df) < 1:
            return "RANGE"
        
        # 获取最新数据
        latest = df.iloc[-1]
        current_price = latest['close']
        
        # 检查MA列是否存在
        ma5_col = f'MA{self.ma_periods[0]}'
        ma10_col = f'MA{self.ma_periods[1]}'
        ma20_col = f'MA{self.ma_periods[2]}'
        
        if not all(col in df.columns for col in [ma5_col, ma10_col, ma20_col]):
            logger.warning("MA columns not found, returning RANGE")
            return "RANGE"
        
        ma5 = latest[ma5_col]
        ma10 = latest[ma10_col]
        ma20 = latest[ma20_col]
        
        # 检查是否有NaN值
        if pd.isna(ma5) or pd.isna(ma10) or pd.isna(ma20):
            return "RANGE"
        
        # 多头趋势判断
        if current_price > ma20 and ma5 > ma10 > ma20:
            return "LONG_ONLY"
        
        # 空头趋势判断
        if current_price < ma20 and ma5 < ma10 < ma20:
            return "SHORT_ONLY"
        
        return "RANGE"
    
    def get_trend_from_multiple_timeframes(self, timeframe_data: Dict[str, pd.DataFrame]) -> TrendType:
        """
        从多个周期判断趋势
        优先级: 月线 > 周线 > 日线
        
        Args:
            timeframe_data: {timeframe: DataFrame} 字典
        
        Returns:
            趋势类型
        """
        priority_timeframes = ["1M", "1W", "1D"]
        
        for tf in priority_timeframes:
            if tf in timeframe_data:
                df = timeframe_data[tf]
                trend = self.analyze_trend(df)
                if trend != "RANGE":
                    logger.info(f"Trend from {tf}: {trend}")
                    return trend
        
        return "RANGE"
