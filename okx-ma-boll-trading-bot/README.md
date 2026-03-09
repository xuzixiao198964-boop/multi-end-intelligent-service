# OKX 多周期 MA + BOLL 自动交易系统

## 项目简介

这是一个基于 OKX API 的多周期趋势 + 均线 + BOLL 自动交易系统。

### 核心原则
1. 大周期决定方向（月线 > 周线 > 日线）
2. 小周期寻找入场（4H, 1H, 30m, 15m, 5m）
3. 均线/BOLL作为支撑压力

## 功能特性

- ✅ 多周期K线数据获取（5m 到 1M）
- ✅ MA5/MA10/MA20 指标计算
- ✅ BOLL 指标计算（周期20，标准差2）
- ✅ 多周期趋势判断（LONG_ONLY / SHORT_ONLY / RANGE）
- ✅ 智能入场信号识别
- ✅ 止损止盈管理
- ✅ 资金管理和风险控制
- ✅ 交易限制（每小时最多2笔，连续亏损暂停）
- ✅ 完整的日志系统

## 项目结构

```
okx-ma-boll-trading-bot/
├── bot/
│   ├── config/          # 配置文件
│   ├── data/            # 数据管理
│   ├── indicator/       # 指标计算
│   ├── strategy/        # 交易策略
│   ├── risk/            # 风险管理
│   ├── order/           # 订单管理
│   ├── logger.py        # 日志系统
│   └── main.py          # 主程序
├── logs/                # 日志目录
├── requirements.txt     # 依赖包
├── .env.example         # 环境变量示例
└── README.md           # 说明文档
```

## 安装步骤

### 1. 安装依赖

```bash
cd okx-ma-boll-trading-bot
pip install -r requirements.txt
```

### 2. 配置环境变量

复制 `.env.example` 为 `.env` 并填入你的 OKX API 密钥：

```bash
cp .env.example .env
```

编辑 `.env` 文件：

```
OKX_API_KEY=your_api_key_here
OKX_SECRET_KEY=your_secret_key_here
OKX_PASSPHRASE=your_passphrase_here
```

### 3. 运行程序

```bash
python -m bot.main
```

或者：

```bash
python bot/main.py
```

## 配置说明

主要配置在 `bot/config/config.py` 中：

- `TRADING_PAIR`: 交易对（默认 ETH-USDT-SWAP）
- `LEVERAGE`: 最大杠杆（默认 3x）
- `RISK_PER_TRADE`: 每笔交易风险（默认 2%）
- `MAX_DRAWDOWN`: 最大回撤（默认 20%）
- `STOP_LOSS_PERCENT`: 固定止损（默认 1%）
- `EXECUTION_INTERVAL`: 执行间隔（默认 60 秒）

## 交易规则

### 趋势判断

**多头趋势 (LONG_ONLY)**:
- 价格 > MA20
- MA5 > MA10 > MA20

**空头趋势 (SHORT_ONLY)**:
- 价格 < MA20
- MA5 < MA10 < MA20

**震荡 (RANGE)**:
- 其他情况

### 入场条件

**做多**:
- 趋势 = LONG_ONLY 或 RANGE
- 价格接近 MA20/MA10/BOLL下轨（距离 ≤ 0.3%）
- K线反弹（收盘价 > 开盘价）

**做空**:
- 趋势 = SHORT_ONLY 或 RANGE
- 价格接近 MA20/MA10/BOLL上轨（距离 ≤ 0.3%）
- K线下跌（收盘价 < 开盘价）

### 止损止盈

- **止损**: 固定 1% 或最近结构低点/高点
- **止盈**: MA5, MA10, MA20, BOLL_MIDDLE, BOLL_UPPER/LOWER

### 风险控制

- 每笔交易风险: 2%
- 最大回撤: 20%
- 连续亏损3次: 暂停交易12小时
- 每小时最多2笔交易
- 同方向只允许一个仓位

## 日志系统

日志文件保存在 `logs/` 目录下，按日期命名。

日志内容包括：
- 开仓记录（入场价格、止损、止盈、仓位）
- 平仓记录（出场价格、盈亏）
- 系统运行状态
- 错误信息

## 注意事项

⚠️ **风险提示**:
1. 本系统仅供学习和研究使用
2. 实盘交易存在资金损失风险
3. 建议先在模拟环境测试
4. 请根据实际情况调整参数

⚠️ **API 限制**:
- 注意 OKX API 的调用频率限制
- 建议使用 API Key 的只读权限进行测试

## 开发计划

- [ ] 添加更多技术指标
- [ ] 优化入场信号算法
- [ ] 实现基于结构低点/高点的止损
- [ ] 添加回测功能
- [ ] Web 界面监控
- [ ] 邮件/Telegram 通知

## 许可证

MIT License

## 联系方式

如有问题或建议，欢迎提交 Issue。
