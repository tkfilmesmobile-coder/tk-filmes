// Camada de comandos (adaptador simulado). Cada função corresponde a uma rota do 02_openapi.yaml (V4.1)
// e roda as mesmas guardas que o servidor deverá aplicar. Para ligar o backend real, troque o corpo
// destas funções por chamadas ao HttpAdapter (http.ts) mantendo as assinaturas.
import { getState, toast, update } from '../data/store'
import { can, type Action } from '../domain/permissions'
import {
  addBusinessDays, balance, canDeliver, firstResponseSla, nextOwner, revisionOutcome,
} from '../domain/rules'
import type { Client, Opportunity, Stage, Role } from '../domain/types'

type Result = { ok: boolean; message: string }
const ok = (message: string): Result => { toast(message); return { ok: true, message } }
const fail = (message: string): Result => { toast(message, true); return { ok: false, message } }

const me = () => { const s = getState(); return s.users.find(u => u.id === s.session.userId)! }
const role = (): Role => getState().session.role
function guard(a: Action): Result | null {
  return can(role(), a) ? null : fail('Seu perfil não tem permissão para esta ação.')
}
const log = (action: string) => update(s => { s.audit.unshift({ at: new Date().toISOString(), by: me().name, action }) })

// ---------- sessão (simulação de perfis) ----------
export function switchRole(r: Role) {
  update(s => {
    s.session.role = r
    const u = s.users.find(x => x.roles.includes(r))
    if (u) { if (r === 'CR' || r === 'CC') s.session.portalUserId = u.id; else s.session.userId = u.id }
  })
}

// ---------- comercial ----------
/** POST /contacts + POST /lead-ingestions · dedup por telefone/e-mail (RN01, RN46) e distribuição (D07). */
export function createLead(input: { name: string; contact: string; phone: string; email?: string; service: string; source: string; manualOwnerId?: string | null }): Result {
  const g = guard('lead.create'); if (g) return g
  const s = getState()
  const digits = (p: string) => p.replace(/\D/g, '')
  const dup = s.opportunities.find(o => digits(o.phone) === digits(input.phone) && o.stage !== 'perdido')
    ?? s.opportunities.find(o => o.name.trim().toLowerCase() === input.name.trim().toLowerCase())
  if (dup) return fail(`Possível duplicidade com "${dup.name}". Abra o registro existente em vez de criar outro.`)
  let ownerId: string | null
  let rr = s.rr
  if (input.manualOwnerId !== undefined && input.manualOwnerId !== 'auto') ownerId = input.manualOwnerId
  else { const n = nextOwner(s.users, 'COM', s.rr); ownerId = n.ownerId; rr = n.index }
  const owner = s.users.find(u => u.id === ownerId)
  const o: Opportunity = {
    id: 'o' + Date.now(), name: input.name.trim(), contact: input.contact.trim(), phone: input.phone, email: input.email,
    service: input.service, source: input.source, stage: 'novo', valueCents: null, ownerId,
    createdAt: new Date().toISOString(), firstHumanResponseAt: null,
    history: [{ at: new Date().toISOString(), by: me().name, text: owner ? `Lead criado e atribuído a ${owner.name}.` : 'Lead criado. Ninguém disponível: entrou na fila.' }],
  }
  update(d => { d.opportunities.unshift(o); d.rr = rr })
  log(`Criou o lead ${o.name}`)
  return ok(owner ? `Lead criado e distribuído para ${owner.name.split(' ')[0]}.` : 'Lead criado na fila: ninguém disponível agora.')
}

/** Registro da primeira resposta humana (D06). Resposta automática não conta. */
export function markFirstResponse(id: string): Result {
  const g = guard('lead.move'); if (g) return g
  const s = getState(); const o = s.opportunities.find(x => x.id === id)!
  if (o.firstHumanResponseAt) return fail('A primeira resposta já foi registrada.')
  const sla = firstResponseSla(o.createdAt, null, s.cfg)
  update(d => {
    const x = d.opportunities.find(y => y.id === id)!
    x.firstHumanResponseAt = new Date().toISOString()
    if (!x.ownerId) x.ownerId = d.session.userId
    x.history.unshift({ at: new Date().toISOString(), by: me().name, text: 'Primeira resposta humana registrada.' })
  })
  return ok(sla.state === 'indisponivel' ? 'Resposta registrada. SLA indisponível: calendário não configurado.' : `Resposta registrada em ${sla.used} min úteis.`)
}

