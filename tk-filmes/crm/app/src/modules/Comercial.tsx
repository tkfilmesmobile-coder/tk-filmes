import { useMemo, useState } from 'react'
import { Plus, Clock, UserPlus, Send, FilePlus2, Check, X, Percent, Inbox } from 'lucide-react'
import { useStore } from '../data/store'
import { userName } from '../data/selectors'
import { brl, firstResponseSla, fmtDate, relDay, fmtTime } from '../domain/rules'
import { can } from '../domain/permissions'
import type { Opportunity, Stage } from '../domain/types'
import { Avatar, Drawer, Empty, Field, Modal, Note, Seg, SkeletonPage, useSkeleton } from '../ui'
import {
  assignLead, createLead, decideDiscount, markFirstResponse, moveOpportunity, newProposalVersion, requestDiscount, sendProposal, setValue,
} from '../api/actions'

const LANES: { id: Stage; label: string }[] = [
  { id: 'novo', label: 'Novos' }, { id: 'qualificacao', label: 'Qualificação' }, { id: 'proposta', label: 'Proposta enviada' }, { id: 'negociacao', label: 'Negociação' },
]
const LOSS = ['Preço acima do orçamento', 'Escolheu outro fornecedor', 'Sem resposta do cliente', 'Projeto adiado', 'Fora do perfil atendido']

export function SlaBadge({ o }: { o: Opportunity }) {
  const cfg = useStore(s => s.cfg)
  const sla = firstResponseSla(o.createdAt, o.firstHumanResponseAt, cfg)
  if (sla.state === 'indisponivel') return <span className="badge">SLA indisponível</span>
  if (sla.state === 'respondido') return null
  const tone = sla.state === 'estourado' ? 'bad' : sla.state === 'atencao' ? 'warn' : 'good'
  return <span className={`badge ${tone}`}><Clock size={12} style={{ marginLeft: -2 }} />{sla.used}/{sla.limit} min úteis</span>
}

