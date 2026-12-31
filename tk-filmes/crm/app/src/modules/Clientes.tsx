import { useMemo, useState } from 'react'
import { ArrowLeft, Phone, Mail, MapPin, Lock, ChevronRight, Clapperboard, CheckCircle2, MessageCircle, Eye, EyeOff, Copy, ExternalLink, Pencil, Plus, Trash2, ShieldCheck, Search, Package, AtSign } from 'lucide-react'
import { useStore, toast } from '../data/store'
import { userName } from '../data/selectors'
import { approvalState, brl, fmtDate, relDay } from '../domain/rules'
import { can, canSee } from '../domain/permissions'
import { NETWORKS, type Client, type SocialAccount, type WorkOrder } from '../domain/types'
import { revealCredential, updateClient } from '../api/actions'
import { go } from '../router'
import { Avatar, Drawer, Empty, Field, Modal, Note, Seg, SkeletonPage, useSkeleton } from '../ui'
import { PackageGrid } from '../ui/Package'
import { STAGE_LABEL, Steps } from './Producao'

const STATUS_FILTERS = [{ v: 'todos', l: 'Todos' }, { v: 'ativo', l: 'Ativos' }, { v: 'em implantação', l: 'Em implantação' }, { v: 'encerrado', l: 'Encerrados' }] as const

export default function Clientes({ param }: { param?: string }) {
  const s = useStore(x => x)
  const loading = useSkeleton('clientes')
  const [q, setQ] = useState('')
  const [st, setSt] = useState<typeof STATUS_FILTERS[number]['v']>('todos')
  const list = useMemo(() => s.clients
    .filter(c => st === 'todos' || c.status === st)
    .filter(c => (c.name + c.segment + c.city + c.contactName).toLowerCase().includes(q.toLowerCase())), [s.clients, q, st])
  const selected = s.clients.find(c => c.id === param)
  const fin = canSee(s.session.role, 'financeiro')
  if (loading) return <SkeletonPage />
  if (selected) return <ClientDetail id={selected.id} />

  return (
    <div className="page">
      <div className="page-head">
        <Seg label="Filtrar por situação" value={st} onChange={setSt} options={STATUS_FILTERS.map(f => ({ ...f, l: f.v === 'todos' ? `Todos · ${s.clients.length}` : f.l }))} />
        <label className="search" style={{ width: 280 }}><input placeholder="Buscar cliente, contato ou cidade" value={q} onChange={e => setQ(e.target.value)} aria-label="Buscar cliente" /></label>
      </div>
      <div className="card flush">
        <div className="clist" role="table" aria-label="Clientes">
          <div className="clist-row head" role="row">
            <span role="columnheader">Cliente</span><span role="columnheader" className="c-contact">Contato</span><span role="columnheader" className="c-num">Em produção</span>{fin && <span role="columnheader" className="c-money">Mensalidade</span>}<span role="columnheader">Situação</span><span />
          </div>
          {list.length === 0 && <Empty icon={<Search />}>Nenhum cliente encontrado.</Empty>}
          {list.map(c => {
            const ks = s.contracts.filter(k => k.clientId === c.id && k.status !== 'encerrado')
            const active = s.workOrders.filter(w => w.clientId === c.id && w.stage !== 'entregue').length
            const waiting = s.workOrders.filter(w => w.clientId === c.id && w.stage === 'aguardando_cliente').length
            return (
              <div key={c.id} className="clist-row" role="row" tabIndex={0} onClick={() => go(`clientes?${c.id}`)} onKeyDown={e => e.key === 'Enter' && go(`clientes?${c.id}`)}>
                <span className="c-name" role="cell"><Avatar name={c.name} photo={c.photo} /><span><b>{c.name}</b><small>{c.segment} · {c.city}</small></span></span>
                <span className="c-contact" role="cell"><b>{c.contactName}</b><small>{c.phone}</small></span>
                <span className="c-num" role="cell"><b className="num">{active}</b>{waiting > 0 && <small>{waiting} com o cliente</small>}</span>
                {fin && <span className="c-money money" role="cell">{(() => { const m = ks.reduce((a, k) => a + k.monthlyCents, 0); return m ? brl(m) : <span className="faint">Por projeto</span> })()}</span>}
                <span role="cell"><span className={`badge ${c.status === 'ativo' ? 'good' : 'plain'}`}>{c.status}</span></span>
                <ChevronRight size={16} color="var(--ink-3)" />
              </div>)
          })}
        </div>
      </div>
    </div>
  )
}

