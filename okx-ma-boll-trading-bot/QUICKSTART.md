# 快速开始指南

## 1. 环境准备

### 安装Python依赖

```bash
cd /workspace/okx-ma-boll-trading-bot
pip install -r requirements.txt
```

## 2. 配置API密钥

### 方法1：环境变量（推荐）

```bash
export OKX_API_KEY="your_api_key"
export OKX_API_SECRET="your_api_secret"
export OKX_API_PASSPHRASE="your_passphrase"
export OKX_SANDBOX="true"  # 测试环境使用 true，实盘使用 false
```

### 方法2：创建 .env 文件

复制 `.env.example` 为 `.env` 并填入你的API密钥：

```bash
cp .env.example .env
# 编辑 .env 文件，填入你的API密钥
```

## 3. 运行程序

### 方法1：使用启动脚本

```bash
./run.sh
```

### 方法2：直接运行Python

```bash
python main.py
```

## 4. 监控日志

日志文件保存在 `logs/` 目录下，文件名格式为 `trading_YYYYMMDD.log`

实时查看日志：

```bash
tail -f logs/trading_$(date +%Y%m%d).log
```

## 5. 停止程序

按 `Ctrl+C` 停止程序

## 注意事项

⚠️ **重要提示**：

1. **首次使用请务必在测试环境（sandbox）中测试**
2. **确保API密钥有足够的权限**（需要交易权限）
3. **建议先用小额资金测试**
4. **定期检查账户余额和持仓情况**
5. **系统每1分钟执行一次策略检查**

## 常见问题

### Q: 如何修改交易对？

A: 编辑 `bot/config/config.py` 中的 `TradingConfig.symbol` 参数

### Q: 如何调整风险参数？

A: 编辑 `bot/config/config.py` 中的 `TradingConfig` 类：
- `risk_per_trade`: 每笔交易风险（默认2%）
- `max_leverage`: 最大杠杆（默认3x）
- `default_stop_loss_pct`: 默认止损百分比（默认1%）

### Q: 如何查看当前持仓？

A: 程序会在日志中记录所有交易，也可以直接调用OKX API查看

### Q: 程序报错怎么办？

A: 检查：
1. API密钥是否正确
2. 网络连接是否正常
3. 账户余额是否充足
4. 查看日志文件中的详细错误信息

## 测试建议

1. **先在测试环境运行24小时**，观察策略执行情况
2. **检查日志**，确认交易逻辑符合预期
3. **验证止损止盈**是否正确设置
4. **确认风控机制**是否正常工作
5. **小资金实盘测试**，逐步增加资金量
