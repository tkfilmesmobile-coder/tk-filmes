import { useState } from 'react'
import { ChevronLeft, ChevronRight, Plus, Eye, EyeOff } from 'lucide-react'
import { useStore } from '../data/store'
import { clientName, userName } from '../data/selectors'
import { fmtTime, ymd } from '../domain/rules'
import type { CalendarEvent } from '../domain/types'
import { Field, Modal, Note, Seg, SkeletonPage, useSkeleton } from '../ui'
import { createEvent } from '../api/actions'

const KINDS = ['gravação', 'reunião', 'prazo', 'publicação'] as const

type View = 'dia' | 'semana' | 'mes'
const cap = (t: string) => t[0].toUpperCase() + t.slice(1)

export default function Agenda() {
  const s = useStore(x => x)
  const loading = useSkeleton('agenda')
  const [view, setView] = useState<View>('semana')
  const [anchor, setAnchor] = useState(() => { const d = new Date(); d.setHours(0, 0, 0, 0); return d })
  const [kinds, setKinds] = useState<string[]>([...KINDS])
  const [creating, setCreating] = useState<string | null>(null)
  const [detail, setDetail] = useState<CalendarEvent | null>(null)
  if (loading) return <SkeletonPage />

  const todayKey = ymd(new Date())
  const evsOn = (key: string) => s.events.filter(e => ymd(new Date(e.start)) === key && kinds.includes(e.kind)).sort((x, y) => x.start.localeCompare(y.start))
  const isOff = (d: Date) => !s.cfg.calendar.days.includes(d.getDay()) || s.cfg.calendar.holidays.includes(ymd(d))
  const shift = (n: number) => setAnchor(d => { const x = new Date(d); if (view === 'dia') x.setDate(x.getDate() + n); else if (view === 'semana') x.setDate(x.getDate() + 7 * n); else { x.setDate(1); x.setMonth(x.getMonth() + n) } return x })
  const openDay = (d: Date) => { setAnchor(new Date(d)); setView('dia') }

  const monday = new Date(anchor); monday.setDate(monday.getDate() - ((monday.getDay() + 6) % 7))
  const week = Array.from({ length: 7 }, (_, i) => { const d = new Date(monday); d.setDate(d.getDate() + i); return d })
  const first = new Date(anchor.getFullYear(), anchor.getMonth(), 1)
  const gridStart = new Date(first); gridStart.setDate(1 - ((first.getDay() + 6) % 7))
  const lastDay = new Date(anchor.getFullYear(), anchor.getMonth() + 1, 0).getDate()
  const cells = Math.ceil((((first.getDay() + 6) % 7) + lastDay) / 7) * 7
  const month = Array.from({ length: cells }, (_, i) => { const d = new Date(gridStart); d.setDate(d.getDate() + i); return d })

  const label = view === 'dia' ? cap(anchor.toLocaleDateString('pt-BR', { weekday: 'long', day: 'numeric', month: 'long', year: 'numeric' }))
    : view === 'semana' ? `${week[0].toLocaleDateString('pt-BR', { day: 'numeric', month: 'short' })} – ${week[6].toLocaleDateString('pt-BR', { day: 'numeric', month: 'short', year: 'numeric' })}`
    : cap(anchor.toLocaleDateString('pt-BR', { month: 'long', year: 'numeric' }))
  const unit = view === 'dia' ? 'Dia' : view === 'semana' ? 'Semana' : 'Mês'
  const evLine = (e: CalendarEvent) => `${e.kind === 'prazo' ? 'Prazo' : fmtTime(e.start)} · ${clientName(s, e.clientId)}`

  return (
    <div className="page">
      <div className="page-head">
        <div className="row wrap">
          <Seg label="Visualização da agenda" value={view} onChange={setView} options={[{ v: 'dia', l: 'Dia' }, { v: 'semana', l: 'Semana' }, { v: 'mes', l: 'Mês' }]} />
          <div className="row" style={{ gap: 6 }}>
            <button className="btn icon" onClick={() => shift(-1)} aria-label={`${unit} anterior`}><ChevronLeft /></button>
            <button className="btn" onClick={() => setAnchor(() => { const d = new Date(); d.setHours(0, 0, 0, 0); return d })}>Hoje</button>
            <button className="btn icon" onClick={() => shift(1)} aria-label={`Próximo ${unit.toLowerCase()}`}><ChevronRight /></button>
          </div>
          <span className="agenda-label">{label}</span>
        </div>
        <div className="row wrap">
          <div className="chips">{KINDS.map(k => <button key={k} className={`chip${kinds.includes(k) ? ' on' : ''}`} onClick={() => setKinds(v => v.includes(k) ? v.filter(x => x !== k) : [...v, k])} aria-pressed={kinds.includes(k)}>{cap(k)}</button>)}</div>
          <button className="btn primary" onClick={() => setCreating(ymd(view === 'dia' ? anchor : new Date()))}><Plus />Novo compromisso</button>
        </div>
      </div>

      {view === 'semana' && <div className="week">{week.map(d => {
        const key = ymd(d)
        return (
          <div key={key} className={`day${key === todayKey ? ' today' : ''}${isOff(d) ? ' off' : ''}`} onDoubleClick={() => setCreating(key)}>
            <button className="day-head" onClick={() => openDay(d)} aria-label={`Ver o dia ${d.getDate()}`}><span>{d.toLocaleDateString('pt-BR', { weekday: 'short' }).replace('.', '')}</span><b>{d.getDate()}</b></button>
            {s.cfg.calendar.holidays.includes(key) && <div className="faint" style={{ fontSize: 11, marginBottom: 6 }}>Feriado</div>}
            {evsOn(key).map(e => <div key={e.id} className={`ev ${e.kind}`} onClick={() => setDetail(e)} role="button" tabIndex={0} onKeyDown={k => k.key === 'Enter' && setDetail(e)}><b>{e.title}</b>{evLine(e)}</div>)}
          </div>)
      })}</div>}

      {view === 'mes' && <div className="month card flush">
        <div className="month-head">{['seg', 'ter', 'qua', 'qui', 'sex', 'sáb', 'dom'].map(w => <span key={w}>{w}</span>)}</div>
        <div className="month-grid">{month.map(d => {
          const key = ymd(d), evs = evsOn(key), out = d.getMonth() !== anchor.getMonth()
          return (
            <div key={key} className={`mcell${out ? ' out' : ''}${key === todayKey ? ' today' : ''}${isOff(d) ? ' off' : ''}`} onClick={() => openDay(d)} onDoubleClick={e => { e.stopPropagation(); setCreating(key) }}
              role="button" tabIndex={0} onKeyDown={k => k.key === 'Enter' && openDay(d)} aria-label={`${d.toLocaleDateString('pt-BR', { day: 'numeric', month: 'long' })}, ${evs.length} compromisso${evs.length === 1 ? '' : 's'}`}>
              <span className="mnum">{d.getDate()}</span>
              <div className="mevs">
                {evs.slice(0, 3).map(e => <span key={e.id} className={`mev ${e.kind}`} onClick={x => { x.stopPropagation(); setDetail(e) }}><i />{e.kind !== 'prazo' && <em>{fmtTime(e.start)}</em>}{e.title}</span>)}
                {evs.length > 3 && <span className="mmore">+{evs.length - 3} mais</span>}
              </div>
              {evs.length > 0 && <span className="mdots">{evs.slice(0, 4).map(e => <i key={e.id} className={e.kind} />)}</span>}
            </div>)
        })}</div>
      </div>}

      {view === 'dia' && (() => {
        const key = ymd(anchor), evs = evsOn(key)
        const hours = Array.from({ length: 14 }, (_, i) => 7 + i)
        return (
          <div className="card dayview">
            {s.cfg.calendar.holidays.includes(key) ? <Note>Feriado: fora do horário comercial.</Note> : isOff(anchor) ? <Note>Dia fora do horário comercial.</Note> : null}
            {evs.filter(e => e.kind === 'prazo').map(e => <div key={e.id} className="dv-deadline" onClick={() => setDetail(e)} role="button" tabIndex={0}>Prazo · {e.title} · {clientName(s, e.clientId)}</div>)}
            <div className="dv-grid">{hours.map(h => {
              const at = evs.filter(e => e.kind !== 'prazo' && new Date(e.start).getHours() === h)
              return (
                <div key={h} className="dv-row">
                  <span className="dv-h">{String(h).padStart(2, '0')}:00</span>
                  <div className="dv-slot" onDoubleClick={() => setCreating(key)}>
                    {at.map(e => (
                      <div key={e.id} className={`dv-ev ${e.kind}`} onClick={() => setDetail(e)} role="button" tabIndex={0} onKeyDown={k => k.key === 'Enter' && setDetail(e)}>
                        <b>{e.title}</b>
                        <span>{fmtTime(e.start)}–{fmtTime(e.end)} · {cap(e.kind)} · {clientName(s, e.clientId)} · {userName(s, e.ownerId)}</span>
                      </div>))}
                  </div>
                </div>)
            })}</div>
            {evs.length === 0 && <p className="faint" style={{ fontSize: 13, marginTop: 12 }}>Nenhum compromisso neste dia.</p>}
          </div>)
      })()}

      <p className="faint" style={{ fontSize: 12 }}>Clique em um dia para abrir a visão do dia. Dois cliques agendam nele. Integração com Google Agenda prevista em fase futura.</p>

      {creating && <NewEvent date={creating} onClose={() => setCreating(null)} />}
      {detail && <Modal title={detail.title} subtitle={`${cap(detail.kind)} · ${clientName(s, detail.clientId)}`} onClose={() => setDetail(null)} footer={<button className="btn" onClick={() => setDetail(null)}>Fechar</button>}>
        <div className="list">
          <div className="item"><span className="muted grow">Quando</span><span>{new Date(detail.start).toLocaleString('pt-BR', { dateStyle: 'medium', timeStyle: 'short' })}</span></div>
          <div className="item"><span className="muted grow">Responsável</span><span>{userName(s, detail.ownerId)}</span></div>
          <div className="item"><span className="muted grow">Portal do cliente</span><span className="row" style={{ gap: 6 }}>{detail.visibleToClient ? <><Eye size={15} />Visível</> : <><EyeOff size={15} />Interno</>}</span></div>
        </div>
      </Modal>}
    </div>
  )
}