type Panel = 'producao' | 'aprovacao' | 'solicitacoes' | null

function ClientDetail({ id }: { id: string }) {
  const s = useStore(x => x)
  const c = s.clients.find(x => x.id === id)!
  const [tab, setTab] = useState<'resumo' | 'contratos' | 'producao' | 'financeiro'>('resumo')
  const [panel, setPanel] = useState<Panel>(null)
  const [editing, setEditing] = useState(false)
  const ks = s.contracts.filter(k => k.clientId === id)
  const wos = s.workOrders.filter(w => w.clientId === id)
  const recs = s.receivables.filter(r => r.clientId === id)
  const reqs = s.requests.filter(r => r.clientId === id)
  const role = s.session.role
  const inProd = wos.filter(w => w.stage !== 'entregue'), waiting = wos.filter(w => w.stage === 'aguardando_cliente'), openReqs = reqs.filter(r => r.status !== 'concluída')
  const tabs = [{ v: 'resumo' as const, l: 'Resumo' }, { v: 'contratos' as const, l: 'Contratos' }, { v: 'producao' as const, l: 'Produção' }, ...(canSee(role, 'financeiro') ? [{ v: 'financeiro' as const, l: 'Financeiro' }] : [])]
  const items = ks.filter(k => k.status !== 'encerrado').flatMap(k => k.items)
  const month = new Date().toLocaleDateString('pt-BR', { month: 'long' })

  return (
    <div className="page">
      <button className="link" onClick={() => go('clientes')} style={{ alignSelf: 'flex-start' }}><ArrowLeft />Todos os clientes</button>
      <section className="hero split client-hero">
        {c.photo ? <img src={c.photo} alt="" /> : <div style={{ position: 'absolute', inset: 0, zIndex: -2, background: 'linear-gradient(120deg,#F3E9E0,#E6D5C6)' }} />}
        <div className="eyebrow">{c.segment} · cliente desde {fmtDate(c.since, { month: 'long', year: 'numeric' })}</div>
        <h2>{c.name}</h2>
        <div className="glass-chips">
          <button className="glass-chip" onClick={() => setPanel('producao')}><i className="chip-ic"><Clapperboard /></i><b>{inProd.length}</b><span>Em produção</span></button>
          <button className="glass-chip" onClick={() => setPanel('aprovacao')}><i className="chip-ic"><CheckCircle2 /></i><b>{waiting.length}</b><span>Aguardando aprovação</span></button>
          <button className="glass-chip" onClick={() => setPanel('solicitacoes')}><i className="chip-ic"><MessageCircle /></i><b>{openReqs.length}</b><span>Solicitações abertas</span></button>
        </div>
      </section>
      <Seg label="Seções do cliente" value={tab} onChange={setTab} options={tabs} />

      {tab === 'resumo' && <>
        <div className="grid g-12">
          <div className="card">
            <div className="card-head"><h2>Cadastro</h2>{can(role, 'client.edit') && <button className="btn ghost sm" onClick={() => setEditing(true)}><Pencil />Editar</button>}</div>
            <div className="row" style={{ marginBottom: 14 }}><Avatar name={c.contactName} lg /><div><div className="item-title">{c.contactName}</div><div className="item-sub">{c.contactRole}</div></div></div>
            <div className="list">
              <div className="item"><Phone size={15} color="var(--brown)" /><span>{c.phone}</span></div>
              <div className="item"><Mail size={15} color="var(--brown)" /><span className="ellipsis">{c.email}</span></div>
              <div className="item"><MapPin size={15} color="var(--brown)" /><span>{c.city}</span></div>
            </div>
            <div className="card flat tight" style={{ marginTop: 16 }}>
              <div className="row" style={{ gap: 8, marginBottom: 6 }}><Lock size={14} color="var(--ink-3)" /><span className="eyebrow">Nota interna</span></div>
              <p style={{ fontSize: 13 }}>{c.notes}</p>
              <p className="faint" style={{ fontSize: 11, marginTop: 6 }}>Nunca aparece no portal do cliente.</p>
            </div>
          </div>
          <div className="card">
            <div className="card-head"><div><h2>Pacote de {month}</h2><div className="item-sub">Entregues no mês, de acordo com o contrato</div></div></div>
            {items.length ? <PackageGrid items={items} /> : <Empty icon={<Package />}>Sem contrato ativo.</Empty>}
          </div>
        </div>
        <Socials client={c} onEdit={() => setEditing(true)} />
      </>}

      {tab === 'contratos' && ks.map(k => (
        <div key={k.id} className="card">
          <div className="card-head"><div><h2>{k.title}</h2><div className="item-sub">{fmtDate(k.start)} a {fmtDate(k.end, { day: '2-digit', month: 'short', year: 'numeric' })}</div></div><span className="badge">{k.status}</span></div>
          <PackageGrid items={k.items} />
          <button className="link" style={{ marginTop: 16 }} onClick={() => go('contratos')}>Abrir em Serviços e contratos</button>
        </div>))}

      {tab === 'producao' && <div className="card"><WorkList list={wos} /></div>}

      {tab === 'financeiro' && (
        <div className="card">
          <Note>Receita contratada, recebimentos e oportunidades aparecem separados. Aqui ficam só os títulos deste cliente.</Note>
          <div className="table-wrap" style={{ marginTop: 16 }}><table className="table"><thead><tr><th>Descrição</th><th>Vencimento</th><th>Situação</th><th className="r">Valor</th></tr></thead>
            <tbody>{recs.map(r => <tr key={r.id}><td>{r.description}</td><td>{fmtDate(r.due)}</td><td><span className="badge plain">{r.status}</span></td><td className="r money">{brl(r.amountCents)}</td></tr>)}</tbody></table></div>
        </div>
      )}

      {panel === 'producao' && <Drawer eyebrow={c.name} title={`Em produção · ${inProd.length}`} onClose={() => setPanel(null)}>
        {inProd.length ? <WorkList list={inProd} /> : <Empty icon={<Clapperboard />}>Nada em produção agora.</Empty>}
        <button className="btn soft" style={{ marginTop: 16 }} onClick={() => go('producao')}>Abrir em Produção</button>
      </Drawer>}
      {panel === 'aprovacao' && <Drawer eyebrow={c.name} title={`Aguardando aprovação · ${waiting.length}`} onClose={() => setPanel(null)}>
        {waiting.length ? <div className="list">{waiting.map(w => {
          const v = [...w.versions].reverse().find(x => x.status === 'enviada')
          const stt = approvalState(v?.deadline ?? null)
          return (
            <div key={w.id} className="item" style={{ display: 'block' }}>
              <div className="row between"><span className="item-title">{w.title}</span><span className={`badge ${stt === 'vencida' ? 'bad' : stt === 'vence hoje' ? 'warn' : 'plain'}`}>{stt}</span></div>
              <div className="item-sub">{w.type} · versão {v?.n ?? '-'} enviada {v?.sentAt ? fmtDate(v.sentAt) : '-'} · responder até {v?.deadline ? fmtDate(v.deadline) : '-'}</div>
              <div className="item-sub">Rodadas de ajuste usadas: {w.roundsUsed} de {s.cfg.revisionRounds}</div>
            </div>)
        })}</div> : <Empty icon={<CheckCircle2 />}>Nada aguardando o cliente.</Empty>}
        <Note>Silêncio não aprova: passado o prazo, o material continua pendente e só gera alerta.</Note>
      </Drawer>}
      {panel === 'solicitacoes' && <Drawer eyebrow={c.name} title={`Solicitações abertas · ${openReqs.length}`} onClose={() => setPanel(null)}>
        {openReqs.length ? <div className="list">{openReqs.map(r => {
          const last = r.messages[r.messages.length - 1]
          return (
            <div key={r.id} className="item" style={{ display: 'block' }}>
              <div className="row between"><span className="item-title">{r.subject}</span><span className="badge plain">{r.status}</span></div>
              <div className="item-sub">{r.protocol} · {r.channel} · aberta {relDay(r.createdAt).toLowerCase()} · {r.ownerId ? userName(s, r.ownerId) : 'sem responsável'}</div>
              {last && <p className="quote">“{last.text}” <span className="faint">· {last.by}</span></p>}
            </div>)
        })}</div> : <Empty icon={<MessageCircle />}>Nenhuma solicitação aberta.</Empty>}
        <button className="btn soft" style={{ marginTop: 16 }} onClick={() => go('atendimento')}>Abrir em Atendimento</button>
      </Drawer>}
      {editing && <EditClient client={c} onClose={() => setEditing(false)} />}
    </div>
  )
}

