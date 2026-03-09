# 多端智能服务系统 (Multi-End Intelligent Service)

手机端发起需求 → 服务端智能路由 → API/PC 端执行 → 结果与调试反馈回手机端。

## 架构概览

```
┌─────────────────┐     HTTPS/WebSocket      ┌─────────────────────────┐
│  手机端 (Web)   │ ◄─────────────────────► │  服务端 (Ubuntu 24.04)  │
│  需求输入       │     结果 + 调试反馈      │  路由 / API / 设备管理   │
│  结果展示       │                          │  调试触发逻辑            │
└─────────────────┘                          └───────────┬─────────────┘
                                                          │
                     DeepSeek / img_web_site / Sora       │ 长连接
                     (对话 / 图片 / 视频)                  │
                                                          ▼
                                                 ┌─────────────────────┐
                                                 │  PC 端 (本机)        │
                                                 │  Cursor / 编程部署   │
                                                 │  Wireshark / VLC /   │
                                                 │  控制台日志          │
                                                 └─────────────────────┘
```

- **手机端**：网页，需求输入、类型标签、结果展示（业务 + 调试）、设备绑定。
- **服务端**：请求解析与路由、四类 API 调用、设备绑定、按需触发 PC 调试、结果汇总推送。
- **PC 端**：接收任务与调试指令，执行 Cursor、抓包摘要、VLC 播放验证、控制台采集，上报结果。

## 项目结构

```
multi-end-intelligent-service/
├── README.md
├── docs/
│   └── REQUIREMENTS-V3.md      # 需求说明书 V3.0
├── server/                     # 服务端 (Python FastAPI, Ubuntu 24.04)
├── mobile-web/                 # 手机端网页 (React + TypeScript + Vite)
└── pc-agent/                   # PC 端代理 (Python)
```

## 环境要求

| 端       | 环境 |
|----------|------|
| 服务端   | Ubuntu 24.04 x86_64, Python 3.11+, Redis（可选，队列/状态） |
| 手机端   | 现代浏览器（Chrome/Safari/微信内置） |
| PC 端    | Windows 10+ / macOS 12+, Python 3.11+, Wireshark 4.0+, VLC 3.0+（按需） |

## 快速开始

### 1. 服务端（Ubuntu 24.04 或本机）

```bash
cd server
python -m venv .venv
.venv\Scripts\activate   # Windows
# source .venv/bin/activate  # Linux/macOS
pip install -r requirements.txt
cp .env.example .env     # 配置 DEEPSEEK_API_KEY、IMG_WEB_SITE_BASE_URL/TOKEN、SORA 等
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

### 2. 手机端网页

```bash
cd mobile-web
npm install
npm run dev
```

浏览器访问 Vite 开发地址（如 http://localhost:5173），Vite 会将 `/api` 代理到服务端 8000 端口。

### 3. PC 端代理（可选，用于编程/部署与调试）

```bash
cd pc-agent
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env     # SERVER_URL、DEVICE_CODE（与手机端绑定用同一设备码）
python -m pc_agent.main
```

PC 端会先调用服务端 `/api/v1/devices/bind` 绑定设备，再通过 WebSocket 连接 `/ws/pc-agent` 接收任务与调试指令并上报结果。

## 外部 API 配置

- **DeepSeek**：对话。
- **img_web_site**：图片生成（与现有 ai-image-platform 对接）。
- **Sora**：视频生成。
- **Cursor**：编程/环境部署（由 PC 端调用或服务端转发）。

配置项见各端 `.env.example`。

## 文档

- [需求说明书 V3.0](docs/REQUIREMENTS-V3.md)

## 许可证

MIT

<!-- 本仓库支持 Cursor Cloud Agent -->
