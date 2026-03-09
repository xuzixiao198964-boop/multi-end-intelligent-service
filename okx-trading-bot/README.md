# OKX 多周期 MA + BOLL 自动交易系统

## 项目简介

这是一个基于多周期趋势分析、均线（MA）和布林带（BOLL）的自动交易系统，用于OKX交易所的合约交易。

## 核心特性

- **多周期分析**：支持13个K线周期（5m到1M）
- **趋势判断**：基于月线、周线、日线判断大趋势
- **智能入场**：在小周期寻找价格接近支撑/压力位的入场点
- **风险管理**：自动计算仓位、止损、止盈
- **风控机制**：连续亏损暂停、最大回撤限制、交易频率限制

## 系统架构

```
okx-trading-bot/
├── bot/
│   ├── config/          # 配置管理
│   ├── data/            # 数据获取（OKX API）
│   ├── indicator/       # 指标计算（MA、BOLL）
│   ├── strategy/        # 交易策略（趋势、入场）
│   ├── risk/            # 风险管理
│   ├── order/           # 订单管理
│   └── main.py          # 主程序
├── logs/                # 日志目录
├── requirements.txt     # 依赖包
└── README.md           # 说明文档
```

## 安装步骤

### 1. 安装依赖

```bash
pip install -r requirements.txt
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
INST_ID=ETH-USDT-SWAP
```

### 3. 运行程序

```bash
python -m bot.main
```

## 交易规则

### 趋势判断

- **多头趋势（LONG_ONLY）**：价格 > MA20 且 MA5 > MA10 > MA20
- **空头趋势（SHORT_ONLY）**：价格 < MA20 且 MA5 < MA10 < MA20
- **震荡（RANGE）**：其他情况

### 入场条件

**做多条件：**
- 趋势为 LONG_ONLY 或 RANGE
- 价格接近 MA20/MA10/BOLL_LOWER（距离 ≤ 0.3%）
- K线反弹（close > open）

**做空条件：**
- 趋势为 SHORT_ONLY 或 RANGE
- 价格接近 MA20/MA10/BOLL_UPPER（距离 ≤ 0.3%）
- K线下跌（close < open）

### 止损止盈

- **止损**：入场价格的1%，或最近结构低点/高点
- **止盈**：参考 MA5、MA10、MA20、BOLL_MIDDLE、BOLL_UPPER

### 资金管理

- 每笔交易风险：账户余额的2%
- 最大杠杆：3倍
- 仓位计算：`position_size = account_balance * 0.02 / stop_distance`

### 交易限制

- 每小时最多2笔交易
- 同方向只允许一个仓位

### 风控机制

- 连续亏损3次：暂停交易12小时
- 最大回撤20%：系统自动停止

## 日志说明

日志文件保存在 `logs/trading_bot.log`，记录内容：

- 开仓信息（方向、价格、止损、止盈）
- 平仓信息
- 止损/止盈触发
- 账户余额变化
- 系统状态

日志格式示例：
```
2026-03-09 14:05:00 - 开仓成功: LONG ETH-USDT-SWAP
入场价格: 2035
止损: 2015
止盈: [2070, 2085, 2100]
```

## 注意事项

1. **API密钥安全**：请妥善保管你的API密钥，不要泄露
2. **测试环境**：建议先在沙箱环境测试
3. **风险提示**：量化交易存在风险，请谨慎使用
4. **资金管理**：建议使用小额资金进行测试
5. **网络稳定**：确保网络连接稳定，避免API调用失败

## 技术栈

- Python 3.8+
- ccxt: 交易所API封装
- pandas: 数据处理
- numpy: 数值计算
- TA-Lib: 技术指标计算（可选）

## 许可证

MIT License
