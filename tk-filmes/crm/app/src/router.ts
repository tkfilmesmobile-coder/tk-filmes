// Rotas por hash (#/comercial, #/portal/aprovacoes…). Simples e sem servidor.
import { useSyncExternalStore } from 'react'

const read = () => location.hash.replace(/^#\/?/, '') || 'visao'
export function useRoute() {
  return useSyncExternalStore(cb => { window.addEventListener('hashchange', cb); return () => window.removeEventListener('hashchange', cb) }, read)
}
export const go = (path: string) => { location.hash = '/' + path; window.scrollTo({ top: 0, behavior: 'smooth' }) }
