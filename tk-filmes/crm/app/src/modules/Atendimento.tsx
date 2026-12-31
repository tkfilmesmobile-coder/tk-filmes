import { useState } from 'react'
import { Send, Inbox } from 'lucide-react'
import { useStore } from '../data/store'
import { clientName, userName } from '../data/selectors'
import { firstResponseSla, fmtTime, relDay } from '../domain/rules'
import type { ServiceRequest } from '../domain/types'
import { Drawer, Empty, Seg, SkeletonPage, useSkeleton } from '../ui'
import { replyRequest, setRequestStatus } from '../api/actions'

export default function Atendimento() {
  const s = useStore(x => x)
  const loading = useSkeleton('atendimento')
  const [tab, setTab] = useState<'abertas' | 'concluidas'>('abertas')
  const [openId, setOpenId] = useState<string | null>(null)
  const list = s.requests.filter(r => tab === 'abertas' ? r.status !== 'concluída' : r.status === 'concluída')
  const open = s.requests.find(r => r.id === openId)
  if (loading) return <SkeletonPage />
  return (
    <div className="page">
      <div className="page-head">
        <Seg label="Situação" value={tab} onChange={setTab} options={[{ v: 'abertas', l: `Em aberto · ${s.requests.filter(r => r.status !== 'concluída').length}` }, { v: 'concluidas', l: 'Concluídas' }]} />
        <p>Primeira resposta humana em até {s.cfg.firstResponseMinutes} minutos úteis.</p>
      </div>
      <div className="card">
        {list.length === 0 ? <Empty icon={<Inbox />}>Nenhuma solicitação aqui.</Empty> :
          <div className="list">{list.map(r => <RequestRow key={r.id} r={r} onOpen={() => setOpenId(r.id)} />)}</div>}
      </div>
      {open && <RequestPanel r={open} onClose={() => setOpenId(null)} />}
    </div>
  )
}

function SlaTag({ r }: { r: ServiceRequest }) {
  const cfg = useStore(s => s.cfg)
  const sla = firstResponseSla(r.createdAt, r.firstHumanResponseAt, cfg)
  if (sla.state === 'indisponivel') return <span className="badge">SLA indisponível</span>
  if (sla.state === 'respondido') return <span className="badge good">Respondido em {sla.used} min úteis</span>
  return <span className={`badge ${sla.state === 'estourado' ? 'bad' : sla.state === 'atencao' ? 'warn' : 'info'}`}>{sla.used}/{sla.limit} min úteis</span>
}

function RequestRow({ r, onOpen }: { r: ServiceRequest; onOpen: () => void }) {
  const s = useStore(x => x)
  return (
    <div className="item click" onClick={onOpen} role="button" tabIndex={0} onKeyDown={e => e.key === 'Enter' && onOpen()}>
      <span className={`dot ${r.status === 'aberta' ? '' : r.status === 'concluída' ? 'good' : 'dark'}`} />
      <div className="grow"><div className="item-title">{r.subject}</div><div className="item-sub">{r.protocol} · {clientName(s, r.clientId)} · {r.channel} · {relDay(r.createdAt)}, {fmtTime(r.createdAt)}</div></div>
      <div className="row wrap" style={{ gap: 8, justifyContent: 'flex-end' }}><SlaTag r={r} /><span className="badge plain">{r.ownerId ? userName(s, r.ownerId).split(' ')[0] : 'Fila'}</span></div>
    </div>
  )
}

function RequestPanel({ r, onClose }: { r: ServiceRequest; onClose: () => void }) {
  const s = useStore(x => x)
  const [text, setText] = useState('')
  return (
    <Drawer title={r.subject} eyebrow={`${r.protocol} · ${clientName(s, r.clientId)}`} onClose={onClose}>
      <div className="stack" style={{ gap: 16 }}>
        <div className="row wrap"><SlaTag r={r} /><span className="badge plain">{r.status}</span></div>
        <div className="stack" style={{ gap: 10 }}>{r.messages.map((m, i) => {
          const team = s.users.some(u => u.name === m.by && !u.roles.includes('CR') && !u.roles.includes('CC'))
          return <div key={i} style={{ alignSelf: team ? 'flex-end' : 'flex-start', maxWidth: '85%', background: team ? 'var(--espresso)' : 'var(--surface)', color: team ? '#fff' : 'var(--ink)', padding: '10px 14px', borderRadius: 18, fontSize: 13, boxShadow: 'var(--shadow-1)' }}>
            {m.text}<div style={{ fontSize: 11, opacity: .65, marginTop: 4 }}>{m.by} · {fmtTime(m.at)}</div></div>
        })}</div>
        {r.status !== 'concluída' && <>
          <textarea className="textarea" placeholder="Escreva a resposta" value={text} onChange={e => setText(e.target.value)} aria-label="Resposta" />
          <div className="row"><button className="btn primary grow" onClick={() => { if (replyRequest(r.id, text).ok) setText('') }}><Send />Responder</button>
            <button className="btn" onClick={() => setRequestStatus(r.id, 'concluída')}>Concluir</button></div>
        </>}
      </div>
    </Drawer>
  )
}
