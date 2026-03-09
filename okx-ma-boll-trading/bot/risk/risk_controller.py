from typing import Dict, List, Optional, Tuple
from datetime import datetime, timedelta
from collections import deque
from bot.config.settings import Settings


class RiskController:
    """风控管理器"""
    
    def __init__(self):
        self.consecutive_losses = 0
        self.trading_paused_until: Optional[datetime] = None
        self.trade_history: deque = deque(maxlen=100)
        self.hourly_trades: Dict[str, int] = {}  # {hour: count}
        self.initial_balance = Settings.ACCOUNT_BALANCE
        self.peak_balance = Settings.ACCOUNT_BALANCE
    
    def can_trade(self) -> Tuple[bool, str]:
        """
        检查是否可以交易
        
        Returns:
            (是否可以交易, 原因)
        """
        # 检查是否在暂停期
        if self.trading_paused_until:
            if datetime.now() < self.trading_paused_until:
                remaining = self.trading_paused_until - datetime.now()
                return False, f"交易暂停中，剩余时间: {remaining}"
            else:
                self.trading_paused_until = None
                self.consecutive_losses = 0
        
        # 检查连续亏损
        if self.consecutive_losses >= Settings.MAX_CONSECUTIVE_LOSSES:
            if not self.trading_paused_until:
                self.trading_paused_until = datetime.now() + timedelta(
                    hours=Settings.TRADING_PAUSE_HOURS
                )
                return False, f"连续亏损{self.consecutive_losses}次，暂停交易{Settings.TRADING_PAUSE_HOURS}小时"
        
        # 检查每小时交易次数
        current_hour = datetime.now().strftime('%Y-%m-%d %H:00:00')
        if current_hour in self.hourly_trades:
            if self.hourly_trades[current_hour] >= Settings.MAX_TRADES_PER_HOUR:
                return False, f"本小时已交易{self.hourly_trades[current_hour]}次，达到上限"
        
        return True, "可以交易"
    
    def check_drawdown(self, current_balance: float) -> Tuple[bool, str]:
        """
        检查最大回撤
        
        Args:
            current_balance: 当前账户余额
            
        Returns:
            (是否超过回撤, 原因)
        """
        if current_balance > self.peak_balance:
            self.peak_balance = current_balance
        
        drawdown = (self.peak_balance - current_balance) / self.peak_balance
        
        if drawdown >= Settings.MAX_DRAWDOWN:
            return False, f"最大回撤{drawdown*100:.2f}%超过限制{Settings.MAX_DRAWDOWN*100:.2f}%"
        
        return True, "回撤正常"
    
    def record_trade(self, trade_result: Dict):
        """
        记录交易结果
        
        Args:
            trade_result: 交易结果字典，包含 'pnl', 'side', 'timestamp' 等
        """
        timestamp = datetime.now()
        current_hour = timestamp.strftime('%Y-%m-%d %H:00:00')
        
        # 更新每小时交易次数
        if current_hour not in self.hourly_trades:
            self.hourly_trades[current_hour] = 0
        self.hourly_trades[current_hour] += 1
        
        # 清理过期的每小时记录（保留最近24小时）
        cutoff_time = timestamp - timedelta(hours=24)
        cutoff_hour = cutoff_time.strftime('%Y-%m-%d %H:00:00')
        self.hourly_trades = {
            hour: count for hour, count in self.hourly_trades.items()
            if hour >= cutoff_hour
        }
        
        # 记录交易历史
        trade_result['timestamp'] = timestamp
        self.trade_history.append(trade_result)
        
        # 更新连续亏损计数
        pnl = trade_result.get('pnl', 0)
        if pnl < 0:
            self.consecutive_losses += 1
        else:
            self.consecutive_losses = 0
    
    def has_position_in_direction(self, positions: List[Dict], side: str) -> bool:
        """
        检查是否已有同方向持仓
        
        Args:
            positions: 持仓列表
            side: 'LONG' 或 'SHORT'
            
        Returns:
            是否已有同方向持仓
        """
        for pos in positions:
            if pos['side'].upper() == side.upper():
                return True
        return False
