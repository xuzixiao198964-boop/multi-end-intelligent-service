# 项目结构说明

```
okx-ma-boll-trading/
├── bot/                          # 主程序目录
│   ├── __init__.py
│   ├── main.py                   # 主程序入口
│   ├── config/                   # 配置模块
│   │   ├── __init__.py
│   │   └── settings.py           # 系统配置
│   ├── data/                     # 数据获取模块
│   │   ├── __init__.py
│   │   └── okx_client.py        # OKX API 客户端
│   ├── indicator/                # 指标计算模块
│   │   ├── __init__.py
│   │   └── calculator.py        # MA、BOLL 指标计算
│   ├── strategy/                 # 交易策略模块
│   │   ├── __init__.py
│   │   ├── trend_analyzer.py    # 趋势分析
│   │   └── entry_strategy.py    # 入场策略
│   ├── risk/                     # 风控模块
│   │   ├── __init__.py
│   │   ├── position_manager.py  # 仓位管理
│   │   └── risk_controller.py   # 风控管理
│   ├── order/                    # 订单管理模块
│   │   ├── __init__.py
│   │   └── order_manager.py     # 订单执行
│   └── utils/                    # 工具模块
│       ├── __init__.py
│       └── logger.py            # 日志系统
├── logs/                         # 日志目录（运行时生成）
├── .env                          # 环境变量配置（需自行创建）
├── .env.example                  # 环境变量示例
├── .gitignore                    # Git 忽略文件
├── requirements.txt              # Python 依赖
├── README.md                     # 项目说明
├── USAGE.md                      # 使用说明
└── PROJECT_STRUCTURE.md          # 本文件
```

## 模块说明

### config/
系统配置模块，从环境变量读取配置参数。

### data/
数据获取模块，负责与 OKX API 交互：
- 获取K线数据
- 获取账户余额
- 获取持仓信息
- 下单和平仓

### indicator/
指标计算模块：
- MA5/MA10/MA20 移动平均线
- BOLL 布林带（上轨、中轨、下轨）

### strategy/
交易策略模块：
- **trend_analyzer.py**: 分析大周期趋势（LONG_ONLY/SHORT_ONLY/RANGE）
- **entry_strategy.py**: 判断入场信号，计算止损止盈

### risk/
风控模块：
- **position_manager.py**: 计算仓位大小
- **risk_controller.py**: 风控检查（连续亏损、最大回撤、交易频率等）

### order/
订单管理模块：
- 执行做多/做空订单
- 设置止损止盈

### utils/
工具模块：
- **logger.py**: 日志记录系统

## 工作流程

1. **数据获取**：获取所有周期的K线数据
2. **指标计算**：计算MA和BOLL指标
3. **趋势判断**：使用大周期判断趋势方向
4. **信号检测**：在小周期寻找入场信号
5. **风控检查**：检查是否可以交易
6. **执行交易**：计算仓位并下单
7. **监控持仓**：监控持仓状态
