// Adaptador HTTP para o backend definitivo (PostgreSQL + /api/v1, conforme 02_openapi.yaml).
// Ainda não conectado: nenhuma credencial ou chave fica no frontend. A sessão virá de cookie
// httpOnly emitido pelo servidor, com MFA para administradores (D15).
export const API_BASE = '/api/v1'

export class NotConnectedError extends Error {
  constructor(route: string) { super(`Backend ainda não conectado (${route}). A demonstração usa a camada simulada.`) }
}

export async function http<T>(method: 'GET' | 'POST' | 'PATCH', route: string, body?: unknown, idempotencyKey?: string): Promise<T> {
  if (!import.meta.env.VITE_API_ENABLED) throw new NotConnectedError(`${method} ${route}`)
  const res = await fetch(API_BASE + route, {
    method, credentials: 'include',
    headers: { 'Content-Type': 'application/json', ...(idempotencyKey ? { 'Idempotency-Key': idempotencyKey } : {}) },
    body: body ? JSON.stringify(body) : undefined,
  })
  if (!res.ok) throw new Error(`${res.status} ${route}`)
  return res.json() as Promise<T>
}
