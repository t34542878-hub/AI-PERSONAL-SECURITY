const RAW_URL = (process.env.NEXT_PUBLIC_API_URL || "").trim().replace(/\/+$/, "");

// Same-origin by default in unified production hosting.
// When NEXT_PUBLIC_API_URL is set (e.g. local dev http://localhost:8000), use it.
export const API_ORIGIN = RAW_URL
  ? RAW_URL.endsWith("/api/v1")
    ? RAW_URL.slice(0, -"/api/v1".length)
    : RAW_URL
  : "";

export const API_BASE = API_ORIGIN ? `${API_ORIGIN}/api/v1` : "/api/v1";

export function getToken(): string | null {
  if (typeof window === "undefined") return null;
  return localStorage.getItem("aps_token");
}

export function setToken(token: string) {
  if (typeof window !== "undefined") {
    localStorage.setItem("aps_token", token);
  }
}

export function clearToken() {
  if (typeof window !== "undefined") {
    localStorage.removeItem("aps_token");
  }
}

export async function apiFetch<T = any>(
  path: string,
  options: RequestInit = {}
): Promise<T> {
  const token = getToken();
  const headers: Record<string, string> = {
    ...(options.headers as Record<string, string>),
  };
  if (!(options.body instanceof FormData) && !headers["Content-Type"]) {
    headers["Content-Type"] = "application/json";
  }
  const normalizedPath = path.startsWith("/") ? path : `/${path}`;
  const isAuthEntry =
    normalizedPath.startsWith("/auth/login") ||
    normalizedPath.startsWith("/auth/register");
  if (token && !isAuthEntry) {
    headers["Authorization"] = `Bearer ${token}`;
  }
  let res: Response;
  try {
    res = await fetch(`${API_BASE}${normalizedPath}`, {
      ...options,
      headers,
    });
  } catch {
    throw new Error(
      `Cannot reach backend API at ${API_BASE || "this server"}. Make sure the backend server is running.`
    );
  }
  if (!res.ok) {
    let detail = `Request failed (${res.status})`;
    try {
      const data = await res.json();
      detail = data.detail || data.message || detail;
    } catch {
      // ignore json parse error
    }
    throw new Error(detail);
  }
  return res.json();
}
