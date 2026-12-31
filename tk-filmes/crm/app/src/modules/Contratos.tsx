import { useState } from 'react'
import { RefreshCcw, XCircle, History } from 'lucide-react'
import { useStore, update, toast } from '../data/store'
import { clientName } from '../data/selectors'
import { balance, brl, fmtDate, leftoverText, renewalState } from '../domain/rules'
import { can } from '../domain/permissions'
import type { Contract } from '../domain/types'
import { Bar, Field, Modal, Note, Seg, SkeletonPage, useSkeleton } from '../ui'
import { confirmRenewal, startCancellation } from '../api/actions'

export default function Contratos() {
  const s = useStore(x => x)
  const loading = useSkeleton('contratos')
  const [tab, setTab] = useState<'contratos' | 'catalogo'>('contratos')
  const [cancel, setCancel] = useState<Contract | null>(null)
  const role = s.session.role
  if (loading) return <SkeletonPage />

  return (
    <div className="page">
      <div className="page-head">
        <Seg label="Seção" value={tab} onChange={setTab} options={[{ v: 'contratos', l: 'Contratos' }, { v: 'catalogo', l: 'Catálogo de serviços' }]} />
      </div>

      {tab === 'contratos' && <div className="grid g-2">{s.contracts.map(k => {
        const r = renewalState(k, s.cfg)
        return (
          <article key={k.id} className="card">
            <div className="card-head" style={{ alignItems: 'flex-start' }}>
              <div><div className="eyebrow">{clientName(s, k.clientId)}</div><h2 style={{ marginTop: 4 }}>{k.title}</h2>
                <div className="item-sub">{fmtDate(k.start)} → {fmtDate(k.end, { day: '2-digit', month: 'short', year: 'numeric' })}{k.monthlyCents ? ` · ${brl(k.monthlyCents)}/mês` : ''}</div></div>
              <span className={`badge ${k.status === 'ativo' ? 'good' : k.status === 'cancelamento em análise' ? 'bad' : 'warn'}`}>{k.status}</span>
            </div>
            <div className="stack" style={{ gap: 14 }}>
              {k.items.map(i => (
                <div key={i.id}>
                  <div className="row between" style={{ fontSize: 13, marginBottom: 6 }}>
                    <span>{i.label} <span className="faint">· por {i.unit}</span></span>
                    <span className="muted">{i.delivered}/{i.contracted + i.extraApproved}{i.courtesy ? ` · +${i.courtesy} cortesia` : ''} · <b style={{ fontWeight: 600, color: balance(i) <= 0 ? 'var(--danger)' : 'var(--ink)' }}>saldo {balance(i)}</b></span>
                  </div>
                  <Bar pct={100 * i.delivered / Math.max(1, i.contracted + i.extraApproved)} />
                </div>))}
            </div>
            <div className="list" style={{ marginTop: 16 }}>
              <div className="item" style={{ fontSize: 12.5 }}><span className="muted grow">Revisões por material</span><span>{k.revisionRounds} rodadas</span></div>
              <div className="item" style={{ fontSize: 12.5 }}><span className="muted grow">Sobra do ciclo</span><span style={{ textAlign: 'right', maxWidth: '60%' }}>{leftoverText(k)}</span></div>
              <div className="item" style={{ fontSize: 12.5 }}><span className="muted grow">Renovação</span><span>{r.mode}{r.days >= 0 ? ` · ${r.days} dias` : ''}</span></div>
            </div>
            {r.alert != null && <div style={{ marginTop: 12 }}><Note tone={r.blocked ? 'bad' : undefined}>{r.blocked ? `Vence em ${r.days} dias e não tem cláusula de renovação automática: confirme com o cliente antes de qualquer cobrança.` : `Vence em ${r.days} dias. Renovação automática prevista em contrato e elegível.`}</Note></div>}
            {k.amendments.length > 0 && <div className="item-sub" style={{ marginTop: 12 }}><History size={12} style={{ verticalAlign: -2 }} /> {k.amendments[0].text} · {fmtDate(k.amendments[0].at)}</div>}
            {can(role, 'contract.renew') && k.status !== 'encerrado' && (
              <div className="row wrap" style={{ marginTop: 16 }}>
                {r.blocked && k.status !== 'cancelamento em análise' && r.days <= 30 && <button className="btn sm primary" onClick={() => confirmRenewal(k.id)}><RefreshCcw />Confirmar renovação</button>}
                {k.status !== 'cancelamento em análise' && <button className="btn sm ghost danger" onClick={() => setCancel(k)}><XCircle />Iniciar cancelamento</button>}
              </div>)}
          </article>)
      })}</div>}

      {tab === 'catalogo' && (
        <div className="card">
          <Note>Preços e quantidades são configurados pela administração. Mudar o catálogo não altera contratos já ativos.</Note>
          <div className="table-wrap" style={{ marginTop: 16 }}><table className="table">
            <thead><tr><th>Serviço</th><th>Cobrança</th><th>Situação</th><th className="r">Preço de referência</th></tr></thead>
            <tbody>{s.catalog.map(c => (
              <tr key={c.id}>
                <td><b style={{ fontWeight: 600 }}>{c.name}</b></td><td>por {c.unit}</td>
                <td>{can(role, 'policy.edit')
                  ? <button className={`badge ${c.active ? 'good' : 'plain'}`} style={{ border: 0, cursor: 'pointer' }} onClick={() => { update(d => { const x = d.catalog.find(y => y.id === c.id)!; x.active = !x.active }); toast(c.active ? 'Serviço desativado para novas propostas.' : 'Serviço reativado.') }}>{c.active ? 'Ativo' : 'Inativo'}</button>
                  : <span className={`badge ${c.active ? 'good' : 'plain'}`}>{c.active ? 'Ativo' : 'Inativo'}</span>}</td>
                <td className="r money">{brl(c.priceCents)}</td>
              </tr>))}</tbody>
          </table></div>
        </div>
      )}

      {cancel && <CancelModal k={cancel} onClose={() => setCancel(null)} />}
    </div>
  )
}

