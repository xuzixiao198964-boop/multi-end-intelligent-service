from typing import Dict, Optional
from bot.config.settings import Settings


class PositionManager:
    """仓位管理器"""
    
    @staticmethod
    def calculate_position_size(account_balance: float, entry_price: float, 
                               stop_loss_price: float, side: str) -> float:
        """
        计算仓位大小
        
        Args:
            account_balance: 账户余额
            entry_price: 入场价格
            stop_loss_price: 止损价格
            side: 'LONG' 或 'SHORT'
            
        Returns:
            仓位大小（合约数量）
        """
        # 计算止损距离
        if side == 'LONG':
            stop_distance = (entry_price - stop_loss_price) / entry_price
        else:  # SHORT
            stop_distance = (stop_loss_price - entry_price) / entry_price
        
        if stop_distance <= 0:
            return 0
        
        # 每笔交易风险：2%
        risk_amount = account_balance * Settings.RISK_PER_TRADE
        
        # 仓位大小 = 风险金额 / 止损距离
        position_value = risk_amount / stop_distance
        
        # 转换为合约数量（假设1个合约 = 1 USDT）
        position_size = position_value / entry_price
        
        # 应用最大杠杆限制
        max_position_value = account_balance * Settings.MAX_LEVERAGE
        max_position_size = max_position_value / entry_price
        
        return min(position_size, max_position_size)
    
    @staticmethod
    def validate_position(account_balance: float, position_size: float, 
                         entry_price: float) -> bool:
        """
        验证仓位是否合理
        
        Args:
            account_balance: 账户余额
            position_size: 仓位大小
            entry_price: 入场价格
            
        Returns:
            是否有效
        """
        position_value = position_size * entry_price
        max_position_value = account_balance * Settings.MAX_LEVERAGE
        
        return position_value <= max_position_value
