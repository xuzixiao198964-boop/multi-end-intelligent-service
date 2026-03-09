# 使用说明

## 环境配置

1. 安装依赖：
```bash
pip install -r requirements.txt
```

2. 配置环境变量：
```bash
cp .env.example .env
# 编辑 .env 文件，填入你的 OKX API 密钥
```

## 配置说明

### .env 文件配置项

- `OKX_API_KEY`: OKX API 密钥
- `OKX_SECRET_KEY`: OKX 密钥
- `OKX_PASSPHRASE`: OKX 密码短语
- `OKX_SANDBOX`: 是否使用沙盒环境（true/false）
- `TRADING_SYMBOL`: 交易对，如 ETH-USDT-SWAP
- `ACCOUNT_BALANCE`: 账户初始余额（用于计算）
- `MAX_LEVERAGE`: 最大杠杆倍数（默认3）
- `RISK_PER_TRADE`: 每笔交易风险比例（默认0.02，即2%）
- `MAX_DRAWDOWN`: 最大回撤比例（默认0.20，即20%）

## 运行

```bash
python bot/main.py
```

## 系统特性

### 交易逻辑

1. **趋势判断**：使用月线、周线、日线判断大趋势
2. **入场信号**：在4H、1H、30m、15m、5m周期寻找入场机会
3. **止损止盈**：自动计算止损和止盈价格

### 风控机制

1. **连续亏损保护**：连续亏损3次后暂停交易12小时
2. **最大回撤保护**：回撤超过20%时停止交易
3. **交易频率限制**：每小时最多2笔交易
4. **同方向限制**：同方向只允许一个仓位

### 日志

日志文件保存在 `logs/` 目录下，按日期命名。

## 注意事项

1. **测试环境**：建议先在沙盒环境测试
2. **资金管理**：确保配置合理的风险参数
3. **监控**：运行期间请定期检查日志和账户状态
4. **API限制**：注意 OKX API 的调用频率限制
