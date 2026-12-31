import { useMemo, useState, type ReactNode } from 'react'
import {
  LayoutDashboard, Handshake, Users, FileSignature, Clapperboard, CalendarDays, Wallet, Headphones, LineChart, Settings,
  Bell, Search, PanelLeftClose, PanelLeftOpen, ExternalLink, Menu, RotateCcw, ChevronRight, Inbox,
} from 'lucide-react'
import { useStore, resetDemo } from '../data/store'
import { notices, metrics } from '../data/selectors'
import { canSee, ROLE_LABEL, type ModuleId } from '../domain/permissions'
import { go } from '../router'
import { Avatar, Drawer, Empty } from '../ui'
import { markNoticesRead, switchRole } from '../api/actions'
import type { Role } from '../domain/types'
import { relDay } from '../domain/rules'

export const MODULES: { id: ModuleId; label: string; icon: typeof Users; group: string }[] = [
  { id: 'visao', label: 'Visão geral', icon: LayoutDashboard, group: 'Gestão' },
  { id: 'comercial', label: 'Comercial', icon: Handshake, group: 'Relacionamento' },
  { id: 'clientes', label: 'Clientes', icon: Users, group: 'Relacionamento' },
  { id: 'atendimento', label: 'Atendimento', icon: Headphones, group: 'Relacionamento' },
  { id: 'contratos', label: 'Serviços e contratos', icon: FileSignature, group: 'Operação' },
  { id: 'producao', label: 'Produção', icon: Clapperboard, group: 'Operação' },
  { id: 'agenda', label: 'Agenda', icon: CalendarDays, group: 'Operação' },
  { id: 'financeiro', label: 'Financeiro', icon: Wallet, group: 'Resultados' },
  { id: 'estrategia', label: 'Estratégia', icon: LineChart, group: 'Resultados' },
  { id: 'config', label: 'Configurações', icon: Settings, group: 'Sistema' },
]

export function Shell({ route, children }: { route: ModuleId; children: ReactNode }) {
  const s = useStore(x => x)
  const [mini, setMini] = useState(false)
  const [open, setOpen] = useState(false)
  const [bell, setBell] = useState(false)
  const role = s.session.role
  const user = s.users.find(u => u.id === s.session.userId)!
  const list = useMemo(() => notices(s), [s])
  const m = useMemo(() => metrics(s), [s])
  const unread = list.filter(n => !n.read).length
  const counts: Partial<Record<ModuleId, number>> = {
    comercial: m.slaRisk.length + m.queue.length || undefined,
    producao: m.awaiting.length || undefined,
    financeiro: m.proofs.length + m.overdueRec.filter(r => r.status === 'aberto').length || undefined,
    atendimento: s.requests.filter(q => q.status === 'aberta').length || undefined,
  }
  const visible = MODULES.filter(x => canSee(role, x.id))
  const groups = [...new Set(visible.map(x => x.group))]
  const current = MODULES.find(x => x.id === route)!

  return (
    <div className={`app${mini ? ' mini' : ''}`}>
      <nav className={`sidebar${open ? ' open' : ''}`} aria-label="Menu principal">
        <div className="sidebar-inner">
          <a className="brand" href="#/visao" aria-label="TK Filmes · voltar ao início" onClick={() => setOpen(false)}><img className="brand-k" src="/img/k.svg" alt="" /><i className="wm-line" /><div className="wm-text"><b>TK FILMES</b><small>CRM</small></div></a>
          <div className="nav">
            {groups.map(g => (
              <div className="nav-group" key={g}>
                <div className="nav-label">{g}</div>
                {visible.filter(x => x.group === g).map(x => (
                  <a key={x.id} href={`#/${x.id}`} className={route === x.id ? 'on' : ''} aria-current={route === x.id ? 'page' : undefined} onClick={() => setOpen(false)} title={x.label}>
                    <x.icon /><span>{x.label}</span>{counts[x.id] ? <em className="count">{counts[x.id]}</em> : null}
                  </a>
                ))}
              </div>
            ))}
          </div>
          <div className="side-foot">
            <button className="portal-link" onClick={() => { switchRole('CR'); go('portal') }} title="Ver como cliente"><ExternalLink /><span>Ver portal do cliente</span></button>
            <button className="btn ghost sm icon collapse" onClick={() => setMini(v => !v)} aria-label={mini ? 'Expandir menu' : 'Recolher menu'}>{mini ? <PanelLeftOpen /> : <PanelLeftClose />}</button>
          </div>
        </div>
      </nav>
      {open && <div className="overlay" style={{ zIndex: 15 }} onClick={() => setOpen(false)} />}

      <main className="main">
        <header className={`topbar${current.id === 'visao' ? ' home' : ''}`}>
          <a className="m-brand" href="#/visao" aria-label="TK Filmes · voltar ao início"><img src="/img/k.svg" alt="" /><i className="wm-line" /><b>TK FILMES</b></a>
          <button className="btn ghost icon menu-btn" onClick={() => setOpen(true)} aria-label="Abrir menu"><Menu /></button>
          <div className="grow">
            <div className="crumb">{current.group}</div>
            <h1>{current.label}</h1>
          </div>
          <GlobalSearch />
          <button className="btn ghost icon bell" onClick={() => setBell(true)} aria-label={`Avisos${unread ? `, ${unread} novos` : ''}`}><Bell />{unread > 0 && <i className="pip" />}</button>
          <div className="me">
            <Avatar name={user.name} photo={user.photo} />
            <div className="who">
              <b>{user.name.split(' ')[0]}</b>
              <select aria-label="Simular perfil" value={role} onChange={e => { switchRole(e.target.value as Role); const r = e.target.value as Role; if (!canSee(r, route)) go('visao') }}>
                {(['AUT', 'COM', 'PRO', 'FIN', 'ATE', 'EST'] as Role[]).map(r => <option key={r} value={r}>{ROLE_LABEL[r]}</option>)}
              </select>
            </div>
          </div>
        </header>
        {children}
      </main>

      {bell && <Drawer title="Avisos" eyebrow={`${unread} não lidos`} onClose={() => { markNoticesRead(list.map(n => n.id)); setBell(false) }}>
        <NoticeList list={list} onGo={r => { markNoticesRead(list.map(n => n.id)); setBell(false); go(r) }} />
        <div style={{ marginTop: 24, borderTop: '1px solid var(--line-soft)', paddingTop: 16 }}>
          <button className="btn ghost sm" onClick={() => { resetDemo(); setBell(false) }}><RotateCcw />Reiniciar dados da demonstração</button>
        </div>
      </Drawer>}
    </div>
  )
}