function WorkList({ list }: { list: WorkOrder[] }) {
  const s = useStore(x => x)
  return (
    <div className="list">{list.map(w => (
      <div key={w.id} className="item" style={{ display: 'block' }}>
        <div className="row between"><span className="item-title">{w.title}</span><span className="faint" style={{ fontSize: 12 }}>{STAGE_LABEL[w.stage]}</span></div>
        <div className="item-sub">{w.type} · {userName(s, w.ownerId)} · entrega {relDay(w.due).toLowerCase()}</div>
        <div style={{ marginTop: 10 }}><Steps stage={w.stage} /></div>
      </div>))}
    </div>
  )
}

const NET_ABBR: Record<string, string> = { Instagram: 'IG', TikTok: 'TT', Facebook: 'FB', YouTube: 'YT', LinkedIn: 'IN', 'Google Meu Negócio': 'G', Pinterest: 'PI', Site: 'WEB', Outro: '•' }
const copy = (text: string, what: string) => { navigator.clipboard?.writeText(text).then(() => toast(`${what} copiado.`), () => toast('Não foi possível copiar.', true)) }

function Socials({ client, onEdit }: { client: Client; onEdit: () => void }) {
  const s = useStore(x => x)
  const [shown, setShown] = useState<string[]>([])
  const canCred = can(s.session.role, 'credentials.view')
  const list = client.socials ?? []
  const toggle = (a: SocialAccount) => {
    if (shown.includes(a.id)) { setShown(v => v.filter(x => x !== a.id)); return }
    if (revealCredential(client.id, a.id)) setShown(v => [...v, a.id])
  }
  return (
    <div className="card">
      <div className="card-head"><div><h2>Redes sociais e acessos</h2><div className="item-sub">Perfis do cliente, links e logins que a equipe usa para operar.</div></div>{can(s.session.role, 'client.edit') && <button className="btn ghost sm" onClick={onEdit}><Plus />Adicionar</button>}</div>
      {list.length === 0 ? <Empty icon={<AtSign />}>Nenhuma rede cadastrada.</Empty> :
        <div className="soc-list">{list.map(a => (
          <div key={a.id} className="soc">
            <span className="soc-ic" aria-hidden="true">{NET_ABBR[a.network]}</span>
            <div className="soc-main">
              <span className="soc-net">{a.network}</span>
              <a className="soc-link" href={a.url} target="_blank" rel="noopener noreferrer">{a.handle}<ExternalLink /></a>
            </div>
            <div className="soc-cred">
              {a.login ? <>
                <span className="soc-field"><small>Login</small><span className="ellipsis">{a.login}</span><button className="btn ghost icon xs" onClick={() => copy(a.login!, 'Login')} aria-label="Copiar login"><Copy /></button></span>
                <span className="soc-field"><small>Senha</small>
                  {canCred ? <>
                    <span className="mono">{shown.includes(a.id) ? a.password : '••••••••••'}</span>
                    <button className="btn ghost icon xs" onClick={() => toggle(a)} aria-label={shown.includes(a.id) ? 'Ocultar senha' : 'Mostrar senha'}>{shown.includes(a.id) ? <EyeOff /> : <Eye />}</button>
                    {a.password && <button className="btn ghost icon xs" onClick={() => { if (revealCredential(client.id, a.id)) copy(a.password!, 'Senha') }} aria-label="Copiar senha"><Copy /></button>}
                  </> : <span className="faint">Restrito ao seu perfil</span>}
                </span>
              </> : <span className="faint" style={{ fontSize: 12 }}>Sem acesso cadastrado</span>}
            </div>
          </div>))}
        </div>}
      <p className="sec-note"><ShieldCheck />Senhas aparecem só para Administração, Produção e Estratégia, e cada visualização fica registrada. Nesta demonstração os dados ficam só neste navegador: não cadastre senhas reais. Na versão com servidor, ficam em cofre criptografado.</p>
    </div>
  )
}

