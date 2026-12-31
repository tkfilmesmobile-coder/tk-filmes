// Portal do cliente. Mostra só o que a matriz libera ao cliente (CR/CC): nada de custos, margens,
// notas internas ou dados de outros clientes. A filtragem real acontece no servidor (allowlist do portal).
import { useMemo, useState } from 'react'
import { PackageGrid } from '../ui/Package'
import { Home, CheckCircle2, CalendarDays, FolderOpen, MessageCircle, Play, Download, ArrowLeft, Wallet, Image as ImageIcon, Lock, Clapperboard } from 'lucide-react'
import { useStore } from '../data/store'
import { approvalState, brl, fmtDate, fmtTime, relDay, isOverdue } from '../domain/rules'
import { go } from '../router'
import { Avatar, Empty, Field, Modal, Note, Seg, Simulated } from '../ui'
import { clientApprove, clientInformPayment, clientOpenRequest, clientRequestChanges, switchRole } from '../api/actions'
import { STAGE_LABEL, Steps } from '../modules/Producao'
import type { ServiceRequest, WorkOrder } from '../domain/types'

type Tab = 'inicio' | 'aprovar' | 'agenda' | 'arquivos' | 'financeiro' | 'ajuda'

export default function Portal({ tab }: { tab: Tab }) {
  const s = useStore(x => x)
  const who = s.users.find(u => u.id === s.session.portalUserId)!
  const client = s.clients.find(c => c.portalUserIds.includes(who.id))!
  const isCR = s.session.role === 'CR'
  // allowlist: somente registros deste cliente
  const wos = useMemo(() => s.workOrders.filter(w => w.clientId === client.id), [s.workOrders, client.id])
  const pending = wos.filter(w => w.stage === 'aguardando_cliente')
  const contracts = s.contracts.filter(k => k.clientId === client.id)
  const events = s.events.filter(e => e.clientId === client.id && e.visibleToClient && new Date(e.end) >= new Date()).sort((a, b) => a.start.localeCompare(b.start))
  const recs = s.receivables.filter(r => r.clientId === client.id)
  const delivered = wos.filter(w => w.stage === 'entregue' || w.stage === 'aprovado')
  const reqs = s.requests.filter(r => r.clientId === client.id)
  const [reviewing, setReviewing] = useState<WorkOrder | null>(null)
  const tabs: { v: Tab; l: string; icon: typeof Home; pip?: boolean }[] = [
    { v: 'inicio', l: 'Início', icon: Home }, { v: 'aprovar', l: 'Aprovar', icon: CheckCircle2, pip: pending.length > 0 },
    { v: 'agenda', l: 'Agenda', icon: CalendarDays }, { v: 'arquivos', l: 'Arquivos', icon: FolderOpen },
    { v: 'financeiro', l: 'Financeiro', icon: Wallet }, { v: 'ajuda', l: 'Ajuda', icon: MessageCircle },
  ]
  const first = who.name.replace(/^Dra?\.\s*/, '').split(' ')[0]

  return (
    <div className="portal">
      <header className="p-top">
                <div className="brand p-brand grow" aria-label="TK Filmes · voltar ao início" role="link" tabIndex={0} onClick={() => go('portal')} onKeyDown={e => e.key === 'Enter' && go('portal')}><img className="brand-k" src="/img/k.svg" alt="" /><i className="wm-line" /><div className="wm-text"><b>TK FILMES</b><small>PORTAL DO CLIENTE</small></div></div>
        <select className="select who" style={{ width: 'auto', height: 36, borderRadius: 999, fontSize: 12 }} value={s.session.role} onChange={e => switchRole(e.target.value as 'CR' | 'CC')} aria-label="Simular acesso">
          <option value="CR">Responsável · aprova</option><option value="CC">Colaboradora · só comenta</option>
        </select>
        <Avatar name={who.name} photo={who.photo} />
        <button className="btn sm ghost" onClick={() => { switchRole('AUT'); go('visao') }}><ArrowLeft />Admin</button>
      </header>

      <div className="p-wrap">
        <div className="p-tabs"><Seg label="Portal" value={tab} onChange={v => go(v === 'inicio' ? 'portal' : `portal/${v}`)} options={tabs.map(t => ({ v: t.v, l: t.l }))} /></div>

        {tab === 'inicio' && <>
          <section className="hero p-hero split">
            <img src="/img/marca-talyta.jpg" alt="Talyta Kumy, TK Filmes" />
            <div className="hero-brand" aria-label="TK Filmes"><img src="/img/k.svg" alt="" /><i className="wm-line" /><b>TK FILMES</b></div>
            <div className="eyebrow">{client.name}</div>
            <h2><span className="g1">Olá,</span> <span className="g2">{first}</span></h2>
            <p>{pending.length ? `${pending.length} ${pending.length > 1 ? 'materiais esperando' : 'material esperando'} sua aprovação.` : 'Nada pendente com você agora.'} Acompanhe aqui tudo o que estamos produzindo.</p>
            <div className="glass-chips">
              <button className="glass-chip" onClick={() => go('portal/aprovar')}><i className="chip-ic"><CheckCircle2 /></i><b>{pending.length}</b><span>Para aprovar</span></button>
              <button className="glass-chip" onClick={() => go('portal/arquivos')}><i className="chip-ic"><Clapperboard /></i><b>{wos.filter(w => !['entregue'].includes(w.stage)).length}</b><span>Em produção</span></button>
              {events[0] && <button className="glass-chip" onClick={() => go('portal/agenda')}><i className="chip-ic"><CalendarDays /></i><b style={{ fontSize: 17, fontWeight: 400, paddingTop: 4 }}><span className="d-only">{relDay(events[0].start)} · </span>{fmtTime(events[0].start)}</b><span><span className="d-only">{events[0].title}</span><span className="m-only">{relDay(events[0].start)}</span></span></button>}
            </div>
          </section>

          {pending[0] && <ApprovalCard w={pending[0]} onReview={() => setReviewing(pending[0])} />}

          <div className="grid g-2">
            <div className="card">
              <div className="p-section-h" style={{ marginBottom: 14 }}><h2>Seu pacote de {new Date().toLocaleDateString('pt-BR', { month: 'long' })}</h2><span className="faint" style={{ fontSize: 12 }}>entregues no mês</span></div>
              <PackageGrid items={contracts.flatMap(k => k.items)} />
            </div>
            <div className="card">
              <div className="p-section-h" style={{ marginBottom: 6 }}><h2>Em produção</h2></div>
              <div className="list">{wos.filter(w => w.stage !== 'entregue').map(w => (
                <div key={w.id} className="item" style={{ display: 'block' }}>
                  <div className="row between"><span className="item-title">{w.title}</span><span className="faint" style={{ fontSize: 11.5 }}>{w.stage === 'aguardando_cliente' ? 'Com você' : STAGE_LABEL[w.stage]}</span></div>
                  <div style={{ marginTop: 8 }}><Steps stage={w.stage} /></div>
                </div>))}</div>
            </div>
          </div>
        </>}

        {tab === 'aprovar' && <>
          <div className="p-section-h"><h2>Materiais para aprovação</h2><span className="faint" style={{ fontSize: 12 }}>Prazo de {s.cfg.approvalBusinessDays} dias úteis</span></div>
          {pending.length === 0 ? <div className="card"><Empty icon={<CheckCircle2 />}>Tudo aprovado. Obrigado!</Empty></div> : pending.map(w => <ApprovalCard key={w.id} w={w} onReview={() => setReviewing(w)} />)}
          <Note>Sua aprovação vale para a versão exata que você está vendo. Se o prazo passar sem resposta, o material continua aguardando: nada é aprovado sem você.</Note>
        </>}

        {tab === 'agenda' && <div className="card">
          <div className="p-section-h" style={{ marginBottom: 8 }}><h2>Próximos compromissos</h2></div>
          {events.length === 0 ? <Empty icon={<CalendarDays />}>Nenhum compromisso marcado.</Empty> :
            <div className="list">{events.map(e => (
              <div key={e.id} className="item"><div className="tile"><CalendarDays /></div>
                <div className="grow"><div className="item-title">{e.title}</div><div className="item-sub">{new Date(e.start).toLocaleDateString('pt-BR', { weekday: 'long', day: 'numeric', month: 'long' })} · {fmtTime(e.start)}</div></div>
                <span className="badge plain">{e.kind}</span></div>))}</div>}
        </div>}

        {tab === 'arquivos' && <div className="card">
          <div className="p-section-h" style={{ marginBottom: 8 }}><h2>Arquivos e entregas</h2><Simulated>Links privados com validade, no backend</Simulated></div>
          {delivered.length === 0 ? <Empty icon={<FolderOpen />}>Os materiais aprovados aparecem aqui.</Empty> :
            delivered.map(w => (
              <div key={w.id} className="file">
                {w.cover ? <img className="cover" src={w.cover} alt="" /> : <div className="cover"><ImageIcon /></div>}
                <div className="grow"><div className="item-title">{w.title}</div><div className="item-sub">{w.type} · {w.stage === 'entregue' ? `entregue ${relDay(w.delivered!.at).toLowerCase()}` : 'aprovado, em finalização'}</div></div>
                <button className="btn sm" disabled={w.stage !== 'entregue'}><Download />Baixar</button>
              </div>))}
          <div className="row" style={{ gap: 8, marginTop: 14 }}><Lock size={13} color="var(--ink-3)" /><span className="faint" style={{ fontSize: 12 }}>Seus arquivos ficam em armazenamento privado. Só pessoas autorizadas da {client.name} têm acesso.</span></div>
        </div>}

        {tab === 'financeiro' && <>
          <div className="card">
            <div className="p-section-h" style={{ marginBottom: 8 }}><h2>Contrato</h2></div>
            {contracts.map(k => <div key={k.id} className="list">
              <div className="item"><span className="muted grow">Plano</span><span>{k.title}</span></div>
              <div className="item"><span className="muted grow">Vigência</span><span>até {fmtDate(k.end, { day: '2-digit', month: 'long', year: 'numeric' })}</span></div>
              {k.monthlyCents > 0 && <div className="item"><span className="muted grow">Valor mensal</span><span className="money">{brl(k.monthlyCents)}</span></div>}
              <div className="item"><span className="muted grow">Ajustes por material</span><span>{k.revisionRounds} rodadas</span></div>
            </div>)}
          </div>
          <div className="card">
            <div className="p-section-h" style={{ marginBottom: 8 }}><h2>Cobranças</h2></div>
            <div className="list">{recs.sort((a, b) => b.due.localeCompare(a.due)).map(r => (
              <div key={r.id} className="item">
                <div className="grow"><div className="item-title">{r.description}</div><div className="item-sub">Vence {fmtDate(r.due, { day: '2-digit', month: 'long' })}</div></div>
                <span className="money" style={{ marginRight: 8 }}>{brl(r.amountCents)}</span>
                {r.status === 'confirmado' ? <span className="badge good">Pago</span>
                  : r.status === 'comprovante recebido' ? <span className="badge info">Em conferência</span>
                  : isCR ? <button className="btn sm" onClick={() => clientInformPayment(r.id)}>{isOverdue(r.due, r.status) ? 'Já paguei' : 'Informar pagamento'}</button> : <span className="badge plain">Em aberto</span>}
              </div>))}</div>
          </div>
        </>}

        {tab === 'ajuda' && <HelpTab reqs={reqs} />}
      </div>

      <nav className="p-nav" aria-label="Navegação do portal">
        {tabs.filter(t => t.v !== 'financeiro').map(t => <a key={t.v} href={t.v === 'inicio' ? '#/portal' : `#/portal/${t.v}`} className={tab === t.v ? 'on' : ''} aria-current={tab === t.v ? 'page' : undefined}><t.icon />{t.l}{t.pip && <i className="pip" />}</a>)}
      </nav>

      {reviewing && <ReviewModal w={reviewing} isCR={isCR} onClose={() => setReviewing(null)} />}
    </div>
  )
}

