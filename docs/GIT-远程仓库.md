# 在 Git 上创建远程仓库并推送代码

本地已完成：`git init`、首次提交。按下面步骤在 GitHub / Gitee / GitLab 创建远程仓库并推送。

---

## 一、在 Git 平台创建空仓库

1. 登录 **GitHub**（或 Gitee / GitLab）。
2. 点击 **New repository**（或「新建仓库」）。
3. 填写：
   - **Repository name**：例如 `multi-end-intelligent-service`
   - **Description**（可选）：多端智能服务
   - 选择 **Public**
   - **不要**勾选 "Add a README"（保持空仓库）。
4. 点击 **Create repository**。

---

## 二、在本地添加远程并推送

创建好后，页面上会给出仓库地址，例如：

- HTTPS：`https://github.com/你的用户名/multi-end-intelligent-service.git`
- SSH：`git@github.com:你的用户名/multi-end-intelligent-service.git`

在 **Git Bash** 中执行（把下面的地址换成你的实际地址）：

```bash
cd /e/work/multi-end-intelligent-service

# 添加远程仓库（名称一般为 origin）
git remote add origin https://github.com/你的用户名/multi-end-intelligent-service.git

# 推送并设置上游分支（首次推送）
git push -u origin master
```

若使用 **SSH**：

```bash
git remote add origin git@github.com:你的用户名/multi-end-intelligent-service.git
git push -u origin master
```

若平台默认分支是 **main**，可先改名再推送：

```bash
git branch -M main
git remote add origin https://github.com/你的用户名/multi-end-intelligent-service.git
git push -u origin main
```

---

## 三、后续提交与推送

```bash
git add .
git commit -m "描述本次修改"
git push
```
