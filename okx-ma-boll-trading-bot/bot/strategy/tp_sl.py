"""
止损止盈计算模块
"""
from typing import Dict, Optional
from bot.config.config import TRADING_CONFIG
from bot.indicator.indicators import Indicators


class TP_SL_Calculator:
    """止损止盈计算器"""
    
    @staticmethod
    def calculate_stop_loss(entry_info: Dict, indicators_data: Dict[str, Dict], 
                          use_structure: bool = True) -> float:
        """
        计算止损价格
        
        Args:
            entry_info: 入场信息
            indicators_data: 各周期的指标数据
            use_structure: 是否使用结构止损
            
        Returns:
            止损价格
        """
        side = entry_info['side']
        entry_price = entry_info['entry_price']
        trigger_timeframe = entry_info.get('trigger_timeframe', '1H')
        
        # 默认止损（1%）
        default_sl_pct = TRADING_CONFIG['default_stop_loss_pct']
        
        if side == 'long':
            default_sl = entry_price * (1 - default_sl_pct)
        else:
            default_sl = entry_price * (1 + default_sl_pct)
        
        # 如果使用结构止损
        if use_structure and trigger_timeframe in indicators_data:
            data = indicators_data[trigger_timeframe]
            if 'df' in data:
                df = data['df']
                structure_levels = Indicators.get_structure_levels(df)
                
                if side == 'long':
                    # 做多止损：结构低点
                    structure_sl = structure_levels['low']
                    # 选择更接近的止损（更保守）
                    sl = max(default_sl, structure_sl)
                else:
                    # 做空止损：结构高点
                    structure_sl = structure_levels['high']
                    # 选择更接近的止损（更保守）
                    sl = min(default_sl, structure_sl)
                
                return sl
        
        return default_sl
    
    @staticmethod
    def calculate_take_profit(entry_info: Dict, indicators_data: Dict[str, Dict]) -> Dict[str, float]:
        """
        计算止盈价格
        
        Args:
            entry_info: 入场信息
            indicators_data: 各周期的指标数据
            
        Returns:
            {'tp1': 价格, 'tp2': 价格, 'tp3': 价格}
        """
        side = entry_info['side']
        entry_price = entry_info['entry_price']
        trigger_timeframe = entry_info.get('trigger_timeframe', '1H')
        
        # 获取触发周期的指标
        if trigger_timeframe not in indicators_data:
            # 使用默认止盈
            if side == 'long':
                return {
                    'tp1': entry_price * 1.02,
                    'tp2': entry_price * 1.04,
                    'tp3': entry_price * 1.06,
                }
            else:
                return {
                    'tp1': entry_price * 0.98,
                    'tp2': entry_price * 0.96,
                    'tp3': entry_price * 0.94,
                }
        
        data = indicators_data[trigger_timeframe]
        ma5 = data.get('ma5')
        ma10 = data.get('ma10')
        ma20 = data.get('ma20')
        boll_middle = data.get('boll_middle')
        boll_upper = data.get('boll_upper')
        
        tps = {}
        
        if side == 'long':
            # 做多止盈
            if ma5 is not None:
                tps['tp1'] = ma5
            else:
                tps['tp1'] = entry_price * 1.02
            
            if ma10 is not None:
                tps['tp2'] = ma10
            else:
                tps['tp2'] = entry_price * 1.04
            
            if ma20 is not None:
                tps['tp3'] = ma20
            elif boll_middle is not None:
                tps['tp3'] = boll_middle
            else:
                tps['tp3'] = entry_price * 1.06
            
            # 确保止盈价格递增
            if tps['tp1'] >= tps['tp2']:
                tps['tp2'] = tps['tp1'] * 1.02
            if tps['tp2'] >= tps['tp3']:
                tps['tp3'] = tps['tp2'] * 1.02
        else:
            # 做空止盈
            if ma5 is not None:
                tps['tp1'] = ma5
            else:
                tps['tp1'] = entry_price * 0.98
            
            if ma10 is not None:
                tps['tp2'] = ma10
            else:
                tps['tp2'] = entry_price * 0.96
            
            if ma20 is not None:
                tps['tp3'] = ma20
            elif boll_middle is not None:
                tps['tp3'] = boll_middle
            else:
                tps['tp3'] = entry_price * 0.94
            
            # 确保止盈价格递减
            if tps['tp1'] <= tps['tp2']:
                tps['tp2'] = tps['tp1'] * 0.98
            if tps['tp2'] <= tps['tp3']:
                tps['tp3'] = tps['tp2'] * 0.98
        
        return tps
