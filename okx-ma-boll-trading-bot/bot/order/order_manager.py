"""
订单管理模块
"""
from typing import Dict, Optional, List
import logging

logger = logging.getLogger(__name__)


class OrderManager:
    """订单管理器"""
    
    def __init__(self, okx_client, config):
        self.client = okx_client
        self.config = config
        self.open_positions = {}  # {inst_id: position_info}
    
    def check_existing_position(self, inst_id: str, side: str) -> bool:
        """
        检查是否已有同方向持仓
        
        Args:
            inst_id: 交易对
            side: buy/sell
        
        Returns:
            是否已有同方向持仓
        """
        positions = self.client.get_positions(inst_id)
        
        for pos in positions:
            if pos.get('pos') and float(pos.get('pos', 0)) != 0:
                pos_side = pos.get('posSide', '')
                # 做多: posSide = 'long' or 'net' with pos > 0
                # 做空: posSide = 'short' or 'net' with pos < 0
                pos_size = float(pos.get('pos', 0))
                
                if side == "buy":
                    if pos_side == "long" or (pos_side == "net" and pos_size > 0):
                        return True
                elif side == "sell":
                    if pos_side == "short" or (pos_side == "net" and pos_size < 0):
                        return True
        
        return False
    
    def place_order(self, inst_id: str, side: str, size: float, entry_price: float,
                   stop_loss: float, take_profit_levels: Dict[str, float]) -> Optional[Dict]:
        """
        下单
        
        Args:
            inst_id: 交易对
            side: buy/sell
            size: 仓位大小
            entry_price: 入场价格（市价单可忽略）
            stop_loss: 止损价格
            take_profit_levels: 止盈水平字典
        
        Returns:
            订单信息或None
        """
        try:
            # 检查是否已有同方向持仓
            if not self.config.allow_same_direction:
                if self.check_existing_position(inst_id, side):
                    logger.warning(f"Existing {side} position found, skipping order")
                    return None
            
            # 格式化数量
            sz = str(abs(size))
            
            # 设置止损止盈
            sl_trigger_px = str(stop_loss)
            sl_ord_px = str(stop_loss)
            
            # 取第一个止盈水平作为主要止盈
            tp_trigger_px = None
            tp_ord_px = None
            if take_profit_levels:
                first_tp = list(take_profit_levels.values())[0]
                tp_trigger_px = str(first_tp)
                tp_ord_px = str(first_tp)
            
            # 下单
            result = self.client.place_order(
                inst_id=inst_id,
                side=side,
                sz=sz,
                ord_type="market",  # 市价单
                leverage=str(self.config.max_leverage),
                sl_trigger_px=sl_trigger_px,
                sl_ord_px=sl_ord_px,
                tp_trigger_px=tp_trigger_px,
                tp_ord_px=tp_ord_px
            )
            
            logger.info(f"Order placed: {side} {sz} {inst_id} at market")
            return result
            
        except Exception as e:
            logger.error(f"Failed to place order: {e}")
            return None
    
    def get_open_positions(self, inst_id: Optional[str] = None) -> List[Dict]:
        """
        获取持仓信息
        
        Args:
            inst_id: 交易对（可选）
        
        Returns:
            持仓列表
        """
        return self.client.get_positions(inst_id)
