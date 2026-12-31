import { Film, Image as ImageIcon, LayoutGrid, UserCog, Package as PackageIcon, Gift } from 'lucide-react'
import type { ContractItem } from '../domain/types'
import { balance } from '../domain/rules'

const iconFor = (label: string) => {
  const l = label.toLowerCase()
  if (l.includes('víde') || l.includes('vide') || l.includes('reels')) return <Film />
  if (l.includes('arte')) return <ImageIcon />
  if (l.includes('post')) return <LayoutGrid />
  if (l.includes('gest')) return <UserCog />
  return <PackageIcon />
}

/** Pacote do mês: um bloco por item, com progresso em anel e o saldo em destaque. */
export function PackageGrid({ items }: { items: ContractItem[] }) {
  return (
    <div className="pkg-grid">{items.map(i => {
      const total = i.contracted + i.extraApproved
      const pct = total ? Math.min(100, 100 * i.delivered / total) : 0
      const left = balance(i)
      const r = 19, c = 2 * Math.PI * r
      return (
        <div key={i.id} className={`pkg${left === 0 ? ' done' : ''}`}>
          <div className="pkg-top">
            <span className="pkg-ic">{iconFor(i.label)}</span>
            <svg className="pkg-ring" width="46" height="46" viewBox="0 0 46 46" aria-hidden="true">
              <circle cx="23" cy="23" r={r} fill="none" stroke="var(--line-soft)" strokeWidth="3" />
              <circle cx="23" cy="23" r={r} fill="none" stroke="var(--caramel)" strokeWidth="3" strokeLinecap="round"
                strokeDasharray={c} strokeDashoffset={c * (1 - pct / 100)} transform="rotate(-90 23 23)" />
            </svg>
          </div>
          <div className="pkg-label">{i.label}</div>
          <div className="pkg-num"><b className="num">{i.delivered}</b><span>de {total}</span></div>
          <div className="pkg-foot">
            {left === 0 ? 'Pacote completo' : `${left} ${left === 1 ? 'restante' : 'restantes'}`}
            {i.courtesy > 0 && <span className="pkg-gift"><Gift />{i.courtesy} de presente</span>}
          </div>
        </div>)
    })}</div>
  )
}