function ApprovalCard({ w, onReview }: { w: WorkOrder; onReview: () => void }) {
  const v = w.versions.find(x => x.status === 'enviada')!
  const st = approvalState(v.deadline)
  return (
    <article className="card">
      <div className="approval">
        <div className="thumb">{w.cover ? <img src={w.cover} alt="" /> : <ImageIcon />}{w.type === 'Vídeo' && <span className="play"><span><Play size={16} /></span></span>}</div>
        <div className="stack" style={{ gap: 8 }}>
          <div className="eyebrow">{w.type} · versão {v.n}</div>
          <h2 style={{ fontSize: 19, fontWeight: 500 }}>{w.title}</h2>
          <div className="item-sub">{st === 'vencida' ? 'O prazo passou, mas ainda aguardamos sua resposta.' : `Responda até ${fmtDate(v.deadline!, { weekday: 'long', day: 'numeric', month: 'long' })}.`}</div>
          <div className="row" style={{ marginTop: 6 }}><button className="btn primary" onClick={onReview}>Revisar material</button></div>
        </div>
      </div>
    </article>
  )
}

function ReviewModal({ w, isCR, onClose }: { w: WorkOrder; isCR: boolean; onClose: () => void }) {
  const s = useStore(x => x)
  const k = s.contracts.find(c => c.id === w.contractId)!
  const v = w.versions.find(x => x.status === 'enviada')
  const [mode, setMode] = useState<'ver' | 'ajuste'>('ver')
  const [comment, setComment] = useState('')
  if (!v) return null
  const left = Math.max(0, k.revisionRounds - w.roundsUsed)
  return (
    <Modal wide title={w.title} subtitle={`Versão ${v.n} · ${w.type}`} onClose={onClose}
      footer={mode === 'ver' ? <>
        <button className="btn" onClick={() => setMode('ajuste')}>Pedir ajuste</button>
        {isCR ? <button className="btn primary" onClick={() => { if (clientApprove(w.id, v.n).ok) onClose() }}><CheckCircle2 />Aprovar versão {v.n}</button>
          : <span className="faint" style={{ fontSize: 12, alignSelf: 'center' }}>Só a responsável pela conta pode aprovar.</span>}
      </> : <>
        <button className="btn ghost" onClick={() => setMode('ver')}>Voltar</button>
        <button className="btn primary" onClick={() => { if (clientRequestChanges(w.id, comment).ok) onClose() }}>Enviar pedido</button>
      </>}>
      {mode === 'ver' ? (
        <div style={{ position: 'relative', borderRadius: 20, overflow: 'hidden', height: 300, background: 'var(--sand)', display: 'grid', placeItems: 'center' }}>
          {w.cover ? <img src={w.cover} alt="" style={{ width: '100%', height: '100%', objectFit: 'cover' }} /> : <ImageIcon size={32} color="var(--brown)" />}
          {w.type === 'Vídeo' && <span style={{ position: 'absolute', inset: 0, display: 'grid', placeItems: 'center' }}><span className="btn icon" style={{ background: 'rgba(255,255,255,.9)', border: 0, width: 56, height: 56 }}><Play /></span></span>}
        </div>
      ) : (
        <div className="stack" style={{ gap: 14 }}>
          <Field label="O que você gostaria de ajustar?"><textarea className="textarea" value={comment} onChange={e => setComment(e.target.value)} autoFocus placeholder="Ex.: trocar a música por algo mais calmo" /></Field>
          <Note>Seu contrato inclui {k.revisionRounds} rodadas de ajuste por material ({left} restante{left !== 1 ? 's' : ''}). Correções de erro nosso não contam.</Note>
        </div>
      )}
    </Modal>
  )
}

