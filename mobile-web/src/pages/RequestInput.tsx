import { useState, useEffect } from "react";
import { useAuth } from "../context/AuthContext";

const TYPE_TAGS = [
  { id: "conversation", label: "对话" },
  { id: "image", label: "生成图片" },
  { id: "video", label: "视频生成" },
  { id: "programming", label: "编程部署" },
] as const;

type TypeId = (typeof TYPE_TAGS)[number]["id"];

const API_BASE = "";

interface Device {
  device_id: string;
  device_code: string;
  name?: string;
  online: boolean;
}

interface RequestInputProps {
  onSubmitted: (requestId: string) => void;
}

export function RequestInput({ onSubmitted }: RequestInputProps) {
  const { authHeaders, user } = useAuth();
  const [text, setText] = useState("");
  const [typeHint, setTypeHint] = useState<TypeId | null>(null);
  const [deviceId, setDeviceId] = useState("");
  const [devices, setDevices] = useState<Device[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    fetch(`${API_BASE}/api/v1/devices`, { headers: authHeaders() })
      .then((r) => r.json())
      .then((d) => setDevices(Array.isArray(d) ? d : []))
      .catch(() => setDevices([]));
  }, [authHeaders]);

  const submit = async () => {
    if (!text.trim()) return;
    setError(null);
    setLoading(true);
    try {
      const res = await fetch(`${API_BASE}/api/v1/requests`, {
        method: "POST",
        headers: authHeaders(),
        body: JSON.stringify({
          text: text.trim(),
          type_hint: typeHint || undefined,
          device_id: deviceId || undefined,
        }),
      });
      if (!res.ok) {
        const data = await res.json().catch(() => ({}));
        throw new Error(data.detail || res.statusText);
      }
      const data = await res.json();
      onSubmitted(data.request_id);
    } catch (e) {
      setError(e instanceof Error ? e.message : "请求失败");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div>
      <p style={{ marginBottom: 8, color: "#666" }}>需求类型（可选）</p>
      <div style={{ display: "flex", flexWrap: "wrap", gap: 8, marginBottom: 16 }}>
        {TYPE_TAGS.map((t) => (
          <button
            key={t.id}
            type="button"
            onClick={() => setTypeHint(typeHint === t.id ? null : t.id)}
            style={{
              padding: "6px 12px",
              borderRadius: 20,
              border: typeHint === t.id ? "2px solid #1890ff" : "1px solid #ddd",
              background: typeHint === t.id ? "#e6f7ff" : "#fff",
            }}
          >
            {t.label}
          </button>
        ))}
      </div>

      <label style={{ display: "block", marginBottom: 4 }}>输入需求</label>
      <textarea
        value={text}
        onChange={(e) => setText(e.target.value)}
        placeholder="输入对话、图片描述、视频描述或编程/部署需求..."
        rows={4}
        style={{ width: "100%", padding: 12, borderRadius: 8, border: "1px solid #ddd", fontSize: 16 }}
      />

      <div style={{ marginTop: 12 }}>
        <label style={{ display: "block", marginBottom: 4, color: "#666" }}>PC 设备（编程/部署时必选）</label>
        {devices.length > 0 ? (
          <select
            value={deviceId}
            onChange={(e) => setDeviceId(e.target.value)}
            style={{ width: "100%", padding: 10, borderRadius: 8, border: "1px solid #ddd" }}
          >
            <option value="">请选择设备</option>
            {devices.map((d) => (
              <option key={d.device_id} value={d.device_id}>
                {d.name || d.device_id} {d.online ? "在线" : "离线"}
              </option>
            ))}
          </select>
        ) : (
          <input
            type="text"
            value={deviceId}
            onChange={(e) => setDeviceId(e.target.value)}
            placeholder="输入设备 ID 或先在「设备绑定」中绑定 PC"
            style={{ width: "100%", padding: 10, borderRadius: 8, border: "1px solid #ddd" }}
          />
        )}
      </div>

      {user && devices.length === 0 && (
        <p style={{ color: "#888", marginTop: 8, fontSize: 14 }}>编程/部署需先绑定 PC：在 PC 端使用本账号登录即可自动绑定。</p>
      )}
      {error && <p style={{ color: "#c00", marginTop: 8 }}>{error}</p>}

      <button
        type="button"
        onClick={submit}
        disabled={loading}
        style={{
          marginTop: 16,
          width: "100%",
          padding: 14,
          borderRadius: 8,
          border: "none",
          background: loading ? "#ccc" : "#1890ff",
          color: "#fff",
          fontSize: 16,
        }}
      >
        {loading ? "提交中…" : "提交"}
      </button>
    </div>
  );
}
