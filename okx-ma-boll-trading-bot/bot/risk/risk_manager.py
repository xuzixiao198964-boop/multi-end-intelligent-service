"""
资金管理和风控模块
"""
from typing import Dict, List, Optional
from datetime import datetime, timedelta
from bot.config.config import TRADING_CONFIG
from bot.data.okx_api import OKXAPI


class RiskManager:
    """风险管理器"""
    
    def __init__(self, okx_api: OKXAPI):
        """
        初始化风险管理器
        
        Args:
            okx_api: OKX API实例
        """
        self.okx_api = okx_api
        self.risk_per_trade = TRADING_CONFIG['risk_per_trade']
        self.max_drawdown = TRADING_CONFIG['max_drawdown']
        self.max_trades_per_hour = TRADING_CONFIG['max_trades_per_hour']
        
        # 交易记录
        self.trade_history: List[Dict] = []
        self.hourly_trades: Dict[str, int] = {}  # {hour: count}
        self.consecutive_losses = 0
        self.pause_until: Optional[datetime] = None
        
        # 账户初始余额（用于计算回撤）
        self.initial_balance: Optional[float] = None
        self.peak_balance: Optional[float] = None
    
    def calculate_position_size(self, entry_price: float, stop_loss: float, 
                               account_balance: float) -> float:
        """
        计算仓位大小
        
        Args:
            entry_price: 入场价格
            stop_loss: 止损价格
            account_balance: 账户余额
            
        Returns:
            仓位大小（合约数量）
        """
        # 计算止损距离
        stop_distance = abs(entry_price - stop_loss) / entry_price
        
        if stop_distance == 0:
            return 0
        
        # 计算风险金额
        risk_amount = account_balance * self.risk_per_trade
        
        # 计算仓位大小
        position_size = risk_amount / stop_distance / entry_price
        
        return position_size
    
    def check_trade_limit(self) -> bool:
        """
        检查交易限制
        
        Returns:
            是否允许交易
        """
        # 检查是否在暂停期
        if self.pause_until and datetime.now() < self.pause_until:
            return False
        
        # 检查每小时交易次数
        current_hour = datetime.now().strftime('%Y-%m-%d %H:00:00')
        current_count = self.hourly_trades.get(current_hour, 0)
        
        if current_count >= self.max_trades_per_hour:
            return False
        
        return True
    
    def check_drawdown(self, current_balance: float) -> bool:
        """
        检查最大回撤
        
        Args:
            current_balance: 当前账户余额
            
        Returns:
            是否超过最大回撤
        """
        if self.initial_balance is None:
            self.initial_balance = current_balance
            self.peak_balance = current_balance
            return True
        
        # 更新峰值余额
        if current_balance > self.peak_balance:
            self.peak_balance = current_balance
        
        # 计算回撤
        drawdown = (self.peak_balance - current_balance) / self.peak_balance
        
        if drawdown >= self.max_drawdown:
            return False
        
        return True
    
    def record_trade(self, trade_info: Dict):
        """
        记录交易
        
        Args:
            trade_info: 交易信息
        """
        self.trade_history.append(trade_info)
        
        # 记录每小时交易次数
        current_hour = datetime.now().strftime('%Y-%m-%d %H:00:00')
        self.hourly_trades[current_hour] = self.hourly_trades.get(current_hour, 0) + 1
        
        # 检查连续亏损
        if trade_info.get('result') == 'loss':
            self.consecutive_losses += 1
            
            # 连续亏损3次，暂停12小时
            if self.consecutive_losses >= 3:
                self.pause_until = datetime.now() + timedelta(hours=12)
                print(f"连续亏损{self.consecutive_losses}次，暂停交易12小时")
        else:
            self.consecutive_losses = 0
    
    def has_existing_position(self, side: str) -> bool:
        """
        检查是否已有同方向持仓
        
        Args:
            side: 'long' 或 'short'
            
        Returns:
            是否已有持仓
        """
        positions = self.okx_api.get_positions()
        
        for pos in positions:
            pos_side = pos.get('side', '').lower()
            if pos_side == side:
                return True
        
        return False
    
    def get_account_balance(self) -> float:
        """
        获取账户余额
        
        Returns:
            账户余额（USDT）
        """
        try:
            balance = self.okx_api.get_balance()
            if 'USDT' in balance.get('total', {}):
                return float(balance['total']['USDT'])
            return 0.0
        except Exception as e:
            print(f"获取账户余额失败: {e}")
            return 0.0
