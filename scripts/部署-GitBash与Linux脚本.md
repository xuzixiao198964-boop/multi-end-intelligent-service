# 部署：Git Bash 执行步骤 + Linux 脚本

## 一、在 Git Bash 中执行（本机 Windows）

在项目根目录打开 Git Bash，按顺序执行。

### 1. 进入项目根目录

```bash
cd /e/work/multi-end-intelligent-service
```

### 2. 上传 server、mobile-web、scripts 到服务器

```bash
scp -r -o StrictHostKeyChecking=accept-new server mobile-web scripts root@104.244.90.202:/root/meis-deploy/
```

提示 `password:` 时输入服务器 root 密码。

### 3. SSH 登录并在服务器上执行安装脚本

```bash
ssh -o StrictHostKeyChecking=accept-new root@104.244.90.202 "cd /root/meis-deploy && chmod +x scripts/install-on-server.sh && sudo ./scripts/install-on-server.sh"
```

再次输入密码。脚本会在 Linux 上完成：安装依赖、构建手机端、部署并启动服务。

### 4. 完成后访问

- API + 手机端网页：**http://104.244.90.202:8001**
- API 文档：**http://104.244.90.202:8001/docs**

---

## 二、一键执行（Git Bash 一条命令完成上述 2+3）

若已进入项目根目录，可直接：

```bash
bash scripts/deploy-to-server.sh
```

会依次执行上传和服务器安装，共提示两次密码。

---

## 三、Linux 服务器上的脚本

以下脚本需在 **Linux 服务器** 上使用（上传完成后在服务器上执行）。

### 3.1 完整安装脚本（推荐）

上传后代码在 `/root/meis-deploy`，在服务器上执行：

```bash
cd /root/meis-deploy
chmod +x scripts/install-on-server.sh
sudo ./scripts/install-on-server.sh
```

脚本内容见项目内 `scripts/install-on-server.sh`。

### 3.2 仅补全手机端 static（已部署过、根路径仍返回 JSON 时）

若服务已部署但当时未包含 mobile-web，根路径会返回 JSON。在服务器上执行下面脚本即可只构建手机端并写入 `server/static`、重启服务。

**用法（在服务器上）：**

```bash
# 代码已在 /root/meis-deploy 时
sudo bash /root/meis-deploy/scripts/linux-fix-mobile-static.sh
```

脚本内容见下一节的 `linux-fix-mobile-static.sh`。

---

## 四、Linux 脚本全文（可保存到服务器执行）

### 完整安装：`scripts/install-on-server.sh`

见仓库内文件：`scripts/install-on-server.sh`（安装系统依赖、Python/Node、构建 mobile-web、部署到 `/opt/meis/server`、配置 systemd、开放 8001）。

### 仅补全 static：`scripts/linux-fix-mobile-static.sh`

仓库内已提供 `scripts/linux-fix-mobile-static.sh`，上传时会一并传到服务器。在服务器上执行：

```bash
chmod +x /root/meis-deploy/scripts/linux-fix-mobile-static.sh
sudo /root/meis-deploy/scripts/linux-fix-mobile-static.sh
```
