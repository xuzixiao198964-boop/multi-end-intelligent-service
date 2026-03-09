"""
风险管理模块
"""
from typing import Dict, Optional, Tuple
from datetime import datetime, timedelta
from collections import deque

from bot.config import (
    RISK_PER_TRADE,
    MAX_DRAWDOWN,
    MAX_CONSECUTIVE_LOSSES,
    TRADING_PAUSE_HOURS,
    MAX_TRADES_PER_HOUR,
    STOP_LOSS_PERCENT
)
from bot.indicator import Indicators


class RiskManager:
    """风险管理器"""
    
    def __init__(self):
        self.initial_balance = None
        self.current_balance = None
        self.consecutive_losses = 0
        self.pause_until = None
        self.trade_history = deque(maxlen=100)  # 最近100笔交易
        self.hourly_trades = deque(maxlen=MAX_TRADES_PER_HOUR)  # 每小时交易记录
        
    def update_balance(self, balance: float):
        """更新账户余额"""
        if self.initial_balance is None:
            self.initial_balance = balance
        self.current_balance = balance
    
    def calculate_position_size(
        self,
        entry_price: float,
        stop_loss_price: float,
        account_balance: float
    ) -> float:
        """
        计算仓位大小
        
        Args:
            entry_price: 入场价格
            stop_loss_price: 止损价格
            account_balance: 账户余额
            
        Returns:
            仓位大小（USDT）
        """
        # 计算止损距离
        if entry_price > stop_loss_price:  # 做多
            stop_distance = (entry_price - stop_loss_price) / entry_price
        else:  # 做空
            stop_distance = (stop_loss_price - entry_price) / entry_price
        
        if stop_distance <= 0:
            return 0
        
        # 计算仓位：风险金额 / 止损距离
        risk_amount = account_balance * RISK_PER_TRADE
        position_size = risk_amount / stop_distance
        
        return position_size
    
    def calculate_stop_loss(
        self,
        entry_price: float,
        direction: str,  # "LONG" or "SHORT"
        use_fixed: bool = True
    ) -> float:
        """
        计算止损价格
        
        Args:
            entry_price: 入场价格
            direction: 方向
            use_fixed: 是否使用固定止损
            
        Returns:
            止损价格
        """
        if use_fixed:
            if direction == "LONG":
                return entry_price * (1 - STOP_LOSS_PERCENT)
            else:  # SHORT
                return entry_price * (1 + STOP_LOSS_PERCENT)
        
        # TODO: 实现基于结构低点/高点的止损
        # 目前使用固定止损
        return self.calculate_stop_loss(entry_price, direction, use_fixed=True)
    
    def calculate_take_profit_levels(
        self,
        indicator_data: Dict,
        direction: str
    ) -> Dict[str, float]:
        """
        计算止盈位
        
        Args:
            indicator_data: 指标数据字典
            direction: 方向
            
        Returns:
            止盈位字典 {TP1: price, TP2: price, ...}
        """
        latest = Indicators.get_latest_values(indicator_data)
        
        tp_levels = {}
        
        if direction == "LONG":
            # 做多止盈：MA5, MA10, MA20, BOLL_MIDDLE, BOLL_UPPER
            if latest["ma"]["MA5"]:
                tp_levels["TP1"] = latest["ma"]["MA5"]
            if latest["ma"]["MA10"]:
                tp_levels["TP2"] = latest["ma"]["MA10"]
            if latest["ma"]["MA20"]:
                tp_levels["TP3"] = latest["ma"]["MA20"]
            if latest["boll"]["BOLL_MIDDLE"]:
                tp_levels["TP4"] = latest["boll"]["BOLL_MIDDLE"]
            if latest["boll"]["BOLL_UPPER"]:
                tp_levels["TP5"] = latest["boll"]["BOLL_UPPER"]
        else:  # SHORT
            # 做空止盈：MA5, MA10, MA20, BOLL_MIDDLE, BOLL_LOWER
            if latest["ma"]["MA5"]:
                tp_levels["TP1"] = latest["ma"]["MA5"]
            if latest["ma"]["MA10"]:
                tp_levels["TP2"] = latest["ma"]["MA10"]
            if latest["ma"]["MA20"]:
                tp_levels["TP3"] = latest["ma"]["MA20"]
            if latest["boll"]["BOLL_MIDDLE"]:
                tp_levels["TP4"] = latest["boll"]["BOLL_MIDDLE"]
            if latest["boll"]["BOLL_LOWER"]:
                tp_levels["TP5"] = latest["boll"]["BOLL_LOWER"]
        
        return tp_levels
    
    def check_max_drawdown(self) -> bool:
        """检查是否超过最大回撤"""
        if self.initial_balance is None or self.current_balance is None:
            return False
        
        drawdown = (self.initial_balance - self.current_balance) / self.initial_balance
        return drawdown >= MAX_DRAWDOWN
    
    def check_trading_pause(self) -> bool:
        """检查是否在交易暂停期"""
        if self.pause_until is None:
            return False
        
        if datetime.now() < self.pause_until:
            return True
        
        # 暂停期已过，重置
        self.pause_until = None
        return False
    
    def check_hourly_limit(self) -> bool:
        """检查是否超过每小时交易限制"""
        now = datetime.now()
        # 清理超过1小时的记录
        while self.hourly_trades and (now - self.hourly_trades[0]) > timedelta(hours=1):
            self.hourly_trades.popleft()
        
        return len(self.hourly_trades) >= MAX_TRADES_PER_HOUR
    
    def record_trade(self, direction: str, entry_price: float, exit_price: float, pnl: float):
        """记录交易"""
        trade_time = datetime.now()
        self.trade_history.append({
            "time": trade_time,
            "direction": direction,
            "entry": entry_price,
            "exit": exit_price,
            "pnl": pnl
        })
        self.hourly_trades.append(trade_time)
        
        # 更新连续亏损计数
        if pnl < 0:
            self.consecutive_losses += 1
            if self.consecutive_losses >= MAX_CONSECUTIVE_LOSSES:
                self.pause_until = datetime.now() + timedelta(hours=TRADING_PAUSE_HOURS)
        else:
            self.consecutive_losses = 0
    
    def can_trade(self) -> Tuple[bool, Optional[str]]:
        """
        检查是否可以交易
        
        Returns:
            (是否可以交易, 原因)
        """
        if self.check_trading_pause():
            return False, "交易暂停中（连续亏损3次）"
        
        if self.check_max_drawdown():
            return False, "超过最大回撤限制"
        
        if self.check_hourly_limit():
            return False, "超过每小时交易限制"
        
        return True, None
