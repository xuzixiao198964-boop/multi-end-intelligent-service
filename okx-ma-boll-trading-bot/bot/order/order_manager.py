"""
订单管理模块
"""
from typing import Dict, Optional
from datetime import datetime
from bot.data.okx_api import OKXAPI
from bot.risk.risk_manager import RiskManager
from bot.strategy.tp_sl import TP_SL_Calculator
from bot.config.config import TRADING_CONFIG


class OrderManager:
    """订单管理器"""
    
    def __init__(self, okx_api: OKXAPI, risk_manager: RiskManager):
        """
        初始化订单管理器
        
        Args:
            okx_api: OKX API实例
            risk_manager: 风险管理器实例
        """
        self.okx_api = okx_api
        self.risk_manager = risk_manager
        self.tp_sl_calculator = TP_SL_Calculator()
    
    def execute_trade(self, entry_info: Dict, indicators_data: Dict[str, Dict]) -> Dict:
        """
        执行交易
        
        Args:
            entry_info: 入场信息
            indicators_data: 各周期的指标数据
            
        Returns:
            交易结果
        """
        side = entry_info['side']
        entry_price = entry_info['entry_price']
        
        # 检查是否已有同方向持仓
        if self.risk_manager.has_existing_position(side):
            return {
                'success': False,
                'reason': f'已有{side}方向持仓',
            }
        
        # 计算止损止盈
        stop_loss = self.tp_sl_calculator.calculate_stop_loss(
            entry_info, 
            indicators_data,
            use_structure=TRADING_CONFIG['use_structure_stop']
        )
        take_profits = self.tp_sl_calculator.calculate_take_profit(
            entry_info,
            indicators_data
        )
        
        # 获取账户余额
        account_balance = self.risk_manager.get_account_balance()
        
        if account_balance <= 0:
            return {
                'success': False,
                'reason': '账户余额不足',
            }
        
        # 计算仓位大小
        position_size = self.risk_manager.calculate_position_size(
            entry_price,
            stop_loss,
            account_balance
        )
        
        if position_size <= 0:
            return {
                'success': False,
                'reason': '仓位计算错误',
            }
        
        # 设置杠杆
        self.okx_api.set_leverage(TRADING_CONFIG['max_leverage'])
        
        # 下单
        order_side = 'buy' if side == 'long' else 'sell'
        order = self.okx_api.place_order(
            side=order_side,
            amount=position_size,
            order_type='market'
        )
        
        if not order or 'id' not in order:
            return {
                'success': False,
                'reason': '下单失败',
            }
        
        # 设置止损（OKX支持止损单）
        # 注意：实际实现可能需要根据OKX API调整
        try:
            self.okx_api.set_stop_loss(
                position_id=order.get('id', ''),
                stop_price=stop_loss,
                side=order_side
            )
        except Exception as e:
            print(f"设置止损失败: {e}，需要手动管理")
        
        # 记录交易
        trade_record = {
            'order_id': order.get('id', ''),
            'side': side,
            'entry_price': entry_price,
            'position_size': position_size,
            'stop_loss': stop_loss,
            'take_profits': take_profits,
            'entry_time': datetime.now(),
            'trigger_timeframe': entry_info.get('trigger_timeframe'),
            'reason': entry_info.get('reason'),
            'status': 'open',
        }
        
        return {
            'success': True,
            'trade': trade_record,
        }
    
    def close_position(self, position_id: str, side: str) -> bool:
        """
        平仓
        
        Args:
            position_id: 持仓ID
            side: 'long' 或 'short'
            
        Returns:
            是否成功
        """
        try:
            # 平仓方向相反
            close_side = 'sell' if side == 'long' else 'buy'
            
            # 获取持仓信息
            positions = self.okx_api.get_positions()
            for pos in positions:
                if pos.get('id') == position_id:
                    amount = float(pos.get('contracts', 0))
                    if amount > 0:
                        order = self.okx_api.place_order(
                            side=close_side,
                            amount=amount,
                            order_type='market'
                        )
                        return order is not None and 'id' in order
            return False
        except Exception as e:
            print(f"平仓失败: {e}")
            return False
