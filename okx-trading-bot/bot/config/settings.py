"""
配置管理模块
"""
import os
from dotenv import load_dotenv

load_dotenv()

class Settings:
    """系统配置"""
    
    # OKX API配置
    OKX_API_KEY = os.getenv('OKX_API_KEY', '')
    OKX_SECRET_KEY = os.getenv('OKX_SECRET_KEY', '')
    OKX_PASSPHRASE = os.getenv('OKX_PASSPHRASE', '')
    
    # 交易配置
    INST_ID = os.getenv('INST_ID', 'ETH-USDT-SWAP')
    MAX_LEVERAGE = int(os.getenv('MAX_LEVERAGE', '3'))
    RISK_PER_TRADE = float(os.getenv('RISK_PER_TRADE', '0.02'))
    MAX_DRAWDOWN = float(os.getenv('MAX_DRAWDOWN', '0.20'))
    MAX_TRADES_PER_HOUR = int(os.getenv('MAX_TRADES_PER_HOUR', '2'))
    
    # K线周期配置（优先级从高到低）
    TIMEFRAMES = ['1M', '1W', '5D', '2D', '1D', '12H', '6H', '4H', '2H', '1H', '30m', '15m', '5m']
    
    # 趋势判断周期（大周期）
    TREND_TIMEFRAMES = ['1M', '1W', '1D']
    
    # 入场触发周期
    ENTRY_TIMEFRAMES = ['4H', '1H', '30m', '15m', '5m']
    
    # 指标参数
    MA_PERIODS = [5, 10, 20]
    BOLL_PERIOD = 20
    BOLL_STD = 2
    
    # 价格接近阈值
    PRICE_PROXIMITY_THRESHOLD = 0.003  # 0.3%
    
    # 止损止盈
    DEFAULT_STOP_LOSS = 0.01  # 1%
    
    # 日志配置
    LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')
    LOG_DIR = os.getenv('LOG_DIR', 'logs')
    
    # 风控配置
    MAX_CONSECUTIVE_LOSSES = 3
    PAUSE_HOURS_AFTER_LOSSES = 12
