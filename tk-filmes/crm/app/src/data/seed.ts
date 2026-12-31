// Dados fictícios coerentes entre módulos. Datas relativas a "agora", para a demonstração funcionar em qualquer dia.
import type {
  CalendarEvent, CatalogService, Client, Contract, Expense, Goal, Opportunity, PolicyConfig, Proposal, Receivable,
  ServiceRequest, User, WorkOrder, Audit, Role,
} from '../domain/types'
import { addBusinessDays, ymd } from '../domain/rules'

const now = () => new Date()
const at = (days: number, h = 9, m = 0) => { const d = now(); d.setDate(d.getDate() + days); d.setHours(h, m, 0, 0); return d.toISOString() }
const minsAgo = (m: number) => new Date(now().getTime() - m * 60000).toISOString()
const day = (days: number) => { const d = now(); d.setDate(d.getDate() + days); return ymd(d) }

export const defaultConfig: PolicyConfig = {
  version: 'V4.1',
  revisionRounds: 2,
  approvalBusinessDays: 2,
  firstResponseMinutes: 30,
  distribution: 'auto',
  renewalAlertDays: [15, 7, 3],
  manualPaymentConfirmation: true,
  calendar: {
    configured: true, timezone: 'America/Maceio', days: [1, 2, 3, 4, 5],
    start: '09:00', end: '18:00', breakStart: '12:00', breakEnd: '13:00',
    holidays: ['2026-12-25', '2027-01-01', '2027-02-15', '2027-02-16', '2027-04-02', '2027-04-21'],
  },
}

