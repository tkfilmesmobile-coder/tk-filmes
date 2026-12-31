import { useEffect } from 'react'
import { useRoute, go } from './router'
import { useStore } from './data/store'
import { canSee, type ModuleId } from './domain/permissions'
import { Shell } from './layout/Shell'
import { Toasts } from './ui'
import { switchRole } from './api/actions'
import Dashboard from './modules/Dashboard'
import Comercial from './modules/Comercial'
import Clientes from './modules/Clientes'
import Contratos from './modules/Contratos'
import Producao from './modules/Producao'
import Agenda from './modules/Agenda'
import Financeiro from './modules/Financeiro'
import Atendimento from './modules/Atendimento'
import Estrategia from './modules/Estrategia'
import Config from './modules/Config'
import Portal from './portal/Portal'

const PAGES: Record<ModuleId, (p: { param?: string }) => React.JSX.Element> = {
  visao: Dashboard, comercial: Comercial, clientes: Clientes, contratos: Contratos, producao: Producao,
  agenda: Agenda, financeiro: Financeiro, atendimento: Atendimento, estrategia: Estrategia, config: Config,
}

export default function App() {
  const route = useRoute()
  const role = useStore(s => s.session.role)
  const [path, param] = route.split('?')
  const [base, sub] = path.split('/')
  const isClient = role === 'CR' || role === 'CC'

  // o cliente nunca vê a administração; a equipe que abre o portal passa a simular o cliente
  useEffect(() => { if (isClient && base !== 'portal') go('portal') }, [isClient, base])

  if (base === 'portal') {
    const tab = (['aprovar', 'agenda', 'arquivos', 'financeiro', 'ajuda'].includes(sub) ? sub : 'inicio') as 'inicio'
    return <>{isClient ? <Portal tab={tab} /> : <PortalGate />}<Toasts /></>
  }
  const id = (Object.keys(PAGES).includes(base) ? base : 'visao') as ModuleId
  const allowed = canSee(role, id) ? id : 'visao'
  const Page = PAGES[allowed]
  return <><Shell route={allowed}><Page key={allowed} param={param} /></Shell><Toasts /></>
}

function PortalGate() {
  useEffect(() => { switchRole('CR') }, [])
  return null
}
