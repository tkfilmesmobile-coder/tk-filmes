// Indicadores e avisos derivados do estado. Nada aqui é digitado à mão: tudo sai dos registros,
// então cada número pode abrir a lista que o originou. Comercial, operação e financeiro ficam separados:
// receita contratada ≠ recebido ≠ oportunidade em negociação.
import type { State } from './seed'
import { approvalState, balance, firstResponseSla, isOverdue, renewalState, fmtDate } from '../domain/rules'
import type { Notice } from '../domain/types'

export const clientName = (s: State, id?: string) => s.clients.find(c => c.id === id)?.name ?? '—'
export const userName = (s: State, id?: string | null) => s.users.find(u => u.id === id)?.name ?? 'Fila'

export function metrics(s: State) {
  const openOpps = s.opportunities.filter(o => !['ganho', 'perdido'].includes(o.stage))
  const pipelineCents = openOpps.reduce((a, o) => a + (o.valueCents ?? 0), 0)
  const closed = s.opportunities.filter(o => o.stage === 'ganho' || o.stage === 'perdido')
  const conversion = closed.length ? Math.round(100 * closed.filter(o => o.stage === 'ganho').length / closed.length) : 0
  const activeContracts = s.contracts.filter(k => k.status !== 'encerrado' && k.status !== 'rascunho')
  const mrrCents = activeContracts.reduce((a, k) => a + k.monthlyCents, 0)
  const activeClients = new Set(activeContracts.map(k => k.clientId)).size
  const inProduction = s.workOrders.filter(w => !['entregue'].includes(w.stage))
  const awaiting = s.workOrders.filter(w => w.stage === 'aguardando_cliente')
  const overdueApprovals = awaiting.filter(w => approvalState(w.versions.find(v => v.status === 'enviada')?.deadline ?? null) === 'vencida')
  const late = inProduction.filter(w => new Date(w.due + 'T23:59:59') < new Date() && w.stage !== 'aprovado')
  const openRec = s.receivables.filter(r => r.status !== 'confirmado')
  const overdueRec = openRec.filter(r => isOverdue(r.due, r.status))
  const receivableCents = openRec.reduce((a, r) => a + r.amountCents, 0)
  const overdueCents = overdueRec.reduce((a, r) => a + r.amountCents, 0)
  const proofs = s.receivables.filter(r => r.status === 'comprovante recebido')
  const monthStart = new Date(); monthStart.setDate(1); monthStart.setHours(0, 0, 0, 0)
  const receivedMonthCents = s.receivables.filter(r => r.status === 'confirmado' && r.confirmedAt && new Date(r.confirmedAt) >= monthStart).reduce((a, r) => a + r.amountCents, 0)
  // capacidade: ordens ativas por pessoa de produção (limite de referência configurável no futuro)
  const prodUsers = s.users.filter(u => u.roles.includes('PRO') || u.roles.includes('AUT'))
  const load = prodUsers.map(u => ({ user: u, count: inProduction.filter(w => w.ownerId === u.id).length }))
  const capacityPct = Math.min(100, Math.round(100 * inProduction.length / (prodUsers.length * 5)))
  const slaRisk = s.opportunities.filter(o => o.stage === 'novo' && ['atencao', 'estourado'].includes(firstResponseSla(o.createdAt, o.firstHumanResponseAt, s.cfg).state))
  const queue = s.opportunities.filter(o => !o.ownerId && o.stage !== 'perdido')
  const renewals = s.contracts.map(k => ({ k, r: renewalState(k, s.cfg) })).filter(x => x.r.alert != null)
  return {
    openOpps, pipelineCents, conversion, mrrCents, activeClients, activeContracts, inProduction, awaiting, overdueApprovals, late,
    openRec, overdueRec, receivableCents, overdueCents, proofs, receivedMonthCents, load, capacityPct, slaRisk, queue, renewals,
  }
}

/** Central de avisos: só o que pede ação fica em "Para você"; o resto é informativo. */
export function notices(s: State): Notice[] {
  const m = metrics(s); const list: Notice[] = []
  const now = new Date().toISOString()
  m.slaRisk.forEach(o => list.push({ id: `sla-${o.id}`, at: o.createdAt, kind: 'acao', title: `Responder ${o.name}`, detail: 'Primeira resposta perto ou além de 30 min úteis.', route: 'comercial', read: false }))
  m.queue.forEach(o => list.push({ id: `fila-${o.id}`, at: o.createdAt, kind: 'acao', title: `${o.name} está na fila`, detail: 'Sem responsável disponível. Atribua manualmente.', route: 'comercial', read: false }))
  m.overdueApprovals.forEach(w => list.push({ id: `apr-${w.id}`, at: now, kind: 'acao', title: `Aprovação vencida · ${w.title}`, detail: `${clientName(s, w.clientId)}. Continua pendente: silêncio não aprova.`, route: 'producao', read: false }))
  m.proofs.forEach(r => list.push({ id: `prova-${r.id}`, at: r.proofAt ?? now, kind: 'acao', title: `Conferir pagamento · ${clientName(s, r.clientId)}`, detail: 'Comprovante recebido. Confirmação é manual.', route: 'financeiro', read: false }))
  m.overdueRec.filter(r => r.status === 'aberto').forEach(r => list.push({ id: `venc-${r.id}`, at: now, kind: 'acao', title: `Cobrança vencida · ${clientName(s, r.clientId)}`, detail: `Venceu em ${fmtDate(r.due)}. Encaminhe para análise.`, route: 'financeiro', read: false }))
  s.proposals.filter(p => p.discountStatus === 'solicitado').forEach(p => list.push({ id: `desc-${p.id}`, at: now, kind: 'acao', title: 'Desconto aguardando autorização', detail: `${s.opportunities.find(o => o.id === p.opportunityId)?.name} · proposta v${p.version}.`, route: 'comercial', read: false }))
  s.workOrders.filter(w => w.revisions.some(r => r.kind === 'pendente')).forEach(w => list.push({ id: `rev-${w.id}-${w.revisions.length}`, at: now, kind: 'acao', title: `Classificar ajuste · ${w.title}`, detail: 'Defina se é pedido do cliente, erro da equipe ou novo escopo.', route: 'producao', read: false }))
  m.renewals.forEach(({ k, r }) => list.push({ id: `ren-${k.id}-${r.alert}`, at: now, kind: r.blocked ? 'acao' : 'info', title: `Renovação em ${r.days} dias · ${clientName(s, k.clientId)}`, detail: `Renovação ${r.mode}.`, route: 'contratos', read: false }))
  s.contracts.forEach(k => k.items.filter(i => balance(i) <= 0 && i.unit === 'unidade').forEach(i => list.push({ id: `saldo-${k.id}-${i.id}`, at: now, kind: 'info', title: `Saldo zerado · ${i.label}`, detail: `${clientName(s, k.clientId)}. Novas entregas dependem de extra aprovado.`, route: 'contratos', read: false })))
  return list.map(n => ({ ...n, read: s.readNotices.includes(n.id) }))
}
