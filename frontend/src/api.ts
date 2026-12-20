import { tg } from './telegram'

export type Item = { id: string; title: string; subtitle: string; price: number; emoji: string }
export type Order = { id: number; items: Record<string, number>; total: number }

async function call<T>(path: string, init: RequestInit = {}): Promise<T> {
  const res = await fetch(path, {
    ...init,
    headers: { 'Content-Type': 'application/json', Authorization: `tma ${tg?.initData ?? ''}`, ...init.headers },
  })
  if (!res.ok) throw new Error((await res.json().catch(() => null))?.detail ?? `HTTP ${res.status}`)
  return res.json() as Promise<T>
}

export const api = {
  catalog: () => call<{ items: Item[] }>('/api/catalog'),
  order: (items: Record<string, number>, comment: string) =>
    call<Order>('/api/orders', { method: 'POST', body: JSON.stringify({ items, comment }) }),
}

export const sum = (n: number) => `${n.toLocaleString('ru-RU').replace(/\u00a0/g, ' ')} sum`
