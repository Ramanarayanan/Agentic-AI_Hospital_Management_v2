import { API_BASE_URL } from '../config/env';

export class ApiError extends Error {
  constructor(message: string, public status: number) {
    super(message);
    this.name = 'ApiError';
  }
}

async function request<T>(path: string, init: RequestInit = {}, token?: string): Promise<T> {
  const headers = new Headers(init.headers);
  if (init.body) headers.set('Content-Type', 'application/json');
  if (token) headers.set('Authorization', `Bearer ${token}`);
  const response = await fetch(new URL(path, API_BASE_URL), { ...init, headers });
  if (!response.ok) {
    let message = `Request failed (${response.status})`;
    try {
      const body = await response.json();
      if (typeof body.detail === 'string') message = body.detail;
      else if (Array.isArray(body.detail)) message = body.detail.map((item: { msg?: string }) => item.msg ?? String(item)).join('; ');
    } catch { /* use fallback */ }
    throw new ApiError(message, response.status);
  }
  return response.json() as Promise<T>;
}

export const apiGet = <T,>(path: string, token?: string) => request<T>(path, {}, token);
export const apiPost = <T,>(path: string, body: unknown, token: string) =>
  request<T>(path, { method: 'POST', body: JSON.stringify(body) }, token);