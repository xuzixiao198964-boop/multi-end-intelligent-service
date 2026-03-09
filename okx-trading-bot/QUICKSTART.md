# 快速开始指南

## 1. 环境准备

确保已安装 Python 3.8 或更高版本：

```bash
python --version
```

## 2. 安装依赖

```bash
cd /workspace/okx-trading-bot
pip install -r requirements.txt
```

**注意**：如果安装 TA-Lib 遇到问题，可以：

- Windows: 下载预编译的 whl 文件从 [这里](https://www.lfd.uci.edu/~gohlke/pythonlibs/#ta-lib)
- Linux/Mac: 先安装系统库 `sudo apt-get install ta-lib` 或 `brew install ta-lib`

如果 TA-Lib 安装困难，可以暂时注释掉相关导入，系统使用 pandas 计算指标。

## 3. 配置 API 密钥

1. 复制环境变量模板：
```bash
cp .env.example .env
```

2. 编辑 `.env` 文件，填入你的 OKX API 信息：
```env
OKX_API_KEY=你的API密钥
OKX_SECRET_KEY=你的密钥
OKX_PASSPHRASE=你的密码短语
INST_ID=ETH-USDT-SWAP
```

**重要**：
- 首次使用建议先在 OKX 沙箱环境测试
- API 密钥需要有交易权限
- 建议使用只读+交易权限，不要给提现权限

## 4. 运行程序

### 方式一：使用启动脚本
```bash
python run.py
```

### 方式二：直接运行模块
```bash
python -m bot.main
```

## 5. 监控日志

程序运行时会：
- 在控制台输出日志
- 在 `logs/trading_bot.log` 保存日志文件

查看实时日志：
```bash
tail -f logs/trading_bot.log
```

## 6. 停止程序

按 `Ctrl+C` 停止程序

## 测试建议

1. **小额测试**：首次运行建议使用小额资金测试
2. **观察日志**：仔细查看日志，确认策略执行符合预期
3. **手动验证**：对比程序判断与手动分析，验证策略正确性
4. **逐步增加**：确认无误后再逐步增加资金

## 常见问题

### Q: 提示 "未获取到K线数据"
A: 检查网络连接和 API 密钥是否正确

### Q: 提示 "账户余额不足"
A: 确保账户有足够的 USDT 余额

### Q: 程序运行但没有交易
A: 这是正常的，系统只在满足条件时才会交易。可以查看日志了解原因。

### Q: 如何修改交易参数？
A: 编辑 `.env` 文件或 `bot/config/settings.py`

## 风险提示

⚠️ **重要**：量化交易存在风险，可能导致资金损失。请：
- 充分理解策略逻辑
- 使用小额资金测试
- 定期检查账户状态
- 不要投入超过承受能力的资金