export function assignLead(id: string, ownerId: string): Result {
  const g = guard('lead.assign'); if (g) return g
  const u = getState().users.find(x => x.id === ownerId)!
  update(d => { const x = d.opportunities.find(y => y.id === id)!; x.ownerId = ownerId; x.history.unshift({ at: new Date().toISOString(), by: me().name, text: `Atribuição manual para ${u.name}.` }) })
  return ok(`Responsável: ${u.name}.`)
}

/** POST /opportunities/{id}/transition · perda exige motivo (RN02–08). Proposta só com valor definido (D01). */
export function moveOpportunity(id: string, stage: Stage, extra?: { lossReason?: string }): Result {
  const g = guard('lead.move'); if (g) return g
  const s = getState(); const o = s.opportunities.find(x => x.id === id)!
  if (o.stage === stage) return { ok: true, message: '' }
  if (stage === 'perdido' && !extra?.lossReason?.trim()) return fail('Informe o motivo da perda.')
  if ((stage === 'proposta' || stage === 'negociacao') && o.valueCents == null) return fail('Defina o valor antes de avançar para proposta.')
  if (stage === 'ganho') {
    const accepted = s.proposals.some(p => p.opportunityId === id && (p.status === 'enviada' || p.status === 'aceita'))
    if (!accepted) return fail('Para marcar como ganho é preciso uma proposta enviada e aceita.')
  }
  const labels: Record<Stage, string> = { novo: 'Novo', qualificacao: 'Qualificação', proposta: 'Proposta', negociacao: 'Negociação', ganho: 'Ganho', perdido: 'Perdido' }
  update(d => {
    const x = d.opportunities.find(y => y.id === id)!
    x.stage = stage; if (extra?.lossReason) x.lossReason = extra.lossReason
    if (stage === 'ganho') d.proposals.filter(p => p.opportunityId === id && p.status === 'enviada').forEach(p => { p.status = 'aceita' })
    x.history.unshift({ at: new Date().toISOString(), by: me().name, text: `Etapa: ${labels[stage]}${extra?.lossReason ? ` · motivo: ${extra.lossReason}` : ''}.` })
  })
  return ok(stage === 'ganho' ? 'Oportunidade ganha. Contrato em rascunho, sem cobrança até a ativação.' : `Movido para ${labels[stage]}.`)
}

export function setValue(id: string, cents: number): Result {
  update(d => { const x = d.opportunities.find(y => y.id === id)!; x.valueCents = cents; x.history.unshift({ at: new Date().toISOString(), by: me().name, text: 'Valor estimado atualizado.' }) })
  return ok('Valor atualizado.')
}

/** POST /proposals/{id}/send · D01: não enviar sem versão e preço; D03: desconto pendente bloqueia envio. */
export function sendProposal(id: string): Result {
  const g = guard('proposal.send'); if (g) return g
  const p = getState().proposals.find(x => x.id === id)!
  if (!p.items.length || p.items.some(i => i.unitCents <= 0)) return fail('Proposta sem itens ou preços definidos.')
  if (p.discountStatus === 'solicitado') return fail('Há desconto aguardando a administração. Envie depois da decisão.')
  update(d => {
    d.proposals.filter(x => x.opportunityId === p.opportunityId && x.status === 'enviada').forEach(x => { x.status = 'substituida' })
    const x = d.proposals.find(y => y.id === id)!; x.status = 'enviada'; x.sentAt = new Date().toISOString()
    const o = d.opportunities.find(y => y.id === p.opportunityId)!
    const total = p.items.reduce((a, i) => a + i.qty * i.unitCents, 0) - (p.discountStatus === 'autorizado' ? p.discountCents : 0)
    o.valueCents = total; if (o.stage === 'qualificacao' || o.stage === 'novo') o.stage = 'proposta'
    o.history.unshift({ at: new Date().toISOString(), by: me().name, text: `Proposta v${p.version} enviada.` })
  })
  return ok(`Proposta v${p.version} enviada. A versão fica bloqueada para edição.`)
}

