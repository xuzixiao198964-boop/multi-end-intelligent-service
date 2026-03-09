# 快速开始指南

## 1. 安装依赖

```bash
pip install -r requirements.txt
```

## 2. 配置 API 密钥

复制 `.env.example` 为 `.env`：

```bash
cp .env.example .env
```

编辑 `.env` 文件，填入你的 OKX API 密钥：

```
OKX_API_KEY=your_api_key_here
OKX_SECRET_KEY=your_secret_key_here
OKX_PASSPHRASE=your_passphrase_here
```

## 3. 运行程序

```bash
python run.py
```

或者：

```bash
python -m bot.main
```

## 4. 查看日志

日志文件保存在 `logs/` 目录下，按日期命名。

## 注意事项

⚠️ **重要提示**：

1. **测试环境**：建议先在 OKX 的模拟交易环境测试
2. **API 权限**：确保 API Key 有交易权限（实盘需要）
3. **资金安全**：建议使用小额资金测试
4. **网络连接**：确保网络连接稳定，能够访问 OKX API

## 常见问题

### Q: 如何获取 OKX API 密钥？

A: 登录 OKX 官网 -> 个人中心 -> API -> 创建 API Key

### Q: 如何修改交易对？

A: 编辑 `bot/config/config.py` 中的 `TRADING_PAIR` 变量

### Q: 如何调整风险参数？

A: 编辑 `bot/config/config.py` 中的相关配置：
- `RISK_PER_TRADE`: 每笔交易风险
- `MAX_DRAWDOWN`: 最大回撤
- `STOP_LOSS_PERCENT`: 止损百分比

### Q: 程序报错 "ModuleNotFoundError"？

A: 请确保已安装所有依赖：`pip install -r requirements.txt`

### Q: API 调用失败？

A: 检查：
1. API 密钥是否正确
2. API 权限是否足够
3. 网络连接是否正常
4. OKX API 服务是否正常