export default function Comercial() {
  const s = useStore(x => x)
  const loading = useSkeleton('comercial')
  const [view, setView] = useState<'kanban' | 'lista'>('kanban')
  const [owner, setOwner] = useState('todos')
  const [q, setQ] = useState('')
  const [openId, setOpenId] = useState<string | null>(null)
  const [creating, setCreating] = useState(false)
  const [drag, setDrag] = useState<string | null>(null)
  const [over, setOver] = useState<Stage | null>(null)
  const role = s.session.role

  const filtered = useMemo(() => s.opportunities.filter(o =>
    (owner === 'todos' || (owner === 'fila' ? !o.ownerId : o.ownerId === owner)) &&
    (!q || (o.name + o.contact + o.service).toLowerCase().includes(q.toLowerCase()))), [s.opportunities, owner, q])
  const closed = filtered.filter(o => o.stage === 'ganho' || o.stage === 'perdido')
  const sellers = s.users.filter(u => u.roles.includes('COM') || u.roles.includes('AUT'))
  const open = s.opportunities.find(o => o.id === openId)
  if (loading) return <SkeletonPage />

  return (
    <div className="page">
      <div className="page-head">
        <div className="row wrap" style={{ gap: 10 }}>
          <Seg label="Visualização" value={view} onChange={setView} options={[{ v: 'kanban', l: 'Funil' }, { v: 'lista', l: 'Lista' }]} />
          <select className="select" style={{ width: 'auto', height: 40, borderRadius: 999 }} value={owner} onChange={e => setOwner(e.target.value)} aria-label="Filtrar por responsável">
            <option value="todos">Todos os responsáveis</option><option value="fila">Na fila</option>
            {sellers.map(u => <option key={u.id} value={u.id}>{u.name}</option>)}
          </select>
          <label className="search" style={{ width: 220 }}><input placeholder="Filtrar oportunidades" value={q} onChange={e => setQ(e.target.value)} aria-label="Filtrar oportunidades" /></label>
        </div>
        {can(role, 'lead.create') && <button className="btn primary" onClick={() => setCreating(true)}><Plus />Novo lead</button>}
      </div>

      {view === 'kanban' ? (
        <div className="kanban">
          {LANES.map(l => {
            const items = filtered.filter(o => o.stage === l.id)
            const total = items.reduce((a, o) => a + (o.valueCents ?? 0), 0)
            return (
              <section key={l.id} className={`lane${over === l.id ? ' drop' : ''}`} aria-label={l.label}
                onDragOver={e => { e.preventDefault(); setOver(l.id) }} onDragLeave={() => setOver(null)}
                onDrop={() => { if (drag) moveOpportunity(drag, l.id); setDrag(null); setOver(null) }}>
                <div className="lane-head"><span>{l.label} <small>· {items.length}</small></span><small className="money">{total ? brl(total) : ''}</small></div>
                {items.map(o => (
                  <article key={o.id} className={`deal${drag === o.id ? ' dragging' : ''}`} draggable={can(role, 'lead.move')}
                    onDragStart={() => setDrag(o.id)} onDragEnd={() => setDrag(null)} onClick={() => setOpenId(o.id)}
                    tabIndex={0} onKeyDown={e => e.key === 'Enter' && setOpenId(o.id)} aria-label={`${o.name}, ${l.label}`}>
                    <b>{o.name}</b>
                    <div className="item-sub">{o.service} · {o.source}</div>
                    <div className="meta">
                      <span className="money" style={{ fontSize: 13, fontWeight: o.valueCents ? 500 : 400, color: o.valueCents ? 'var(--ink)' : 'var(--ink-3)' }}>{brl(o.valueCents)}</span>
                      {o.ownerId ? <Avatar name={userName(s, o.ownerId)} /> : <span className="badge warn">Fila</span>}
                    </div>
                    {o.stage === 'novo' && <div style={{ marginTop: 10 }}><SlaBadge o={o} /></div>}
                    {s.proposals.some(p => p.opportunityId === o.id && p.discountStatus === 'solicitado') && <div style={{ marginTop: 10 }}><span className="badge warn">Desconto em análise</span></div>}
                  </article>
                ))}
                {!items.length && <div className="faint" style={{ fontSize: 12, padding: '20px 6px', textAlign: 'center' }}>Arraste uma oportunidade para cá</div>}
              </section>
            )
          })}
        </div>
      ) : (
        <div className="card">
          <div className="table-wrap"><table className="table">
            <thead><tr><th>Oportunidade</th><th>Etapa</th><th>Serviço</th><th>Responsável</th><th>Criado</th><th className="r">Valor</th></tr></thead>
            <tbody>{filtered.filter(o => o.stage !== 'ganho' && o.stage !== 'perdido').map(o => (
              <tr key={o.id} className="click" onClick={() => setOpenId(o.id)}>
                <td><b style={{ fontWeight: 600 }}>{o.name}</b><div className="item-sub">{o.contact}</div></td>
                <td>{LANES.find(l => l.id === o.stage)?.label}</td><td>{o.service}</td><td>{userName(s, o.ownerId)}</td><td>{relDay(o.createdAt)}</td>
                <td className="r money">{brl(o.valueCents)}</td>
              </tr>))}</tbody>
          </table></div>
        </div>
      )}

      <div className="card">
        <div className="card-head"><h2>Encerrados</h2><span className="faint" style={{ fontSize: 12 }}>{closed.filter(o => o.stage === 'ganho').length} ganhos · {closed.filter(o => o.stage === 'perdido').length} perdidos</span></div>
        {closed.length === 0 ? <Empty icon={<Inbox />}>Nenhum negócio encerrado no filtro atual.</Empty> :
          <div className="list">{closed.map(o => (
            <div key={o.id} className="item click" onClick={() => setOpenId(o.id)} role="button" tabIndex={0} onKeyDown={e => e.key === 'Enter' && setOpenId(o.id)}>
              <span className={`dot ${o.stage === 'ganho' ? 'good' : 'bad'}`} />
              <div className="grow"><div className="item-title">{o.name}</div><div className="item-sub">{o.stage === 'ganho' ? 'Convertido em contrato' : `Motivo: ${o.lossReason}`}</div></div>
              <span className="money muted">{brl(o.valueCents)}</span>
            </div>))}
          </div>}
      </div>

      {creating && <NewLead onClose={() => setCreating(false)} />}
      {open && <Deal o={open} onClose={() => setOpenId(null)} />}
    </div>
  )
}

