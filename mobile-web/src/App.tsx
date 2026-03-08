import { useState, useEffect } from "react";
import { AuthProvider, useAuth } from "./context/AuthContext";
import { RequestInput } from "./pages/RequestInput";
import { ResultView } from "./pages/ResultView";
import { DeviceBind } from "./pages/DeviceBind";
import { LoginRegister } from "./pages/LoginRegister";
import { ForgotPassword } from "./pages/ForgotPassword";
import { ResetPassword } from "./pages/ResetPassword";

const API_BASE = "";

type Tab = "input" | "result" | "device";

function AppContent() {
  const { user, isGuest, guestQuotaRemaining, logout, refreshQuota, authHeaders } = useAuth();
  const [tab, setTab] = useState<Tab>("input");
  const [lastRequestId, setLastRequestId] = useState<string | null>(null);
  const [boundDevice, setBoundDevice] = useState<{ device_id: string; name?: string; online: boolean } | null>(null);

  const hasAuth = !!user || isGuest;

  useEffect(() => {
    if (user) {
      fetch(`${API_BASE}/api/v1/devices/mine`, { headers: authHeaders() })
        .then((r) => (r.ok ? r.json() : null))
        .then((d) => setBoundDevice(d))
        .catch(() => setBoundDevice(null));
    } else {
      setBoundDevice(null);
    }
  }, [user, authHeaders]);

  if (!hasAuth) {
    const params = typeof window !== "undefined" ? new URLSearchParams(window.location.search) : new URLSearchParams();
    const resetToken = params.get("reset");
    if (resetToken) return <ResetPassword token={resetToken} />;
    if (typeof window !== "undefined" && window.location.hash === "#forgot") return <ForgotPassword />;
    return <LoginRegister />;
  }

  const headerStyle = {
    display: "flex",
    justifyContent: "space-between",
    alignItems: "center",
    flexWrap: "wrap" as const,
    gap: 8,
    padding: "12px 16px",
    borderBottom: "1px solid #eee",
    background: "#fafafa",
  };
  const userText = user ? `${user.username}（${user.email}）` : `游客试用（剩余 ${guestQuotaRemaining} 次）`;
  const bindText = boundDevice
    ? `已绑定 PC：${boundDevice.name || boundDevice.device_id} ${boundDevice.online ? "在线" : "离线"}`
    : "未绑定 PC（PC 端使用同一账号登录即自动绑定）";

  return (
    <div style={{ minHeight: "100vh", display: "flex", flexDirection: "column" }}>
      <header style={headerStyle}>
        <div>
          <strong>多端智能服务</strong>
          <span style={{ marginLeft: 8, color: "#666", fontSize: 14 }}>{userText}</span>
        </div>
        {user && <button type="button" onClick={logout} style={{ padding: "6px 12px", border: "1px solid #ccc", borderRadius: 6, background: "#fff" }}>退出</button>}
      </header>

      {/* 展示区域：可放轮播、公告等 */}
      <section style={{ padding: "12px 16px", background: "linear-gradient(180deg, #e6f7ff 0%, #fff 60px)", minHeight: 60 }}>
        <p style={{ margin: 0, color: "#666", fontSize: 14 }}>{bindText}</p>
      </section>

      <nav style={{ display: "flex", gap: 8, padding: "12px 16px", borderBottom: "1px solid #eee" }}>
        <button
          type="button"
          onClick={() => setTab("input")}
          style={{ padding: "8px 12px", borderRadius: 8, border: tab === "input" ? "2px solid #1890ff" : "1px solid #ddd" }}
        >
          需求输入
        </button>
        <button
          type="button"
          onClick={() => setTab("result")}
          style={{ padding: "8px 12px", borderRadius: 8, border: tab === "result" ? "2px solid #1890ff" : "1px solid #ddd" }}
        >
          结果
        </button>
        {user && (
          <button
            type="button"
            onClick={() => { setTab("device"); fetch(`${API_BASE}/api/v1/devices/mine`, { headers: authHeaders() }).then(r => r.ok ? r.json() : null).then(setBoundDevice); }}
            style={{ padding: "8px 12px", borderRadius: 8, border: tab === "device" ? "2px solid #1890ff" : "1px solid #ddd" }}
          >
            设备绑定
          </button>
        )}
      </nav>

      <main style={{ flex: 1, padding: "12px 16px", paddingBottom: 80 }}>
        {tab === "input" && (
          <RequestInput
            onSubmitted={(id) => {
              setLastRequestId(id);
              setTab("result");
              if (isGuest) refreshQuota();
            }}
          />
        )}
        {tab === "result" && <ResultView requestId={lastRequestId} />}
        {tab === "device" && user && <DeviceBind boundDevice={boundDevice} onUnbound={() => setBoundDevice(null)} />}
      </main>
    </div>
  );
}

export default function App() {
  return (
    <AuthProvider>
      <AppContent />
    </AuthProvider>
  );
}
