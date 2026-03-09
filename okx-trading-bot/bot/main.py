"""
主程序入口
"""
import time
import logging
from datetime import datetime
from typing import Dict
from bot.config.settings import Settings
from bot.data.okx_client import OKXClient
from bot.indicator.indicators import Indicators
from bot.strategy.trend import TrendAnalyzer
from bot.strategy.entry import EntrySignal
from bot.risk.risk_manager import RiskManager
from bot.order.order_manager import OrderManager

# 配置日志
logging.basicConfig(
    level=getattr(logging, Settings.LOG_LEVEL),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(f'{Settings.LOG_DIR}/trading_bot.log'),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)

class TradingBot:
    """交易机器人主类"""
    
    def __init__(self):
        """初始化交易机器人"""
        self.settings = Settings
        self.client = OKXClient(
            api_key=self.settings.OKX_API_KEY,
            secret_key=self.settings.OKX_SECRET_KEY,
            passphrase=self.settings.OKX_PASSPHRASE
        )
        self.risk_manager = RiskManager(
            risk_per_trade=self.settings.RISK_PER_TRADE,
            max_drawdown=self.settings.MAX_DRAWDOWN,
            max_trades_per_hour=self.settings.MAX_TRADES_PER_HOUR,
            max_consecutive_losses=self.settings.MAX_CONSECUTIVE_LOSSES,
            pause_hours=self.settings.PAUSE_HOURS_AFTER_LOSSES
        )
        self.order_manager = OrderManager(self.client, self.risk_manager)
        
        logger.info("交易机器人初始化完成")
    
    def fetch_all_candles(self) -> Dict[str, Dict]:
        """
        获取所有周期的K线数据并计算指标
        
        Returns:
            各周期的指标数据字典
        """
        data_dict = {}
        
        for timeframe in self.settings.TIMEFRAMES:
            try:
                # 获取K线
                df = self.client.get_candles(
                    inst_id=self.settings.INST_ID,
                    bar=timeframe,
                    limit=200
                )
                
                if df.empty:
                    continue
                
                # 计算指标
                df = Indicators.calculate_all_indicators(
                    df,
                    ma_periods=self.settings.MA_PERIODS,
                    boll_period=self.settings.BOLL_PERIOD,
                    boll_std=self.settings.BOLL_STD
                )
                
                # 获取最新值
                latest_values = Indicators.get_latest_values(df)
                data_dict[timeframe] = latest_values
                
            except Exception as e:
                logger.error(f"获取 {timeframe} K线数据失败: {e}")
                continue
        
        return data_dict
    
    def run_cycle(self):
        """执行一个交易周期"""
        try:
            # 1. 获取K线数据
            logger.info("开始获取K线数据...")
            data_dict = self.fetch_all_candles()
            
            if not data_dict:
                logger.warning("未获取到K线数据")
                return
            
            # 2. 判断大周期趋势
            trend = TrendAnalyzer.analyze_trend(data_dict)
            logger.info(f"当前趋势: {trend}")
            
            # 3. 检查是否可以交易
            can_trade, reason = self.risk_manager.can_trade()
            if not can_trade:
                logger.info(f"暂不可交易: {reason}")
                return
            
            # 4. 检查入场条件
            signal, trigger_timeframe, entry_data = EntrySignal.check_entry(
                trend=trend,
                data_dict=data_dict,
                entry_timeframes=self.settings.ENTRY_TIMEFRAMES,
                threshold=self.settings.PRICE_PROXIMITY_THRESHOLD
            )
            
            if signal == EntrySignal.SIGNAL_NONE:
                logger.debug("无入场信号")
                return
            
            logger.info(f"发现入场信号: {signal}, 触发周期: {trigger_timeframe}")
            
            # 5. 检查是否已有持仓
            side = 'long' if signal == EntrySignal.SIGNAL_LONG else 'short'
            if self.order_manager.has_position(self.settings.INST_ID, side):
                logger.info(f"已有 {side} 方向持仓，跳过")
                return
            
            # 6. 获取账户余额
            balance_info = self.client.get_balance()
            # 兼容不同的余额格式
            if 'USDT' in balance_info:
                if isinstance(balance_info['USDT'], dict):
                    balance = balance_info['USDT'].get('free', 0)
                else:
                    balance = balance_info['USDT']
            elif 'total' in balance_info:
                balance = balance_info['total'].get('USDT', 0)
            else:
                # 尝试从所有余额中找到USDT
                for key, value in balance_info.items():
                    if 'USDT' in str(key).upper():
                        if isinstance(value, dict):
                            balance = value.get('free', 0) or value.get('total', 0)
                        else:
                            balance = value
                        break
                else:
                    balance = 0
            
            if balance <= 0:
                logger.warning("账户余额不足")
                return
            
            self.risk_manager.update_balance(balance)
            
            # 7. 开仓
            entry_price = entry_data.get('price', 0)
            if entry_price <= 0:
                logger.warning("无法获取有效入场价格")
                return
            
            order = self.order_manager.open_position(
                inst_id=self.settings.INST_ID,
                side=side,
                entry_price=entry_price,
                balance=balance,
                entry_data=entry_data
            )
            
            if order:
                logger.info(f"开仓成功: {side.upper()} {self.settings.INST_ID}")
                logger.info(f"入场价格: {entry_price}")
                logger.info(f"止损: {self.order_manager.current_positions.get(self.settings.INST_ID, {}).get('stop_loss', 'N/A')}")
                logger.info(f"止盈: {self.order_manager.current_positions.get(self.settings.INST_ID, {}).get('tp_levels', [])}")
            else:
                logger.warning("开仓失败")
            
            # 8. 检查现有持仓的止损止盈
            positions = self.client.get_positions(self.settings.INST_ID)
            for pos in positions:
                current_price = float(pos.get('markPrice', 0))
                if current_price > 0:
                    self.order_manager.check_stop_loss_take_profit(
                        self.settings.INST_ID,
                        current_price
                    )
            
        except Exception as e:
            logger.error(f"执行交易周期失败: {e}", exc_info=True)
    
    def run(self):
        """运行交易机器人"""
        logger.info("=" * 50)
        logger.info("交易机器人启动")
        logger.info(f"交易对: {self.settings.INST_ID}")
        logger.info(f"风险比例: {self.settings.RISK_PER_TRADE * 100}%")
        logger.info("=" * 50)
        
        while True:
            try:
                self.run_cycle()
                # 等待1分钟
                time.sleep(60)
            except KeyboardInterrupt:
                logger.info("收到停止信号，退出程序")
                break
            except Exception as e:
                logger.error(f"运行错误: {e}", exc_info=True)
                time.sleep(60)

def main():
    """主函数"""
    bot = TradingBot()
    bot.run()

if __name__ == '__main__':
    main()
