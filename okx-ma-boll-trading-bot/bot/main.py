"""
OKX 多周期 MA + BOLL 自动交易系统主程序
"""
import time
import logging
from datetime import datetime
from typing import Optional, Dict

from bot.config import (
    TRADING_PAIR,
    EXECUTION_INTERVAL,
    LEVERAGE
)
from bot.order import OKXClient
from bot.data import DataManager
from bot.strategy import TrendAnalyzer, TrendDirection, EntrySignals
from bot.risk import RiskManager
from bot.logger import setup_logger, log_trade


class TradingBot:
    """交易机器人主类"""
    
    def __init__(self):
        self.okx_client = OKXClient()
        self.data_manager = DataManager(self.okx_client)
        self.trend_analyzer = TrendAnalyzer()
        self.risk_manager = RiskManager()
        self.logger = setup_logger()
        
        self.current_position = None  # 当前持仓信息
        
    def initialize(self):
        """初始化"""
        self.logger.info("=" * 50)
        self.logger.info("OKX 多周期 MA + BOLL 自动交易系统启动")
        self.logger.info("=" * 50)
        
        # 获取初始余额
        try:
            balance_info = self.okx_client.get_balance()
            # 解析余额（需要根据OKX返回格式调整）
            total_equity = float(balance_info.get("details", [{}])[0].get("eq", "0"))
            if total_equity == 0:
                # 尝试其他字段
                total_equity = float(balance_info.get("totalEq", "0"))
            
            self.risk_manager.update_balance(total_equity)
            self.logger.info(f"初始账户余额: {total_equity} USDT")
        except Exception as e:
            self.logger.error(f"获取账户余额失败: {e}")
    
    def check_existing_positions(self):
        """检查现有持仓"""
        try:
            positions = self.okx_client.get_positions(TRADING_PAIR)
            if positions:
                for pos in positions:
                    if float(pos.get("pos", "0")) != 0:
                        self.current_position = {
                            "instId": pos.get("instId"),
                            "posSide": pos.get("posSide"),  # long or short
                            "pos": float(pos.get("pos", "0")),
                            "avgPx": float(pos.get("avgPx", "0")),
                            "upl": float(pos.get("upl", "0")),  # 未实现盈亏
                        }
                        self.logger.info(f"检测到现有持仓: {self.current_position}")
                        return True
        except Exception as e:
            self.logger.error(f"检查持仓失败: {e}")
        
        self.current_position = None
        return False
    
    def execute_trading_cycle(self):
        """执行一个交易周期"""
        try:
            # 1. 获取K线数据
            self.logger.debug("获取K线数据...")
            candles_data = self.data_manager.fetch_all_timeframes()
            
            # 2. 计算指标
            self.logger.debug("计算技术指标...")
            indicator_data = self.data_manager.calculate_all_indicators(candles_data)
            
            # 3. 判断大周期趋势
            trend_timeframe_data = {
                tf: indicator_data[tf]
                for tf in ["1M", "1W", "1D"]
                if tf in indicator_data
            }
            trend = self.trend_analyzer.get_multi_timeframe_trend(trend_timeframe_data)
            self.logger.info(f"当前趋势: {trend.value}")
            
            # 4. 检查现有持仓
            has_position = self.check_existing_positions()
            
            if has_position:
                # 如果有持仓，检查是否需要平仓（这里可以添加平仓逻辑）
                self.logger.debug("已有持仓，跳过开仓检查")
                return
            
            # 5. 检查是否可以交易
            can_trade, reason = self.risk_manager.can_trade()
            if not can_trade:
                self.logger.warning(f"无法交易: {reason}")
                return
            
            # 6. 检查入场条件
            direction, trigger_tf, entry_price = EntrySignals.scan_entry_timeframes(
                indicator_data, trend
            )
            
            if direction and entry_price:
                self.logger.info(f"发现入场信号: {direction} @ {trigger_tf}, 价格: {entry_price}")
                
                # 7. 计算止损止盈
                stop_loss = self.risk_manager.calculate_stop_loss(
                    entry_price, direction
                )
                
                # 获取触发周期的指标数据用于计算止盈
                trigger_indicators = indicator_data.get(trigger_tf, {})
                take_profit_levels = self.risk_manager.calculate_take_profit_levels(
                    trigger_indicators, direction
                )
                
                # 8. 计算仓位
                account_balance = self.risk_manager.current_balance or 1000  # 默认值
                position_size = self.risk_manager.calculate_position_size(
                    entry_price, stop_loss, account_balance
                )
                
                # 转换为合约数量（假设是USDT计价）
                # 需要根据实际合约规格调整
                contract_size = position_size / entry_price
                contract_size_str = f"{contract_size:.4f}"
                
                self.logger.info(f"止损: {stop_loss:.2f}")
                self.logger.info(f"止盈位: {take_profit_levels}")
                self.logger.info(f"仓位大小: {contract_size_str} 张")
                
                # 9. 下单
                try:
                    side = "buy" if direction == "LONG" else "sell"
                    pos_side = "long" if direction == "LONG" else "short"
                    
                    # 使用第一个止盈位作为主要止盈
                    tp_price = list(take_profit_levels.values())[0] if take_profit_levels else None
                    
                    order_result = self.okx_client.place_order(
                        inst_id=TRADING_PAIR,
                        side=side,
                        ord_type="market",
                        sz=contract_size_str,
                        sl_trigger_px=str(stop_loss),
                        sl_ord_px=str(stop_loss),
                        tp_trigger_px=str(tp_price) if tp_price else None,
                        tp_ord_px=str(tp_price) if tp_price else None,
                        td_mode="cross",
                        pos_side=pos_side
                    )
                    
                    self.logger.info(f"下单成功: {order_result}")
                    
                    # 记录交易
                    log_trade(
                        direction=direction,
                        entry=entry_price,
                        stop_loss=stop_loss,
                        take_profit=take_profit_levels,
                        position_size=contract_size_str,
                        trigger_timeframe=trigger_tf
                    )
                    
                except Exception as e:
                    self.logger.error(f"下单失败: {e}")
            else:
                self.logger.debug("未发现入场信号")
                
        except Exception as e:
            self.logger.error(f"执行交易周期失败: {e}", exc_info=True)
    
    def run(self):
        """运行主循环"""
        self.initialize()
        
        self.logger.info(f"开始运行，执行间隔: {EXECUTION_INTERVAL} 秒")
        
        try:
            while True:
                try:
                    self.execute_trading_cycle()
                except KeyboardInterrupt:
                    self.logger.info("收到停止信号，退出程序")
                    break
                except Exception as e:
                    self.logger.error(f"执行周期出错: {e}", exc_info=True)
                
                # 等待下次执行
                time.sleep(EXECUTION_INTERVAL)
                
        except Exception as e:
            self.logger.error(f"程序运行出错: {e}", exc_info=True)


if __name__ == "__main__":
    bot = TradingBot()
    bot.run()