function NewEvent({ date, onClose }: { date: string; onClose: () => void }) {
  const s = useStore(x => x)
  const [f, setF] = useState({ kind: 'gravação' as typeof KINDS[number], title: '', clientId: '', date, start: '10:00', end: '11:00', ownerId: s.session.userId, visible: true })
  const submit = () => {
    const st = new Date(`${f.date}T${f.start}:00`), en = new Date(`${f.date}T${f.end}:00`)
    if (createEvent({ kind: f.kind, title: f.title, clientId: f.clientId || undefined, start: st.toISOString(), end: en.toISOString(), ownerId: f.ownerId, visibleToClient: f.visible }).ok) onClose()
  }
  return (
    <Modal title="Novo compromisso" subtitle="O sistema avisa se o horário conflita com a agenda do responsável." onClose={onClose}
      footer={<><button className="btn ghost" onClick={onClose}>Cancelar</button><button className="btn primary" onClick={submit}>Agendar</button></>}>
      <div className="form-grid">
        <Field label="Tipo"><select className="select" value={f.kind} onChange={e => setF({ ...f, kind: e.target.value as typeof f.kind })}>{KINDS.map(k => <option key={k} value={k}>{k}</option>)}</select></Field>
        <Field label="Cliente"><select className="select" value={f.clientId} onChange={e => setF({ ...f, clientId: e.target.value })}><option value="">Interno</option>{s.clients.map(c => <option key={c.id} value={c.id}>{c.name}</option>)}</select></Field>
        <Field label="Título" full><input className="input" value={f.title} onChange={e => setF({ ...f, title: e.target.value })} autoFocus /></Field>
        <Field label="Data"><input className="input" type="date" value={f.date} onChange={e => setF({ ...f, date: e.target.value })} /></Field>
        <Field label="Responsável"><select className="select" value={f.ownerId} onChange={e => setF({ ...f, ownerId: e.target.value })}>{s.users.filter(u => !u.roles.includes('CR') && !u.roles.includes('CC')).map(u => <option key={u.id} value={u.id}>{u.name}</option>)}</select></Field>
        <Field label="Início"><input className="input" type="time" value={f.start} onChange={e => setF({ ...f, start: e.target.value })} /></Field>
        <Field label="Término"><input className="input" type="time" value={f.end} onChange={e => setF({ ...f, end: e.target.value })} /></Field>
        <label className="check full"><input type="checkbox" checked={f.visible} onChange={e => setF({ ...f, visible: e.target.checked })} />Mostrar no portal do cliente</label>
      </div>
    </Modal>
  )
}
