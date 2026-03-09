# 快速启动指南

## 1. 环境准备

```bash
# 安装Python依赖
pip install -r requirements.txt

# 如果ta-lib安装失败，可以跳过（系统使用pandas计算指标）
# 或者按照README.md中的说明安装ta-lib
```

## 2. 配置API密钥

```bash
# 复制环境变量模板
cp .env.example .env

# 编辑.env文件，填入你的OKX API信息
nano .env  # 或使用其他编辑器
```

**重要**：首次使用请设置 `OKX_SANDBOX=true` 在测试环境运行！

## 3. 测试导入

```bash
# 测试所有模块是否能正常导入
python test_imports.py
```

## 4. 运行交易机器人

```bash
# 启动主程序
python main.py
```

## 5. 监控日志

```bash
# 实时查看日志
tail -f logs/trading.log
```

## 常见问题

### Q: API调用失败？
A: 检查：
1. API密钥是否正确
2. API权限是否包含交易权限
3. 网络连接是否正常
4. 是否在沙盒环境测试（首次使用建议）

### Q: 模块导入错误？
A: 确保：
1. 已安装所有依赖：`pip install -r requirements.txt`
2. 在项目根目录运行
3. Python版本 >= 3.8

### Q: 如何停止机器人？
A: 按 `Ctrl+C` 停止程序

## 安全提示

⚠️ **实盘交易前必读**：

1. ✅ 先在沙盒环境测试（`OKX_SANDBOX=true`）
2. ✅ 使用小额资金测试
3. ✅ 仔细检查止损止盈设置
4. ✅ 定期查看日志和账户状态
5. ✅ 确保网络稳定，避免断线导致的问题

## 下一步

- 阅读 `README.md` 了解详细功能
- 根据需求调整 `bot/config/config.py` 中的参数
- 自定义交易策略（修改 `bot/strategy/` 下的文件）
