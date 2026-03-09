"""
日志系统模块
"""
import logging
import os
from datetime import datetime
from typing import Dict, Optional

# 日志目录
LOG_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "logs")


def setup_logger(name: str = "trading_bot", level: int = logging.INFO) -> logging.Logger:
    """
    设置日志记录器
    
    Args:
        name: 日志记录器名称
        level: 日志级别
        
    Returns:
        Logger对象
    """
    # 确保日志目录存在
    os.makedirs(LOG_DIR, exist_ok=True)
    
    # 创建日志记录器
    logger = logging.getLogger(name)
    logger.setLevel(level)
    
    # 避免重复添加处理器
    if logger.handlers:
        return logger
    
    # 文件处理器
    log_file = os.path.join(LOG_DIR, f"trading_{datetime.now().strftime('%Y%m%d')}.log")
    file_handler = logging.FileHandler(log_file, encoding='utf-8')
    file_handler.setLevel(level)
    
    # 控制台处理器
    console_handler = logging.StreamHandler()
    console_handler.setLevel(level)
    
    # 格式化器
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    
    file_handler.setFormatter(formatter)
    console_handler.setFormatter(formatter)
    
    logger.addHandler(file_handler)
    logger.addHandler(console_handler)
    
    return logger


def log_trade(
    direction: str,
    entry: float,
    stop_loss: float,
    take_profit: Dict[str, float],
    position_size: str,
    trigger_timeframe: str,
    exit_price: Optional[float] = None,
    pnl: Optional[float] = None
):
    """
    记录交易日志
    
    Args:
        direction: 方向 (LONG/SHORT)
        entry: 入场价格
        stop_loss: 止损价格
        take_profit: 止盈位字典
        position_size: 仓位大小
        trigger_timeframe: 触发周期
        exit_price: 出场价格（可选）
        pnl: 盈亏（可选）
    """
    logger = logging.getLogger("trading_bot")
    
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M")
    
    if exit_price is not None and pnl is not None:
        # 平仓日志
        log_msg = f"""
{timestamp}
{'='*50}
平仓 {direction} {trigger_timeframe}
入场: {entry:.2f}
出场: {exit_price:.2f}
盈亏: {pnl:.2f} USDT
{'='*50}
"""
    else:
        # 开仓日志
        tp_str = ", ".join([f"{k}={v:.2f}" for k, v in take_profit.items()])
        log_msg = f"""
{timestamp}
{'='*50}
开仓 {direction} {trigger_timeframe}
入场: {entry:.2f}
止损: {stop_loss:.2f}
止盈: {tp_str}
仓位: {position_size} 张
{'='*50}
"""
    
    logger.info(log_msg)
