import { useMemo, useState } from 'react'
import { Send, PackageCheck, Gift, Film, Image as ImageIcon, Globe, LayoutGrid, Play, Inbox } from 'lucide-react'
import { useStore } from '../data/store'
import { clientName, userName } from '../data/selectors'
import { approvalState, balance, fmtDate, fmtTime, relDay } from '../domain/rules'
import { can } from '../domain/permissions'
import type { WOStage, WorkOrder } from '../domain/types'
import { Bar, Drawer, Empty, Note, Seg, SkeletonPage, useSkeleton } from '../ui'
import { advanceStage, approveExtra, classifyRevision, registerDelivery, sendForApproval } from '../api/actions'

export const STAGE_LABEL: Record<WOStage, string> = {
  briefing: 'Briefing', producao: 'Em produção', revisao_interna: 'Revisão interna', aguardando_cliente: 'Com o cliente', ajustes: 'Ajustes', aprovado: 'Aprovado', entregue: 'Entregue',
}
const ORDER: WOStage[] = ['briefing', 'producao', 'revisao_interna', 'aguardando_cliente', 'aprovado', 'entregue']
export const typeIcon = (t: WorkOrder['type']) => t === 'Vídeo' ? <Film /> : t === 'Site' ? <Globe /> : t === 'Gestão' ? <LayoutGrid /> : <ImageIcon />

export function Steps({ stage }: { stage: WOStage }) {
  const idx = ORDER.indexOf(stage === 'ajustes' ? 'aguardando_cliente' : stage)
  return <div className="steps" aria-label={`Etapa: ${STAGE_LABEL[stage]}`}>{ORDER.map((st, i) => <i key={st} className={i < idx ? 'on' : i === idx ? 'now' : ''} />)}</div>
}

export function ApprovalBadge({ w }: { w: WorkOrder }) {
  const v = w.versions.find(x => x.status === 'enviada')
  if (!v) return null
  const st = approvalState(v.deadline)
  return <span className={`badge ${st === 'vencida' ? 'bad' : st === 'vence hoje' ? 'warn' : 'info'}`}>{st === 'vencida' ? 'Prazo vencido · segue pendente' : st === 'vence hoje' ? 'Vence hoje' : `Até ${fmtDate(v.deadline!)}`}</span>
}

type Tab = 'andamento' | 'cliente' | 'prontos' | 'entregues'
export default function Producao() {
  const s = useStore(x => x)
  const loading = useSkeleton('producao')
  const [tab, setTab] = useState<Tab>('andamento')
  const [client, setClient] = useState('todos')
  const [openId, setOpenId] = useState<string | null>(null)
  const byTab: Record<Tab, WOStage[]> = { andamento: ['briefing', 'producao', 'revisao_interna', 'ajustes'], cliente: ['aguardando_cliente'], prontos: ['aprovado'], entregues: ['entregue'] }
  const list = useMemo(() => s.workOrders.filter(w => byTab[tab].includes(w.stage) && (client === 'todos' || w.clientId === client)).sort((a, b) => a.due.localeCompare(b.due)), [s.workOrders, tab, client])
  const count = (t: Tab) => s.workOrders.filter(w => byTab[t].includes(w.stage)).length
  const open = s.workOrders.find(w => w.id === openId)
  if (loading) return <SkeletonPage />

  return (
    <div className="page">
      <div className="page-head">
        <Seg label="Situação" value={tab} onChange={setTab} options={[
          { v: 'andamento', l: `Em andamento · ${count('andamento')}` }, { v: 'cliente', l: `Com o cliente · ${count('cliente')}` },
          { v: 'prontos', l: `Prontos · ${count('prontos')}` }, { v: 'entregues', l: 'Entregues' }]} />
        <select className="select" style={{ width: 'auto', height: 40, borderRadius: 999 }} value={client} onChange={e => setClient(e.target.value)} aria-label="Filtrar por cliente">
          <option value="todos">Todos os clientes</option>{s.clients.map(c => <option key={c.id} value={c.id}>{c.name}</option>)}
        </select>
      </div>

      {list.length === 0 ? <div className="card"><Empty icon={<Inbox />}>Nada nesta etapa.</Empty></div> :
        <div className="grid g-2">{list.map(w => {
          const k = s.contracts.find(c => c.id === w.contractId)!
          return (
            <article key={w.id} className="card click" onClick={() => setOpenId(w.id)} tabIndex={0} onKeyDown={e => e.key === 'Enter' && setOpenId(w.id)} aria-label={w.title}>
              <div className="wo">
                {w.cover ? <img className="cover" src={w.cover} alt="" /> : <div className="cover">{typeIcon(w.type)}</div>}
                <div className="grow">
                  <div className="eyebrow" style={{ marginBottom: 4 }}>{w.type} · {clientName(s, w.clientId)}</div>
                  <div className="item-title" style={{ fontSize: 15 }}>{w.title}</div>
                  <div className="item-sub">{userName(s, w.ownerId)} · entrega {relDay(w.due).toLowerCase()}</div>
                </div>
              </div>
              <div style={{ margin: '18px 0 12px' }}><Steps stage={w.stage} /></div>
              <div className="row between wrap">
                <span className="badge plain">{STAGE_LABEL[w.stage]}</span>
                <div className="row" style={{ gap: 8 }}>
                  <ApprovalBadge w={w} />
                  {w.revisions.some(r => r.kind === 'pendente') && <span className="badge warn">Ajuste a classificar</span>}
                  <span className="faint" style={{ fontSize: 12 }}>Rodadas {w.roundsUsed}/{k.revisionRounds}</span>
                </div>
              </div>
            </article>)
        })}</div>}

      {open && <WorkOrderPanel w={open} onClose={() => setOpenId(null)} />}
    </div>
  )
}

