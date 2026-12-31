import { useMemo, useState } from 'react'
import { Plus, CheckCheck, Scale } from 'lucide-react'
import { useStore } from '../data/store'
import { clientName, metrics } from '../data/selectors'
import { brl, brlShort, fmtDate, isOverdue } from '../domain/rules'
import { can } from '../domain/permissions'
import { AreaChart, Field, Modal, Note, Seg, Simulated, SkeletonPage, useSkeleton } from '../ui'
import { addExpense, confirmPayment, sendToAnalysis } from '../api/actions'

export default function Financeiro() {
  const s = useStore(x => x)
  const loading = useSkeleton('financeiro')
  const m = useMemo(() => metrics(s), [s])
  const [tab, setTab] = useState<'receber' | 'despesas' | 'rentabilidade'>('receber')
  const [filter, setFilter] = useState<'todos' | 'vencidos' | 'conferir'>('todos')
  const [adding, setAdding] = useState(false)
  const role = s.session.role
  const months = Array.from({ length: 6 }, (_, i) => { const d = new Date(); d.setMonth(d.getMonth() - 5 + i); return d.toLocaleDateString('pt-BR', { month: 'short' }).replace('.', '') })
  const recs = s.receivables.filter(r => filter === 'todos' || (filter === 'vencidos' ? isOverdue(r.due, r.status) : r.status === 'comprovante recebido')).sort((a, b) => a.due.localeCompare(b.due))
  if (loading) return <SkeletonPage />

  const status = (r: typeof s.receivables[number]) => {
    if (r.status === 'confirmado') return <span className="badge good">Recebido</span>
    if (r.status === 'comprovante recebido') return <span className="badge info">Comprovante · conferir</span>
    if (r.status === 'em análise administrativa') return <span className="badge warn">Em análise</span>
    if (isOverdue(r.due, r.status)) return <span className="badge bad">Vencido</span>
    return <span className="badge plain">A vencer</span>
  }

  return (
    <div className="page">
      <div className="grid g-3">
        <div className="card"><div className="stat"><span className="lbl">Recebido no mês</span><span className="num">{brlShort(m.receivedMonthCents)}</span><span className="faint" style={{ fontSize: 12 }}>Só pagamentos confirmados</span></div></div>
        <div className="card"><div className="stat"><span className="lbl">A receber</span><span className="num">{brlShort(m.receivableCents)}</span><span className="faint" style={{ fontSize: 12 }}>{m.openRec.length} títulos em aberto</span></div></div>
        <div className="card"><div className="stat"><span className="lbl">Vencido</span><span className="num" style={{ color: m.overdueCents ? 'var(--danger)' : undefined }}>{brlShort(m.overdueCents)}</span><span className="faint" style={{ fontSize: 12 }}>Alerta e análise; nada é suspenso sozinho</span></div></div>
      </div>

      <div className="grid g-21">
        <div className="card">
          <div className="card-head"><h2>Recebimentos confirmados</h2><span className="faint" style={{ fontSize: 12 }}>últimos 6 meses</span></div>
          <AreaChart values={s.receivedSeries.map((v, i) => i === 5 ? Math.max(v, m.receivedMonthCents) : v)} labels={months} fmt={brlShort} onPick={() => { setTab('receber'); setFilter('todos') }} />
        </div>
        <div className="card">
          <div className="card-head"><h2>Receita contratada</h2></div>
          <div className="stat"><span className="num">{brlShort(m.mrrCents)}</span><span className="lbl">recorrente por mês · {m.activeContracts.filter(k => k.monthlyCents).length} contratos</span></div>
          <p className="faint" style={{ fontSize: 12, marginTop: 14 }}>Valor previsto em contrato. Não se soma ao recebido nem ao que está em negociação no comercial.</p>
        </div>
      </div>

      <div className="page-head">
        <Seg label="Seção" value={tab} onChange={setTab} options={[{ v: 'receber', l: 'Recebíveis' }, { v: 'despesas', l: 'Despesas' }, { v: 'rentabilidade', l: 'Rentabilidade' }]} />
        {tab === 'receber' && <div className="chips">
          {(['todos', 'conferir', 'vencidos'] as const).map(f => <button key={f} className={`chip${filter === f ? ' on' : ''}`} onClick={() => setFilter(f)}>{f === 'todos' ? 'Todos' : f === 'conferir' ? `A conferir · ${m.proofs.length}` : `Vencidos · ${m.overdueRec.length}`}</button>)}
        </div>}
        {tab === 'despesas' && can(role, 'payment.confirm') && <button className="btn primary" onClick={() => setAdding(true)}><Plus />Lançar despesa</button>}
      </div>

      {tab === 'receber' && (
        <div className="card">
          <Note>Comprovante não quita: cada recebimento é conferido e confirmado manualmente pelo financeiro.</Note>
          <div className="table-wrap" style={{ marginTop: 16 }}><table className="table">
            <thead><tr><th>Cliente</th><th>Descrição</th><th>Vencimento</th><th>Situação</th><th className="r">Valor</th><th className="r">Ação</th></tr></thead>
            <tbody>{recs.map(r => (
              <tr key={r.id}>
                <td><b style={{ fontWeight: 600 }}>{clientName(s, r.clientId)}</b></td><td>{r.description}</td><td>{fmtDate(r.due)}</td><td>{status(r)}</td>
                <td className="r money">{brl(r.amountCents)}</td>
                <td className="r">
                  {r.status === 'comprovante recebido' && can(role, 'payment.confirm') && <button className="btn sm primary" onClick={() => confirmPayment(r.id)}><CheckCheck />Confirmar</button>}
                  {r.status === 'aberto' && isOverdue(r.due, r.status) && can(role, 'receivable.analysis') && <button className="btn sm" onClick={() => sendToAnalysis(r.id)}><Scale />Analisar</button>}
                  {r.status === 'confirmado' && <span className="faint" style={{ fontSize: 11.5 }}>por {r.confirmedBy?.split(' ')[0]}</span>}
                </td>
              </tr>))}</tbody>
          </table></div>
        </div>
      )}

      {tab === 'despesas' && (
        <div className="card"><div className="table-wrap"><table className="table">
          <thead><tr><th>Descrição</th><th>Categoria</th><th>Cliente</th><th>Data</th><th className="r">Valor</th></tr></thead>
          <tbody>{s.expenses.map(e => <tr key={e.id}><td>{e.description}</td><td>{e.category}</td><td>{e.clientId ? clientName(s, e.clientId) : <span className="faint">Geral</span>}</td><td>{fmtDate(e.date)}</td><td className="r money">{brl(e.amountCents)}</td></tr>)}</tbody>
        </table></div></div>
      )}

      {tab === 'rentabilidade' && (
        <div className="card">
          <div className="card-head"><h2>Margem por cliente</h2><Simulated>Rateio de horas reais depende do backend</Simulated></div>
          <div className="table-wrap"><table className="table">
            <thead><tr><th>Cliente</th><th className="r">Receita do contrato</th><th className="r">Custos diretos</th><th className="r">Margem</th></tr></thead>
            <tbody>{s.clients.map(c => {
              const ks = s.contracts.filter(k => k.clientId === c.id)
              const rev = ks.reduce((a, k) => a + (k.monthlyCents || s.receivables.filter(r => r.contractId === k.id).reduce((x, r) => x + r.amountCents, 0)), 0)
              const cost = s.expenses.filter(e => e.clientId === c.id).reduce((a, e) => a + e.amountCents, 0)
              const partial = cost === 0
              const pct = rev ? Math.round(100 * (rev - cost) / rev) : 0
              return <tr key={c.id}><td><b style={{ fontWeight: 600 }}>{c.name}</b></td><td className="r money">{brl(rev)}</td><td className="r money">{cost ? brl(cost) : <span className="faint">sem custo lançado</span>}</td>
                <td className="r">{partial ? <span className="badge plain">Parcial</span> : <span className={`badge ${pct >= 40 ? 'good' : 'warn'}`}>{pct}%</span>}</td></tr>
            })}</tbody>
          </table></div>
          <p className="faint" style={{ fontSize: 12, marginTop: 12 }}>Sem custo disponível, a margem aparece como parcial em vez de 100%.</p>
        </div>
      )}

      {adding && <ExpenseModal onClose={() => setAdding(false)} />}
    </div>
  )
}

