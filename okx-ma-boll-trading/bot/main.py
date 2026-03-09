#!/usr/bin/env python3
"""
OKX 多周期 MA + BOLL 自动交易系统
主程序
"""

import time
from datetime import datetime
from typing import Dict

from bot.config.settings import Settings
from bot.data.okx_client import OKXClient
from bot.indicator.calculator import IndicatorCalculator
from bot.strategy.trend_analyzer import TrendAnalyzer
from bot.strategy.entry_strategy import EntryStrategy
from bot.risk.risk_controller import RiskController
from bot.order.order_manager import OrderManager
from bot.utils.logger import Logger


class TradingBot:
    """交易机器人主类"""
    
    def __init__(self):
        self.settings = Settings
        self.okx_client = OKXClient()
        self.risk_controller = RiskController()
        self.order_manager = OrderManager(self.okx_client)
        self.logger = Logger()
        
        self.symbol = Settings.TRADING_SYMBOL
        self.timeframe_data: Dict[str, Dict] = {}
        
        self.logger.log_info("=" * 50)
        self.logger.log_info("OKX MA + BOLL 交易系统启动")
        self.logger.log_info(f"交易对: {self.symbol}")
        self.logger.log_info("=" * 50)
    
    def fetch_all_timeframes(self) -> bool:
        """获取所有周期的K线数据"""
        try:
            for timeframe in Settings.TIMEFRAMES:
                df = self.okx_client.get_candles(self.symbol, timeframe, limit=200)
                
                if df.empty:
                    self.logger.log_warning(f"获取 {timeframe} K线数据失败")
                    continue
                
                # 计算指标
                df_with_indicators = IndicatorCalculator.calculate_all_indicators(df)
                
                # 获取最新指标值
                indicators = IndicatorCalculator.get_latest_indicators(df_with_indicators)
                
                if indicators:
                    self.timeframe_data[timeframe] = indicators
            
            return len(self.timeframe_data) > 0
            
        except Exception as e:
            self.logger.log_error("获取K线数据失败", e)
            return False
    
    def analyze_trend(self) -> str:
        """分析大周期趋势"""
        try:
            # 获取大周期数据
            trend_data = {}
            for tf in Settings.TREND_TIMEFRAMES:
                if tf in self.timeframe_data:
                    trend_data[tf] = self.timeframe_data[tf]
            
            if not trend_data:
                return 'RANGE'
            
            trend = TrendAnalyzer.get_trend_from_timeframes(trend_data)
            return trend
            
        except Exception as e:
            self.logger.log_error("趋势分析失败", e)
            return 'RANGE'
    
    def check_entry_signals(self, trend: str) -> Dict:
        """检查入场信号"""
        signals = {}
        
        for timeframe in Settings.ENTRY_TIMEFRAMES:
            if timeframe not in self.timeframe_data:
                continue
            
            indicators = self.timeframe_data[timeframe]
            signal = EntryStrategy.get_entry_signal(indicators, trend)
            
            if signal != 'NONE':
                signals[timeframe] = {
                    'signal': signal,
                    'indicators': indicators,
                }
                self.logger.log_signal(timeframe, signal, trend, indicators)
        
        return signals
    
    def execute_trade(self, signal_info: Dict, trend: str) -> bool:
        """执行交易"""
        try:
            # 检查是否可以交易
            can_trade, reason = self.risk_controller.can_trade()
            if not can_trade:
                self.logger.log_warning(f"无法交易: {reason}")
                return False
            
            # 获取账户余额
            balance_info = self.okx_client.get_balance()
            account_balance = balance_info.get('total', 0)
            
            if account_balance == 0:
                self.logger.log_warning("账户余额为0")
                return False
            
            # 检查回撤
            can_trade_dd, dd_reason = self.risk_controller.check_drawdown(account_balance)
            if not can_trade_dd:
                self.logger.log_error(f"回撤检查失败: {dd_reason}")
                return False
            
            # 获取当前持仓
            positions = self.okx_client.get_positions(self.symbol)
            
            signal = signal_info['signal']
            indicators = signal_info['indicators']
            
            # 检查是否已有同方向持仓
            if self.risk_controller.has_position_in_direction(positions, signal):
                self.logger.log_info(f"已有{signal}方向持仓，跳过")
                return False
            
            # 执行订单
            if signal == 'LONG':
                result = self.order_manager.execute_long_order(
                    self.symbol, indicators, account_balance
                )
            else:  # SHORT
                result = self.order_manager.execute_short_order(
                    self.symbol, indicators, account_balance
                )
            
            if result.get('success'):
                # 记录开仓
                self.logger.log_open_position(
                    self.symbol,
                    signal,
                    result['entry_price'],
                    result['stop_loss'],
                    result['take_profit'],
                    result['position_size']
                )
                
                # 记录交易（初始pnl为0，后续更新）
                self.risk_controller.record_trade({
                    'side': signal,
                    'entry_price': result['entry_price'],
                    'pnl': 0,
                })
                
                return True
            else:
                self.logger.log_error(f"下单失败: {result.get('message', '未知错误')}")
                return False
                
        except Exception as e:
            self.logger.log_error("执行交易失败", e)
            return False
    
    def monitor_positions(self):
        """监控持仓"""
        try:
            positions = self.okx_client.get_positions(self.symbol)
            
            for pos in positions:
                # 这里可以添加持仓监控逻辑
                # 例如：检查是否触发止盈止损、追踪止损等
                pass
                
        except Exception as e:
            self.logger.log_error("监控持仓失败", e)
    
    def run_once(self):
        """执行一次交易循环"""
        try:
            # 1. 获取K线数据
            if not self.fetch_all_timeframes():
                self.logger.log_warning("获取K线数据失败，跳过本次循环")
                return
            
            # 2. 判断大周期趋势
            trend = self.analyze_trend()
            self.logger.log_info(f"当前趋势: {trend}")
            
            # 3. 检查入场条件
            signals = self.check_entry_signals(trend)
            
            # 4. 执行交易
            if signals:
                # 选择优先级最高的时间周期（4H > 1H > 30m > 15m > 5m）
                for tf in Settings.ENTRY_TIMEFRAMES:
                    if tf in signals:
                        signal_info = signals[tf]
                        if self.execute_trade(signal_info, trend):
                            break  # 成功执行一笔交易后停止
            
            # 5. 监控持仓
            self.monitor_positions()
            
            # 6. 记录账户余额
            balance_info = self.okx_client.get_balance()
            self.logger.log_balance(balance_info.get('total', 0))
            
        except Exception as e:
            self.logger.log_error("交易循环执行失败", e)
    
    def run(self):
        """主循环"""
        self.logger.log_info("开始运行交易循环...")
        
        while True:
            try:
                current_time = datetime.now()
                self.logger.log_info(f"\n执行时间: {current_time.strftime('%Y-%m-%d %H:%M:%S')}")
                
                self.run_once()
                
                # 等待1分钟
                time.sleep(60)
                
            except KeyboardInterrupt:
                self.logger.log_info("收到停止信号，退出程序")
                break
            except Exception as e:
                self.logger.log_error("主循环异常", e)
                time.sleep(60)


def main():
    """主函数"""
    bot = TradingBot()
    bot.run()


if __name__ == '__main__':
    main()