function NewLead({ onClose }: { onClose: () => void }) {
  const s = useStore(x => x)
  const [f, setF] = useState({ name: '', contact: '', phone: '', email: '', service: s.catalog[0].name, source: 'Instagram', owner: s.cfg.distribution === 'auto' ? 'auto' : '' })
  const [err, setErr] = useState<Record<string, string>>({})
  const sellers = s.users.filter(u => u.roles.includes('COM'))
  function submit() {
    const e: Record<string, string> = {}
    if (f.name.trim().length < 2) e.name = 'Informe o nome da empresa ou pessoa.'
    if (f.phone.replace(/\D/g, '').length < 10) e.phone = 'Telefone com DDD.'
    if (f.email && !/^\S+@\S+\.\S+$/.test(f.email)) e.email = 'E-mail inválido.'
    if (!f.owner) e.owner = 'Escolha o responsável.'
    setErr(e); if (Object.keys(e).length) return
    const r = createLead({ name: f.name, contact: f.contact || f.name, phone: f.phone, email: f.email, service: f.service, source: f.source, manualOwnerId: f.owner === 'auto' ? 'auto' : f.owner || null })
    if (r.ok) onClose()
  }
  const set = (k: keyof typeof f) => (e: React.ChangeEvent<HTMLInputElement | HTMLSelectElement>) => setF({ ...f, [k]: e.target.value })
  return (
    <Modal title="Novo lead" subtitle="O sistema confere duplicidade por telefone e nome antes de criar." onClose={onClose}
      footer={<><button className="btn ghost" onClick={onClose}>Cancelar</button><button className="btn primary" onClick={submit}>Criar lead</button></>}>
      <div className="form-grid">
        <Field label="Empresa ou pessoa" error={err.name} full><input className="input" value={f.name} onChange={set('name')} autoFocus /></Field>
        <Field label="Contato"><input className="input" value={f.contact} onChange={set('contact')} /></Field>
        <Field label="Telefone" error={err.phone}><input className="input" value={f.phone} onChange={set('phone')} placeholder="(82) 90000-0000" inputMode="tel" /></Field>
        <Field label="E-mail" error={err.email} full><input className="input" value={f.email} onChange={set('email')} type="email" /></Field>
        <Field label="Serviço de interesse"><select className="select" value={f.service} onChange={set('service')}>{s.catalog.filter(c => c.active).map(c => <option key={c.id}>{c.name}</option>)}</select></Field>
        <Field label="Origem"><select className="select" value={f.source} onChange={set('source')}>{['Instagram', 'WhatsApp', 'Site', 'Indicação', 'Formulário'].map(o => <option key={o}>{o}</option>)}</select></Field>
        <Field label="Responsável" error={err.owner} hint="Automático: revezamento entre quem está disponível. Sem ninguém, vai para a fila." full>
          <select className="select" value={f.owner} onChange={set('owner')}>
            <option value="auto">Distribuição automática</option>
            {sellers.map(u => <option key={u.id} value={u.id} disabled={!u.available}>{u.name}{u.available ? '' : ' · indisponível'}</option>)}
          </select>
        </Field>
      </div>
    </Modal>
  )
}

