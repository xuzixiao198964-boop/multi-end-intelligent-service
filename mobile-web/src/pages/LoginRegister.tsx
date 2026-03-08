import { useState } from "react";
import { useAuth } from "../context/AuthContext";

const PASSWORD_HINT = "6～32 位，需包含大写、小写、数字、特殊字符";
const PASSWORD_MIN = 6;
const PASSWORD_MAX = 32;

function validatePassword(pwd: string): string | null {
  if (pwd.length < PASSWORD_MIN) return `密码至少 ${PASSWORD_MIN} 位`;
  if (pwd.length > PASSWORD_MAX) return `密码不超过 ${PASSWORD_MAX} 位`;
  if (!/[A-Z]/.test(pwd)) return "密码需包含大写字母";
  if (!/[a-z]/.test(pwd)) return "密码需包含小写字母";
  if (!/[0-9]/.test(pwd)) return "密码需包含数字";
  if (!/[^A-Za-z0-9]/.test(pwd)) return "密码需包含特殊字符（如 !@#$% 等）";
  return null;
}

type Tab = "login" | "register";

export function LoginRegister() {
  const { login, register, setGuest } = useAuth();
  const [tab, setTab] = useState<Tab>("login");
  const [username, setUsername] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [passwordConfirm, setPasswordConfirm] = useState("");
  const [regUsername, setRegUsername] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);
  const [registerDone, setRegisterDone] = useState<string | null>(null);

  const handleLogin = async (e: React.FormEvent) => {
    e.preventDefault();
    setError("");
    setLoading(true);
    try {
      await login(username.trim(), password);
    } catch (err) {
      setError(err instanceof Error ? err.message : "登录失败");
    } finally {
      setLoading(false);
    }
  };

  const handleRegister = async (e: React.FormEvent) => {
    e.preventDefault();
    setError("");
    setRegisterDone(null);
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
      const out = await register(email.trim(), password, passwordConfirm, regUsername.trim() || undefined);
      if (out.needVerify) {
        setRegisterDone(out.verifyUrl ? `请查收邮件点击验证链接，或访问：${out.verifyUrl}` : "请查收邮件完成验证后登录。");
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : "注册失败");
    } finally {
      setLoading(false);
    }
  };

  const handleGuest = async () => {
    setError("");
    setLoading(true);
    try {
      await setGuest();
    } catch {
      setError("游客模式开启失败");
    } finally {
      setLoading(false);
    }
  };

  const style = {
    container: { maxWidth: 400, margin: "0 auto", padding: 24 },
    title: { fontSize: "1.25rem", marginBottom: 16 },
    tabs: { display: "flex", gap: 8, marginBottom: 16 },
    tab: (active: boolean) =>
      ({ padding: "8px 16px", border: "none", background: active ? "#1890ff" : "#f0f0f0", color: active ? "#fff" : "#333", borderRadius: 8, cursor: "pointer" } as const),
    input: { width: "100%", padding: 12, marginBottom: 12, borderRadius: 8, border: "1px solid #ddd", boxSizing: "border-box" as const },
    btn: { width: "100%", padding: 12, borderRadius: 8, border: "none", background: "#1890ff", color: "#fff", fontSize: 16, cursor: "pointer" },
    btnGuest: { width: "100%", padding: 12, marginTop: 12, borderRadius: 8, border: "1px solid #1890ff", background: "#fff", color: "#1890ff", fontSize: 16, cursor: "pointer" },
    err: { color: "#c00", marginTop: 8 },
    ok: { color: "#0a0", marginTop: 8 },
  };

  return (
    <div style={style.container}>
      <h1 style={style.title}>多端智能服务</h1>
      <div style={style.tabs}>
        <button type="button" style={style.tab(tab === "login")} onClick={() => setTab("login")}>
          登录
        </button>
        <button type="button" style={style.tab(tab === "register")} onClick={() => setTab("register")}>
          注册
        </button>
      </div>

      {tab === "login" && (
        <form onSubmit={handleLogin}>
          <input
            type="text"
            placeholder="用户名或邮箱"
            value={username}
            onChange={(e) => setUsername(e.target.value)}
            style={style.input}
            autoComplete="username"
          />
          <input
            type="password"
            placeholder="密码"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            style={style.input}
            autoComplete="current-password"
          />
          {error && <p style={style.err}>{error}</p>}
          <button type="submit" disabled={loading} style={style.btn}>
            {loading ? "登录中…" : "登录"}
          </button>
          <p style={{ marginTop: 12, fontSize: 14 }}>
            <a href="#forgot" style={{ color: "#1890ff" }}>忘记密码？通过邮箱找回</a>
          </p>
        </form>
      )}

      {tab === "register" && (
        <form onSubmit={handleRegister}>
          <input
            type="email"
            placeholder="邮箱"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            style={style.input}
            autoComplete="email"
          />
          <input
            type="text"
            placeholder="用户名（可选）"
            value={regUsername}
            onChange={(e) => setRegUsername(e.target.value)}
            style={style.input}
            autoComplete="username"
          />
          <input
            type="password"
            placeholder="密码"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            style={style.input}
            autoComplete="new-password"
          />
          <p style={{ margin: "-6px 0 12px", color: "#888", fontSize: 12 }}>{PASSWORD_HINT}</p>
          <input
            type="password"
            placeholder="确认密码"
            value={passwordConfirm}
            onChange={(e) => setPasswordConfirm(e.target.value)}
            style={style.input}
            autoComplete="new-password"
          />
          {error && <p style={style.err}>{error}</p>}
          {registerDone && <p style={style.ok}>{registerDone}</p>}
          <button type="submit" disabled={loading} style={style.btn}>
            {loading ? "提交中…" : "注册"}
          </button>
        </form>
      )}

      <p style={{ marginTop: 24, color: "#666", fontSize: 14 }}>或</p>
      <button type="button" onClick={handleGuest} disabled={loading} style={style.btnGuest}>
        游客试用（限次）
      </button>
    </div>
  );
}
