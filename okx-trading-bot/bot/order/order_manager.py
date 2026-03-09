"""
订单管理模块
"""
from typing import Dict, List, Optional
from bot.data.okx_client import OKXClient
from bot.risk.risk_manager import RiskManager

class OrderManager:
    """订单管理器"""
    
    def __init__(self, client: OKXClient, risk_manager: RiskManager):
        """
        初始化订单管理器
        
        Args:
            client: OKX客户端
            risk_manager: 风险管理器
        """
        self.client = client
        self.risk_manager = risk_manager
        self.current_positions: Dict[str, Dict] = {}
    
    def has_position(self, inst_id: str, side: Optional[str] = None) -> bool:
        """
        检查是否有持仓
        
        Args:
            inst_id: 交易对
            side: 方向 'long' 或 'short'，None表示任意方向
            
        Returns:
            是否有持仓
        """
        positions = self.client.get_positions(inst_id)
        if not positions:
            return False
        
        if side is None:
            return len(positions) > 0
        
        for pos in positions:
            if pos.get('side', '').lower() == side.lower():
                return True
        
        return False
    
    def open_position(self, inst_id: str, side: str, entry_price: float,
                     balance: float, entry_data: Dict) -> Optional[Dict]:
        """
        开仓
        
        Args:
            inst_id: 交易对
            side: 方向 'long' 或 'short'
            entry_price: 入场价格
            balance: 账户余额
            entry_data: 入场时的指标数据
            
        Returns:
            订单信息
        """
        # 检查是否已有同方向持仓
        if self.has_position(inst_id, side):
            return None
        
        # 计算止损
        stop_loss = self.risk_manager.calculate_stop_loss(entry_price, side)
        
        # 计算仓位
        position_size = self.risk_manager.calculate_position_size(
            balance, entry_price, stop_loss
        )
        
        if position_size <= 0:
            return None
        
        # 计算止盈
        tp_levels = self.risk_manager.calculate_take_profit_levels(
            entry_price, side, entry_data
        )
        
        # 下单
        order_side = 'buy' if side.lower() == 'long' else 'sell'
        order = self.client.place_order(
            inst_id=inst_id,
            side=order_side,
            amount=position_size,
            order_type='market',
            stop_loss=stop_loss
        )
        
        if order:
            # 记录交易
            self.risk_manager.record_trade({
                'inst_id': inst_id,
                'side': side,
                'entry_price': entry_price,
                'position_size': position_size,
                'stop_loss': stop_loss,
                'take_profit_levels': tp_levels,
                'order': order
            })
            
            self.current_positions[inst_id] = {
                'side': side,
                'entry_price': entry_price,
                'stop_loss': stop_loss,
                'tp_levels': tp_levels
            }
        
        return order
    
    def close_position(self, inst_id: str) -> Optional[Dict]:
        """
        平仓
        
        Args:
            inst_id: 交易对
            
        Returns:
            订单信息
        """
        return self.client.close_position(inst_id)
    
    def check_stop_loss_take_profit(self, inst_id: str, current_price: float) -> bool:
        """
        检查止损止盈（由交易所自动执行，这里只是记录）
        
        Args:
            inst_id: 交易对
            current_price: 当前价格
            
        Returns:
            是否触发止损止盈
        """
        if inst_id not in self.current_positions:
            return False
        
        pos = self.current_positions[inst_id]
        side = pos['side']
        entry_price = pos['entry_price']
        stop_loss = pos['stop_loss']
        tp_levels = pos.get('tp_levels', [])
        
        # 检查止损
        if side.lower() == 'long':
            if current_price <= stop_loss:
                # 触发止损
                self.risk_manager.record_loss()
                del self.current_positions[inst_id]
                return True
        else:
            if current_price >= stop_loss:
                # 触发止损
                self.risk_manager.record_loss()
                del self.current_positions[inst_id]
                return True
        
        # 检查止盈
        for tp in tp_levels:
            if side.lower() == 'long':
                if current_price >= tp:
                    # 触发止盈
                    self.risk_manager.record_profit()
                    del self.current_positions[inst_id]
                    return True
            else:
                if current_price <= tp:
                    # 触发止盈
                    self.risk_manager.record_profit()
                    del self.current_positions[inst_id]
                    return True
        
        return False