export function newProposalVersion(opportunityId: string): Result {
  const g = guard('proposal.send'); if (g) return g
  const s = getState(); const list = s.proposals.filter(p => p.opportunityId === opportunityId)
  const o = s.opportunities.find(x => x.id === opportunityId)!
  const last = list.sort((a, b) => b.version - a.version)[0]
  const svc = s.catalog.find(c => c.name === o.service) ?? s.catalog[0]
  const items = last ? structuredClone(last.items) : [{ serviceId: svc.id, label: svc.name, qty: 1, unitCents: o.valueCents ?? svc.priceCents }]
  const v = (last?.version ?? 0) + 1
  update(d => { d.proposals.push({ id: 'pr' + Date.now(), opportunityId, version: v, items, discountCents: 0, discountStatus: 'nenhum', status: 'rascunho' }) })
  return ok(`Rascunho v${v} criado.`)
}

/** D03 · comercial solicita; só a administração autoriza. */
export function requestDiscount(id: string, cents: number): Result {
  const g = guard('discount.request'); if (g) return g
  if (cents <= 0) return fail('Informe o valor do desconto.')
  update(d => { const p = d.proposals.find(x => x.id === id)!; p.discountCents = cents; p.discountStatus = role() === 'AUT' ? 'autorizado' : 'solicitado'; p.discountBy = role() === 'AUT' ? me().name : undefined })
  return ok(role() === 'AUT' ? 'Desconto aplicado e autorizado pela administração.' : 'Desconto solicitado. Aguardando a administração.')
}
export function decideDiscount(id: string, approve: boolean): Result {
  const g = guard('discount.authorize'); if (g) return g
  update(d => { const p = d.proposals.find(x => x.id === id)!; p.discountStatus = approve ? 'autorizado' : 'negado'; p.discountBy = me().name; if (!approve) p.discountCents = 0 })
  log(`${approve ? 'Autorizou' : 'Negou'} desconto na proposta ${id}`)
  return ok(approve ? 'Desconto autorizado e registrado.' : 'Desconto negado.')
}

// ---------- produção ----------
/** POST /artifact-versions/{id}/approval · prazo em dias úteis configurado (D08). */
export function sendForApproval(woId: string): Result {
  const g = guard('approval.send'); if (g) return g
  const s = getState()
  const deadline = addBusinessDays(new Date(), s.cfg.approvalBusinessDays, s.cfg.calendar).toISOString()
  update(d => {
    const w = d.workOrders.find(x => x.id === woId)!
    const sent = w.versions.filter(v => v.sentAt)
    sent.forEach(v => { if (v.status === 'enviada') v.status = 'substituida' })
    const n = (sent.at(-1)?.n ?? 0) + 1
    w.versions = [...sent, { n, sentAt: new Date().toISOString(), deadline, status: 'enviada' }]
    w.stage = 'aguardando_cliente'
  })
  return ok(`Versão enviada ao cliente. Prazo: ${s.cfg.approvalBusinessDays} dias úteis.`)
}

/** POST /approvals/{id}/respond · versão exata e destinatário autorizado (RN18, RN19). */
export function clientApprove(woId: string, version: number): Result {
  const s = getState()
  if (s.session.role !== 'CR') return fail('Apenas o responsável autorizado pode aprovar.')
  const w = s.workOrders.find(x => x.id === woId)!
  const cur = w.versions.find(v => v.status === 'enviada')
  if (!cur || cur.n !== version) return fail('Esta versão não está mais em aprovação. Atualize a página.')
  update(d => { const x = d.workOrders.find(y => y.id === woId)!; x.versions.find(v => v.n === version)!.status = 'aprovada'; x.stage = 'aprovado' })
  return ok(`Versão ${version} aprovada. Obrigado!`)
}