function Deal({ o, onClose }: { o: Opportunity; onClose: () => void }) {
  const s = useStore(x => x)
  const role = s.session.role
  const [lost, setLost] = useState(false)
  const [reason, setReason] = useState(LOSS[0])
  const [discount, setDiscount] = useState('')
  const [value, setVal] = useState(o.valueCents ? String(o.valueCents / 100) : '')
  const props = s.proposals.filter(p => p.opportunityId === o.id).sort((a, b) => b.version - a.version)
  const sellers = s.users.filter(u => u.roles.includes('COM') || u.roles.includes('AUT'))
  const closed = o.stage === 'ganho' || o.stage === 'perdido'

  return (
    <Drawer title={o.name} eyebrow={LANES.find(l => l.id === o.stage)?.label ?? (o.stage === 'ganho' ? 'Ganho' : 'Perdido')} onClose={onClose}>
      <div className="stack" style={{ gap: 20 }}>
        <div className="list">
          <div className="item"><span className="muted grow">Contato</span><span>{o.contact} · {o.phone}</span></div>
          <div className="item"><span className="muted grow">Serviço</span><span>{o.service}</span></div>
          <div className="item"><span className="muted grow">Origem</span><span>{o.source} · {relDay(o.createdAt)}, {fmtTime(o.createdAt)}</span></div>
          <div className="item"><span className="muted grow">Responsável</span>
            {can(role, 'lead.assign') && !closed ? <select className="select" style={{ width: 'auto', height: 34 }} value={o.ownerId ?? ''} onChange={e => assignLead(o.id, e.target.value)} aria-label="Responsável">
              {!o.ownerId && <option value="">Fila</option>}{sellers.map(u => <option key={u.id} value={u.id}>{u.name}</option>)}
            </select> : <span>{userName(s, o.ownerId)}</span>}
          </div>
        </div>

        {o.stage === 'novo' && (
          <div className="card flat tight">
            <div className="row between"><h3>Primeira resposta</h3><SlaBadge o={o} /></div>
            <p className="muted" style={{ fontSize: 12.5, margin: '6px 0 12px' }}>Meta interna de {s.cfg.firstResponseMinutes} minutos úteis. Mensagem automática não conta.</p>
            {o.firstHumanResponseAt ? <Note tone="good">Respondido em {fmtTime(o.firstHumanResponseAt)}.</Note> : <button className="btn soft sm" onClick={() => markFirstResponse(o.id)}><UserPlus />Registrar primeira resposta</button>}
          </div>
        )}

        {!closed && (
          <div className="row" style={{ alignItems: 'flex-end' }}>
            <Field label="Valor estimado (R$)"><input className="input" value={value} onChange={e => setVal(e.target.value)} inputMode="decimal" /></Field>
            <button className="btn sm" style={{ height: 42 }} onClick={() => { const v = Math.round(parseFloat(value.replace(',', '.')) * 100); if (v > 0) setValue(o.id, v) }}>Salvar</button>
          </div>
        )}

        <div>
          <div className="row between" style={{ marginBottom: 10 }}><h3>Propostas</h3>{!closed && can(role, 'proposal.send') && <button className="link" onClick={() => newProposalVersion(o.id)}><FilePlus2 />Nova versão</button>}</div>
          {props.length === 0 ? <p className="faint" style={{ fontSize: 12.5 }}>Nenhuma proposta ainda.</p> : props.map(p => {
            const subtotal = p.items.reduce((a, i) => a + i.qty * i.unitCents, 0)
            return (
              <div key={p.id} className="card flat tight" style={{ marginBottom: 10, opacity: p.status === 'substituida' ? .6 : 1 }}>
                <div className="row between"><b style={{ fontWeight: 600 }}>Versão {p.version}</b>
                  <span className={`badge ${p.status === 'enviada' ? 'info' : p.status === 'aceita' ? 'good' : p.status === 'substituida' ? 'plain' : ''}`}>{p.status === 'substituida' ? 'Substituída' : p.status[0].toUpperCase() + p.status.slice(1)}</span></div>
                {p.items.map((i, k) => <div key={k} className="row between item-sub" style={{ marginTop: 8 }}><span>{i.qty}× {i.label}</span><span className="money">{brl(i.qty * i.unitCents)}</span></div>)}
                {p.discountCents > 0 && <div className="row between item-sub" style={{ marginTop: 6 }}><span>Desconto · {p.discountStatus}{p.discountBy ? ` por ${p.discountBy}` : ''}</span><span className="money">− {brl(p.discountCents)}</span></div>}
                <div className="row between" style={{ marginTop: 10, borderTop: '1px solid var(--line-soft)', paddingTop: 10 }}><span className="muted" style={{ fontSize: 12 }}>{p.sentAt ? `Enviada em ${fmtDate(p.sentAt)}` : 'Rascunho editável'}</span><b className="money" style={{ fontWeight: 500 }}>{brl(subtotal - (p.discountStatus === 'autorizado' ? p.discountCents : 0))}</b></div>

                {p.status === 'rascunho' && (
                  <div className="stack" style={{ marginTop: 12, gap: 10 }}>
                    {p.discountStatus === 'solicitado' && (can(role, 'discount.authorize')
                      ? <div className="row"><span className="grow item-sub">Desconto solicitado pelo comercial.</span><button className="btn sm soft" onClick={() => decideDiscount(p.id, false)}><X />Negar</button><button className="btn sm primary" onClick={() => decideDiscount(p.id, true)}><Check />Autorizar</button></div>
                      : <Note>Desconto aguardando autorização da administração.</Note>)}
                    {p.discountStatus !== 'solicitado' && can(role, 'discount.request') && (
                      <div className="row"><input className="input" style={{ height: 34 }} placeholder="Desconto em R$" value={discount} onChange={e => setDiscount(e.target.value)} aria-label="Valor do desconto" inputMode="decimal" />
                        <button className="btn sm" onClick={() => { requestDiscount(p.id, Math.round(parseFloat(discount.replace(',', '.') || '0') * 100)); setDiscount('') }}><Percent />{role === 'AUT' ? 'Aplicar' : 'Solicitar'}</button></div>)}
                    <button className="btn sm primary" onClick={() => sendProposal(p.id)}><Send />Enviar proposta</button>
                  </div>
                )}
              </div>)
          })}
        </div>

        {!closed && can(role, 'lead.move') && (
          <div className="stack" style={{ gap: 10 }}>
            <h3>Etapa</h3>
            <div className="chips">{LANES.map(l => <button key={l.id} className={`chip${o.stage === l.id ? ' on' : ''}`} onClick={() => moveOpportunity(o.id, l.id)}>{l.label}</button>)}</div>
            <div className="row">
              <button className="btn soft grow" onClick={() => moveOpportunity(o.id, 'ganho')}><Check />Marcar como ganho</button>
              <button className="btn ghost danger" onClick={() => setLost(true)}>Perdido</button>
            </div>
            {lost && <div className="card flat tight stack">
              <Field label="Motivo da perda (obrigatório)"><select className="select" value={reason} onChange={e => setReason(e.target.value)}>{LOSS.map(r => <option key={r}>{r}</option>)}</select></Field>
              <button className="btn sm danger" onClick={() => { if (moveOpportunity(o.id, 'perdido', { lossReason: reason }).ok) setLost(false) }}>Confirmar perda</button>
            </div>}
          </div>
        )}

        <div>
          <h3 style={{ marginBottom: 8 }}>Histórico</h3>
          <div className="list">{o.history.map((h, i) => <div key={i} className="item" style={{ alignItems: 'flex-start' }}><span className="dot muted" style={{ marginTop: 6 }} /><div className="grow"><div style={{ fontSize: 13 }}>{h.text}</div><div className="item-sub">{h.by} · {relDay(h.at)}, {fmtTime(h.at)}</div></div></div>)}</div>
        </div>
      </div>
    </Drawer>
  )
}
