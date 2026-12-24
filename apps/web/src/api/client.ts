import type { ContextResponse, QueryResponse } from '../types/evidence';

const BASE = '/api';

export class ApiError extends Error {
  readonly code: string;
  constructor(code: string, message: string) {
    super(message);
    this.name = 'ApiError';
    this.code = code;
  }
}

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`${BASE}${path}`, {
    headers: { 'Content-Type': 'application/json' },
    ...init,
  });
  if (!response.ok) {
    const body = (await response.json().catch(() => ({}))) as {
      code?: string;
      message?: string;
    };
    throw new ApiError(body.code ?? 'E-006', body.message ?? '本机服务不可用');
  }
  return (await response.json()) as T;
}

export function postQuery(query: string): Promise<QueryResponse> {
  return request<QueryResponse>('/query', {
    method: 'POST',
    body: JSON.stringify({ query }),
  });
}

export function getContext(urn: string): Promise<ContextResponse> {
  return request<ContextResponse>(`/context/${encodeURIComponent(urn)}`);
}

export function getCitation(urn: string, style = 'plain'): Promise<{ style: string; text: string }> {
  return request<{ style: string; text: string }>(
    `/cite/${encodeURIComponent(urn)}?style=${encodeURIComponent(style)}`,
  );
}
