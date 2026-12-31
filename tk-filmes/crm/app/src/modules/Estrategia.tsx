import { useMemo } from 'react'
import { Sparkles } from 'lucide-react'
import { useStore } from '../data/store'
import { metrics } from '../data/selectors'
import { brlShort } from '../domain/rules'
import { go } from '../router'
import { Bar, Simulated, SkeletonPage, useSkeleton } from '../ui'

export default function Estrategia() {
  const s = useStore(x => x)
  const loading = useSkeleton('estrategia')
  const m = useMemo(() => metrics(s), [s])
  const current: Record<string, number> = { mrr: m.mrrCents, clients: m.activeClients, conversion: m.conversion }
  const sources = Object.entries(s.opportunities.reduce<Record<string, { total: number; won: number }>>((a, o) => {
    a[o.source] ??= { total: 0, won: 0 }; a[o.source].total++; if (o.stage === 'ganho') a[o.source].won++; return a
  }, {})).sort((a, b) => b[1].total - a[1].total)
  const losses = Object.entries(s.opportunities.filter(o => o.lossReason).reduce<Record<string, number>>((a, o) => { a[o.lossReason!] = (a[o.lossReason!] ?? 0) + 1; return a }, {}))
  const maxSrc = Math.max(1, ...sources.map(x => x[1].total))
  if (loading) return <SkeletonPage />

  return (
    <div className="page">
      <div className="page-head"><p>Objetivos do período e de onde vêm os resultados. Cada indicador sai dos registros do sistema.</p></div>
      <div className="grid g-2">{s.goals.map(g => {
        const cur = current[g.metric] ?? g.current
        const pct = Math.min(100, Math.round(100 * cur / g.target))
        const show = (v: number) => g.unit === 'R$' ? brlShort(v) : `${v}${g.unit}`
        return (
          <div key={g.id} className="card">
            <div className="row between"><h2>{g.title}</h2><span className="faint" style={{ fontSize: 12 }}>meta {show(g.target)}</span></div>
            <div className="num" style={{ fontSize: 34, margin: '14px 0 12px' }}>{show(cur)}</div>
            <Bar pct={pct} />
            <div className="row between" style={{ marginTop: 8, fontSize: 12 }}><span className="muted">{pct}% da meta</span>{g.metric === 'ontime' && <Simulated>Calculado no backend</Simulated>}</div>
          </div>)
      })}</div>

      <div className="grid g-2">
        <div className="card">
          <div className="card-head"><h2>Leads por origem</h2><button className="link" onClick={() => go('comercial')}>Ver funil</button></div>
          <div className="bars-h">{sources.map(([src, v]) => (
            <button key={src} onClick={() => go('comercial')}><span className="muted">{src}</span><div className="bar"><i style={{ width: `${100 * v.total / maxSrc}%` }} /></div><span style={{ textAlign: 'right' }}>{v.total}{v.won ? ` · ${v.won}✓` : ''}</span></button>))}
          </div>
        </div>
        <div className="card">
          <div className="card-head"><h2>Motivos de perda</h2></div>
          {losses.length === 0 ? <p className="faint">Nenhuma perda registrada.</p> :
            <div className="list">{losses.map(([r, n]) => <div key={r} className="item"><span className="dot bad" /><span className="grow">{r}</span><span className="muted">{n}</span></div>)}</div>}
        </div>
      </div>

      <div className="card" style={{ background: 'linear-gradient(120deg, rgba(255,255,255,.8), rgba(244,230,218,.7))' }}>
        <div className="row" style={{ alignItems: 'flex-start' }}>
          <div className="tile"><Sparkles /></div>
          <div className="grow">
            <h2>Inteligência artificial</h2>
            <p className="muted" style={{ fontSize: 13, marginTop: 4, maxWidth: 620 }}>Resumos de reunião, sugestão de pauta e leitura de métricas entram em fase futura, depois de medir uso e custo. A operação não depende de nenhum serviço externo.</p>
          </div>
          <span className="badge plain">Fase futura</span>
        </div>
      </div>
    </div>
  )
}
