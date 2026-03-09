"""
风险管理模块
"""
from typing import Dict, Optional, List, Tuple
from datetime import datetime, timedelta
from bot.indicator.indicators import Indicators

class RiskManager:
    """风险管理器"""
    
    def __init__(self, risk_per_trade: float = 0.02, max_drawdown: float = 0.20,
                 max_trades_per_hour: int = 2, max_consecutive_losses: int = 3,
                 pause_hours: int = 12):
        """
        初始化风险管理器
        
        Args:
            risk_per_trade: 每笔交易风险比例
            max_drawdown: 最大回撤
            max_trades_per_hour: 每小时最大交易次数
            max_consecutive_losses: 最大连续亏损次数
            pause_hours: 连续亏损后暂停小时数
        """
        self.risk_per_trade = risk_per_trade
        self.max_drawdown = max_drawdown
        self.max_trades_per_hour = max_trades_per_hour
        self.max_consecutive_losses = max_consecutive_losses
        self.pause_hours = pause_hours
        
        # 交易记录
        self.trade_history: List[Dict] = []
        self.trades_this_hour: List[datetime] = []
        self.consecutive_losses = 0
        self.pause_until: Optional[datetime] = None
        
        # 账户记录
        self.initial_balance: Optional[float] = None
        self.peak_balance: Optional[float] = None
    
    def calculate_position_size(self, balance: float, entry_price: float, 
                               stop_loss_price: float) -> float:
        """
        计算仓位大小
        
        Args:
            balance: 账户余额
            entry_price: 入场价格
            stop_loss_price: 止损价格
            
        Returns:
            仓位大小
        """
        if entry_price == 0 or stop_loss_price == 0:
            return 0
        
        # 计算止损距离
        stop_distance = abs(entry_price - stop_loss_price) / entry_price
        
        if stop_distance == 0:
            return 0
        
        # 计算仓位：风险金额 / 止损距离
        risk_amount = balance * self.risk_per_trade
        position_size = risk_amount / stop_distance
        
        return position_size
    
    def calculate_stop_loss(self, entry_price: float, side: str, 
                           default_stop: float = 0.01) -> float:
        """
        计算止损价格
        
        Args:
            entry_price: 入场价格
            side: 方向 'long' 或 'short'
            default_stop: 默认止损比例
            
        Returns:
            止损价格
        """
        if side.lower() == 'long':
            return entry_price * (1 - default_stop)
        else:
            return entry_price * (1 + default_stop)
    
    def calculate_take_profit_levels(self, entry_price: float, side: str,
                                    data: Dict) -> List[float]:
        """
        计算止盈目标位
        
        Args:
            entry_price: 入场价格
            side: 方向 'long' 或 'short'
            data: 指标数据（包含MA和BOLL）
            
        Returns:
            止盈价格列表
        """
        tp_levels = []
        
        if side.lower() == 'long':
            # 做多：向上看MA5, MA10, MA20, BOLL_MIDDLE, BOLL_UPPER
            for level_name in ['MA5', 'MA10', 'MA20', 'BOLL_MIDDLE', 'BOLL_UPPER']:
                level = data.get(level_name)
                if level and level > entry_price:
                    tp_levels.append(level)
        else:
            # 做空：向下看MA5, MA10, MA20, BOLL_MIDDLE, BOLL_LOWER
            for level_name in ['MA5', 'MA10', 'MA20', 'BOLL_MIDDLE', 'BOLL_LOWER']:
                level = data.get(level_name)
                if level and level < entry_price:
                    tp_levels.append(level)
        
        # 排序去重
        if side.lower() == 'long':
            tp_levels = sorted(set(tp_levels))
        else:
            tp_levels = sorted(set(tp_levels), reverse=True)
        
        return tp_levels[:3]  # 最多3个止盈位
    
    def can_trade(self) -> Tuple[bool, str]:
        """
        检查是否可以交易
        
        Returns:
            (是否可以交易, 原因)
        """
        now = datetime.now()
        
        # 检查暂停状态
        if self.pause_until and now < self.pause_until:
            remaining = (self.pause_until - now).total_seconds() / 3600
            return False, f"系统暂停中，剩余 {remaining:.1f} 小时"
        
        # 检查每小时交易限制
        self.trades_this_hour = [t for t in self.trades_this_hour 
                                if (now - t).total_seconds() < 3600]
        
        if len(self.trades_this_hour) >= self.max_trades_per_hour:
            return False, f"已达到每小时最大交易次数限制 ({self.max_trades_per_hour})"
        
        # 检查最大回撤
        if self.peak_balance and self.initial_balance:
            current_drawdown = (self.peak_balance - self.initial_balance) / self.peak_balance
            if current_drawdown > self.max_drawdown:
                return False, f"超过最大回撤限制 ({self.max_drawdown*100:.1f}%)"
        
        return True, "可以交易"
    
    def record_trade(self, trade_info: Dict):
        """记录交易"""
        now = datetime.now()
        self.trades_this_hour.append(now)
        self.trade_history.append({
            **trade_info,
            'timestamp': now
        })
    
    def record_loss(self):
        """记录亏损"""
        self.consecutive_losses += 1
        if self.consecutive_losses >= self.max_consecutive_losses:
            self.pause_until = datetime.now() + timedelta(hours=self.pause_hours)
            self.consecutive_losses = 0
    
    def record_profit(self):
        """记录盈利"""
        self.consecutive_losses = 0
    
    def update_balance(self, balance: float):
        """更新账户余额"""
        if self.initial_balance is None:
            self.initial_balance = balance
            self.peak_balance = balance
        
        if balance > self.peak_balance:
            self.peak_balance = balance