export function seed() {
  const cfg = structuredClone(defaultConfig)
  const users: User[] = [
    { id: 'u1', name: 'Talyta Kumy', initials: 'TK', roles: ['AUT'], available: true, photo: '/img/talyta.jpg' },
    { id: 'u2', name: 'Bruna Lopes', initials: 'BL', roles: ['COM'], available: true },
    { id: 'u3', name: 'Diego Alves', initials: 'DA', roles: ['PRO'], available: true },
    { id: 'u4', name: 'Lívia Matos', initials: 'LM', roles: ['FIN'], available: true },
    { id: 'u5', name: 'Rafa Nunes', initials: 'RN', roles: ['ATE', 'COM'], available: false },
    { id: 'u6', name: 'Clara Reis', initials: 'CR', roles: ['EST'], available: true },
    { id: 'p1', name: 'Dra. Helena Prado', initials: 'HP', roles: ['CR'], available: true, },
    { id: 'p2', name: 'Júlia Prado', initials: 'JP', roles: ['CC'], available: true },
  ]

  const clients: Client[] = [
    { id: 'c1', name: 'Clínica Lumière', segment: 'Saúde e estética', city: 'Maceió', since: '2026-03-02', status: 'ativo', contactName: 'Dra. Helena Prado', contactRole: 'Sócia-diretora', phone: '(82) 99999-1010', email: 'contato@lumiere.exemplo', photo: '/img/clinica.jpg', portalUserIds: ['p1', 'p2'], notes: 'Prefere gravações pela manhã. Margem do contrato abaixo da meta: revisar na renovação.', socials: [{ id: 's11', network: 'Instagram', handle: '@clinicalumiere.exemplo', url: 'https://instagram.com/', login: 'contato@lumiere.exemplo', password: 'demo-lumiere-01' }, { id: 's12', network: 'Facebook', handle: 'Clínica Lumière', url: 'https://facebook.com/', login: 'contato@lumiere.exemplo', password: 'demo-lumiere-02' }, { id: 's13', network: 'Google Meu Negócio', handle: 'Clínica Lumière · Maceió', url: 'https://business.google.com/', login: 'contato@lumiere.exemplo', password: 'demo-lumiere-03' }, { id: 's14', network: 'Site', handle: 'lumiere.exemplo', url: 'https://example.com/' }] },
    { id: 'c2', name: 'Café Aurora', segment: 'Alimentação', city: 'União dos Palmares', since: '2026-06-10', status: 'ativo', contactName: 'Marcos Lima', contactRole: 'Proprietário', phone: '(82) 99999-2020', email: 'marcos@aurora.exemplo', portalUserIds: [], notes: 'Pagamento costuma atrasar alguns dias.', socials: [{ id: 's21', network: 'Instagram', handle: '@cafeaurora.exemplo', url: 'https://instagram.com/', login: 'cafe@aurora.exemplo', password: 'demo-aurora-01' }, { id: 's22', network: 'TikTok', handle: '@cafeaurora.exemplo', url: 'https://tiktok.com/', login: 'cafe@aurora.exemplo', password: 'demo-aurora-02' }] },
    { id: 'c3', name: 'Estúdio Horizonte', segment: 'Arquitetura', city: 'Maceió', since: '2026-09-15', status: 'ativo', contactName: 'Paula Rocha', contactRole: 'Arquiteta', phone: '(82) 99999-3030', email: 'paula@horizonte.exemplo', portalUserIds: [], notes: 'Site por marcos; domínio no nome do cliente.', socials: [{ id: 's31', network: 'Instagram', handle: '@estudiohorizonte.exemplo', url: 'https://instagram.com/', login: 'ola@horizonte.exemplo', password: 'demo-horizonte-01' }, { id: 's32', network: 'LinkedIn', handle: 'Estúdio Horizonte', url: 'https://linkedin.com/', login: 'ola@horizonte.exemplo', password: 'demo-horizonte-02' }, { id: 's33', network: 'Site', handle: 'horizonte.exemplo', url: 'https://example.com/' }] },
    { id: 'c4', name: 'Casamento Marina & Caio', segment: 'Eventos', city: 'Maragogi', since: '2026-10-20', status: 'ativo', contactName: 'Marina Souza', contactRole: 'Noiva', phone: '(82) 99999-4040', email: 'marina@exemplo.com', photo: '/img/casamento.jpg', portalUserIds: [], notes: 'Entrega do filme até 60 dias após o evento.', socials: [{ id: 's41', network: 'Instagram', handle: '@marinaecaio.exemplo', url: 'https://instagram.com/' }] },
    { id: 'c5', name: 'Academia Pulso', segment: 'Esporte', city: 'Arapiraca', since: '2026-01-12', status: 'ativo', contactName: 'Tiago Pereira', contactRole: 'Gerente', phone: '(82) 99999-5050', email: 'tiago@pulso.exemplo', portalUserIds: [], notes: 'Renovação em discussão.', socials: [{ id: 's51', network: 'Instagram', handle: '@academiapulso.exemplo', url: 'https://instagram.com/', login: 'marketing@pulso.exemplo', password: 'demo-pulso-01' }, { id: 's52', network: 'YouTube', handle: 'Academia Pulso', url: 'https://youtube.com/', login: 'marketing@pulso.exemplo', password: 'demo-pulso-02' }, { id: 's53', network: 'TikTok', handle: '@academiapulso.exemplo', url: 'https://tiktok.com/', login: 'marketing@pulso.exemplo', password: 'demo-pulso-03' }] },
  ]

  const catalog: CatalogService[] = [
    { id: 's1', name: 'Vídeo editado', unit: 'unidade', priceCents: 45000, active: true },
    { id: 's2', name: 'Arte para redes', unit: 'unidade', priceCents: 12000, active: true },
    { id: 's3', name: 'Post com legenda', unit: 'unidade', priceCents: 9000, active: true },
    { id: 's4', name: 'Gestão de perfil', unit: 'período', priceCents: 180000, active: true },
    { id: 's5', name: 'Site institucional', unit: 'marco', priceCents: 350000, active: true },
    { id: 's6', name: 'Filme de evento', unit: 'unidade', priceCents: 600000, active: true },
  ]

  const contracts: Contract[] = [
    { id: 'k1', clientId: 'c1', title: 'Gestão de conteúdo mensal', status: 'ativo', start: day(-300), end: day(12), monthlyCents: 480000, autoRenewClause: true, leftoverRule: 'transfere', revisionRounds: 2,
      items: [
        { id: 'k1a', serviceId: 's1', label: 'Vídeos', unit: 'unidade', contracted: 12, delivered: 8, courtesy: 0, extraApproved: 0 },
        { id: 'k1b', serviceId: 's2', label: 'Artes', unit: 'unidade', contracted: 8, delivered: 5, courtesy: 1, extraApproved: 0 },
        { id: 'k1c', serviceId: 's3', label: 'Posts', unit: 'unidade', contracted: 16, delivered: 10, courtesy: 0, extraApproved: 0 },
        { id: 'k1d', serviceId: 's4', label: 'Gestão de perfil', unit: 'período', contracted: 1, delivered: 0, courtesy: 0, extraApproved: 0 },
      ], amendments: [{ at: at(-120), by: 'Talyta Kumy', text: 'Aditivo: +4 posts por ciclo.' }] },
    { id: 'k2', clientId: 'c2', title: 'Conteúdo para redes', status: 'ativo', start: day(-200), end: day(40), monthlyCents: 190000, autoRenewClause: false, leftoverRule: null, revisionRounds: 2,
      items: [
        { id: 'k2a', serviceId: 's1', label: 'Vídeos', unit: 'unidade', contracted: 4, delivered: 4, courtesy: 0, extraApproved: 0 },
        { id: 'k2b', serviceId: 's2', label: 'Artes', unit: 'unidade', contracted: 6, delivered: 3, courtesy: 0, extraApproved: 0 },
      ], amendments: [] },
    { id: 'k3', clientId: 'c3', title: 'Site institucional', status: 'ativo', start: day(-100), end: day(90), monthlyCents: 0, autoRenewClause: false, leftoverRule: 'expira', revisionRounds: 3,
      items: [{ id: 'k3a', serviceId: 's5', label: 'Marcos do site', unit: 'marco', contracted: 4, delivered: 2, courtesy: 0, extraApproved: 0 }], amendments: [] },
    { id: 'k4', clientId: 'c4', title: 'Cobertura do casamento', status: 'ativo', start: day(-60), end: day(60), monthlyCents: 0, autoRenewClause: false, leftoverRule: 'expira', revisionRounds: 2,
      items: [
        { id: 'k4a', serviceId: 's6', label: 'Filme do evento', unit: 'unidade', contracted: 1, delivered: 0, courtesy: 0, extraApproved: 0 },
        { id: 'k4b', serviceId: 's1', label: 'Teaser', unit: 'unidade', contracted: 1, delivered: 0, courtesy: 0, extraApproved: 0 },
      ], amendments: [] },
    { id: 'k5', clientId: 'c5', title: 'Vídeos mensais', status: 'em renovação', start: day(-360), end: day(6), monthlyCents: 150000, autoRenewClause: false, leftoverRule: null, revisionRounds: 2,
      items: [{ id: 'k5a', serviceId: 's1', label: 'Vídeos', unit: 'unidade', contracted: 4, delivered: 3, courtesy: 0, extraApproved: 0 }], amendments: [] },
  ]

  const dl = (days: number) => addBusinessDays(new Date(at(days, 10)), cfg.approvalBusinessDays, cfg.calendar).toISOString()
  const workOrders: WorkOrder[] = [
    { id: 'w1', clientId: 'c1', contractId: 'k1', itemId: 'k1a', title: 'Clareamento em 3 passos', type: 'Vídeo', stage: 'aguardando_cliente', ownerId: 'u3', due: day(2), roundsUsed: 1, cover: '/img/clinica.jpg',
      versions: [{ n: 1, sentAt: at(-4, 10), deadline: dl(-4), status: 'ajustes' }, { n: 2, sentAt: at(-1, 10), deadline: dl(-1), status: 'enviada' }],
      revisions: [{ at: at(-3, 15), kind: 'cliente', comment: 'Trocar a música por algo mais calmo.', by: 'Dra. Helena Prado' }] },
    { id: 'w2', clientId: 'c1', contractId: 'k1', itemId: 'k1b', title: 'Campanha de janeiro', type: 'Arte', stage: 'aguardando_cliente', ownerId: 'u3', due: day(1), roundsUsed: 0,
      versions: [{ n: 1, sentAt: at(-6, 11), deadline: dl(-6), status: 'enviada' }], revisions: [] },
    { id: 'w3', clientId: 'c2', contractId: 'k2', itemId: 'k2b', title: 'Novo menu de verão', type: 'Arte', stage: 'producao', ownerId: 'u3', due: day(4), roundsUsed: 0, versions: [], revisions: [] },
    { id: 'w4', clientId: 'c3', contractId: 'k3', itemId: 'k3a', title: 'Marco 3 · páginas internas', type: 'Site', stage: 'revisao_interna', ownerId: 'u1', due: day(8), roundsUsed: 0, versions: [{ n: 1, sentAt: null, deadline: null, status: 'rascunho' }], revisions: [] },
    { id: 'w5', clientId: 'c4', contractId: 'k4', itemId: 'k4b', title: 'Teaser do casamento', type: 'Vídeo', stage: 'ajustes', ownerId: 'u3', due: day(5), roundsUsed: 2, cover: '/img/casamento.jpg',
      versions: [{ n: 1, sentAt: at(-14), deadline: dl(-14), status: 'ajustes' }, { n: 2, sentAt: at(-7), deadline: dl(-7), status: 'ajustes' }],
      revisions: [{ at: at(-12), kind: 'cliente', comment: 'Incluir a entrada da noiva.', by: 'Marina Souza' }, { at: at(-5), kind: 'cliente', comment: 'Encurtar para 60 segundos.', by: 'Marina Souza' }] },
    { id: 'w6', clientId: 'c1', contractId: 'k1', itemId: 'k1c', title: 'Cuidados pós-procedimento', type: 'Post', stage: 'aprovado', ownerId: 'u3', due: day(0), roundsUsed: 0,
      versions: [{ n: 1, sentAt: at(-3), deadline: dl(-3), status: 'aprovada' }], revisions: [] },
    { id: 'w7', clientId: 'c5', contractId: 'k5', itemId: 'k5a', title: 'Desafio de janeiro', type: 'Vídeo', stage: 'briefing', ownerId: 'u3', due: day(9), roundsUsed: 0, versions: [], revisions: [] },
    { id: 'w8', clientId: 'c2', contractId: 'k2', itemId: 'k2a', title: 'Bastidores da cozinha', type: 'Vídeo', stage: 'entregue', ownerId: 'u3', due: day(-5), roundsUsed: 1,
      versions: [{ n: 1, sentAt: at(-12), deadline: dl(-12), status: 'aprovada' }], revisions: [], delivered: { at: at(-6), courtesy: false } },
  ]

  const opportunities: Opportunity[] = [
    { id: 'o1', name: 'Odonto Sorriso Pleno', contact: 'Renata Alves', phone: '(82) 98888-1111', service: 'Gestão de perfil', source: 'Instagram', stage: 'novo', valueCents: null, ownerId: 'u2', createdAt: minsAgo(12), firstHumanResponseAt: null, history: [{ at: minsAgo(12), by: 'Sistema', text: 'Lead recebido pelo Instagram e distribuído para Bruna Lopes.' }] },
    { id: 'o2', name: 'Pousada Mar Azul', contact: 'Fernando Dias', phone: '(82) 98888-2222', service: 'Vídeo editado', source: 'Site', stage: 'novo', valueCents: null, ownerId: null, createdAt: minsAgo(48), firstHumanResponseAt: null, history: [{ at: minsAgo(48), by: 'Sistema', text: 'Lead recebido pelo site. Nenhum responsável disponível: entrou na fila.' }] },
    { id: 'o3', name: 'Loja Brisa', contact: 'Camila Torres', phone: '(82) 98888-3333', service: 'Arte para redes', source: 'Indicação', stage: 'qualificacao', valueCents: 98000, ownerId: 'u2', createdAt: at(-3, 10), firstHumanResponseAt: at(-3, 10, 14), history: [{ at: at(-3, 10, 14), by: 'Bruna Lopes', text: 'Primeiro contato por WhatsApp.' }] },
    { id: 'o4', name: 'Clínica Jardim', contact: 'Dr. André Costa', phone: '(82) 98888-4444', service: 'Site institucional', source: 'Formulário', stage: 'proposta', valueCents: 320000, ownerId: 'u2', createdAt: at(-9, 14), firstHumanResponseAt: at(-9, 14, 20), history: [{ at: at(-6), by: 'Bruna Lopes', text: 'Proposta v1 enviada.' }] },
    { id: 'o5', name: 'Hamburgueria Brasa', contact: 'Lucas Melo', phone: '(82) 98888-5555', service: 'Gestão de perfil', source: 'Instagram', stage: 'negociacao', valueCents: 240000, ownerId: 'u2', createdAt: at(-15, 9), firstHumanResponseAt: at(-15, 9, 10), history: [{ at: at(-2), by: 'Bruna Lopes', text: 'Cliente pediu desconto de 10%. Solicitação enviada à administração.' }] },
    { id: 'o6', name: 'Academia Pulso', contact: 'Tiago Pereira', phone: '(82) 99999-5050', service: 'Vídeo editado', source: 'Indicação', stage: 'ganho', valueCents: 150000, ownerId: 'u2', createdAt: at(-370), firstHumanResponseAt: at(-370, 9, 30), clientId: 'c5', history: [{ at: at(-362), by: 'Talyta Kumy', text: 'Proposta aceita. Convertida em contrato.' }] },
    { id: 'o7', name: 'Ótica Visão', contact: 'Sérgio Ramos', phone: '(82) 98888-7777', service: 'Vídeo editado', source: 'Instagram', stage: 'perdido', valueCents: 90000, ownerId: 'u2', createdAt: at(-30), firstHumanResponseAt: at(-30, 9, 20), lossReason: 'Preço acima do orçamento', history: [{ at: at(-20), by: 'Bruna Lopes', text: 'Perdido: preço acima do orçamento.' }] },
  ]

  const proposals: Proposal[] = [
    { id: 'pr1', opportunityId: 'o4', version: 1, status: 'enviada', sentAt: at(-6), discountCents: 0, discountStatus: 'nenhum', items: [{ serviceId: 's5', label: 'Site institucional · 4 marcos', qty: 1, unitCents: 320000 }] },
    { id: 'pr2', opportunityId: 'o5', version: 1, status: 'substituida', sentAt: at(-8), discountCents: 0, discountStatus: 'nenhum', items: [{ serviceId: 's4', label: 'Gestão de perfil', qty: 1, unitCents: 240000 }] },
    { id: 'pr3', opportunityId: 'o5', version: 2, status: 'rascunho', discountCents: 24000, discountStatus: 'solicitado', items: [{ serviceId: 's4', label: 'Gestão de perfil', qty: 1, unitCents: 240000 }] },
  ]

  const receivables: Receivable[] = [
    { id: 'r1', clientId: 'c1', contractId: 'k1', description: 'Mensalidade de dezembro', amountCents: 480000, due: day(-2), status: 'comprovante recebido', proofAt: at(-1, 17) },
    { id: 'r2', clientId: 'c2', contractId: 'k2', description: 'Mensalidade de dezembro', amountCents: 190000, due: day(-9), status: 'aberto' },
    { id: 'r3', clientId: 'c3', contractId: 'k3', description: 'Marco 2 do site', amountCents: 350000, due: day(-20), status: 'confirmado', confirmedBy: 'Lívia Matos', confirmedAt: at(-19) },
    { id: 'r4', clientId: 'c1', contractId: 'k1', description: 'Mensalidade de janeiro', amountCents: 480000, due: day(28), status: 'aberto' },
    { id: 'r5', clientId: 'c5', contractId: 'k5', description: 'Mensalidade de dezembro', amountCents: 150000, due: day(-12), status: 'confirmado', confirmedBy: 'Lívia Matos', confirmedAt: at(-12) },
    { id: 'r6', clientId: 'c4', contractId: 'k4', description: 'Parcela 2 de 3', amountCents: 400000, due: day(10), status: 'aberto' },
    { id: 'r7', clientId: 'c2', contractId: 'k2', description: 'Mensalidade de janeiro', amountCents: 190000, due: day(21), status: 'aberto' },
  ]

  const expenses: Expense[] = [
    { id: 'e1', description: 'Freelancer de captação', category: 'Equipe', amountCents: 60000, date: day(-8), clientId: 'c4' },
    { id: 'e2', description: 'Deslocamento Maragogi', category: 'Logística', amountCents: 22000, date: day(-10), clientId: 'c4' },
    { id: 'e3', description: 'Licenças de software', category: 'Ferramentas', amountCents: 35000, date: day(-15) },
    { id: 'e4', description: 'Hospedagem do site', category: 'Infra', amountCents: 9000, date: day(-4), clientId: 'c3' },
  ]

  const events: CalendarEvent[] = [
    { id: 'ev1', kind: 'gravação', title: 'Gravação na clínica', clientId: 'c1', start: at(0, 14), end: at(0, 16), ownerId: 'u3', visibleToClient: true },
    { id: 'ev2', kind: 'reunião', title: 'Retorno do novo menu', clientId: 'c2', start: at(0, 16, 30), end: at(0, 17), ownerId: 'u2', visibleToClient: false },
    { id: 'ev3', kind: 'prazo', title: 'Aprovação · Clareamento v2', clientId: 'c1', start: workOrders[0].versions[1].deadline!, end: workOrders[0].versions[1].deadline!, ownerId: 'u3', visibleToClient: true },
    { id: 'ev4', kind: 'publicação', title: 'Post · Cuidados pós-procedimento', clientId: 'c1', start: at(2, 18), end: at(2, 18, 15), ownerId: 'u3', visibleToClient: true },
    { id: 'ev5', kind: 'reunião', title: 'Renovação · Academia Pulso', clientId: 'c5', start: at(3, 10), end: at(3, 11), ownerId: 'u1', visibleToClient: false },
    { id: 'ev6', kind: 'gravação', title: 'Ensaio pré-wedding', clientId: 'c4', start: at(5, 15), end: at(5, 18), ownerId: 'u3', visibleToClient: false },
    { id: 'ev7', kind: 'prazo', title: 'Entrega · Marco 3 do site', clientId: 'c3', start: at(8, 18), end: at(8, 18), ownerId: 'u1', visibleToClient: false },
  ]

  const requests: ServiceRequest[] = [
    { id: 'q1', protocol: 'AT-0142', clientId: 'c1', subject: 'Mudar horário da gravação', channel: 'Portal', status: 'aberta', ownerId: null, createdAt: minsAgo(20), firstHumanResponseAt: null, messages: [{ at: minsAgo(20), by: 'Dra. Helena Prado', text: 'Podemos começar a gravação às 15h em vez de 14h?' }] },
    { id: 'q2', protocol: 'AT-0141', clientId: 'c2', subject: 'Segunda via da cobrança', channel: 'WhatsApp', status: 'em andamento', ownerId: 'u5', createdAt: at(-1, 11), firstHumanResponseAt: at(-1, 11, 9), messages: [{ at: at(-1, 11), by: 'Marcos Lima', text: 'Pode me reenviar a cobrança de dezembro?' }, { at: at(-1, 11, 9), by: 'Rafa Nunes', text: 'Claro, já encaminhei ao financeiro.' }] },
    { id: 'q3', protocol: 'AT-0138', clientId: 'c3', subject: 'Acesso ao painel do site', channel: 'E-mail', status: 'concluída', ownerId: 'u5', createdAt: at(-6, 15), firstHumanResponseAt: at(-6, 15, 12), messages: [{ at: at(-6, 15), by: 'Paula Rocha', text: 'Não consigo entrar no painel.' }, { at: at(-6, 15, 12), by: 'Rafa Nunes', text: 'Acesso refeito. Link enviado por e-mail.' }] },
  ]

  const goals: Goal[] = [
    { id: 'g1', title: 'Receita recorrente mensal', metric: 'mrr', target: 1200000, current: 0, unit: 'R$' },
    { id: 'g2', title: 'Clientes ativos', metric: 'clients', target: 8, current: 0, unit: '' },
    { id: 'g3', title: 'Conversão de leads', metric: 'conversion', target: 35, current: 0, unit: '%' },
    { id: 'g4', title: 'Entregas no prazo', metric: 'ontime', target: 95, current: 88, unit: '%' },
  ]

  // Recebido nos últimos 6 meses (centavos), para o gráfico gerencial.
  const receivedSeries = [620000, 710000, 680000, 905000, 980000, 830000]

  const audit: Audit[] = [{ at: minsAgo(5), by: 'Sistema', action: 'Demonstração iniciada com dados fictícios.' }]

  return {
    cfg, users, clients, catalog, contracts, workOrders, opportunities, proposals, receivables, expenses, events, requests, goals,
    receivedSeries, audit,
    session: { role: 'AUT' as Role, userId: 'u1', portalUserId: 'p1' },
    rr: 0, readNotices: [] as string[], processedEvents: [] as string[],
  }
}
export type State = ReturnType<typeof seed>
