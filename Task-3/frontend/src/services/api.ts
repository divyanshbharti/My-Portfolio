const API_URL = import.meta.env.VITE_API_URL ?? "http://127.0.0.1:8000";
export const token = () => localStorage.getItem("collabspace_token");
export async function api<T>(path: string, options: RequestInit = {}): Promise<T> {
  const response = await fetch(`${API_URL}${path}`, { ...options, headers: { "Content-Type": "application/json", ...(token() ? { Authorization: `Bearer ${token()}` } : {}), ...options.headers } });
  if (!response.ok) throw new Error((await response.json().catch(() => ({ detail: "Request failed" }))).detail);
  return response.status === 204 ? (undefined as T) : response.json();
}
