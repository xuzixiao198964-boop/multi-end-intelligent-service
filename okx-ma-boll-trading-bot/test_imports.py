"""
测试所有模块导入是否正常
"""
import sys

def test_imports():
    """测试导入"""
    try:
        print("测试配置模块...")
        from bot.config.config import TIMEFRAMES, TRADING_CONFIG, OKX_CONFIG
        print("✓ 配置模块导入成功")
        
        print("\n测试数据模块...")
        from bot.data.okx_api import OKXAPI
        print("✓ 数据模块导入成功")
        
        print("\n测试指标模块...")
        from bot.indicator.indicators import Indicators
        print("✓ 指标模块导入成功")
        
        print("\n测试策略模块...")
        from bot.strategy.trend import TrendAnalyzer
        from bot.strategy.entry import EntrySignal
        from bot.strategy.tp_sl import TP_SL_Calculator
        print("✓ 策略模块导入成功")
        
        print("\n测试风险管理模块...")
        from bot.risk.risk_manager import RiskManager
        print("✓ 风险管理模块导入成功")
        
        print("\n测试订单管理模块...")
        from bot.order.order_manager import OrderManager
        print("✓ 订单管理模块导入成功")
        
        print("\n测试日志模块...")
        from bot.utils.logger import TradingLogger
        print("✓ 日志模块导入成功")
        
        print("\n" + "="*50)
        print("所有模块导入测试通过！")
        print("="*50)
        return True
        
    except ImportError as e:
        print(f"\n✗ 导入失败: {e}")
        import traceback
        traceback.print_exc()
        return False
    except Exception as e:
        print(f"\n✗ 错误: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == '__main__':
    success = test_imports()
    sys.exit(0 if success else 1)
