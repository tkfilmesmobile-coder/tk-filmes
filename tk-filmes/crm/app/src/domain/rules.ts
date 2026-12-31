// Regras de negócio puras (sem interface). Cada função cita a política V4.1 que implementa.
// Tudo que é configurável vem de PolicyConfig / Contract; nada de valor fixo aqui.
import type { BusinessCalendar, Contract, ContractItem, PolicyConfig, Role, User, WorkOrder } from './types'

const pad = (n: number) => String(n).padStart(2, '0')
export const ymd = (d: Date) => `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}`
const hm = (s: string) => { const [h, m] = s.split(':').map(Number); return h * 60 + m }

function isBusinessDay(d: Date, cal: BusinessCalendar) {
  return cal.days.includes(d.getDay()) && !cal.holidays.includes(ymd(d))
}

/** Janelas úteis de um dia em minutos desde 00:00 (descontando intervalo). */
function windows(cal: BusinessCalendar): [number, number][] {
  const s = hm(cal.start), e = hm(cal.end), bs = hm(cal.breakStart), be = hm(cal.breakEnd)
  if (bs > s && be < e && be > bs) return [[s, bs], [be, e]]
  return [[s, e]]
}

/** D06 · minutos úteis entre dois instantes, pelo calendário configurado. */
export function businessMinutesBetween(from: Date, to: Date, cal: BusinessCalendar): number {
  if (to <= from) return 0
  let total = 0
  const day = new Date(from); day.setHours(0, 0, 0, 0)
  while (day <= to) {
    if (isBusinessDay(day, cal)) {
      for (const [a, b] of windows(cal)) {
        const ws = new Date(day); ws.setMinutes(a)
        const we = new Date(day); we.setMinutes(b)
        const s = Math.max(ws.getTime(), from.getTime()), e = Math.min(we.getTime(), to.getTime())
        if (e > s) total += (e - s) / 60000
      }
    }
    day.setDate(day.getDate() + 1)
  }
  return Math.round(total)
}

export type SlaState = { state: 'indisponivel' | 'respondido' | 'no prazo' | 'atencao' | 'estourado'; used: number; limit: number }

/** D06 · primeira resposta humana. Sem calendário configurado: SLA indisponível. Mensagem automática não conta. */
export function firstResponseSla(createdAt: string, respondedAt: string | null, cfg: PolicyConfig, now = new Date()): SlaState {
  const limit = cfg.firstResponseMinutes
  if (!cfg.calendar.configured) return { state: 'indisponivel', used: 0, limit }
  const used = businessMinutesBetween(new Date(createdAt), respondedAt ? new Date(respondedAt) : now, cfg.calendar)
  if (respondedAt) return { state: 'respondido', used, limit }
  if (used >= limit) return { state: 'estourado', used, limit }
  if (used >= limit * 0.6) return { state: 'atencao', used, limit }
  return { state: 'no prazo', used, limit }
}

/** D08 · soma dias úteis (prazo de aprovação). */
export function addBusinessDays(from: Date, days: number, cal: BusinessCalendar): Date {
  const d = new Date(from); let left = days
  while (left > 0) { d.setDate(d.getDate() + 1); if (isBusinessDay(d, cal)) left-- }
  return d
}

/** D08 · silêncio não aprova: vencido apenas alerta, nunca muda o estado. */
export function approvalState(deadline: string | null, now = new Date()): 'sem prazo' | 'no prazo' | 'vence hoje' | 'vencida' {
  if (!deadline) return 'sem prazo'
  const d = new Date(deadline)
  if (d < now) return 'vencida'
  if (ymd(d) === ymd(now)) return 'vence hoje'
  return 'no prazo'
}

/** D02 · classificação obrigatória do pedido de ajuste. */
export function revisionOutcome(wo: WorkOrder, contract: Contract, kind: 'cliente' | 'erro_equipe' | 'novo_escopo') {
  const limit = contract.revisionRounds
  if (kind === 'erro_equipe') return { ok: true, consumes: false, message: 'Erro da equipe: ajuste sem consumir rodada.' }
  if (kind === 'novo_escopo') return { ok: true, consumes: false, message: 'Novo escopo: segue para análise e proposta comercial.' }
  if (wo.roundsUsed >= limit) return { ok: false, consumes: false, message: `As ${limit} rodadas do contrato já foram usadas. Novo ajuste depende de análise ou proposta.` }
  return { ok: true, consumes: true, message: `Rodada ${wo.roundsUsed + 1} de ${limit} registrada.` }
}

