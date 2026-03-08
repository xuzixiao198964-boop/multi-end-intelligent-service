"""
PC 端登录/注册窗口，与网页端一致的逻辑：登录、注册（邮箱、密码确认、密码规则）、忘记密码入口。
"""
import logging
import re
import sys
from pathlib import Path

import httpx

logger = logging.getLogger(__name__)

# 与网页端一致
PASSWORD_HINT = "6～32 位，需包含大写、小写、数字、特殊字符"
PASSWORD_MIN = 6
PASSWORD_MAX = 32


def _validate_password(pwd: str) -> str | None:
    if len(pwd) < PASSWORD_MIN:
        return f"密码至少 {PASSWORD_MIN} 位"
    if len(pwd) > PASSWORD_MAX:
        return f"密码不超过 {PASSWORD_MAX} 位"
    if not re.search(r"[A-Z]", pwd):
        return "密码需包含大写字母"
    if not re.search(r"[a-z]", pwd):
        return "密码需包含小写字母"
    if not re.search(r"[0-9]", pwd):
        return "密码需包含数字"
    if not re.search(r"[^A-Za-z0-9]", pwd):
        return "密码需包含特殊字符（如 !@#$% 等）"
    return None


def _env_dir() -> Path:
    """与 config 一致：exe 时取 exe 所在目录，否则取项目根。"""
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parents[1]


def _save_token_to_env(token: str) -> None:
    """将 token 写入 .env（更新或追加 MEIS_TOKEN）。"""
    base = _env_dir()
    env_path = base / ".env"
    lines: list[str] = []
    found = False
    if env_path.exists():
        for line in env_path.read_text(encoding="utf-8", errors="replace").splitlines():
            if line.strip().startswith("MEIS_TOKEN="):
                lines.append(f"MEIS_TOKEN={token}\n")
                found = True
            else:
                lines.append(line.rstrip("\n") + "\n")
    if not found:
        lines.append(f"MEIS_TOKEN={token}\n")
    env_path.write_text("".join(lines), encoding="utf-8")


