from typing import Dict, Optional, List
from bot.data.okx_client import OKXClient
from bot.risk.position_manager import PositionManager
from bot.strategy.entry_strategy import EntryStrategy


class OrderManager:
    """订单管理器"""
    
    def __init__(self, okx_client: OKXClient):
        self.okx_client = okx_client
    
    def execute_long_order(self, symbol: str, indicators: Dict, 
                          account_balance: float) -> Dict:
        """
        执行做多订单
        
        Args:
            symbol: 交易对
            indicators: 指标字典
            account_balance: 账户余额
            
        Returns:
            订单结果
        """
        entry_price = indicators.get('price', 0)
        if entry_price == 0:
            return {'success': False, 'message': '无效的入场价格'}
        
        # 计算止损
        stop_loss = EntryStrategy.calculate_stop_loss(entry_price, 'LONG')
        
        # 计算仓位
        position_size = PositionManager.calculate_position_size(
            account_balance, entry_price, stop_loss, 'LONG'
        )
        
        if position_size == 0:
            return {'success': False, 'message': '仓位计算失败'}
        
        # 计算止盈
        take_profits = EntryStrategy.calculate_take_profits(indicators, 'LONG')
        take_profit = take_profits[0] if take_profits else entry_price * 1.02
        
        # 下单
        order = self.okx_client.place_order(
            symbol=symbol,
            side='buy',
            amount=position_size,
            order_type='market',
            stop_loss=stop_loss,
            take_profit=take_profit
        )
        
        if order:
            return {
                'success': True,
                'order': order,
                'entry_price': entry_price,
                'stop_loss': stop_loss,
                'take_profit': take_profit,
                'position_size': position_size,
            }
        
        return {'success': False, 'message': '下单失败'}
    
    def execute_short_order(self, symbol: str, indicators: Dict, 
                           account_balance: float) -> Dict:
        """
        执行做空订单
        
        Args:
            symbol: 交易对
            indicators: 指标字典
            account_balance: 账户余额
            
        Returns:
            订单结果
        """
        entry_price = indicators.get('price', 0)
        if entry_price == 0:
            return {'success': False, 'message': '无效的入场价格'}
        
        # 计算止损
        stop_loss = EntryStrategy.calculate_stop_loss(entry_price, 'SHORT')
        
        # 计算仓位
        position_size = PositionManager.calculate_position_size(
            account_balance, entry_price, stop_loss, 'SHORT'
        )
        
        if position_size == 0:
            return {'success': False, 'message': '仓位计算失败'}
        
        # 计算止盈
        take_profits = EntryStrategy.calculate_take_profits(indicators, 'SHORT')
        take_profit = take_profits[0] if take_profits else entry_price * 0.98
        
        # 下单
        order = self.okx_client.place_order(
            symbol=symbol,
            side='sell',
            amount=position_size,
            order_type='market',
            stop_loss=stop_loss,
            take_profit=take_profit
        )
        
        if order:
            return {
                'success': True,
                'order': order,
                'entry_price': entry_price,
                'stop_loss': stop_loss,
                'take_profit': take_profit,
                'position_size': position_size,
            }
        
        return {'success': False, 'message': '下单失败'}
