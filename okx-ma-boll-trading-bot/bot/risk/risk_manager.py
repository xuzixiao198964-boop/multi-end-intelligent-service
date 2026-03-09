"""
风险管理模块
"""
from typing import Dict, Optional, Tuple
from datetime import datetime, timedelta
import pandas as pd
import logging

logger = logging.getLogger(__name__)


class RiskManager:
    """风险管理器"""
    
    def __init__(self, config):
        self.config = config
        self.consecutive_losses = 0
        self.last_loss_time = None
        self.trade_history = []
        self.hourly_trades = {}  # {hour: count}
        self.max_balance = None
        self.current_balance = None
    
    def calculate_position_size(self, account_balance: float, entry_price: float, 
                               stop_loss_price: float, side: str) -> float:
        """
        计算仓位大小
        
        position_size = account_balance * risk_per_trade / stop_distance
        
        Args:
            account_balance: 账户余额
            entry_price: 入场价格
            stop_loss_price: 止损价格
            side: buy/sell
        
        Returns:
            仓位大小（合约数量）
        """
        if side == "buy":
            stop_distance = abs(entry_price - stop_loss_price) / entry_price
        else:  # sell
            stop_distance = abs(entry_price - stop_loss_price) / entry_price
        
        if stop_distance == 0:
            stop_distance = self.config.default_stop_loss_pct
        
        risk_amount = account_balance * self.config.risk_per_trade
        position_size = risk_amount / (entry_price * stop_distance)
        
        # 考虑杠杆
        max_position = account_balance * self.config.max_leverage / entry_price
        position_size = min(position_size, max_position)
        
        logger.info(f"Position size calculated: {position_size:.4f}, stop_distance: {stop_distance:.4%}")
        return position_size
    
    def calculate_stop_loss(self, entry_price: float, side: str, 
                           structure_level: Optional[float] = None) -> float:
        """
        计算止损价格
        
        止损 = 最近结构低点/高点 或 固定1%
        
        Args:
            entry_price: 入场价格
            side: buy/sell
            structure_level: 结构水平（可选）
        
        Returns:
            止损价格
        """
        if structure_level:
            return structure_level
        
        # 固定1%止损
        if side == "buy":
            return entry_price * (1 - self.config.default_stop_loss_pct)
        else:  # sell
            return entry_price * (1 + self.config.default_stop_loss_pct)
    
    def calculate_take_profit_levels(self, df: pd.DataFrame, side: str) -> Dict[str, float]:
        """
        计算止盈水平
        
        止盈参考: MA5, MA10, MA20, BOLL_MIDDLE, BOLL_UPPER
        
        Args:
            df: 包含指标的DataFrame
            side: buy/sell
        
        Returns:
            {TP1: price, TP2: price, ...}
        """
        if df.empty or len(df) < 1:
            return {}
        
        latest = df.iloc[-1]
        tp_levels = {}
        
        # 做多止盈
        if side == "buy":
            if not pd.isna(latest.get('MA5')):
                tp_levels['TP1'] = latest['MA5']
            if not pd.isna(latest.get('MA10')):
                tp_levels['TP2'] = latest['MA10']
            if not pd.isna(latest.get('MA20')):
                tp_levels['TP3'] = latest['MA20']
            if not pd.isna(latest.get('BOLL_MIDDLE')):
                tp_levels['TP4'] = latest['BOLL_MIDDLE']
            if not pd.isna(latest.get('BOLL_UPPER')):
                tp_levels['TP5'] = latest['BOLL_UPPER']
        
        # 做空止盈（反转）
        else:  # sell
            if not pd.isna(latest.get('MA5')):
                tp_levels['TP1'] = latest['MA5']
            if not pd.isna(latest.get('MA10')):
                tp_levels['TP2'] = latest['MA10']
            if not pd.isna(latest.get('MA20')):
                tp_levels['TP3'] = latest['MA20']
            if not pd.isna(latest.get('BOLL_MIDDLE')):
                tp_levels['TP4'] = latest['BOLL_MIDDLE']
            if not pd.isna(latest.get('BOLL_LOWER')):
                tp_levels['TP5'] = latest['BOLL_LOWER']
        
        return tp_levels
    
    def check_trade_limits(self) -> Tuple[bool, str]:
        """
        检查交易限制
        
        Returns:
            (是否允许交易, 原因)
        """
        now = datetime.now()
        current_hour = now.replace(minute=0, second=0, microsecond=0)
        
        # 检查每小时交易次数
        if current_hour in self.hourly_trades:
            if self.hourly_trades[current_hour] >= self.config.max_trades_per_hour:
                return False, f"Max trades per hour reached: {self.config.max_trades_per_hour}"
        
        # 检查连续亏损
        if self.consecutive_losses >= self.config.max_consecutive_losses:
            if self.last_loss_time:
                pause_until = self.last_loss_time + timedelta(hours=self.config.pause_hours_after_losses)
                if now < pause_until:
                    return False, f"Paused due to {self.consecutive_losses} consecutive losses until {pause_until}"
                else:
                    # 暂停期已过，重置
                    self.consecutive_losses = 0
                    self.last_loss_time = None
        
        return True, ""
    
    def check_drawdown(self, current_balance: float) -> Tuple[bool, str]:
        """
        检查最大回撤
        
        Args:
            current_balance: 当前账户余额
        
        Returns:
            (是否允许交易, 原因)
        """
        if self.max_balance is None:
            self.max_balance = current_balance
            self.current_balance = current_balance
            return True, ""
        
        # 更新最大余额
        if current_balance > self.max_balance:
            self.max_balance = current_balance
        
        self.current_balance = current_balance
        
        # 计算回撤
        drawdown = (self.max_balance - current_balance) / self.max_balance
        
        if drawdown >= self.config.max_drawdown:
            return False, f"Max drawdown exceeded: {drawdown:.2%} >= {self.config.max_drawdown:.2%}"
        
        return True, ""
    
    def record_trade(self, side: str, entry_price: float, exit_price: Optional[float] = None, 
                    pnl: Optional[float] = None):
        """
        记录交易
        
        Args:
            side: buy/sell
            entry_price: 入场价格
            exit_price: 出场价格（可选）
            pnl: 盈亏（可选）
        """
        now = datetime.now()
        current_hour = now.replace(minute=0, second=0, microsecond=0)
        
        # 更新每小时交易计数
        if current_hour not in self.hourly_trades:
            self.hourly_trades[current_hour] = 0
        self.hourly_trades[current_hour] += 1
        
        # 清理旧的小时记录（保留最近24小时）
        cutoff = now - timedelta(hours=24)
        self.hourly_trades = {
            h: c for h, c in self.hourly_trades.items() 
            if h >= cutoff.replace(minute=0, second=0, microsecond=0)
        }
        
        # 记录交易
        trade = {
            'time': now,
            'side': side,
            'entry_price': entry_price,
            'exit_price': exit_price,
            'pnl': pnl
        }
        self.trade_history.append(trade)
        
        # 更新连续亏损计数
        if pnl is not None and pnl < 0:
            self.consecutive_losses += 1
            self.last_loss_time = now
        elif pnl is not None and pnl > 0:
            self.consecutive_losses = 0
            self.last_loss_time = None
