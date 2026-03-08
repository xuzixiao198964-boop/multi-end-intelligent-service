# 部署说明（服务端 + 手机端 一次完成）

- **手机端**：网页形式，在服务器上执行 `npm run build` 得到静态文件，由服务端同一端口 8000 提供。
- **服务端**：Python，在服务器上 venv + systemd 启动。
- 代码上传后，**在服务器上**由脚本完成：安装依赖 → 构建 mobile-web → 部署并启动服务。

---

## 方式一：一键执行（推荐）

1. 打开 **Git Bash**。
2. 进入项目根目录（按你实际路径改）：
   ```bash
   cd /e/work/multi-end-intelligent-service
   ```
3. 执行（会**两次**提示输入 SSH 密码）：
   ```bash
   bash scripts/deploy-to-server.sh
   ```
4. 出现 `password:` 时输入服务器密码，回车。
5. 完成后访问：**http://104.244.90.202:8001**（API + 手机端网页同一地址）。

---

## 方式二：分两步（上传失败或只想重跑服务器构建时）

**第一步：只上传**
```bash
cd /e/work/multi-end-intelligent-service
bash scripts/deploy-upload-only.sh
```
输入一次密码。

**第二步：只在服务器上构建并启动**
```bash
bash scripts/deploy-run-on-server-only.sh
```
再输入一次密码。适用于代码已上传、只需重新执行安装/构建/启动时。

---

## 脚本做了哪些事

**本机（Git Bash）**  
- 用 `scp` 上传 `server`、`mobile-web`、`scripts` 到服务器 `/root/meis-deploy/`。  
- 用 `ssh` 在服务器上执行 `scripts/install-on-server.sh`。

**服务器上（install-on-server.sh）**  
- 安装 Python 3.12、Node 18。  
- 把 server 拷到 `/opt/meis/server`。  
- 在 mobile-web 里执行 `npm install`、`npm run build`，把 `dist` 拷到 `server/static`。  
- 创建 venv、安装 Python 依赖、配置 systemd、启动服务。  
- 开放 8001 端口。

更详细的 **Git Bash 逐条命令** 与 **Linux 脚本说明** 见：`scripts/部署-GitBash与Linux脚本.md`。

---

## 部署后改配置

SSH 登录后编辑 .env 并重启：

```bash
ssh root@104.244.90.202
sudo nano /opt/meis/server/.env
# 改 DEEPSEEK_API_KEY、IMG_WEB_SITE_BASE_URL 等
sudo systemctl restart meis-server
```