/** Pedido de ajuste do cliente: entra como "pendente de classificação" (D02). */
export function clientRequestChanges(woId: string, comment: string): Result {
  const s = getState()
  if (s.session.role !== 'CR' && s.session.role !== 'CC') return fail('Ação disponível no portal do cliente.')
  if (comment.trim().length < 5) return fail('Descreva o ajuste que você precisa.')
  const who = s.users.find(u => u.id === s.session.portalUserId)!
  update(d => {
    const x = d.workOrders.find(y => y.id === woId)!
    const v = x.versions.find(y => y.status === 'enviada'); if (v) v.status = 'ajustes'
    x.revisions.push({ at: new Date().toISOString(), kind: 'pendente', comment: comment.trim(), by: who.name }); x.stage = 'ajustes'
  })
  return ok('Pedido de ajuste enviado à equipe.')
}

/** D02 · equipe classifica o pedido; só "cliente" consome rodada. */
export function classifyRevision(woId: string, idx: number, kind: 'cliente' | 'erro_equipe' | 'novo_escopo'): Result {
  const g = guard('revision.classify'); if (g) return g
  const s = getState(); const w = s.workOrders.find(x => x.id === woId)!; const k = s.contracts.find(c => c.id === w.contractId)!
  const r = revisionOutcome(w, k, kind)
  if (!r.ok) return fail(r.message)
  update(d => {
    const x = d.workOrders.find(y => y.id === woId)!; x.revisions[idx].kind = kind
    if (r.consumes) x.roundsUsed += 1
    if (kind === 'novo_escopo') {
      const c = d.clients.find(cc => cc.id === x.clientId)!
      d.opportunities.unshift({ id: 'o' + Date.now(), name: c.name, contact: c.contactName, phone: c.phone, service: 'Novo escopo', source: 'Pedido de ajuste', stage: 'qualificacao', valueCents: null, ownerId: 'u2', createdAt: new Date().toISOString(), firstHumanResponseAt: new Date().toISOString(), clientId: c.id, history: [{ at: new Date().toISOString(), by: me().name, text: `Gerado a partir do pedido em "${x.title}".` }] })
    }
  })
  return ok(r.message)
}

export function advanceStage(woId: string, stage: 'producao' | 'revisao_interna'): Result {
  const g = guard('approval.send'); if (g) return g
  update(d => { d.workOrders.find(y => y.id === woId)!.stage = stage })
  return ok(stage === 'producao' ? 'Em produção.' : 'Enviado para revisão interna.')
}

/** POST /deliveries · D05: saldo nunca negativo; cortesia separada e autorizada. */
export function registerDelivery(woId: string, courtesy = false): Result {
  const g = guard('delivery.register'); if (g) return g
  if (courtesy && !can(role(), 'courtesy.authorize')) return fail('Cortesia depende de autorização da administração.')
  const s = getState(); const w = s.workOrders.find(x => x.id === woId)!
  if (w.stage !== 'aprovado') return fail('Só é possível entregar material aprovado pelo cliente.')
  const k = s.contracts.find(c => c.id === w.contractId)!; const item = k.items.find(i => i.id === w.itemId)!
  const r = canDeliver(item, courtesy)
  if (!r.ok) return fail(r.message)
  update(d => {
    const x = d.workOrders.find(y => y.id === woId)!; x.stage = 'entregue'; x.delivered = { at: new Date().toISOString(), courtesy }
    const it = d.contracts.find(c => c.id === x.contractId)!.items.find(i => i.id === x.itemId)!
    if (courtesy) it.courtesy += 1; else it.delivered += 1
  })
  log(`Registrou entrega de ${w.title}${courtesy ? ' (cortesia)' : ''}`)
  return ok(`${r.message} Saldo de ${item.label.toLowerCase()}: ${courtesy ? balance(item) : balance(item) - 1}.`)
}

/** D05 · extra pago só depois de aprovado pela administração. */
export function approveExtra(contractId: string, itemId: string, qty: number): Result {
  const g = guard('extra.authorize'); if (g) return g
  update(d => { d.contracts.find(c => c.id === contractId)!.items.find(i => i.id === itemId)!.extraApproved += qty; d.contracts.find(c => c.id === contractId)!.amendments.unshift({ at: new Date().toISOString(), by: me().name, text: `Extra aprovado: +${qty}.` }) })
  return ok(`Extra de ${qty} aprovado e registrado no contrato.`)
}

