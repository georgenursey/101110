import { WHOOP_API_BASE } from '../config/whoopConfig';
import type { PaginatedResponse } from '../types/whoop';

export class WhoopApiError extends Error {
  constructor(public status: number, message: string) {
    super(message);
    this.name = 'WhoopApiError';
  }
}

async function request<T>(
  path: string,
  accessToken: string,
  params?: Record<string, string | number | undefined>,
): Promise<T> {
  const url = new URL(`${WHOOP_API_BASE}${path}`);
  for (const [key, value] of Object.entries(params ?? {})) {
    if (value !== undefined) url.searchParams.set(key, String(value));
  }

  const res = await fetch(url.toString(), {
    headers: { Authorization: `Bearer ${accessToken}` },
  });

  if (!res.ok) {
    const body = await res.text().catch(() => '');
    throw new WhoopApiError(res.status, `WHOOP API ${path} failed: ${res.status} ${body}`);
  }

  return res.json() as Promise<T>;
}

export async function fetchCollection<T>(
  path: string,
  accessToken: string,
  params?: Record<string, string | number | undefined>,
): Promise<T[]> {
  const page = await request<PaginatedResponse<T>>(path, accessToken, params);
  return page.records;
}

export async function fetchResource<T>(path: string, accessToken: string): Promise<T> {
  return request<T>(path, accessToken);
}
