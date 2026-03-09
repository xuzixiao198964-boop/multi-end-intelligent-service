"""
配置管理模块
"""
import os
from typing import Dict, List
from dataclasses import dataclass


@dataclass
class OKXConfig:
    """OKX API配置"""
    api_key: str = os.getenv("OKX_API_KEY", "")
    api_secret: str = os.getenv("OKX_API_SECRET", "")
    api_passphrase: str = os.getenv("OKX_API_PASSPHRASE", "")
    sandbox: bool = os.getenv("OKX_SANDBOX", "false").lower() == "true"
    base_url: str = "https://www.okx.com" if not os.getenv("OKX_SANDBOX", "false").lower() == "true" else "https://www.okx.com"


@dataclass
class TradingConfig:
    """交易配置"""
    # 交易对
    symbol: str = "ETH-USDT-SWAP"
    
    # K线周期列表（按优先级排序）
    timeframes: List[str] = None
    
    # MA参数
    ma_periods: List[int] = None
    
    # BOLL参数
    boll_period: int = 20
    boll_std: float = 2.0
    
    # 入场条件
    price_proximity_threshold: float = 0.003  # 0.3%
    
    # 止损止盈
    default_stop_loss_pct: float = 0.01  # 1%
    
    # 资金管理
    risk_per_trade: float = 0.02  # 2%
    max_leverage: int = 3
    
    # 交易限制
    max_trades_per_hour: int = 2
    allow_same_direction: bool = False
    
    # 风控
    max_consecutive_losses: int = 3
    pause_hours_after_losses: int = 12
    max_drawdown: float = 0.20  # 20%
    
    def __post_init__(self):
        if self.timeframes is None:
            self.timeframes = [
                "5m", "15m", "30m", "1H", "2H", "4H", 
                "6H", "12H", "1D", "2D", "5D", "1W", "1M"
            ]
        if self.ma_periods is None:
            self.ma_periods = [5, 10, 20]
        
        # 大周期（用于趋势判断）
        self.trend_timeframes = ["1M", "1W", "1D"]
        
        # 入场周期
        self.entry_timeframes = ["4H", "1H", "30m", "15m", "5m"]


@dataclass
class LogConfig:
    """日志配置"""
    log_dir: str = "logs"
    log_level: str = "INFO"
    log_format: str = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    date_format: str = "%Y-%m-%d %H:%M:%S"
