"""
日志系统
"""
import logging
import os
from datetime import datetime
from pathlib import Path
from bot.config import LogConfig


def setup_logger(config: LogConfig) -> logging.Logger:
    """
    设置日志系统
    
    Args:
        config: 日志配置
    
    Returns:
        Logger实例
    """
    # 创建日志目录
    log_dir = Path(config.log_dir)
    log_dir.mkdir(exist_ok=True)
    
    # 创建日志文件路径
    log_file = log_dir / f"trading_{datetime.now().strftime('%Y%m%d')}.log"
    
    # 配置日志格式
    formatter = logging.Formatter(
        config.log_format,
        datefmt=config.date_format
    )
    
    # 根日志记录器
    logger = logging.getLogger()
    logger.setLevel(getattr(logging, config.log_level))
    
    # 文件处理器
    file_handler = logging.FileHandler(log_file, encoding='utf-8')
    file_handler.setLevel(logging.INFO)
    file_handler.setFormatter(formatter)
    
    # 控制台处理器
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(formatter)
    
    # 添加处理器
    if not logger.handlers:
        logger.addHandler(file_handler)
        logger.addHandler(console_handler)
    
    return logger


def log_trade(logger: logging.Logger, action: str, symbol: str, side: str,
              entry: float, tp: float = None, sl: float = None, **kwargs):
    """
    记录交易日志
    
    Args:
        logger: Logger实例
        action: 操作类型（OPEN, CLOSE, STOP, TAKE_PROFIT）
        symbol: 交易对
        side: 方向（buy/sell）
        entry: 入场价格
        tp: 止盈价格（可选）
        sl: 止损价格（可选）
        **kwargs: 其他信息
    """
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M")
    
    msg = f"{timestamp}\n{action} {side.upper()} {symbol}\nentry {entry}"
    
    if tp:
        msg += f"\ntp {tp}"
    if sl:
        msg += f"\nsl {sl}"
    
    for key, value in kwargs.items():
        msg += f"\n{key} {value}"
    
    logger.info(msg)
