"""
配置文件
"""
import os
from pathlib import Path
from typing import Dict, List
from dotenv import load_dotenv

# 加载环境变量
env_path = Path(__file__).parent.parent.parent / ".env"
if env_path.exists():
    load_dotenv(env_path)

# OKX API 配置
OKX_API_KEY = os.getenv("OKX_API_KEY", "")
OKX_SECRET_KEY = os.getenv("OKX_SECRET_KEY", "")
OKX_PASSPHRASE = os.getenv("OKX_PASSPHRASE", "")
OKX_BASE_URL = "https://www.okx.com"

# 交易配置
TRADING_PAIR = "ETH-USDT-SWAP"  # 交易对
LEVERAGE = 3  # 最大杠杆
RISK_PER_TRADE = 0.02  # 每笔交易风险 2%
MAX_DRAWDOWN = 0.20  # 最大回撤 20%
STOP_LOSS_PERCENT = 0.01  # 固定止损 1%

# K线周期配置（优先级从高到低）
TIME_FRAMES = [
    "1M",  # 月线
    "1W",  # 周线
    "1D",  # 日线
    "4H",  # 4小时
    "2H",  # 2小时
    "1H",  # 1小时
    "30m",  # 30分钟
    "15m",  # 15分钟
    "5m",   # 5分钟
]

# 趋势判断周期（大周期）
TREND_TIMEFRAMES = ["1M", "1W", "1D"]

# 入场触发周期
ENTRY_TIMEFRAMES = ["4H", "1H", "30m", "15m", "5m"]

# 指标参数
MA_PERIODS = [5, 10, 20]  # MA周期
BOLL_PERIOD = 20  # BOLL周期
BOLL_STD = 2  # BOLL标准差

# 价格接近阈值
PRICE_PROXIMITY_THRESHOLD = 0.003  # 0.3%

# 交易限制
MAX_TRADES_PER_HOUR = 2  # 每小时最多交易次数
MAX_CONSECUTIVE_LOSSES = 3  # 连续亏损次数
TRADING_PAUSE_HOURS = 12  # 暂停交易小时数

# 执行频率
EXECUTION_INTERVAL = 60  # 每60秒执行一次

# K线获取数量
CANDLE_LIMIT = 200
