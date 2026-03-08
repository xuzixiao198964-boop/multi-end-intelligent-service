# 服务端部署说明（104.244.90.202）

以下步骤需要**您本机**执行（我无法直接登录您的服务器）。按顺序操作即可。

**安全提示**：部署完成后建议修改 root 密码，且不要将含密码的文档提交到公开仓库。

---

## 一、您需要准备

- 已拿到服务器：**IP 104.244.90.202，SSH 端口 22，用户 root，密码 FHd8gWrTDTLb**
- 本机已安装 SSH 客户端（Windows 可用 PowerShell 或 Git Bash；或 Xshell / MobaXterm 等）

---

## 二、方式 A：一键脚本（推荐）

在**您本机**用 PowerShell 进入项目根目录，执行：

```powershell
cd E:\work\multi-end-intelligent-service
.\scripts\deploy-to-server.ps1
```

脚本会依次：用 **scp** 上传 `server` 到 104.244.90.202，再用 **ssh** 在服务器上执行安装命令。过程中会**两次**提示输入 SSH 密码（FHd8gWrTDTLb），输入即可。完成后服务在 http://104.244.90.202:8000。

（需本机已装 OpenSSH：设置 → 应用 → 可选功能 → 添加 “OpenSSH 客户端”。）

---

## 三、方式 B：手动两步

**步骤 1：上传项目**（需包含 server、mobile-web、scripts，否则手机端根路径会只返回 JSON）

```powershell
scp -r server mobile-web scripts root@104.244.90.202:/root/meis-deploy
```

提示输入密码时输入：**FHd8gWrTDTLb**

**步骤 2：SSH 登录并安装**

```powershell
ssh root@104.244.90.202
```

输入密码后，在服务器上执行：

```bash
cd /root/meis-deploy
chmod +x scripts/install-on-server.sh
sudo ./scripts/install-on-server.sh
```

脚本会：安装 Python 3.12、venv，创建用户 `meis`、构建手机端并复制到 server/static、创建 systemd 服务并开放 8001 端口。

---

## 四、步骤 3：配置环境变量（必做）

在服务器上编辑配置文件：

```bash
sudo nano /opt/meis/server/.env
```

至少设置（按您实际值修改）：

- `DEEPSEEK_API_KEY`：DeepSeek 对话 API Key
- `IMG_WEB_SITE_BASE_URL`：图片生成平台地址（若用现有 img_web_site，填其 API 根地址）
- `IMG_WEB_SITE_TOKEN`：若 img_web_site 需要鉴权，填 Token
- `SECRET_KEY`：改成随机字符串（生产环境必改）

保存后重启服务：

```bash
sudo systemctl restart meis-server
```

---

## 五、步骤 4：开放端口与访问

1. **云安全组 / 防火墙**  
   在云控制台（如 Vultr、阿里云等）为 104.244.90.202 放行 **TCP 8001**。

2. **本机验证**  
   浏览器访问：**http://104.244.90.202:8001**  
   - 若部署时已包含 mobile-web 并成功构建：根路径会打开**手机端网页**。  
   - 若根路径返回 `{"service":"multi-end-intelligent-service","docs":"/docs"}`：说明 `server/static` 未就绪（未上传 mobile-web 或构建未执行）。请用**方式 A**重新部署（会上传 server + mobile-web + scripts 并在服务器上构建），或见下方「手机端只看到 JSON 的排查」。  
   - API 文档：http://104.244.90.202:8001/docs  

3. **手机端只看到 JSON 的排查**  
   - 原因：服务端只有存在 `server/static` 且内含 `index.html` 时，根路径才返回手机端页面，否则返回上述 JSON。  
   - 解决：用 **方式 A** 执行 `.\scripts\deploy-to-server.ps1`（会同时上传 mobile-web 并在服务器执行 `install-on-server.sh` 构建并复制到 `server/static`）。若此前仅上传了 server，需重新部署一次完整流程。  

4. **手机端 / PC 端**  
   - 手机网页的 API 代理或配置里，把服务端地址改为：`http://104.244.90.202:8001`  
   - PC 端 `.env` 中：`SERVER_URL=http://104.244.90.202:8001`  

---

## 六、常用命令（在服务器上）

| 操作           | 命令 |
|----------------|------|
| 查看服务状态   | `sudo systemctl status meis-server` |
| 重启服务       | `sudo systemctl restart meis-server` |
| 查看最近日志   | `sudo journalctl -u meis-server -n 50 --no-pager` |
| 编辑配置       | `sudo nano /opt/meis/server/.env` |

---

## 七、如需 HTTPS 与域名

若要用域名并启用 HTTPS：

1. 在服务器安装 Nginx：`sudo apt install -y nginx`
2. 配置 Nginx 反向代理到 `127.0.0.1:8000`，并配置 SSL（如 Let’s Encrypt）。
3. 手机端 / PC 端改为访问 `https://您的域名`。

（具体 Nginx 与证书配置步骤可按您使用的域名和云厂商文档操作。）

---

## 八、您需要做的清单（简要）

1. 本机执行：`scp -r server root@104.244.90.202:/root/meis-server`（或使用 WinSCP 上传）。
2. 本机执行：`ssh root@104.244.90.202`，输入密码登录。
3. 服务器执行：`cd /root/meis-server && chmod +x scripts/install-on-server.sh && sudo ./scripts/install-on-server.sh`。
4. 服务器执行：`sudo nano /opt/meis/server/.env`，填写 API Key 等并保存，再执行 `sudo systemctl restart meis-server`。
5. 在云控制台为 104.244.90.202 放行 TCP 8000。
6. 浏览器访问 http://104.244.90.202:8000 验证；手机端与 PC 端将地址改为该服务器地址。

完成以上步骤即完成服务端在 104.244.90.202 的安装与部署。
