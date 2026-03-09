"""
配置文件管理模块
"""
import os
import yaml
from dotenv import load_dotenv
from pathlib import Path

# 加载环境变量
load_dotenv()

# 项目根目录
BASE_DIR = Path(__file__).parent.parent.parent

# K线周期配置
TIMEFRAMES = ['5m', '15m', '30m', '1H', '2H', '4H', '6H', '12H', '1D', '2D', '5D', '1W', '1M']

# 周期优先级（从大到小）
TIMEFRAME_PRIORITY = {
    '1M': 1,
    '1W': 2,
    '5D': 3,
    '2D': 4,
    '1D': 5,
    '12H': 6,
    '6H': 7,
    '4H': 8,
    '2H': 9,
    '1H': 10,
    '30m': 11,
    '15m': 12,
    '5m': 13
}

# 大周期（用于趋势判断）
MAJOR_TIMEFRAMES = ['1M', '1W', '1D']

# 触发周期（用于入场）
TRIGGER_TIMEFRAMES = ['4H', '1H', '30m', '15m', '5m']

# OKX API配置
OKX_CONFIG = {
    'apiKey': os.getenv('OKX_API_KEY', ''),
    'secret': os.getenv('OKX_SECRET_KEY', ''),
    'password': os.getenv('OKX_PASSPHRASE', ''),
    'sandbox': os.getenv('OKX_SANDBOX', 'false').lower() == 'true',
    'enableRateLimit': True,
}

# 交易配置
TRADING_CONFIG = {
    'symbol': os.getenv('TRADING_SYMBOL', 'ETH-USDT-SWAP'),
    'max_leverage': int(os.getenv('MAX_LEVERAGE', '3')),
    'risk_per_trade': float(os.getenv('RISK_PER_TRADE', '0.02')),
    'max_drawdown': float(os.getenv('MAX_DRAWDOWN', '0.20')),
    'max_trades_per_hour': int(os.getenv('MAX_TRADES_PER_HOUR', '2')),
    'default_stop_loss_pct': float(os.getenv('DEFAULT_STOP_LOSS_PCT', '0.01')),
    'use_structure_stop': os.getenv('USE_STRUCTURE_STOP', 'true').lower() == 'true',
}

# 指标参数
INDICATOR_CONFIG = {
    'ma_periods': [5, 10, 20],
    'boll_period': 20,
    'boll_std': 2,
}

# 价格接近阈值
PRICE_PROXIMITY_THRESHOLD = 0.003  # 0.3%

# 日志配置
LOG_CONFIG = {
    'log_dir': BASE_DIR / 'logs',
    'log_file': 'trading.log',
    'log_level': 'INFO',
}