// ---------- financeiro ----------
/** Cliente informa pagamento: comprovante não quita (D12). */
export function clientInformPayment(id: string): Result {
  update(d => { const r = d.receivables.find(x => x.id === id)!; r.status = 'comprovante recebido'; r.proofAt = new Date().toISOString() })
  return ok('Comprovante enviado. O financeiro confirma o recebimento em seguida.')
}
/** POST /payments + /allocations · confirmação manual no MVP (D12). Idempotente. */
export function confirmPayment(id: string): Result {
  const g = guard('payment.confirm'); if (g) return g
  const r = getState().receivables.find(x => x.id === id)!
  if (r.status === 'confirmado') return fail('Este recebimento já foi confirmado.')
  update(d => { const x = d.receivables.find(y => y.id === id)!; x.status = 'confirmado'; x.confirmedBy = me().name; x.confirmedAt = new Date().toISOString() })
  log(`Confirmou recebimento ${r.description}`)
  return ok('Recebimento confirmado manualmente e conciliado.')
}
/** D09 · vencido vai para análise administrativa; nada é suspenso automaticamente. */
export function sendToAnalysis(id: string): Result {
  const g = guard('receivable.analysis'); if (g) return g
  update(d => { d.receivables.find(y => y.id === id)!.status = 'em análise administrativa' })
  return ok('Enviado para análise da administração. Nenhum acesso foi suspenso.')
}
export function addExpense(input: { description: string; category: string; amountCents: number; clientId?: string }): Result {
  const g = guard('payment.confirm'); if (g) return g
  if (!input.description.trim() || input.amountCents <= 0) return fail('Preencha descrição e valor.')
  update(d => { d.expenses.unshift({ id: 'e' + Date.now(), date: new Date().toISOString().slice(0, 10), ...input }) })
  return ok('Despesa lançada.')
}

// ---------- contratos ----------
/** D11 · sem cláusula expressa, a renovação exige confirmação da administração. */
export function confirmRenewal(contractId: string): Result {
  const g = guard('contract.renew'); if (g) return g
  update(d => {
    const k = d.contracts.find(c => c.id === contractId)!
    const end = new Date(k.end + 'T12:00:00'); end.setFullYear(end.getFullYear() + 1)
    k.end = end.toISOString().slice(0, 10); k.status = 'ativo'
    k.amendments.unshift({ at: new Date().toISOString(), by: me().name, text: 'Renovação confirmada pela administração.' })
  })
  return ok('Renovação confirmada. Nova vigência registrada.')
}
/** D10 · cancelamento passa por análise; reembolso nunca é automático. */
export function startCancellation(contractId: string, reason: string): Result {
  const g = guard('contract.cancel'); if (g) return g
  if (reason.trim().length < 3) return fail('Informe o motivo.')
  const k = getState().contracts.find(c => c.id === contractId)!
  if (k.status === 'cancelamento em análise') return fail('Este contrato já está em análise de cancelamento.')
  update(d => { const x = d.contracts.find(c => c.id === contractId)!; x.status = 'cancelamento em análise'; x.amendments.unshift({ at: new Date().toISOString(), by: me().name, text: `Cancelamento em análise: ${reason}.` }) })
  return ok('Cancelamento em análise. Checklist aberto; nenhum reembolso automático.')
}

