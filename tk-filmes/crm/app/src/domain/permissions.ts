// Matriz de acesso da demonstração, derivada de 03_permissoes.csv (papéis AUT, COM, PRO, FIN, ATE, EST, CR, CC).
// No produto final, a autorização acontece no servidor (organization + membership + brand + ação + estado);
// aqui ela só decide o que a interface mostra e bloqueia.
import type { Role } from './types'

export type ModuleId = 'visao' | 'comercial' | 'clientes' | 'contratos' | 'producao' | 'agenda' | 'financeiro' | 'atendimento' | 'estrategia' | 'config'

export const ROLE_LABEL: Record<Role, string> = {
  AUT: 'Administração', COM: 'Comercial', PRO: 'Produção', FIN: 'Financeiro', ATE: 'Atendimento', EST: 'Estratégia',
  CR: 'Cliente responsável', CC: 'Cliente colaborador',
}

const ACCESS: Record<ModuleId, Role[]> = {
  visao: ['AUT', 'COM', 'PRO', 'FIN', 'ATE', 'EST'],
  comercial: ['AUT', 'COM'],
  clientes: ['AUT', 'COM', 'PRO', 'FIN', 'ATE', 'EST'],
  contratos: ['AUT', 'COM', 'PRO', 'FIN'],
  producao: ['AUT', 'PRO'],
  agenda: ['AUT', 'PRO', 'ATE', 'COM'],
  financeiro: ['AUT', 'FIN'],
  atendimento: ['AUT', 'ATE'],
  estrategia: ['AUT', 'EST', 'FIN'],
  config: ['AUT'],
}
export const canSee = (role: Role, m: ModuleId) => ACCESS[m].includes(role)

export type Action =
  | 'lead.create' | 'lead.move' | 'lead.assign' | 'proposal.send' | 'discount.request' | 'discount.authorize'
  | 'approval.send' | 'revision.classify' | 'delivery.register' | 'courtesy.authorize' | 'extra.authorize'
  | 'payment.confirm' | 'receivable.analysis' | 'contract.renew' | 'contract.cancel' | 'policy.edit' | 'request.reply'
  | 'client.edit' | 'credentials.view'

const ACTIONS: Record<Action, Role[]> = {
  'lead.create': ['AUT', 'COM'], 'lead.move': ['AUT', 'COM'], 'lead.assign': ['AUT', 'COM'],
  'proposal.send': ['AUT', 'COM'], 'discount.request': ['AUT', 'COM'], 'discount.authorize': ['AUT'], // D03
  'approval.send': ['AUT', 'PRO'], 'revision.classify': ['AUT', 'PRO'], 'delivery.register': ['AUT', 'PRO'],
  'courtesy.authorize': ['AUT'], 'extra.authorize': ['AUT'], // D05
  'payment.confirm': ['AUT', 'FIN'], 'receivable.analysis': ['AUT', 'FIN'], // D12 · D09
  'contract.renew': ['AUT'], 'contract.cancel': ['AUT'], 'policy.edit': ['AUT'], 'request.reply': ['AUT', 'ATE'],
  'client.edit': ['AUT', 'COM', 'ATE'], 'credentials.view': ['AUT', 'PRO', 'EST'], // acessos das redes: quem opera o perfil
}
export const can = (role: Role, a: Action) => ACTIONS[a].includes(role)
