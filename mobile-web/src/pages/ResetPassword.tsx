import { useState } from "react";

const API_BASE = "";
const PASSWORD_HINT = "6～32 位，需包含大写、小写、数字、特殊字符";

function validatePassword(pwd: string): string | null {
  if (pwd.length < 6) return "密码至少 6 位";
  if (pwd.length > 32) return "密码不超过 32 位";
  if (!/[A-Z]/.test(pwd)) return "密码需包含大写字母";
  if (!/[a-z]/.test(pwd)) return "密码需包含小写字母";
  if (!/[0-9]/.test(pwd)) return "密码需包含数字";
  if (!/[^A-Za-z0-9]/.test(pwd)) return "密码需包含特殊字符（如 !@#$% 等）";
  return null;
}

interface ResetPasswordProps {
  token: string;
}

export function ResetPassword({ token }: ResetPasswordProps) {
  const [password, setPassword] = useState("");
  const [passwordConfirm, setPasswordConfirm] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [done, setDone] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError("");
    if (password !== passwordConfirm) {
      setError("两次输入的密码不一致");
      return;
    }
    const pwdErr = validatePassword(password);
    if (pwdErr) {
      setError(pwdErr);
      return;
    }
    setLoading(true);
    try {
      const res = await fetch(`${API_BASE}/api/v1/auth/reset-password`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ token, new_password: password }),
      });
      const data = await res.json().catch(() => ({}));
      if (!res.ok) {
        setError(data.detail || "重置失败");
        return;
      }
      setDone(true);
      window.history.replaceState({}, "", window.location.pathname);
    } catch {
      setError("网络错误");
    } finally {
      setLoading(false);
    }
  };

  const style = {
    container: { maxWidth: 400, margin: "0 auto", padding: 24 },
    title: { fontSize: "1.25rem", marginBottom: 16 },
    input: { width: "100%", padding: 12, marginBottom: 12, borderRadius: 8, border: "1px solid #ddd", boxSizing: "border-box" as const },
    btn: { width: "100%", padding: 12, borderRadius: 8, border: "none", background: "#1890ff", color: "#fff", fontSize: 16, cursor: "pointer" },
    link: { display: "block", marginTop: 16, color: "#1890ff", fontSize: 14 },
    err: { color: "#c00", marginTop: 8 },
    ok: { color: "#0a0", marginTop: 8 },
  };

  if (done) {
    return (
      <div style={style.container}>
        <p style={style.ok}>密码已重置，请使用新密码登录。</p>
        <a href="#" style={style.link} onClick={(e) => { e.preventDefault(); window.location.reload(); }}>
          去登录
        </a>
      </div>
    );
  }

  return (
    <div style={style.container}>
      <h1 style={style.title}>设置新密码</h1>
      <form onSubmit={handleSubmit}>
        <input
          type="password"
          placeholder="新密码"
          value={password}
          onChange={(e) => setPassword(e.target.value)}
          style={style.input}
          autoComplete="new-password"
        />
        <p style={{ margin: "-6px 0 12px", color: "#888", fontSize: 12 }}>{PASSWORD_HINT}</p>
        <input
          type="password"
          placeholder="确认新密码"
          value={passwordConfirm}
          onChange={(e) => setPasswordConfirm(e.target.value)}
          style={style.input}
          autoComplete="new-password"
        />
        {error && <p style={style.err}>{error}</p>}
        <button type="submit" disabled={loading} style={style.btn}>
          {loading ? "提交中…" : "确认重置"}
        </button>
      </form>
      <a href="#" style={style.link} onClick={(e) => { e.preventDefault(); window.location.href = window.location.pathname; }}>
        返回登录
      </a>
    </div>
  );
}
