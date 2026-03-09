# OKX 多周期 MA + BOLL 自动交易系统

## 项目简介

这是一个基于多周期趋势分析、移动平均线（MA）和布林带（BOLL）的自动交易系统，用于OKX交易所的合约交易。

## 核心原则

1. **大周期决定方向**：使用月线、周线、日线判断整体趋势
2. **小周期寻找入场**：在4H、1H、30m、15m、5m周期寻找入场机会
3. **均线/BOLL作为支撑压力**：价格接近关键均线或BOLL轨道时触发交易

## 周期优先级

月线 > 周线 > 日线 > 4H > 1H > 30m > 15m > 5m

## 功能特性

### 1. 多周期K线获取
支持以下周期：
- 5m, 15m, 30m, 1H, 2H, 4H, 6H, 12H, 1D, 2D, 5D, 1W, 1M

### 2. 技术指标计算
- **MA指标**：MA5, MA10, MA20
- **BOLL指标**：上轨、中轨、下轨（周期20，标准差2）

### 3. 趋势判断
- **多头趋势（LONG_ONLY）**：价格 > MA20 且 MA5 > MA10 > MA20
- **空头趋势（SHORT_ONLY）**：价格 < MA20 且 MA5 < MA10 < MA20
- **震荡（RANGE）**：其他情况

### 4. 入场条件
- 价格接近关键水平（MA20/MA10/BOLL轨道）距离 <= 0.3%
- K线形态确认（做多：收盘 > 开盘，做空：收盘 < 开盘）

### 5. 风险管理
- 每笔交易风险：2%
- 最大杠杆：3x
- 止损：固定1%或结构水平
- 止盈：参考MA5/MA10/MA20/BOLL中轨/上轨

### 6. 交易限制
- 每小时最多2笔交易
- 同方向只允许一个仓位
- 连续亏损3次暂停12小时
- 最大回撤20%停止交易

## 项目结构

```
okx-ma-boll-trading-bot/
├── bot/
│   ├── config/          # 配置管理
│   ├── data/            # 数据获取（OKX API）
│   ├── indicator/       # 指标计算
│   ├── strategy/        # 策略逻辑
│   ├── risk/            # 风险管理
│   ├── order/           # 订单管理
│   └── logger.py        # 日志系统
├── logs/                # 日志文件
├── main.py              # 主程序
├── requirements.txt     # 依赖包
└── README.md           # 说明文档
```

## 安装与配置

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 配置环境变量

创建 `.env` 文件或设置环境变量：

```bash
export OKX_API_KEY="your_api_key"
export OKX_API_SECRET="your_api_secret"
export OKX_API_PASSPHRASE="your_passphrase"
export OKX_SANDBOX="false"  # true for sandbox, false for production
```

### 3. 修改配置（可选）

编辑 `bot/config/config.py` 中的 `TradingConfig` 类来调整：
- 交易对（默认：ETH-USDT-SWAP）
- 风险参数
- 交易限制
- 指标参数

## 使用方法

### 运行程序

```bash
python main.py
```

程序将每1分钟执行一次策略检查。

### 日志输出

日志文件保存在 `logs/` 目录下，格式为 `trading_YYYYMMDD.log`。

交易记录示例：
```
2026-03-09 14:05
OPEN BUY ETH-USDT-SWAP
entry 2035
tp 2070
sl 2015
```

## 策略执行流程

每1分钟执行：

1. 获取所有周期K线数据
2. 计算MA和BOLL指标
3. 判断大周期趋势（月线 > 周线 > 日线）
4. 检查入场条件（4H/1H/30m/15m/5m）
5. 计算仓位大小
6. 下单并设置止损止盈
7. 记录交易日志

## 注意事项

⚠️ **风险提示**：

1. 本系统仅供学习和研究使用
2. 实盘交易存在资金损失风险
3. 建议先在测试环境（sandbox）中充分测试
4. 请根据实际情况调整风险参数
5. 定期检查系统运行状态和账户情况

## API说明

### OKX API端点

- `GET /api/v5/market/candles` - 获取K线数据
- `GET /api/v5/account/balance` - 获取账户余额
- `GET /api/v5/account/positions` - 获取持仓信息
- `POST /api/v5/trade/order` - 下单

详细API文档请参考：[OKX API文档](https://www.okx.com/docs-v5/zh/)

## 开发计划

- [ ] 添加更多技术指标
- [ ] 优化入场条件判断
- [ ] 实现动态止损止盈
- [ ] 添加回测功能
- [ ] Web界面监控
- [ ] 邮件/短信通知

## 许可证

MIT License

## 联系方式

如有问题或建议，请提交Issue。