function NoticeList({ list, onGo }: { list: ReturnType<typeof notices>; onGo: (r: string) => void }) {
  const [tab, setTab] = useState<'acao' | 'info'>('acao')
  const shown = list.filter(n => n.kind === tab)
  return (<>
    <div className="seg" style={{ marginBottom: 16 }}>
      <button className={tab === 'acao' ? 'on' : ''} onClick={() => setTab('acao')}>Para você · {list.filter(n => n.kind === 'acao').length}</button>
      <button className={tab === 'info' ? 'on' : ''} onClick={() => setTab('info')}>Informativos · {list.filter(n => n.kind === 'info').length}</button>
    </div>
    {shown.length === 0 ? <Empty icon={<Inbox />}>Tudo em dia por aqui.</Empty> :
      <div className="list">{shown.map(n => (
        <div key={n.id} className="item click" onClick={() => n.route && onGo(n.route)} role="button" tabIndex={0} onKeyDown={e => e.key === 'Enter' && n.route && onGo(n.route)}>
          <span className={`dot${n.read ? ' muted' : ''}`} />
          <div className="grow"><div className="item-title">{n.title}</div><div className="item-sub">{n.detail}</div></div>
          <ChevronRight size={16} color="var(--ink-3)" />
        </div>))}
      </div>}
  </>)
}

function GlobalSearch() {
  const s = useStore(x => x)
  const [q, setQ] = useState('')
  const results = useMemo(() => {
    const t = q.trim().toLowerCase(); if (t.length < 2) return []
    return [
      ...s.clients.filter(c => c.name.toLowerCase().includes(t)).map(c => ({ k: 'Cliente', label: c.name, route: `clientes?${c.id}` })),
      ...s.opportunities.filter(o => o.name.toLowerCase().includes(t)).map(o => ({ k: 'Oportunidade', label: o.name, route: 'comercial' })),
      ...s.workOrders.filter(w => w.title.toLowerCase().includes(t)).map(w => ({ k: 'Produção', label: w.title, route: 'producao' })),
      ...s.requests.filter(r => (r.protocol + r.subject).toLowerCase().includes(t)).map(r => ({ k: 'Atendimento', label: `${r.protocol} · ${r.subject}`, route: 'atendimento' })),
    ].slice(0, 7)
  }, [q, s])
  return (
    <div style={{ position: 'relative', marginLeft: 'auto' }} className="search-wrap">
      <label className="search"><Search /><input placeholder="Buscar clientes, propostas, protocolos" value={q} onChange={e => setQ(e.target.value)} aria-label="Busca global" /></label>
      {results.length > 0 && (
        <div className="card tight" style={{ position: 'absolute', top: 48, left: 0, right: 0, zIndex: 30, padding: 8 }}>
          {results.map((r, i) => (
            <button key={i} className="item click" style={{ width: 'calc(100% + 20px)', border: 0, background: 'none', textAlign: 'left' }} onClick={() => { setQ(''); go(r.route) }}>
              <div className="grow"><div className="item-title ellipsis">{r.label}</div><div className="item-sub">{r.k}</div></div>
            </button>
          ))}
        </div>
      )}
    </div>
  )
}

export const greet = () => { const h = new Date().getHours(); return h < 12 ? 'Bom dia' : h < 18 ? 'Boa tarde' : 'Boa noite' }
export const today = () => relDay(new Date().toISOString())
