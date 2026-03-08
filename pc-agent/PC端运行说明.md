# PC 端运行说明

## 默认操作：每次修改代码后生成 exe

PC 端**每次修改代码后**，请运行以下任一脚本生成可执行文件（默认操作）：

- **双击** `build-exe.bat`（CMD），或  
- 在 `pc-agent` 目录执行：`.\build-exe.ps1`（PowerShell）

生成后的 exe 在 `dist\PC-Agent.exe`，同目录需有 `dist\.env`（脚本会自动从项目根目录的 `.env` 或 `.env.example` 复制）。

---

## 一、无法“编译”的原因

PC 端是 **Python 项目**，不是 C++/Go，没有“编译成 exe”这一步。有两种使用方式：

1. **直接运行**：本机安装 Python，用 `run.bat` 或命令行运行。
2. **打包成 exe（默认）**：每次修改后运行 `build-exe.bat` 生成 `dist\PC-Agent.exe`，可在本机或未装 Python 的电脑运行。

---

## 二、需要下载与安装的内容

### 1. Python 3.11 或更高

- **下载地址**：https://www.python.org/downloads/
- **推荐版本**：Python 3.11 或 3.12（Windows 选 “Windows installer (64-bit)”）
- **安装路径**：默认即可（如 `C:\Users\你的用户名\AppData\Local\Programs\Python\Python311`）
- **安装时务必勾选**：“Add python.exe to PATH”，否则命令行找不到 `python`。

安装后打开新的 CMD 或 PowerShell，执行：

```bat
python --version
```

应显示 `Python 3.11.x` 或类似。

---

## 三、运行方式

### 方式 A：双击运行（推荐）

1. 在项目里找到 **`run.bat`**（与 `pc_agent` 文件夹同级）。
2. 双击运行。
3. 首次运行会自动创建 `.venv`、安装依赖；若没有 `.env` 会复制 `.env.example` 并提示你编辑。
4. 在 `.env` 中设置：
   - `SERVER_URL`：服务端地址，例如 `http://104.244.90.202:8001`（部署到 104.244.90.202 后填此地址）
   - `DEVICE_CODE`：设备码，例如 `my-pc-001`（与手机端绑定同一设备码）
5. 保存后再次双击 `run.bat`，即可连接服务端并接收任务。

### 方式 B：命令行运行

```bat
cd E:\work\multi-end-intelligent-service\pc-agent
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
REM 编辑 .env 设置 SERVER_URL 和 DEVICE_CODE
.venv\Scripts\python.exe -m pc_agent.main
```

---

## 四、打包成 exe（默认操作）

每次修改代码后，在 `pc-agent` 目录**双击 `build-exe.bat`** 或执行 `.\build-exe.ps1` 即可生成 `dist\PC-Agent.exe`。脚本会使用 `PC-Agent.spec`、自动安装 PyInstaller 并把 `.env` 复制到 `dist`。

- 生成的 exe：`dist\PC-Agent.exe`
- 同目录需有 `dist\.env`（脚本会从项目根目录的 `.env` 或 `.env.example` 复制）
- 拷贝 `dist` 文件夹到其他电脑即可运行（无需安装 Python）

---

## 五、常见问题

| 现象 | 处理 |
|------|------|
| 提示“python 不是内部或外部命令” | 未安装 Python 或未勾选 “Add to PATH”；重新安装并勾选，或使用完整路径如 `C:\Python311\python.exe` |
| `pip install` 很慢或失败 | 使用国内源：`pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple` |
| 连接服务端失败 | 检查 `.env` 中 `SERVER_URL` 是否与服务器地址、端口一致（当前服务端端口为 8001）；服务器需已启动且防火墙放行 8001 端口 |
| 忘记密码 | 请在浏览器打开网页端登录页（与 `SERVER_URL` 同源，如 `http://服务器:8001`），点击「忘记密码？通过邮箱找回」，按提示输入邮箱并重置密码；重置后用新密码在 `.env` 中更新 `MEIS_PASSWORD` 或重新在网页端登录后复制 token 到 `MEIS_TOKEN` |