/** D05 · saldo nunca negativo. Cortesia e extra aprovado ficam separados do contratado. */
export const balance = (i: ContractItem) => i.contracted + i.extraApproved - i.delivered
export function canDeliver(i: ContractItem, courtesy: boolean) {
  if (courtesy) return { ok: true, message: 'Cortesia registrada à parte, sem consumir saldo.' }
  if (balance(i) <= 0) return { ok: false, message: 'Saldo zerado. Entrega extra só com aprovação da administração, ou como cortesia autorizada.' }
  return { ok: true, message: 'Entrega registrada e saldo atualizado.' }
}

/** D11 · renovação. */
export function renewalState(c: Contract, cfg: PolicyConfig, now = new Date()) {
  const days = Math.ceil((new Date(c.end).getTime() - now.getTime()) / 86400000)
  const alert = cfg.renewalAlertDays.find(a => days <= a && days >= 0)
  const mode = c.autoRenewClause ? 'automática (cláusula expressa)' : 'exige confirmação'
  return { days, alert: alert ?? null, mode, blocked: !c.autoRenewClause || c.status === 'cancelamento em análise' }
}

/** D04 · sobra do ciclo conforme o contrato. Omisso: administração decide e o saldo é preservado. */
export function leftoverText(c: Contract) {
  if (c.leftoverRule === 'expira') return 'Saldo não utilizado expira no fim do ciclo (cláusula do contrato).'
  if (c.leftoverRule === 'transfere') return 'Saldo não utilizado transfere para o ciclo seguinte (cláusula do contrato).'
  return 'Contrato omisso sobre sobra: saldo preservado e encaminhado à administração.'
}

/** D07 · distribuição automática entre elegíveis disponíveis (revezamento). Ninguém disponível: fila. */
export function nextOwner(users: User[], role: Role, lastIndex: number) {
  const eligible = users.filter(u => u.roles.includes(role) && u.available)
  if (!eligible.length) return { ownerId: null as string | null, index: lastIndex }
  const index = (lastIndex + 1) % eligible.length
  return { ownerId: eligible[index].id, index }
}

/** D09 · vencido gera alerta e análise, nunca suspensão automática. */
export const isOverdue = (due: string, status: string, now = new Date()) =>
  status !== 'confirmado' && new Date(due + 'T23:59:59') < now

export const brl = (cents: number | null | undefined) =>
  cents == null ? 'A definir' : (cents / 100).toLocaleString('pt-BR', { style: 'currency', currency: 'BRL' })
export const brlShort = (cents: number) => {
  const v = cents / 100
  return v >= 1000 ? `R$ ${(v / 1000).toLocaleString('pt-BR', { maximumFractionDigits: 1 })} mil` : brl(cents)
}
export const fmtDate = (iso: string, opt: Intl.DateTimeFormatOptions = { day: '2-digit', month: 'short' }) =>
  new Date(iso.length === 10 ? iso + 'T12:00:00' : iso).toLocaleDateString('pt-BR', opt).replace('.', '')
export const fmtTime = (iso: string) => new Date(iso).toLocaleTimeString('pt-BR', { hour: '2-digit', minute: '2-digit' })
export const relDay = (iso: string, now = new Date()) => {
  const d = new Date(iso.length === 10 ? iso + 'T12:00:00' : iso)
  const a = new Date(now); a.setHours(0, 0, 0, 0); const b = new Date(d); b.setHours(0, 0, 0, 0)
  const diff = Math.round((b.getTime() - a.getTime()) / 86400000)
  if (diff === 0) return 'Hoje'; if (diff === 1) return 'Amanhã'; if (diff === -1) return 'Ontem'
  if (diff > 1 && diff < 7) return d.toLocaleDateString('pt-BR', { weekday: 'long' })
  return fmtDate(iso)
}
