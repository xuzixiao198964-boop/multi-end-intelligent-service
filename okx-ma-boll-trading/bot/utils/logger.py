import logging
import os
from datetime import datetime
from typing import Dict, Optional


class Logger:
    """日志管理器"""
    
    def __init__(self, log_dir: str = 'logs'):
        self.log_dir = log_dir
        os.makedirs(log_dir, exist_ok=True)
        
        # 配置日志
        log_file = os.path.join(log_dir, f'trading_{datetime.now().strftime("%Y%m%d")}.log')
        
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(log_file, encoding='utf-8'),
                logging.StreamHandler()
            ]
        )
        
        self.logger = logging.getLogger(__name__)
    
    def log_open_position(self, symbol: str, side: str, entry_price: float, 
                         stop_loss: float, take_profit: float, position_size: float):
        """记录开仓"""
        message = (
            f"开仓 - {side} {symbol} | "
            f"入场: {entry_price:.2f} | "
            f"止损: {stop_loss:.2f} | "
            f"止盈: {take_profit:.2f} | "
            f"仓位: {position_size:.4f}"
        )
        self.logger.info(message)
    
    def log_close_position(self, symbol: str, side: str, entry_price: float, 
                          exit_price: float, pnl: float):
        """记录平仓"""
        message = (
            f"平仓 - {side} {symbol} | "
            f"入场: {entry_price:.2f} | "
            f"出场: {exit_price:.2f} | "
            f"盈亏: {pnl:.2f} USDT"
        )
        self.logger.info(message)
    
    def log_stop_loss(self, symbol: str, side: str, entry_price: float, 
                     stop_loss: float, pnl: float):
        """记录止损"""
        message = (
            f"止损 - {side} {symbol} | "
            f"入场: {entry_price:.2f} | "
            f"止损: {stop_loss:.2f} | "
            f"亏损: {pnl:.2f} USDT"
        )
        self.logger.warning(message)
    
    def log_take_profit(self, symbol: str, side: str, entry_price: float, 
                       take_profit: float, pnl: float):
        """记录止盈"""
        message = (
            f"止盈 - {side} {symbol} | "
            f"入场: {entry_price:.2f} | "
            f"止盈: {take_profit:.2f} | "
            f"盈利: {pnl:.2f} USDT"
        )
        self.logger.info(message)
    
    def log_balance(self, balance: float, equity: float = None):
        """记录账户余额"""
        if equity:
            message = f"账户余额: {balance:.2f} USDT | 权益: {equity:.2f} USDT"
        else:
            message = f"账户余额: {balance:.2f} USDT"
        self.logger.info(message)
    
    def log_signal(self, timeframe: str, signal: str, trend: str, indicators: Dict):
        """记录交易信号"""
        message = (
            f"信号 - {timeframe} | "
            f"趋势: {trend} | "
            f"信号: {signal} | "
            f"价格: {indicators.get('price', 0):.2f}"
        )
        self.logger.info(message)
    
    def log_error(self, message: str, error: Optional[Exception] = None):
        """记录错误"""
        if error:
            self.logger.error(f"{message}: {str(error)}", exc_info=True)
        else:
            self.logger.error(message)
    
    def log_info(self, message: str):
        """记录信息"""
        self.logger.info(message)
    
    def log_warning(self, message: str):
        """记录警告"""
        self.logger.warning(message)
