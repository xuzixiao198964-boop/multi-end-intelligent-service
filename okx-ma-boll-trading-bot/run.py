#!/usr/bin/env python3
"""
快速启动脚本
"""
import sys
import os

# 添加项目根目录到路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from bot.main import TradingBot

if __name__ == "__main__":
    bot = TradingBot()
    bot.run()
