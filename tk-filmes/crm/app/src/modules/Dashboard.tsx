import { useMemo } from 'react'
import { ArrowUpRight, ChevronRight, CalendarDays, Inbox, Clapperboard, Video, Users } from 'lucide-react'
import { useStore } from '../data/store'
import { metrics, notices, clientName } from '../data/selectors'
import { brl, brlShort, fmtTime, relDay } from '../domain/rules'
import { canSee } from '../domain/permissions'
import { go } from '../router'
import { AreaChart, Bar, Empty, Ring, SkeletonPage, useSkeleton } from '../ui'
import { greet } from '../layout/Shell'

const STAGES = [['novo', 'Novos'], ['qualificacao', 'Qualificação'], ['proposta', 'Proposta'], ['negociacao', 'Negociação']] as const

export default function Dashboard() {
  const s = useStore(x => x)
  const loading = useSkeleton('visao')
  const m = useMemo(() => metrics(s), [s])
  const todo = useMemo(() => notices(s).filter(n => n.kind === 'acao').slice(0, 4), [s])
  const role = s.session.role
  const user = s.users.find(u => u.id === s.session.userId)!
  const upcoming = [...s.events].filter(e => new Date(e.end) >= new Date()).sort((a, b) => a.start.localeCompare(b.start)).slice(0, 4)
  const todayCount = upcoming.filter(e => relDay(e.start) === 'Hoje').length
  const months = Array.from({ length: 6 }, (_, i) => { const d = new Date(); d.setMonth(d.getMonth() - 5 + i); return d.toLocaleDateString('pt-BR', { month: 'short' }).replace('.', '') })
  if (loading) return <SkeletonPage />

  return (
    <div className="page">
      <section className="hero split portrait">
        <img src="/img/marca-talyta.jpg" alt="Talyta Kumy, TK Filmes" />
        <div className="hero-brand" aria-label="TK Filmes"><img src="/img/k.svg" alt="" /><i className="wm-line" /><b>TK FILMES</b></div>
        <div className="eyebrow">{new Date().toLocaleDateString('pt-BR', { weekday: 'long', day: 'numeric', month: 'long' })}</div>
        <h2><span className="g1">{greet()},</span> <span className="g2">{user.name.split(' ')[0]}</span></h2>
        <p>{todayCount ? `${todayCount} compromisso${todayCount > 1 ? 's' : ''} hoje` : 'Nenhum compromisso hoje'} e {todo.length ? `${todo.length} ponto${todo.length > 1 ? 's' : ''} pedindo sua atenção.` : 'tudo em dia.'}</p>
        <div className="glass-chips">
          <button className="glass-chip" onClick={() => go('clientes')}><i className="chip-ic"><Users /></i><b>{m.activeClients}</b><span>Clientes ativos</span></button>
          <button className="glass-chip" onClick={() => go(canSee(role, 'producao') ? 'producao' : 'visao')}><i className="chip-ic"><Clapperboard /></i><b>{m.inProduction.length}</b><span>Em produção</span></button>
          {upcoming[0] && <button className="glass-chip" onClick={() => go('agenda')}><i className="chip-ic"><CalendarDays /></i><b style={{ fontSize: 18, fontWeight: 400, paddingTop: 4 }}><span className="d-only">{relDay(upcoming[0].start)} · </span>{fmtTime(upcoming[0].start)}</b><span><span className="d-only">{upcoming[0].title}</span><span className="m-only">{relDay(upcoming[0].start)}</span></span></button>}
        </div>
      </section>

      <div className="grid g-21">
        <div className="card">
          <div className="card-head"><h2>Para você agora</h2>{todo.length > 0 && <span className="faint" style={{ fontSize: 12 }}>{todo.length} prioridades</span>}</div>
          {todo.length === 0 ? <Empty icon={<Inbox />}>Nenhuma pendência. Bom trabalho.</Empty> :
            <div className="list">{todo.map(n => (
              <div key={n.id} className="item click" role="button" tabIndex={0} onClick={() => n.route && go(n.route)} onKeyDown={e => e.key === 'Enter' && n.route && go(n.route)}>
                <span className="dot" /><div className="grow"><div className="item-title">{n.title}</div><div className="item-sub">{n.detail}</div></div><ChevronRight size={16} color="var(--ink-3)" />
              </div>))}
            </div>}
        </div>
        <div className="card">
          <div className="card-head"><h2>Próximos compromissos</h2><button className="link" onClick={() => go('agenda')}>Agenda <ArrowUpRight /></button></div>
          <div className="list">{upcoming.map(e => (
            <div key={e.id} className="item">
              <div className="tile">{e.kind === 'gravação' ? <Video /> : <CalendarDays />}</div>
              <div className="grow"><div className="item-title ellipsis">{e.title}</div><div className="item-sub">{relDay(e.start)} · {fmtTime(e.start)} · {clientName(s, e.clientId)}</div></div>
            </div>))}
          </div>
        </div>
      </div>

      <div className="grid g-3">
        {canSee(role, 'comercial') && (
          <div className="card">
            <div className="section-title" style={{ marginBottom: 18 }}>Comercial</div>
            <div className="stat"><span className="num">{brlShort(m.pipelineCents)}</span><span className="lbl">em negociação · {m.openOpps.length} oportunidades</span></div>
            <div className="bars-h" style={{ marginTop: 22 }}>
              {STAGES.map(([k, l]) => { const n = s.opportunities.filter(o => o.stage === k).length; return (
                <button key={k} onClick={() => go('comercial')} aria-label={`${l}: ${n}`}><span className="muted">{l}</span><div className="bar"><i style={{ width: `${(n / Math.max(1, m.openOpps.length)) * 100}%` }} /></div><span style={{ textAlign: 'right' }}>{n}</span></button>) })}
            </div>
            <div className="row between" style={{ marginTop: 20 }}><span className="muted" style={{ fontSize: 12.5 }}>Conversão dos encerrados</span><b style={{ fontWeight: 500 }}>{m.conversion}%</b></div>
          </div>
        )}
        <div className="card">
          <div className="section-title" style={{ marginBottom: 18 }}>Operação</div>
          <div className="row" style={{ gap: 20 }}>
            <Ring pct={m.capacityPct} label="Capacidade ocupada" />
            <div className="stat"><span className="lbl">Capacidade da equipe</span><span className="muted" style={{ fontSize: 12 }}>{m.inProduction.length} ordens ativas</span></div>
          </div>
          <div className="list" style={{ marginTop: 14 }}>
            <button className="item click" style={{ border: 0, background: 'none', width: 'calc(100% + 20px)', textAlign: 'left' }} onClick={() => go('producao')}><Clapperboard size={17} color="var(--brown)" /><span className="grow">Aguardando o cliente</span><b style={{ fontWeight: 500 }}>{m.awaiting.length}</b></button>
            <button className="item click" style={{ border: 0, background: 'none', width: 'calc(100% + 20px)', textAlign: 'left' }} onClick={() => go('producao')}><span className={`dot ${m.overdueApprovals.length ? 'bad' : 'good'}`} /><span className="grow">Aprovações vencidas</span><b style={{ fontWeight: 500 }}>{m.overdueApprovals.length}</b></button>
            <button className="item click" style={{ border: 0, background: 'none', width: 'calc(100% + 20px)', textAlign: 'left' }} onClick={() => go('producao')}><span className={`dot ${m.late.length ? 'bad' : 'good'}`} /><span className="grow">Entregas atrasadas</span><b style={{ fontWeight: 500 }}>{m.late.length}</b></button>
          </div>
        </div>
        {canSee(role, 'financeiro') ? (
          <div className="card">
            <div className="section-title" style={{ marginBottom: 18 }}>Financeiro</div>
            <div className="stat"><span className="num">{brlShort(m.mrrCents)}</span><span className="lbl">receita recorrente contratada / mês</span></div>
            <AreaChart values={s.receivedSeries.map((v, i) => i === 5 ? Math.max(v, m.receivedMonthCents) : v)} labels={months} fmt={brlShort} height={120} onPick={() => go('financeiro')} />
            <div className="row between" style={{ fontSize: 12.5 }}><span className="muted">A receber</span><b style={{ fontWeight: 500 }} className="money">{brl(m.receivableCents)}</b></div>
            {m.overdueCents > 0 && <div className="row between" style={{ fontSize: 12.5, marginTop: 6 }}><span style={{ color: 'var(--danger)' }}>Vencido</span><b style={{ fontWeight: 500, color: 'var(--danger)' }} className="money">{brl(m.overdueCents)}</b></div>}
          </div>
        ) : (
          <div className="card">
            <div className="section-title" style={{ marginBottom: 18 }}>Equipe</div>
            <div className="list">{m.load.map(l => (
              <div key={l.user.id} className="item"><Users size={16} color="var(--brown)" /><span className="grow">{l.user.name}</span><span className="muted">{l.count} ordens</span></div>))}
            </div>
            <div style={{ marginTop: 12 }}><Bar pct={m.capacityPct} /></div>
          </div>
        )}
      </div>
    </div>
  )
}
