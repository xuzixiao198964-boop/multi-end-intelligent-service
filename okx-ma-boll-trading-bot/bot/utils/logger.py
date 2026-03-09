"""
日志系统模块
"""
import logging
import os
from datetime import datetime
from pathlib import Path
from typing import Dict
from bot.config.config import LOG_CONFIG, TRADING_CONFIG


class TradingLogger:
    """交易日志记录器"""
    
    def __init__(self):
        """初始化日志系统"""
        # 创建日志目录
        log_dir = LOG_CONFIG['log_dir']
        log_dir.mkdir(parents=True, exist_ok=True)
        
        # 配置日志
        log_file = log_dir / LOG_CONFIG['log_file']
        
        logging.basicConfig(
            level=getattr(logging, LOG_CONFIG['log_level']),
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(log_file, encoding='utf-8'),
                logging.StreamHandler()
            ]
        )
        
        self.logger = logging.getLogger(__name__)
    
    def log_open_position(self, trade_info: Dict):
        """
        记录开仓
        
        Args:
            trade_info: 交易信息
        """
        side = trade_info['side'].upper()
        entry_price = trade_info['entry_price']
        stop_loss = trade_info['stop_loss']
        take_profits = trade_info['take_profits']
        
        tp_str = ', '.join([f"TP{k[-1]}={v:.2f}" for k, v in take_profits.items()])
        
        message = (
            f"{side} {TRADING_CONFIG['symbol']} | "
            f"Entry: {entry_price:.2f} | "
            f"SL: {stop_loss:.2f} | "
            f"{tp_str}"
        )
        
        self.logger.info(f"开仓: {message}")
    
    def log_close_position(self, trade_info: Dict, result: str, pnl: float = 0.0):
        """
        记录平仓
        
        Args:
            trade_info: 交易信息
            result: 'profit', 'loss', 'stop_loss'
            pnl: 盈亏金额
        """
        side = trade_info['side'].upper()
        entry_price = trade_info['entry_price']
        
        result_map = {
            'profit': '止盈',
            'loss': '止损',
            'stop_loss': '止损',
        }
        
        message = (
            f"{result_map.get(result, '平仓')} {side} {TRADING_CONFIG['symbol']} | "
            f"Entry: {entry_price:.2f} | "
            f"PnL: {pnl:.2f} USDT"
        )
        
        self.logger.info(message)
    
    def log_balance(self, balance: float):
        """
        记录账户余额
        
        Args:
            balance: 账户余额
        """
        self.logger.info(f"账户余额: {balance:.2f} USDT")
    
    def log_error(self, message: str):
        """
        记录错误
        
        Args:
            message: 错误信息
        """
        self.logger.error(message)
    
    def log_info(self, message: str):
        """
        记录信息
        
        Args:
            message: 信息
        """
        self.logger.info(message)
    
    def log_warning(self, message: str):
        """
        记录警告
        
        Args:
            message: 警告信息
        """
        self.logger.warning(message)
