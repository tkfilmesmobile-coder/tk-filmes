// Tipos de domínio. Espelham as entidades do 01_schema.sql / 02_openapi.yaml (V4.1),
// simplificados para a demonstração. Valores monetários em centavos, como no DDL (amount_cents).

export type Role = 'AUT' | 'COM' | 'PRO' | 'FIN' | 'ATE' | 'EST' | 'CR' | 'CC'

export interface User { id: string; name: string; initials: string; roles: Role[]; available: boolean; photo?: string }

export interface BusinessCalendar {
  configured: boolean
  timezone: string
  days: number[]            // 0 = domingo … 6 = sábado
  start: string; end: string            // "09:00"
  breakStart: string; breakEnd: string  // intervalo
  holidays: string[]        // AAAA-MM-DD
}

export interface PolicyConfig {
  version: string
  revisionRounds: number          // D02 · padrão do contrato
  approvalBusinessDays: number    // D08
  firstResponseMinutes: number    // D06 · minutos úteis
  distribution: 'auto' | 'manual' // D07
  renewalAlertDays: number[]      // D11
  manualPaymentConfirmation: true // D12 · fixo no MVP
  calendar: BusinessCalendar
}

export type Stage = 'novo' | 'qualificacao' | 'proposta' | 'negociacao' | 'ganho' | 'perdido'

export interface HistoryEntry { at: string; by: string; text: string }

export interface Opportunity {
  id: string; name: string; contact: string; phone: string; email?: string
  service: string; source: string; stage: Stage; valueCents: number | null
  ownerId: string | null      // null = fila (D07)
  createdAt: string; firstHumanResponseAt: string | null
  lossReason?: string; clientId?: string
  history: HistoryEntry[]
}

export interface ProposalItem { serviceId: string; label: string; qty: number; unitCents: number }
export interface Proposal {
  id: string; opportunityId: string; version: number; items: ProposalItem[]
  discountCents: number; discountStatus: 'nenhum' | 'solicitado' | 'autorizado' | 'negado'; discountBy?: string
  status: 'rascunho' | 'enviada' | 'aceita' | 'substituida'; sentAt?: string
}

export interface Client {
  id: string; name: string; segment: string; city: string; since: string; status: 'ativo' | 'em implantação' | 'encerrado'
  contactName: string; contactRole: string; phone: string; email: string; photo?: string
  portalUserIds: string[]; notes: string   // notes = interno, nunca no portal
  socials?: SocialAccount[]                // acessos: só perfis com 'credentials.view' veem login e senha
}

export const NETWORKS = ['Instagram', 'TikTok', 'Facebook', 'YouTube', 'LinkedIn', 'Google Meu Negócio', 'Pinterest', 'Site', 'Outro'] as const
export type SocialNetwork = typeof NETWORKS[number]
export interface SocialAccount { id: string; network: SocialNetwork; handle: string; url: string; login?: string; password?: string }

export type Unit = 'unidade' | 'período' | 'marco'
export interface ContractItem {
  id: string; serviceId: string; label: string; unit: Unit
  contracted: number; delivered: number; courtesy: number; extraApproved: number
}
export interface Contract {
  id: string; clientId: string; title: string; status: 'ativo' | 'rascunho' | 'em renovação' | 'encerrado' | 'cancelamento em análise'
  start: string; end: string; monthlyCents: number
  autoRenewClause: boolean           // D11
  leftoverRule: 'expira' | 'transfere' | null   // D04 · null = contrato omisso
  revisionRounds: number             // D02 · configurável por contrato
  items: ContractItem[]
  amendments: HistoryEntry[]
}

export type WOStage = 'briefing' | 'producao' | 'revisao_interna' | 'aguardando_cliente' | 'ajustes' | 'aprovado' | 'entregue'
export interface ArtifactVersion { n: number; sentAt: string | null; deadline: string | null; status: 'rascunho' | 'enviada' | 'aprovada' | 'ajustes' | 'substituida'; note?: string }
export interface RevisionRequest { at: string; kind: 'cliente' | 'erro_equipe' | 'novo_escopo' | 'pendente'; comment: string; by: string }
export interface WorkOrder {
  id: string; clientId: string; contractId: string; itemId: string; title: string
  type: 'Vídeo' | 'Arte' | 'Post' | 'Site' | 'Gestão'; stage: WOStage; ownerId: string; due: string
  roundsUsed: number; versions: ArtifactVersion[]; revisions: RevisionRequest[]; cover?: string
  delivered?: { at: string; courtesy: boolean }
}

export interface Receivable {
  id: string; clientId: string; contractId: string; description: string; amountCents: number; due: string
  status: 'aberto' | 'comprovante recebido' | 'confirmado' | 'em análise administrativa'
  proofAt?: string; confirmedBy?: string; confirmedAt?: string
}
export interface Expense { id: string; description: string; category: string; amountCents: number; date: string; clientId?: string }

export interface CalendarEvent {
  id: string; kind: 'gravação' | 'reunião' | 'prazo' | 'publicação'; title: string; clientId?: string
  start: string; end: string; ownerId: string; visibleToClient: boolean
}

export interface ServiceRequest {
  id: string; protocol: string; clientId: string; subject: string; channel: string
  status: 'aberta' | 'em andamento' | 'aguardando cliente' | 'concluída'; ownerId: string | null
  createdAt: string; firstHumanResponseAt: string | null; messages: HistoryEntry[]
}

export interface Notice { id: string; at: string; kind: 'acao' | 'info'; title: string; detail: string; route?: string; read: boolean }

export interface CatalogService { id: string; name: string; unit: Unit; priceCents: number; active: boolean }

export interface Goal { id: string; title: string; metric: string; target: number; current: number; unit: string }

export interface Audit { at: string; by: string; action: string }
