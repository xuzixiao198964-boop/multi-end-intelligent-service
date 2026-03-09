"""
OKX多周期MA+BOLL自动交易系统主程序
"""
import time
from datetime import datetime
from bot.config.config import TIMEFRAMES
from bot.data.okx_api import OKXAPI
from bot.indicator.indicators import Indicators
from bot.strategy.trend import TrendAnalyzer
from bot.strategy.entry import EntrySignal
from bot.risk.risk_manager import RiskManager
from bot.order.order_manager import OrderManager
from bot.utils.logger import TradingLogger


class TradingBot:
    """交易机器人主类"""
    
    def __init__(self):
        """初始化交易机器人"""
        self.okx_api = OKXAPI()
        self.risk_manager = RiskManager(self.okx_api)
        self.order_manager = OrderManager(self.okx_api, self.risk_manager)
        self.logger = TradingLogger()
        
        # 缓存指标数据
        self.indicators_cache = {}
        
        self.logger.log_info("交易机器人初始化完成")
    
    def fetch_all_candles(self) -> dict:
        """
        获取所有周期的K线数据
        
        Returns:
            各周期的K线数据字典
        """
        candles_data = {}
        
        for timeframe in TIMEFRAMES:
            try:
                candles = self.okx_api.get_candles(timeframe, limit=200)
                if candles:
                    candles_data[timeframe] = candles
            except Exception as e:
                self.logger.log_error(f"获取{timeframe}周期K线失败: {e}")
        
        return candles_data
    
    def calculate_all_indicators(self, candles_data: dict) -> dict:
        """
        计算所有周期的指标
        
        Args:
            candles_data: 各周期的K线数据
            
        Returns:
            各周期的指标数据
        """
        indicators_data = {}
        
        for timeframe, candles in candles_data.items():
            try:
                indicators = Indicators.calculate_all_indicators(candles)
                if indicators:
                    indicators_data[timeframe] = indicators
            except Exception as e:
                self.logger.log_error(f"计算{timeframe}周期指标失败: {e}")
        
        return indicators_data
    
    def run_cycle(self):
        """执行一个交易周期"""
        try:
            # 1. 获取K线数据
            self.logger.log_info("开始获取K线数据...")
            candles_data = self.fetch_all_candles()
            
            if not candles_data:
                self.logger.log_error("未能获取K线数据，跳过本次循环")
                return
            
            # 2. 计算指标
            self.logger.log_info("计算技术指标...")
            indicators_data = self.calculate_all_indicators(candles_data)
            
            if not indicators_data:
                self.logger.log_error("指标计算失败，跳过本次循环")
                return
            
            # 更新缓存
            self.indicators_cache = indicators_data
            
            # 3. 判断大周期趋势
            trend = TrendAnalyzer.analyze_trend(indicators_data)
            self.logger.log_info(f"当前趋势: {trend}")
            
            # 4. 检查交易限制
            if not self.risk_manager.check_trade_limit():
                self.logger.log_warning("交易限制：已达到交易频率限制或处于暂停期")
                return
            
            # 5. 检查账户余额和回撤
            account_balance = self.risk_manager.get_account_balance()
            if account_balance > 0:
                self.logger.log_balance(account_balance)
                
                if not self.risk_manager.check_drawdown(account_balance):
                    self.logger.log_error(f"回撤超过限制({TRADING_CONFIG['max_drawdown']*100}%)，停止交易")
                    return
            
            # 6. 检查入场条件
            # 检查做多条件
            long_entry, trigger_tf, entry_info = EntrySignal.check_long_entry(trend, indicators_data)
            if long_entry and entry_info:
                self.logger.log_info(f"检测到做多信号，触发周期: {trigger_tf}")
                result = self.order_manager.execute_trade(entry_info, indicators_data)
                
                if result.get('success'):
                    trade_info = result['trade']
                    self.logger.log_open_position(trade_info)
                    self.risk_manager.record_trade({
                        'side': 'long',
                        'entry_price': trade_info['entry_price'],
                        'time': datetime.now(),
                    })
                else:
                    self.logger.log_warning(f"做多交易执行失败: {result.get('reason')}")
            
            # 检查做空条件
            short_entry, trigger_tf, entry_info = EntrySignal.check_short_entry(trend, indicators_data)
            if short_entry and entry_info:
                self.logger.log_info(f"检测到做空信号，触发周期: {trigger_tf}")
                result = self.order_manager.execute_trade(entry_info, indicators_data)
                
                if result.get('success'):
                    trade_info = result['trade']
                    self.logger.log_open_position(trade_info)
                    self.risk_manager.record_trade({
                        'side': 'short',
                        'entry_price': trade_info['entry_price'],
                        'time': datetime.now(),
                    })
                else:
                    self.logger.log_warning(f"做空交易执行失败: {result.get('reason')}")
            
            # 7. 检查现有持仓（这里可以添加止盈止损检查逻辑）
            # 实际实现中需要定期检查持仓状态，触发止盈止损
            
        except Exception as e:
            self.logger.log_error(f"交易周期执行错误: {e}")
            import traceback
            self.logger.log_error(traceback.format_exc())
    
    def run(self):
        """运行交易机器人"""
        self.logger.log_info("=" * 50)
        self.logger.log_info("交易机器人启动")
        self.logger.log_info("=" * 50)
        
        # 设置杠杆
        try:
            self.okx_api.set_leverage(TRADING_CONFIG['max_leverage'])
            self.logger.log_info(f"设置杠杆: {TRADING_CONFIG['max_leverage']}x")
        except Exception as e:
            self.logger.log_error(f"设置杠杆失败: {e}")
        
        # 主循环：每1分钟执行一次
        while True:
            try:
                cycle_start = datetime.now()
                self.logger.log_info(f"开始交易周期: {cycle_start.strftime('%Y-%m-%d %H:%M:%S')}")
                
                self.run_cycle()
                
                cycle_end = datetime.now()
                cycle_duration = (cycle_end - cycle_start).total_seconds()
                self.logger.log_info(f"交易周期完成，耗时: {cycle_duration:.2f}秒")
                
                # 等待到下一分钟
                sleep_time = 60 - (cycle_duration % 60)
                if sleep_time > 0:
                    time.sleep(sleep_time)
                
            except KeyboardInterrupt:
                self.logger.log_info("收到停止信号，正在关闭...")
                break
            except Exception as e:
                self.logger.log_error(f"主循环错误: {e}")
                time.sleep(60)  # 出错后等待1分钟再继续


def main():
    """主函数"""
    bot = TradingBot()
    bot.run()


if __name__ == '__main__':
    main()
