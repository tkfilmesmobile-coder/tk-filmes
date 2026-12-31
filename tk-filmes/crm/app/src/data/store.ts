// Estado da demonstração: um único store, persistido no navegador (localStorage).
// Todas as telas leem daqui, então uma mudança aparece em todos os módulos relacionados.
import { useSyncExternalStore } from 'react'
import { seed, type State } from './seed'

const KEY = 'tk-crm-demo-v2'
let state: State = load()
const subs = new Set<() => void>()

function load(): State {
  try { const raw = localStorage.getItem(KEY); if (raw) return JSON.parse(raw) as State } catch { /* demo nova */ }
  return seed()
}
function emit() { try { localStorage.setItem(KEY, JSON.stringify(state)) } catch { /* sem persistência */ } subs.forEach(f => f()) }

export const getState = () => state
export function update(mut: (draft: State) => void) { const next = structuredClone(state); mut(next); state = next; emit() }
export function resetDemo() { state = seed(); emit() }
export function useStore<T>(sel: (s: State) => T): T {
  return useSyncExternalStore(cb => { subs.add(cb); return () => subs.delete(cb) }, () => sel(state))
}

// ---- avisos rápidos (toast) ----
export type Toast = { id: number; text: string; bad?: boolean }
let toasts: Toast[] = []
const tsubs = new Set<() => void>()
export function toast(text: string, bad = false) {
  const t = { id: Date.now() + Math.random(), text, bad }
  toasts = [...toasts, t]; tsubs.forEach(f => f())
  setTimeout(() => { toasts = toasts.filter(x => x.id !== t.id); tsubs.forEach(f => f()) }, 3600)
}
export const useToasts = () => useSyncExternalStore(cb => { tsubs.add(cb); return () => tsubs.delete(cb) }, () => toasts)