function HelpTab({ reqs }: { reqs: ServiceRequest[] }) {
  const [subject, setSubject] = useState('')
  const [text, setText] = useState('')
  return (<>
    <div className="card">
      <div className="p-section-h" style={{ marginBottom: 12 }}><h2>Fale com a equipe</h2><span className="faint" style={{ fontSize: 12 }}>Resposta humana em horário comercial</span></div>
      <div className="stack" style={{ gap: 12 }}>
        <Field label="Assunto"><input className="input" value={subject} onChange={e => setSubject(e.target.value)} /></Field>
        <Field label="Mensagem"><textarea className="textarea" value={text} onChange={e => setText(e.target.value)} /></Field>
        <button className="btn primary" style={{ alignSelf: 'flex-start' }} onClick={() => { if (clientOpenRequest(subject, text).ok) { setSubject(''); setText('') } }}><MessageCircle />Enviar</button>
      </div>
    </div>
    <div className="card">
      <div className="p-section-h" style={{ marginBottom: 8 }}><h2>Suas solicitações</h2></div>
      <div className="list">{reqs.map(r => (
        <div key={r.id} className="item"><span className={`dot ${r.status === 'concluída' ? 'good' : ''}`} />
          <div className="grow"><div className="item-title">{r.subject}</div><div className="item-sub">{r.protocol} · {relDay(r.createdAt)}</div></div>
          <span className="badge plain">{r.status}</span></div>))}</div>
    </div>
  </>)
}
