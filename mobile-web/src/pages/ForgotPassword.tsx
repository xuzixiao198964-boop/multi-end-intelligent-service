import { useState } from "react";

const API_BASE = "";

export function ForgotPassword() {
  const [email, setEmail] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [done, setDone] = useState("");
  const [resetUrl, setResetUrl] = useState("");

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError("");
    setDone("");
    setResetUrl("");
    if (!email.trim()) {
      setError("请输入注册时使用的邮箱");
      return;
    }
    setLoading(true);
    try {
      const res = await fetch(`${API_BASE}/api/v1/auth/forgot-password`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ email: email.trim() }),
      });
      const data = await res.json().catch(() => ({}));
      if (!res.ok) {
        setError(data.detail || "请求失败");
        return;
      }
      setDone(data.message || "若该邮箱已注册，将收到重置链接。");
      if (data.reset_url) setResetUrl(data.reset_url);
      if (data.reset_token) setResetUrl(`${window.location.origin}${window.location.pathname}?reset=${data.reset_token}`);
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
    ok: { color: "#0a0", marginTop: 8, fontSize: 14 },
  };

  return (
    <div style={style.container}>
      <h1 style={style.title}>通过邮箱找回密码</h1>
      <form onSubmit={handleSubmit}>
        <input
          type="email"
          placeholder="请输入注册时使用的邮箱"
          value={email}
          onChange={(e) => setEmail(e.target.value)}
          style={style.input}
          autoComplete="email"
        />
        {error && <p style={style.err}>{error}</p>}
        {done && <p style={style.ok}>{done}</p>}
        {resetUrl && (
          <p style={{ ...style.ok, wordBreak: "break-all" as const }}>
            或直接访问：<a href={resetUrl} style={{ color: "#1890ff" }}>重置密码链接</a>
          </p>
        )}
        <button type="submit" disabled={loading} style={style.btn}>
          {loading ? "提交中…" : "发送重置链接"}
        </button>
      </form>
      <a href="#" style={style.link} onClick={(e) => { e.preventDefault(); window.location.href = window.location.pathname + window.location.search; }}>
        返回登录
      </a>
    </div>
  );
}