function WorkOrderPanel({ w, onClose }: { w: WorkOrder; onClose: () => void }) {
  const s = useStore(x => x)
  const role = s.session.role
  const k = s.contracts.find(c => c.id === w.contractId)!
  const item = k.items.find(i => i.id === w.itemId)!
  const bal = balance(item)
  const current = w.versions.find(v => v.status === 'enviada')

  return (
    <Drawer title={w.title} eyebrow={`${w.type} · ${clientName(s, w.clientId)}`} onClose={onClose}>
      <div className="stack" style={{ gap: 20 }}>
        {w.cover && <div style={{ position: 'relative', borderRadius: 20, overflow: 'hidden', height: 170 }}>
          <img src={w.cover} alt="" style={{ width: '100%', height: '100%', objectFit: 'cover' }} />
          <span style={{ position: 'absolute', inset: 0, display: 'grid', placeItems: 'center' }}><span className="btn icon" style={{ background: 'rgba(255,255,255,.85)', border: 0 }} aria-hidden><Play /></span></span>
        </div>}
        <div><Steps stage={w.stage} /><div className="row between" style={{ marginTop: 10 }}><span className="badge plain">{STAGE_LABEL[w.stage]}</span><ApprovalBadge w={w} /></div></div>

        {current && approvalState(current.deadline) === 'vencida' && <Note tone="bad">O prazo de {s.cfg.approvalBusinessDays} dias úteis venceu. A versão {current.n} continua pendente: sem resposta não há aprovação. Retome o contato com o cliente.</Note>}

        <div className="card flat tight">
          <div className="row between"><h3>Rodadas de ajuste</h3><span className="muted" style={{ fontSize: 12.5 }}>{w.roundsUsed} de {k.revisionRounds} no contrato</span></div>
          <div style={{ marginTop: 10 }}><Bar pct={100 * w.roundsUsed / k.revisionRounds} tone="dark" /></div>
          <p className="faint" style={{ fontSize: 11.5, marginTop: 8 }}>Erro da equipe não consome rodada. Novo escopo vira análise comercial.</p>
        </div>

        {w.revisions.length > 0 && (
          <div>
            <h3 style={{ marginBottom: 8 }}>Pedidos de ajuste</h3>
            {w.revisions.map((r, i) => (
              <div key={i} className="card flat tight" style={{ marginBottom: 8 }}>
                <div style={{ fontSize: 13 }}>“{r.comment}”</div>
                <div className="item-sub" style={{ marginTop: 4 }}>{r.by} · {relDay(r.at)}, {fmtTime(r.at)}</div>
                {r.kind === 'pendente' ? (can(role, 'revision.classify') ? (
                  <div className="stack" style={{ marginTop: 10, gap: 8 }}>
                    <span className="item-sub">Classifique antes de seguir:</span>
                    <div className="chips">
                      <button className="chip" onClick={() => classifyRevision(w.id, i, 'cliente')}>Pedido do cliente</button>
                      <button className="chip" onClick={() => classifyRevision(w.id, i, 'erro_equipe')}>Erro da equipe</button>
                      <button className="chip" onClick={() => classifyRevision(w.id, i, 'novo_escopo')}>Novo escopo</button>
                    </div>
                  </div>) : <span className="badge warn" style={{ marginTop: 8 }}>Aguardando classificação</span>)
                  : <span className="badge plain" style={{ marginTop: 8 }}>{r.kind === 'cliente' ? 'Pedido do cliente · consumiu rodada' : r.kind === 'erro_equipe' ? 'Erro da equipe · sem consumo' : 'Novo escopo · em análise comercial'}</span>}
              </div>))}
          </div>
        )}

        <div>
          <h3 style={{ marginBottom: 8 }}>Versões</h3>
          {w.versions.length === 0 ? <p className="faint" style={{ fontSize: 12.5 }}>Nenhuma versão enviada ainda.</p> :
            <div className="list">{[...w.versions].reverse().map(v => (
              <div key={v.n} className="item"><span className={`dot ${v.status === 'aprovada' ? 'good' : v.status === 'enviada' ? 'dark' : 'muted'}`} />
                <div className="grow"><div className="item-title">Versão {v.n}</div><div className="item-sub">{v.sentAt ? `Enviada ${relDay(v.sentAt).toLowerCase()}` : 'Rascunho interno'}{v.deadline ? ` · prazo ${fmtDate(v.deadline)}` : ''}</div></div>
                <span className="badge plain">{v.status}</span></div>))}
            </div>}
        </div>

        <div className="card flat tight">
          <div className="row between"><h3>Saldo do contrato · {item.label}</h3><b style={{ fontWeight: 400, fontSize: 20 }}>{bal}</b></div>
          <div className="item-sub" style={{ marginTop: 4 }}>{item.delivered} de {item.contracted + item.extraApproved} entregues{item.courtesy ? ` · ${item.courtesy} cortesia` : ''}</div>
          {bal <= 0 && can(role, 'extra.authorize') && <button className="btn sm soft" style={{ marginTop: 10 }} onClick={() => approveExtra(k.id, item.id, 1)}>Aprovar 1 extra pago</button>}
        </div>

        <div className="stack" style={{ gap: 8 }}>
          {w.stage === 'briefing' && can(role, 'approval.send') && <button className="btn primary" onClick={() => advanceStage(w.id, 'producao')}>Iniciar produção</button>}
          {w.stage === 'producao' && can(role, 'approval.send') && <button className="btn primary" onClick={() => advanceStage(w.id, 'revisao_interna')}>Enviar para revisão interna</button>}
          {['revisao_interna', 'ajustes'].includes(w.stage) && can(role, 'approval.send') && (
            <button className="btn primary" disabled={w.revisions.some(r => r.kind === 'pendente')} onClick={() => sendForApproval(w.id)}><Send />Enviar nova versão ao cliente</button>)}
          {w.revisions.some(r => r.kind === 'pendente') && <span className="faint" style={{ fontSize: 11.5 }}>Classifique o pedido de ajuste para liberar o envio.</span>}
          {w.stage === 'aprovado' && can(role, 'delivery.register') && <>
            <button className="btn primary" onClick={() => registerDelivery(w.id)}><PackageCheck />Registrar entrega</button>
            {can(role, 'courtesy.authorize') && <button className="btn soft" onClick={() => registerDelivery(w.id, true)}><Gift />Entregar como cortesia</button>}
          </>}
          {w.delivered && <Note tone="good">Entregue {relDay(w.delivered.at).toLowerCase()}{w.delivered.courtesy ? ' como cortesia, sem consumir saldo' : ''}.</Note>}
        </div>
      </div>
    </Drawer>
  )
}