function ExpenseModal({ onClose }: { onClose: () => void }) {
  const s = useStore(x => x)
  const [f, setF] = useState({ description: '', category: 'Equipe', amount: '', clientId: '' })
  return (
    <Modal title="Lançar despesa" onClose={onClose} footer={<><button className="btn ghost" onClick={onClose}>Cancelar</button>
      <button className="btn primary" onClick={() => { if (addExpense({ description: f.description, category: f.category, amountCents: Math.round(parseFloat(f.amount.replace(',', '.') || '0') * 100), clientId: f.clientId || undefined }).ok) onClose() }}>Lançar</button></>}>
      <div className="form-grid">
        <Field label="Descrição" full><input className="input" value={f.description} onChange={e => setF({ ...f, description: e.target.value })} autoFocus /></Field>
        <Field label="Categoria"><select className="select" value={f.category} onChange={e => setF({ ...f, category: e.target.value })}>{['Equipe', 'Logística', 'Ferramentas', 'Infra', 'Equipamento'].map(c => <option key={c}>{c}</option>)}</select></Field>
        <Field label="Valor (R$)"><input className="input" inputMode="decimal" value={f.amount} onChange={e => setF({ ...f, amount: e.target.value })} /></Field>
        <Field label="Cliente (custo direto)" hint="Deixe em branco para custo geral." full><select className="select" value={f.clientId} onChange={e => setF({ ...f, clientId: e.target.value })}><option value="">Geral</option>{s.clients.map(c => <option key={c.id} value={c.id}>{c.name}</option>)}</select></Field>
      </div>
    </Modal>
  )
}
