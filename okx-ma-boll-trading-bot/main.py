"""
OKX 多周期 MA + BOLL 自动交易系统
主程序
"""
import time
import sys
from datetime import datetime
from typing import Dict
import pandas as pd

from bot.config import OKXConfig, TradingConfig, LogConfig
from bot.data import OKXClient
from bot.indicator import parse_candle_data, calculate_indicators
from bot.strategy import TrendAnalyzer, EntryConditionChecker
from bot.risk import RiskManager
from bot.order import OrderManager
from bot.logger import setup_logger, log_trade


class TradingBot:
    """交易机器人"""
    
    def __init__(self):
        # 加载配置
        self.okx_config = OKXConfig()
        self.trading_config = TradingConfig()
        self.log_config = LogConfig()
        
        # 设置日志
        self.logger = setup_logger(self.log_config)
        self.logger.info("=" * 50)
        self.logger.info("OKX MA + BOLL Trading Bot Started")
        self.logger.info("=" * 50)
        
        # 初始化组件
        self.client = OKXClient(
            self.okx_config.api_key,
            self.okx_config.api_secret,
            self.okx_config.api_passphrase,
            self.okx_config.sandbox
        )
        
        self.trend_analyzer = TrendAnalyzer(self.trading_config.ma_periods)
        self.entry_checker = EntryConditionChecker(
            self.trading_config.price_proximity_threshold
        )
        self.risk_manager = RiskManager(self.trading_config)
        self.order_manager = OrderManager(self.client, self.trading_config)
        
        # 缓存K线数据
        self.candle_cache: Dict[str, pd.DataFrame] = {}
    
    def fetch_all_candles(self) -> Dict[str, pd.DataFrame]:
        """
        获取所有周期的K线数据
        
        Returns:
            {timeframe: DataFrame} 字典
        """
        timeframe_data = {}
        
        for tf in self.trading_config.timeframes:
            try:
                # 获取K线
                candles = self.client.get_candles(
                    self.trading_config.symbol,
                    tf,
                    limit=200
                )
                
                if not candles:
                    self.logger.warning(f"No candles for {tf}")
                    continue
                
                # 解析为DataFrame
                df = parse_candle_data(candles)
                
                if df.empty:
                    continue
                
                # 计算指标
                df = calculate_indicators(
                    df,
                    self.trading_config.ma_periods,
                    self.trading_config.boll_period,
                    self.trading_config.boll_std
                )
                
                timeframe_data[tf] = df
                self.candle_cache[tf] = df
                
            except Exception as e:
                self.logger.error(f"Error fetching candles for {tf}: {e}")
        
        return timeframe_data
    
    def get_account_balance(self) -> float:
        """
        获取账户余额
        
        Returns:
            账户余额（USDT）
        """
        try:
            balance_info = self.client.get_balance()
            if balance_info:
                details = balance_info.get('details', [])
                for detail in details:
                    if detail.get('ccy') == 'USDT':
                        return float(detail.get('availBal', 0))
            return 0.0
        except Exception as e:
            self.logger.error(f"Error getting balance: {e}")
            return 0.0
    
    def execute_strategy(self):
        """执行策略"""
        try:
            # 1. 获取K线
            self.logger.info("Fetching candles...")
            timeframe_data = self.fetch_all_candles()
            
            if not timeframe_data:
                self.logger.warning("No timeframe data available")
                return
            
            # 2. 判断大周期趋势
            self.logger.info("Analyzing trend...")
            trend = self.trend_analyzer.get_trend_from_multiple_timeframes(timeframe_data)
            self.logger.info(f"Trend: {trend}")
            
            # 3. 检查交易限制
            can_trade, reason = self.risk_manager.check_trade_limits()
            if not can_trade:
                self.logger.info(f"Trade limit: {reason}")
                return
            
            # 4. 检查入场条件
            can_entry, side, trigger_tf = self.entry_checker.check_entry_conditions(
                timeframe_data,
                trend,
                self.trading_config.entry_timeframes
            )
            
            if not can_entry:
                self.logger.info("No entry condition met")
                return
            
            self.logger.info(f"Entry condition met: {side} on {trigger_tf}")
            
            # 5. 获取账户余额
            balance = self.get_account_balance()
            if balance <= 0:
                self.logger.warning("Insufficient balance")
                return
            
            # 检查回撤
            can_trade, reason = self.risk_manager.check_drawdown(balance)
            if not can_trade:
                self.logger.error(f"Drawdown limit: {reason}")
                return
            
            # 6. 获取入场价格（使用最新收盘价）
            trigger_df = timeframe_data[trigger_tf]
            entry_price = float(trigger_df.iloc[-1]['close'])
            
            # 7. 计算止损
            stop_loss = self.risk_manager.calculate_stop_loss(entry_price, side)
            
            # 8. 计算仓位
            position_size = self.risk_manager.calculate_position_size(
                balance,
                entry_price,
                stop_loss,
                side
            )
            
            if position_size <= 0:
                self.logger.warning("Invalid position size")
                return
            
            # 9. 计算止盈
            take_profit_levels = self.risk_manager.calculate_take_profit_levels(
                trigger_df,
                side
            )
            
            # 10. 下单
            order_result = self.order_manager.place_order(
                self.trading_config.symbol,
                side,
                position_size,
                entry_price,
                stop_loss,
                take_profit_levels
            )
            
            if order_result:
                # 记录交易
                tp_price = list(take_profit_levels.values())[0] if take_profit_levels else None
                log_trade(
                    self.logger,
                    "OPEN",
                    self.trading_config.symbol,
                    side,
                    entry_price,
                    tp=tp_price,
                    sl=stop_loss,
                    size=position_size
                )
                
                self.risk_manager.record_trade(side, entry_price)
                self.logger.info(f"Order placed successfully: {order_result}")
            else:
                self.logger.warning("Failed to place order")
        
        except Exception as e:
            self.logger.error(f"Error in strategy execution: {e}", exc_info=True)
    
    def run(self):
        """运行机器人"""
        self.logger.info("Bot started, running every 1 minute...")
        
        while True:
            try:
                self.execute_strategy()
            except KeyboardInterrupt:
                self.logger.info("Bot stopped by user")
                break
            except Exception as e:
                self.logger.error(f"Unexpected error: {e}", exc_info=True)
            
            # 等待1分钟
            time.sleep(60)


def main():
    """主函数"""
    bot = TradingBot()
    bot.run()


if __name__ == "__main__":
    main()
