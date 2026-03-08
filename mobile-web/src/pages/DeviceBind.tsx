import { useAuth } from "../context/AuthContext";

const API_BASE = "";

interface DeviceBindProps {
  boundDevice: { device_id: string; device_code?: string; name?: string; online: boolean } | null;
  onUnbound: () => void;
}

export function DeviceBind({ boundDevice, onUnbound }: DeviceBindProps) {
  const { authHeaders } = useAuth();

  const unbind = async () => {
    if (!confirm("确定解绑当前 PC？")) return;
    try {
      const res = await fetch(`${API_BASE}/api/v1/devices/mine`, {
        method: "DELETE",
        headers: authHeaders(),
      });
      if (res.ok) onUnbound();
    } catch {
      // ignore
    }
  };

  return (
    <div>
      <p style={{ color: "#666", marginBottom: 12 }}>
        绑定关系为一对一：一个账号只能绑定一台 PC，PC 端使用同一账号登录即自动完成绑定。
      </p>
      {boundDevice ? (
        <div style={{ padding: 16, border: "1px solid #eee", borderRadius: 8 }}>
          <p style={{ margin: "0 0 8px" }}>
            <strong>当前绑定 PC</strong>：{boundDevice.name || boundDevice.device_id} {boundDevice.online ? "（在线）" : "（离线）"}
          </p>
          <button
            type="button"
            onClick={unbind}
            style={{ padding: "8px 16px", color: "#c00", border: "1px solid #c00", borderRadius: 6, background: "#fff" }}
          >
            解绑
          </button>
        </div>
      ) : (
        <p style={{ color: "#888" }}>暂无绑定。请在 PC 端使用本账号登录，即可自动绑定。</p>
      )}
    </div>
  );
}