def run_login_register_ui(server_url: str) -> str | None:
    """
    显示登录/注册窗口，与网页端一致逻辑。成功登录或注册后返回 access_token，否则返回 None。
    """
    try:
        import tkinter as tk
        from tkinter import ttk, messagebox
    except ImportError:
        logger.warning("tkinter 不可用，跳过登录窗口。请使用 .env 配置 MEIS_TOKEN 或 MEIS_USERNAME/MEIS_PASSWORD")
        return None

    root = tk.Tk()
    root.title("多端智能服务 - 登录/注册")
    root.geometry("420x480")
    root.resizable(True, True)

    api_base = server_url.rstrip("/")
    result_holder: list[str | None] = [None]  # 用 list 以便在闭包中赋值

    def open_forgot():
        import webbrowser
        webbrowser.open(f"{api_base}#forgot")

    # 错误/成功提示
    msg_var = tk.StringVar()
    msg_label = ttk.Label(root, textvariable=msg_var, foreground="red", wraplength=360)
    msg_label.pack(pady=(8, 0), padx=20, fill=tk.X)

    def show_msg(text: str, is_error: bool = True):
        msg_var.set(text)
        msg_label.config(foreground="red" if is_error else "green")

    def clear_msg():
        msg_var.set("")
        msg_label.config(foreground="red")

    # 登录
    def do_login(username: str, password: str) -> bool:
        clear_msg()
        if not username.strip():
            show_msg("请输入用户名或邮箱")
            return False
        try:
            r = httpx.post(
                f"{api_base}/api/v1/auth/login",
                json={"username": username.strip(), "password": password},
                timeout=15.0,
            )
            data = r.json() if r.headers.get("content-type", "").startswith("application/json") else {}
            if r.status_code == 200 and data.get("access_token"):
                result_holder[0] = (data.get("access_token") or "").strip()
                return True
            show_msg(data.get("detail", "登录失败") or f"HTTP {r.status_code}")
            return False
        except Exception as e:
            show_msg(f"请求失败: {e}")
            return False

    # 注册
    def do_register(email: str, username: str, password: str, password_confirm: str) -> bool:
        clear_msg()
        if not email.strip():
            show_msg("请输入邮箱")
            return False
        if password != password_confirm:
            show_msg("两次输入的密码不一致")
            return False
        err = _validate_password(password)
        if err:
            show_msg(err)
            return False
        try:
            r = httpx.post(
                f"{api_base}/api/v1/auth/register",
                json={
                    "email": email.strip(),
                    "password": password,
                    "password_confirm": password_confirm,
                    "username": username.strip() or None,
                },
                timeout=15.0,
            )
            data = r.json() if r.headers.get("content-type", "").startswith("application/json") else {}
            if r.status_code == 200:
                if data.get("access_token"):
                    result_holder[0] = (data.get("access_token") or "").strip()
                    return True
                if data.get("email_verification_required"):
                    show_msg("注册成功，请查收邮件验证后登录。", is_error=False)
                    return False
                show_msg(data.get("message", "注册成功"), is_error=False)
                return False
            show_msg(data.get("detail", "注册失败") or f"HTTP {r.status_code}")
            return False
        except Exception as e:
            show_msg(f"请求失败: {e}")
            return False

    # 主区域：笔记本（登录 / 注册）
    notebook = ttk.Notebook(root)
    notebook.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)

    # ---- 登录 ----
    login_frame = ttk.Frame(notebook, padding=10)
    notebook.add(login_frame, text="登录")
    ttk.Label(login_frame, text="用户名或邮箱").pack(anchor=tk.W)
    login_username = ttk.Entry(login_frame, width=40)
    login_username.pack(fill=tk.X, pady=(0, 8))
    ttk.Label(login_frame, text="密码").pack(anchor=tk.W)
    login_password = ttk.Entry(login_frame, width=40, show="*")
    login_password.pack(fill=tk.X, pady=(0, 8))
    ttk.Button(login_frame, text="忘记密码？通过邮箱找回", command=open_forgot).pack(anchor=tk.W, pady=(0, 8))
    def on_login():
        if do_login(login_username.get(), login_password.get()):
            _save_token_to_env(result_holder[0])
            root.quit()
            root.destroy()
    ttk.Button(login_frame, text="登录", command=on_login).pack(pady=8)

    # ---- 注册 ----
    reg_frame = ttk.Frame(notebook, padding=10)
    notebook.add(reg_frame, text="注册")
    ttk.Label(reg_frame, text="邮箱").pack(anchor=tk.W)
    reg_email = ttk.Entry(reg_frame, width=40)
    reg_email.pack(fill=tk.X, pady=(0, 8))
    ttk.Label(reg_frame, text="用户名（可选）").pack(anchor=tk.W)
    reg_username = ttk.Entry(reg_frame, width=40)
    reg_username.pack(fill=tk.X, pady=(0, 8))
    ttk.Label(reg_frame, text="密码").pack(anchor=tk.W)
    reg_password = ttk.Entry(reg_frame, width=40, show="*")
    reg_password.pack(fill=tk.X, pady=(0, 4))
    ttk.Label(reg_frame, text=PASSWORD_HINT, font=("", 8), foreground="gray").pack(anchor=tk.W, pady=(0, 8))
    ttk.Label(reg_frame, text="确认密码").pack(anchor=tk.W)
    reg_confirm = ttk.Entry(reg_frame, width=40, show="*")
    reg_confirm.pack(fill=tk.X, pady=(0, 8))
    def on_register():
        if do_register(reg_email.get(), reg_username.get(), reg_password.get(), reg_confirm.get()):
            _save_token_to_env(result_holder[0])
            root.quit()
            root.destroy()
    ttk.Button(reg_frame, text="注册", command=on_register).pack(pady=8)

    # 游客 / 跳过
    skip_frame = ttk.Frame(root, padding=10)
    skip_frame.pack(fill=tk.X)
    def skip_and_exit():
        result_holder[0] = None
        root.quit()
        root.destroy()
    ttk.Button(skip_frame, text="暂不登录（游客模式，限次）", command=skip_and_exit).pack()

    root.mainloop()
    return result_holder[0]
