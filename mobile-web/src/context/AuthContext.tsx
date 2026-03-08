import React, { createContext, useContext, useState, useCallback, useEffect } from "react";

const API_BASE = "";

export interface UserMe {
  user_id: string;
  email: string;
  username: string;
  email_verified: boolean;
}

type AuthState = {
  token: string | null;
  user: UserMe | null;
  guestId: string | null;
  guestQuotaRemaining: number;
  isGuest: boolean;
};

const defaultState: AuthState = {
  token: null,
  user: null,
  guestId: null,
  guestQuotaRemaining: 0,
  isGuest: false,
};

type AuthContextType = AuthState & {
  login: (username: string, password: string) => Promise<void>;
  register: (email: string, password: string, passwordConfirm: string, username?: string) => Promise<{ needVerify?: boolean; verifyUrl?: string }>;
  logout: () => void;
  setGuest: () => Promise<void>;
  refreshQuota: () => Promise<void>;
  refreshMe: () => Promise<void>;
  authHeaders: () => Record<string, string>;
};

const AuthContext = createContext<AuthContextType | null>(null);

const TOKEN_KEY = "meis_token";
const GUEST_ID_KEY = "meis_guest_id";
const IS_GUEST_KEY = "meis_is_guest";

function loadStored(): Partial<AuthState> {
  const token = localStorage.getItem(TOKEN_KEY);
  const guestId = localStorage.getItem(GUEST_ID_KEY);
  const isGuest = localStorage.getItem(IS_GUEST_KEY) === "1";
  return { token, guestId, isGuest };
}

export function AuthProvider({ children }: { children: React.ReactNode }) {
  const [state, setState] = useState<AuthState>(() => ({
    ...defaultState,
    ...loadStored(),
    guestQuotaRemaining: 0,
  }));

  const refreshQuota = useCallback(async () => {
    const gid = state.guestId || localStorage.getItem(GUEST_ID_KEY);
    if (!gid) return;
    try {
      const res = await fetch(`${API_BASE}/api/v1/auth/guest-quota`, {
        headers: { "X-Guest-Id": gid },
      });
      if (res.ok) {
        const d = await res.json();
        setState((s) => ({ ...s, guestQuotaRemaining: d.remaining ?? 0 }));
      }
    } catch {
      setState((s) => ({ ...s, guestQuotaRemaining: 0 }));
    }
  }, [state.guestId]);

  const refreshMe = useCallback(async () => {
    const token = state.token || localStorage.getItem(TOKEN_KEY);
    if (!token) return;
    try {
      const res = await fetch(`${API_BASE}/api/v1/auth/me`, {
        headers: { Authorization: `Bearer ${token}` },
      });
      if (res.ok) {
        const user = await res.json();
        setState((s) => ({ ...s, user }));
      } else {
        localStorage.removeItem(TOKEN_KEY);
        setState((s) => ({ ...s, token: null, user: null }));
      }
    } catch {
      setState((s) => ({ ...s, user: null }));
    }
  }, [state.token]);

  useEffect(() => {
    if (state.token) refreshMe();
  }, [state.token]);

  useEffect(() => {
    if (state.guestId || state.isGuest) refreshQuota();
  }, [state.guestId, state.isGuest]);

  // 邮箱验证链接：?verify=xxx
  useEffect(() => {
    const params = new URLSearchParams(window.location.search);
    const verify = params.get("verify");
    if (!verify) return;
    (async () => {
      try {
        const res = await fetch(`${API_BASE}/api/v1/auth/verify-email?verify=${encodeURIComponent(verify)}`);
        if (res.ok) {
          const data = await res.json();
          if (data.access_token && data.user) {
            localStorage.setItem(TOKEN_KEY, data.access_token);
            localStorage.removeItem(GUEST_ID_KEY);
            localStorage.removeItem(IS_GUEST_KEY);
            setState({ ...defaultState, token: data.access_token, user: data.user, isGuest: false });
            window.history.replaceState({}, "", window.location.pathname);
          }
        }
      } catch {
        // ignore
      }
    })();
  }, []);

  const login = useCallback(async (username: string, password: string) => {
    const res = await fetch(`${API_BASE}/api/v1/auth/login`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ username, password }),
    });
    if (!res.ok) {
      const d = await res.json().catch(() => ({}));
      throw new Error(d.detail || "登录失败");
    }
    const data = await res.json();
    localStorage.setItem(TOKEN_KEY, data.access_token);
    localStorage.removeItem(GUEST_ID_KEY);
    localStorage.removeItem(IS_GUEST_KEY);
    setState({
      ...defaultState,
      token: data.access_token,
      user: data.user,
      guestQuotaRemaining: 0,
      isGuest: false,
    });
  }, []);

  const register = useCallback(
    async (email: string, password: string, passwordConfirm: string, username?: string): Promise<{ needVerify?: boolean; verifyUrl?: string }> => {
      const res = await fetch(`${API_BASE}/api/v1/auth/register`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ email, password, password_confirm: passwordConfirm, username }),
      });
      if (!res.ok) {
        const d = await res.json().catch(() => ({}));
        throw new Error(d.detail || "注册失败");
      }
      const data = await res.json();
      if (data.access_token && data.user) {
        localStorage.setItem(TOKEN_KEY, data.access_token);
        localStorage.removeItem(GUEST_ID_KEY);
        localStorage.removeItem(IS_GUEST_KEY);
        setState({
          ...defaultState,
          token: data.access_token,
          user: data.user,
          isGuest: false,
        });
        return {};
      }
      return {
        needVerify: data.email_verification_required,
        verifyUrl: data.verify_url || (data.verify_token ? `?verify=${data.verify_token}` : undefined),
      };
    },
    []
  );

  const logout = useCallback(() => {
    localStorage.removeItem(TOKEN_KEY);
    setState({ ...defaultState });
  }, []);

  const setGuest = useCallback(async () => {
    let gid = localStorage.getItem(GUEST_ID_KEY);
    if (!gid) {
      gid = "g-" + Math.random().toString(36).slice(2, 18);
      localStorage.setItem(GUEST_ID_KEY, gid);
    }
    localStorage.setItem(IS_GUEST_KEY, "1");
    localStorage.removeItem(TOKEN_KEY);
    setState((s) => ({
      ...s,
      token: null,
      user: null,
      guestId: gid,
      isGuest: true,
    }));
    const res = await fetch(`${API_BASE}/api/v1/auth/guest-quota`, {
      headers: { "X-Guest-Id": gid! },
    });
    if (res.ok) {
      const d = await res.json();
      setState((s) => ({ ...s, guestQuotaRemaining: d.remaining ?? 0 }));
    }
  }, []);

  const authHeaders = useCallback((): Record<string, string> => {
    const h: Record<string, string> = { "Content-Type": "application/json" };
    const token = state.token || localStorage.getItem(TOKEN_KEY);
    if (token) h["Authorization"] = `Bearer ${token}`;
    const gid = state.guestId || localStorage.getItem(GUEST_ID_KEY);
    if (gid) h["X-Guest-Id"] = gid;
    return h;
  }, [state.token, state.guestId]);

  const value: AuthContextType = {
    ...state,
    login,
    register,
    logout,
    setGuest,
    refreshQuota,
    refreshMe,
    authHeaders,
  };

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth() {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error("useAuth must be used within AuthProvider");
  return ctx;
}
