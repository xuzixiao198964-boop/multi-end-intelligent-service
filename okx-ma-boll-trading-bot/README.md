# OKX 多周期 MA + BOLL 自动交易系统

## 项目简介

这是一个基于多周期趋势分析、移动平均线（MA）和布林带（BOLL）的自动交易系统，用于OKX交易所的合约交易。

## 核心特性

- **多周期分析**：支持13个时间周期（5m到1M）
- **趋势判断**：基于月线、周线、日线判断大趋势
- **技术指标**：MA5/10/20 + BOLL指标
- **智能入场**：价格接近支撑/压力位时触发
- **风险控制**：止损止盈、资金管理、交易限制
- **日志记录**：完整的交易日志系统

## 系统架构

```
okx-ma-boll-trading-bot/
├── bot/
│   ├── config/          # 配置管理
│   ├── data/            # 数据获取（OKX API）
│   ├── indicator/       # 技术指标计算
│   ├── strategy/        # 交易策略
│   │   ├── trend.py     # 趋势判断
│   │   ├── entry.py     # 入场条件
│   │   └── tp_sl.py     # 止损止盈
│   ├── risk/            # 风险管理
│   ├── order/           # 订单管理
│   └── utils/           # 工具类（日志等）
├── logs/                # 日志目录
├── main.py              # 主程序
├── requirements.txt     # 依赖包
└── README.md           # 说明文档
```

## 安装步骤

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

**注意**：`ta-lib` 可能需要单独安装：

```bash
# Ubuntu/Debian
sudo apt-get install ta-lib
pip install ta-lib

# macOS
brew install ta-lib
pip install ta-lib
```

### 2. 配置环境变量

复制 `.env.example` 为 `.env` 并填写你的OKX API信息：

```bash
cp .env.example .env
```

编辑 `.env` 文件：

```env
OKX_API_KEY=your_api_key
OKX_SECRET_KEY=your_secret_key
OKX_PASSPHRASE=your_passphrase
OKX_SANDBOX=false  # 测试环境设为true

TRADING_SYMBOL=ETH-USDT-SWAP
MAX_LEVERAGE=3
RISK_PER_TRADE=0.02
MAX_DRAWDOWN=0.20
MAX_TRADES_PER_HOUR=2
```

## 使用方法

### 运行交易机器人

```bash
python main.py
```

系统会每1分钟执行一次交易周期：
1. 获取所有周期的K线数据
2. 计算技术指标
3. 判断大周期趋势
4. 检查入场条件
5. 执行交易（如果满足条件）

## 交易规则

### 趋势判断

- **多头趋势（LONG_ONLY）**：价格 > MA20 且 MA5 > MA10 > MA20
- **空头趋势（SHORT_ONLY）**：价格 < MA20 且 MA5 < MA10 < MA20
- **震荡（RANGE）**：其他情况

### 入场条件

**做多条件**：
- 趋势为 LONG_ONLY 或 RANGE
- 价格接近 MA20/MA10/BOLL下轨（距离 ≤ 0.3%）
- K线反弹（close > open）

**做空条件**：
- 趋势为 SHORT_ONLY 或 RANGE
- 价格接近 MA20/MA10/BOLL上轨（距离 ≤ 0.3%）
- K线下跌（close < open）

### 止损止盈

- **止损**：结构低点/高点 或 固定1%
- **止盈**：TP1=MA5, TP2=MA10, TP3=MA20/BOLL中轨

### 风险控制

- 每笔交易风险：2%
- 最大杠杆：3x
- 每小时最多2笔交易
- 同方向只允许一个仓位
- 连续亏损3次：暂停12小时
- 最大回撤20%：停止交易

## 日志说明

日志文件保存在 `logs/trading.log`，记录内容：
- 开仓信息（方向、价格、止损、止盈）
- 平仓信息（盈亏）
- 账户余额
- 错误信息

## 注意事项

⚠️ **重要提示**：

1. **测试环境**：首次使用请在沙盒环境（`OKX_SANDBOX=true`）中测试
2. **API权限**：确保API密钥有交易权限
3. **资金安全**：建议使用小额资金测试
4. **网络稳定**：确保网络连接稳定，避免API调用失败
5. **监控运行**：定期检查日志，确保系统正常运行

## 技术栈

- Python 3.8+
- ccxt：交易所API封装
- pandas：数据处理
- numpy：数值计算
- ta-lib：技术指标（可选）

## 许可证

本项目仅供学习和研究使用，使用本系统进行实盘交易的风险由使用者自行承担。

## 更新日志

### v1.0.0 (2026-03-09)
- 初始版本发布
- 实现多周期MA+BOLL交易系统
- 完整的风险管理和日志系统
