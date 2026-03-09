import os
from dotenv import load_dotenv

load_dotenv()


class Settings:
    """系统配置"""
    
    # OKX API 配置
    OKX_API_KEY = os.getenv('OKX_API_KEY', '')
    OKX_SECRET_KEY = os.getenv('OKX_SECRET_KEY', '')
    OKX_PASSPHRASE = os.getenv('OKX_PASSPHRASE', '')
    OKX_SANDBOX = os.getenv('OKX_SANDBOX', 'false').lower() == 'true'
    
    # 交易配置
    TRADING_SYMBOL = os.getenv('TRADING_SYMBOL', 'ETH-USDT-SWAP')
    ACCOUNT_BALANCE = float(os.getenv('ACCOUNT_BALANCE', '10000'))
    MAX_LEVERAGE = int(os.getenv('MAX_LEVERAGE', '3'))
    RISK_PER_TRADE = float(os.getenv('RISK_PER_TRADE', '0.02'))
    MAX_DRAWDOWN = float(os.getenv('MAX_DRAWDOWN', '0.20'))
    
    # K线周期配置
    TIMEFRAMES = ['5m', '15m', '30m', '1H', '2H', '4H', '6H', '12H', '1D', '2D', '5D', '1W', '1M']
    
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
    DEFAULT_STOP_LOSS_PCT = 0.01  # 1%
    
    # 交易限制
    MAX_TRADES_PER_HOUR = 2
    
    # 风控
    MAX_CONSECUTIVE_LOSSES = 3
    TRADING_PAUSE_HOURS = 12