// ---------- atendimento ----------
export function replyRequest(id: string, text: string): Result {
  const g = guard('request.reply'); if (g) return g
  if (!text.trim()) return fail('Escreva a resposta.')
  update(d => {
    const q = d.requests.find(x => x.id === id)!
    q.messages.push({ at: new Date().toISOString(), by: me().name, text: text.trim() })
    if (!q.firstHumanResponseAt) q.firstHumanResponseAt = new Date().toISOString()
    if (!q.ownerId) q.ownerId = d.session.userId
    if (q.status === 'aberta') q.status = 'em andamento'
  })
  return ok('Resposta enviada.')
}
export function setRequestStatus(id: string, status: 'em andamento' | 'aguardando cliente' | 'concluída'): Result {
  update(d => { d.requests.find(x => x.id === id)!.status = status })
  return ok(`Solicitação ${status}.`)
}
export function clientOpenRequest(subject: string, text: string): Result {
  const s = getState(); const who = s.users.find(u => u.id === s.session.portalUserId)!
  const client = s.clients.find(c => c.portalUserIds.includes(who.id))!
  if (subject.trim().length < 3 || text.trim().length < 5) return fail('Preencha o assunto e a mensagem.')
  const n = 143 + s.requests.length
  update(d => { d.requests.unshift({ id: 'q' + Date.now(), protocol: `AT-0${n}`, clientId: client.id, subject: subject.trim(), channel: 'Portal', status: 'aberta', ownerId: null, createdAt: new Date().toISOString(), firstHumanResponseAt: null, messages: [{ at: new Date().toISOString(), by: who.name, text: text.trim() }] }) })
  return ok(`Solicitação aberta. Protocolo AT-0${n}.`)
}

// ---------- agenda ----------
export function createEvent(input: { kind: 'gravação' | 'reunião' | 'prazo' | 'publicação'; title: string; clientId?: string; start: string; end: string; ownerId: string; visibleToClient: boolean }): Result {
  if (!input.title.trim()) return fail('Dê um título ao compromisso.')
  if (new Date(input.end) < new Date(input.start)) return fail('O término precisa ser depois do início.')
  const clash = getState().events.find(e => e.ownerId === input.ownerId && new Date(e.start) < new Date(input.end) && new Date(e.end) > new Date(input.start) && e.kind !== 'prazo')
  update(d => { d.events.push({ id: 'ev' + Date.now(), ...input }) })
  return clash ? ok(`Agendado. Atenção: conflita com "${clash.title}".`) : ok('Compromisso agendado.')
}

// ---------- configurações ----------
export function updateConfig(mut: (c: ReturnType<typeof getState>['cfg']) => void): Result {
  const g = guard('policy.edit'); if (g) return g
  update(d => { mut(d.cfg) })
  log('Alterou configuração de políticas')
  return { ok: true, message: 'Salvo' } // salvamento silencioso: sem aviso a cada tecla
}
export function toggleAvailability(userId: string): Result {
  const g = guard('policy.edit'); if (g) return g
  update(d => { const u = d.users.find(x => x.id === userId)!; u.available = !u.available })
  return ok('Disponibilidade atualizada.')
}

/** Outbox: reprocessar um evento não duplica efeito (idempotência). */
export function replayEvent(key: string): Result {
  const s = getState()
  if (s.processedEvents.includes(key)) return ok('Evento já processado: nada foi duplicado.')
  update(d => { d.processedEvents.push(key) })
  return ok('Evento processado.')
}

export function markNoticesRead(ids: string[]) { update(d => { d.readNotices = Array.from(new Set([...d.readNotices, ...ids])) }) }

// ---------- clientes ----------
/** PATCH /clients/{id} · cadastro, redes sociais e acessos. Senhas: no backend real vão para cofre criptografado. */
export function updateClient(id: string, patch: Partial<Omit<Client, 'id'>>): Result {
  const g = guard('client.edit'); if (g) return g
  if (patch.name !== undefined && !patch.name.trim()) return fail('Informe o nome do cliente.')
  update(s => { const c = s.clients.find(x => x.id === id); if (c) Object.assign(c, patch) })
  log(`Cadastro atualizado: ${getState().clients.find(x => x.id === id)?.name}`)
  return ok('Cadastro salvo.')
}

/** GET /clients/{id}/credentials/{socialId} · cada visualização de senha fica registrada na auditoria. */
export function revealCredential(clientId: string, socialId: string): boolean {
  if (!can(role(), 'credentials.view')) { fail('Seu perfil não tem acesso às senhas.'); return false }
  const c = getState().clients.find(x => x.id === clientId), a = c?.socials?.find(x => x.id === socialId)
  log(`Senha visualizada: ${a?.network} de ${c?.name}`)
  return true
}
