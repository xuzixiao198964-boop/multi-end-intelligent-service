"""
技术指标计算模块
"""
import numpy as np
from typing import Dict, List, Tuple


class Indicators:
    """技术指标计算类"""
    
    @staticmethod
    def calculate_ma(prices: List[float], period: int) -> List[float]:
        """
        计算移动平均线
        
        Args:
            prices: 价格列表（通常是收盘价）
            period: 周期
            
        Returns:
            MA值列表
        """
        if len(prices) < period:
            return [None] * len(prices)
        
        ma_values = []
        for i in range(len(prices)):
            if i < period - 1:
                ma_values.append(None)
            else:
                ma = sum(prices[i - period + 1:i + 1]) / period
                ma_values.append(ma)
        
        return ma_values
    
    @staticmethod
    def calculate_bollinger_bands(
        prices: List[float],
        period: int = 20,
        std: float = 2.0
    ) -> Tuple[List[float], List[float], List[float]]:
        """
        计算布林带
        
        Args:
            prices: 价格列表（通常是收盘价）
            period: 周期，默认20
            std: 标准差倍数，默认2
            
        Returns:
            (上轨, 中轨, 下轨)
        """
        if len(prices) < period:
            return ([None] * len(prices), [None] * len(prices), [None] * len(prices))
        
        upper_bands = []
        middle_bands = []
        lower_bands = []
        
        for i in range(len(prices)):
            if i < period - 1:
                upper_bands.append(None)
                middle_bands.append(None)
                lower_bands.append(None)
            else:
                window = prices[i - period + 1:i + 1]
                middle = np.mean(window)
                std_dev = np.std(window)
                
                upper = middle + (std * std_dev)
                lower = middle - (std * std_dev)
                
                upper_bands.append(upper)
                middle_bands.append(middle)
                lower_bands.append(lower)
        
        return upper_bands, middle_bands, lower_bands
    
    @staticmethod
    def parse_candles(candles: List[List]) -> Dict[str, List[float]]:
        """
        解析K线数据
        
        Args:
            candles: K线数据，格式: [[ts, open, high, low, close, vol, ...], ...]
            
        Returns:
            解析后的数据字典
        """
        # K线数据是倒序的（最新的在前），需要反转
        candles = list(reversed(candles))
        
        timestamps = []
        opens = []
        highs = []
        lows = []
        closes = []
        volumes = []
        
        for candle in candles:
            timestamps.append(int(candle[0]))
            opens.append(float(candle[1]))
            highs.append(float(candle[2]))
            lows.append(float(candle[3]))
            closes.append(float(candle[4]))
            volumes.append(float(candle[5]))
        
        return {
            "timestamp": timestamps,
            "open": opens,
            "high": highs,
            "low": lows,
            "close": closes,
            "volume": volumes
        }
    
    @staticmethod
    def calculate_all_indicators(
        candles: List[List],
        ma_periods: List[int] = [5, 10, 20],
        boll_period: int = 20,
        boll_std: float = 2.0
    ) -> Dict:
        """
        计算所有指标
        
        Args:
            candles: K线数据
            ma_periods: MA周期列表
            boll_period: BOLL周期
            boll_std: BOLL标准差
            
        Returns:
            包含所有指标的数据字典
        """
        parsed = Indicators.parse_candles(candles)
        closes = parsed["close"]
        
        result = {
            **parsed,
            "ma": {},
            "boll": {}
        }
        
        # 计算MA
        for period in ma_periods:
            result["ma"][f"MA{period}"] = Indicators.calculate_ma(closes, period)
        
        # 计算BOLL
        boll_upper, boll_middle, boll_lower = Indicators.calculate_bollinger_bands(
            closes, boll_period, boll_std
        )
        
        result["boll"] = {
            "BOLL_UPPER": boll_upper,
            "BOLL_MIDDLE": boll_middle,
            "BOLL_LOWER": boll_lower
        }
        
        return result
    
    @staticmethod
    def get_latest_values(indicator_data: Dict) -> Dict:
        """
        获取最新的指标值
        
        Args:
            indicator_data: 指标数据字典
            
        Returns:
            最新值字典
        """
        latest = {
            "price": indicator_data["close"][-1],
            "open": indicator_data["open"][-1],
            "high": indicator_data["high"][-1],
            "low": indicator_data["low"][-1],
            "ma": {},
            "boll": {}
        }
        
        # 获取最新MA值
        for ma_name, ma_values in indicator_data["ma"].items():
            latest["ma"][ma_name] = ma_values[-1] if ma_values[-1] is not None else None
        
        # 获取最新BOLL值
        for boll_name, boll_values in indicator_data["boll"].items():
            latest["boll"][boll_name] = boll_values[-1] if boll_values[-1] is not None else None
        
        return latest
    
    @staticmethod
    def is_price_near_level(price: float, level: float, threshold: float = 0.003) -> bool:
        """
        判断价格是否接近某个水平
        
        Args:
            price: 当前价格
            level: 目标水平
            threshold: 阈值（0.003 = 0.3%）
            
        Returns:
            是否接近
        """
        if level is None:
            return False
        
        distance = abs(price - level) / level
        return distance <= threshold
