import { useState, useEffect, useRef } from "react";
import { useAuth } from "../context/AuthContext";

const API_BASE = "";
const POLL_INTERVAL_MS = 2000;

interface ResultViewProps {
  requestId: string | null;
}

interface ResultData {
  request_id: string;
  status: string;
  result?: Record<string, unknown> | null;
  debug_summary?: Record<string, unknown> | null;
  message?: string | null;
  progress?: string | null;
}

export function ResultView({ requestId }: ResultViewProps) {
  const { authHeaders } = useAuth();
  const [data, setData] = useState<ResultData | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const timerRef = useRef<ReturnType<typeof setInterval> | null>(null);

  const fetchResult = async () => {
    if (!requestId) return;
    try {
      const res = await fetch(`${API_BASE}/api/v1/requests/${requestId}`, { headers: authHeaders() });
      if (!res.ok) throw new Error(res.statusText);
      const json: ResultData = await res.json();
      setData(json);
      setError(null);
      return json;
    } catch (e) {
      setError(e instanceof Error ? e.message : "获取结果失败");
      return null;
    }
  };

  useEffect(() => {
    if (!requestId) return;
    setLoading(true);
    fetchResult().then((first) => {
      setLoading(false);
      if (!first) return;
      const shouldPoll = first.status === "pending" || first.status === "processing";
      if (!shouldPoll) return;
      timerRef.current = setInterval(async () => {
        const next = await fetchResult();
        if (next && next.status !== "pending" && next.status !== "processing" && timerRef.current) {
          clearInterval(timerRef.current);
          timerRef.current = null;
        }
      }, POLL_INTERVAL_MS);
    });
    return () => {
      if (timerRef.current) clearInterval(timerRef.current);
    };
  }, [requestId]);

  if (!requestId) {
    return <p style={{ color: "#666" }}>请先在「需求输入」中提交一条需求。</p>;
  }

  if (loading && !data) return <p>加载中…</p>;
  if (error && !data) return <p style={{ color: "#c00" }}>{error}</p>;
  if (!data) return null;

  const { status, result, debug_summary, message, progress } = data;
  const isDone = status === "done" || status === "failed";

  return (
    <div>
      <div style={{ marginBottom: 12 }}>
        <strong>请求 ID</strong> {requestId}
        <span style={{ marginLeft: 12, color: status === "done" ? "#52c41a" : status === "failed" ? "#ff4d4f" : "#1890ff" }}>
          {status === "pending" && "排队中"}
          {status === "processing" && "处理中"}
          {status === "done" && "已完成"}
          {status === "failed" && "失败"}
        </span>
      </div>
      {progress && !isDone && (
        <p style={{ color: "#1890ff", marginBottom: 8 }}>{progress}</p>
      )}
      {message && <p style={{ marginBottom: 8 }}>{message}</p>}

      {result && Object.keys(result).length > 0 && (
        <section style={{ marginTop: 16, padding: 12, background: "#f9f9f9", borderRadius: 8 }}>
          <h3 style={{ marginTop: 0, fontSize: "1rem" }}>业务结果</h3>
          {result.content != null && (
            <div style={{ whiteSpace: "pre-wrap", wordBreak: "break-word" }}>{String(result.content)}</div>
          )}
          {Array.isArray(result.image_urls) && result.image_urls.length > 0 && (
            <div style={{ display: "flex", flexWrap: "wrap", gap: 8 }}>
              {result.image_urls.map((url, i) => (
                <a key={i} href={url} target="_blank" rel="noopener noreferrer" style={{ display: "block" }}>
                  <img src={url} alt="" style={{ maxWidth: "100%", height: "auto", maxHeight: 280, borderRadius: 8 }} />
                </a>
              ))}
            </div>
          )}
          {result.video_url != null && (
            <div>
              <a href={String(result.video_url)} target="_blank" rel="noopener noreferrer" style={{ marginRight: 8 }}>
                打开视频
              </a>
              <video
                src={String(result.video_url)}
                controls
                style={{ maxWidth: "100%", borderRadius: 8 }}
              />
            </div>
          )}
          {(result.output != null || result.error != null) && (
            <pre style={{ whiteSpace: "pre-wrap", wordBreak: "break-all", fontSize: 14 }}>
              {result.output != null ? String(result.output) : ""}
              {result.error != null ? `\n错误: ${result.error}` : ""}
            </pre>
          )}
          {!result.content && !(result.image_urls as string[] | undefined)?.length && result.video_url == null && result.output == null && result.error == null && (
            <pre style={{ whiteSpace: "pre-wrap", wordBreak: "break-all" }}>{JSON.stringify(result, null, 2)}</pre>
          )}
        </section>
      )}

      {debug_summary && Object.keys(debug_summary).length > 0 && (
        <section style={{ marginTop: 16, padding: 12, background: "#fffbe6", borderRadius: 8, border: "1px solid #ffe58f" }}>
          <h3 style={{ marginTop: 0, fontSize: "1rem" }}>调试反馈</h3>
          {debug_summary.wireshark != null && (
            <div style={{ marginBottom: 8 }}>
              <strong>抓包</strong>
              <pre style={{ whiteSpace: "pre-wrap", fontSize: 12, marginTop: 4 }}>{JSON.stringify(debug_summary.wireshark, null, 2)}</pre>
            </div>
          )}
          {debug_summary.vlc_verify != null && (
            <div style={{ marginBottom: 8 }}>
              <strong>播放验证</strong>
              <pre style={{ whiteSpace: "pre-wrap", fontSize: 12, marginTop: 4 }}>{JSON.stringify(debug_summary.vlc_verify, null, 2)}</pre>
            </div>
          )}
          {debug_summary.console != null && (
            <div style={{ marginBottom: 8 }}>
              <strong>控制台</strong>
              <pre style={{ whiteSpace: "pre-wrap", fontSize: 12, marginTop: 4 }}>{String(debug_summary.console)}</pre>
            </div>
          )}
          {debug_summary.hint != null && <p style={{ margin: 0 }}>{String(debug_summary.hint)}</p>}
          {Object.keys(debug_summary).filter((k) => !["wireshark", "vlc_verify", "console", "hint"].includes(k)).length > 0 && (
            <pre style={{ whiteSpace: "pre-wrap", fontSize: 12, marginTop: 8 }}>{JSON.stringify(debug_summary, null, 2)}</pre>
          )}
        </section>
      )}
    </div>
  );
}