function EditClient({ client, onClose }: { client: Client; onClose: () => void }) {
  const [f, setF] = useState({ name: client.name, segment: client.segment, city: client.city, contactName: client.contactName, contactRole: client.contactRole, phone: client.phone, email: client.email })
  const [soc, setSoc] = useState<SocialAccount[]>(client.socials ?? [])
  const set = (i: number, patch: Partial<SocialAccount>) => setSoc(v => v.map((x, j) => j === i ? { ...x, ...patch } : x))
  const save = () => { if (updateClient(client.id, { ...f, socials: soc.filter(x => x.handle.trim() || x.url.trim()) }).ok) onClose() }
  return (
    <Modal wide title="Editar cadastro" subtitle={client.name} onClose={onClose}
      footer={<><button className="btn ghost" onClick={onClose}>Cancelar</button><button className="btn primary" onClick={save}>Salvar</button></>}>
      <div className="form-grid">
        <Field label="Nome do cliente"><input className="input" value={f.name} onChange={e => setF({ ...f, name: e.target.value })} /></Field>
        <Field label="Segmento"><input className="input" value={f.segment} onChange={e => setF({ ...f, segment: e.target.value })} /></Field>
        <Field label="Contato principal"><input className="input" value={f.contactName} onChange={e => setF({ ...f, contactName: e.target.value })} /></Field>
        <Field label="Cargo"><input className="input" value={f.contactRole} onChange={e => setF({ ...f, contactRole: e.target.value })} /></Field>
        <Field label="Telefone"><input className="input" value={f.phone} onChange={e => setF({ ...f, phone: e.target.value })} /></Field>
        <Field label="E-mail"><input className="input" type="email" value={f.email} onChange={e => setF({ ...f, email: e.target.value })} /></Field>
        <Field label="Cidade"><input className="input" value={f.city} onChange={e => setF({ ...f, city: e.target.value })} /></Field>
      </div>
      <div className="card-head" style={{ marginTop: 22 }}><h2>Redes sociais e acessos</h2><button className="btn ghost sm" onClick={() => setSoc(v => [...v, { id: `s${Date.now()}`, network: 'Instagram', handle: '', url: '' }])}><Plus />Adicionar rede</button></div>
      <div className="soc-edit">{soc.map((a, i) => (
        <div key={a.id} className="soc-edit-row">
          <select className="select" value={a.network} onChange={e => set(i, { network: e.target.value as SocialAccount['network'] })} aria-label="Rede">{NETWORKS.map(n => <option key={n}>{n}</option>)}</select>
          <input className="input" placeholder="@perfil ou nome" value={a.handle} onChange={e => set(i, { handle: e.target.value })} aria-label="Perfil" />
          <input className="input" placeholder="Link do perfil (https://…)" value={a.url} onChange={e => set(i, { url: e.target.value })} aria-label="Link do perfil" />
          <button className="btn ghost icon" onClick={() => setSoc(v => v.filter((_, j) => j !== i))} aria-label="Remover rede"><Trash2 /></button>
          <input className="input" placeholder="E-mail de login" value={a.login ?? ''} onChange={e => set(i, { login: e.target.value })} aria-label="E-mail de login" autoComplete="off" />
          <input className="input" type="password" placeholder="Senha" value={a.password ?? ''} onChange={e => set(i, { password: e.target.value })} aria-label="Senha" autoComplete="new-password" />
        </div>))}
        {soc.length === 0 && <p className="faint" style={{ fontSize: 13 }}>Nenhuma rede ainda.</p>}
      </div>
    </Modal>
  )
}