function CancelModal({ k, onClose }: { k: Contract; onClose: () => void }) {
  const s = useStore(x => x)
  const [reason, setReason] = useState('')
  const [checks, setChecks] = useState<boolean[]>([false, false, false, false, false])
  const items = ['Saldo de entregas conferido', 'Obrigações pendentes levantadas', 'Valores e reembolso analisados (sem reembolso automático)', 'Materiais e arquivos a entregar definidos', 'Acessos a revogar listados']
  const open = s.receivables.filter(r => r.contractId === k.id && r.status !== 'confirmado')
  return (
    <Modal title="Iniciar cancelamento" subtitle={`${clientName(s, k.clientId)} · ${k.title}. O contrato entra em análise; nada é cancelado ou reembolsado automaticamente.`} onClose={onClose}
      footer={<><button className="btn ghost" onClick={onClose}>Voltar</button><button className="btn primary" disabled={!checks.every(Boolean)} onClick={() => { if (startCancellation(k.id, reason).ok) onClose() }}>Abrir análise</button></>}>
      <div className="stack" style={{ gap: 14 }}>
        <Field label="Motivo"><textarea className="textarea" value={reason} onChange={e => setReason(e.target.value)} /></Field>
        <div className="stack" style={{ gap: 10 }}>{items.map((t, i) => (
          <label key={t} className="check"><input type="checkbox" checked={checks[i]} onChange={e => setChecks(c => c.map((x, j) => j === i ? e.target.checked : x))} />{t}</label>))}</div>
        {open.length > 0 && <Note>{open.length} título(s) em aberto neste contrato, somando {brl(open.reduce((a, r) => a + r.amountCents, 0))}. O histórico financeiro é preservado.</Note>}
      </div>
    </Modal>
  )
}
