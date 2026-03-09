# OKX 多周期 MA + BOLL 自动交易系统

## 系统概述

这是一个基于多周期趋势分析、均线（MA）和布林带（BOLL）的自动交易系统。

## 核心原则

1. 大周期决定方向
2. 小周期寻找入场
3. 均线/BOLL作为支撑压力

## 周期优先级

月线 > 周线 > 日线 > 4H > 1H > 30m > 15m > 5m

## 安装

```bash
pip install -r requirements.txt
```

## 配置

复制 `.env.example` 到 `.env` 并填入你的 OKX API 密钥。

## 运行

```bash
python bot/main.py
```
