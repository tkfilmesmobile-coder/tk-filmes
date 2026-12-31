import { createPortal } from 'react-dom'
// Componentes reutilizáveis do design system.
import { useEffect, useState, type ReactNode } from 'react'
import { X, Info, AlertCircle, CheckCircle2, FlaskConical } from 'lucide-react'
import { useToasts } from '../data/store'

export function Modal({ title, subtitle, onClose, children, footer, wide }: { title: string; subtitle?: string; onClose: () => void; children: ReactNode; footer?: ReactNode; wide?: boolean }) {
  useEffect(() => { const k = (e: KeyboardEvent) => e.key === 'Escape' && onClose(); window.addEventListener('keydown', k); return () => window.removeEventListener('keydown', k) }, [onClose])
  return createPortal(<>
    <div className="overlay" onClick={onClose} />
    <div className="modal-layer">
      <div className={`modal${wide ? ' wide' : ''}`} role="dialog" aria-modal="true" aria-label={title}>
        <div className="modal-head">
          <div><h2>{title}</h2>{subtitle && <p>{subtitle}</p>}</div>
          <button className="btn ghost sm icon" onClick={onClose} aria-label="Fechar"><X /></button>
        </div>
        <div className="modal-body">{children}</div>
        {footer && <div className="modal-foot">{footer}</div>}
      </div>
    </div>
  </>, document.body)
}

export function Drawer({ title, onClose, children, eyebrow }: { title: string; eyebrow?: string; onClose: () => void; children: ReactNode }) {
  useEffect(() => { const k = (e: KeyboardEvent) => e.key === 'Escape' && onClose(); window.addEventListener('keydown', k); return () => window.removeEventListener('keydown', k) }, [onClose])
  return createPortal(<>
    <div className="overlay" onClick={onClose} />
    <aside className="drawer" role="dialog" aria-modal="true" aria-label={title}>
      <div className="row between" style={{ marginBottom: 20, alignItems: 'flex-start' }}>
        <div>{eyebrow && <div className="eyebrow" style={{ marginBottom: 6 }}>{eyebrow}</div>}<h2 style={{ fontSize: 20, fontWeight: 500 }}>{title}</h2></div>
        <button className="btn ghost sm icon" onClick={onClose} aria-label="Fechar"><X /></button>
      </div>
      {children}
    </aside>
  </>, document.body)
}

export function Toasts() {
  const list = useToasts()
  return <div className="toasts" role="status" aria-live="polite">{list.map(t => <div key={t.id} className={`toast${t.bad ? ' bad' : ''}`}>{t.bad ? <AlertCircle /> : <CheckCircle2 />}{t.text}</div>)}</div>
}

export function Note({ children, tone }: { children: ReactNode; tone?: 'bad' | 'good' }) {
  return <div className={`note${tone ? ' ' + tone : ''}`}>{tone === 'bad' ? <AlertCircle /> : tone === 'good' ? <CheckCircle2 /> : <Info />}<div>{children}</div></div>
}

/** Marca funcionalidades que ainda dependem de backend ou integração real. */
export const Simulated = ({ children = 'Simulado na demonstração' }: { children?: ReactNode }) => <span className="sim"><FlaskConical />{children}</span>

export function Field({ label, error, hint, children, full }: { label: string; error?: string; hint?: string; children: ReactNode; full?: boolean }) {
  return <label className={`field${error ? ' err' : ''}${full ? ' full' : ''}`}><span>{label}</span>{children}{error ? <em className="msg">{error}</em> : hint && <small>{hint}</small>}</label>
}

export function Seg<T extends string>({ value, options, onChange, label }: { value: T; options: { v: T; l: string }[]; onChange: (v: T) => void; label: string }) {
  return <div className="seg" role="tablist" aria-label={label}>{options.map(o => <button key={o.v} role="tab" aria-selected={value === o.v} className={value === o.v ? 'on' : ''} onClick={() => onChange(o.v)}>{o.l}</button>)}</div>
}

export function Bar({ pct, tone }: { pct: number; tone?: 'dark' | 'good' }) {
  return <div className={`bar${tone ? ' ' + tone : ''}`} role="progressbar" aria-valuenow={Math.round(pct)} aria-valuemin={0} aria-valuemax={100}><i style={{ width: `${Math.max(0, Math.min(100, pct))}%` }} /></div>
}

export function Ring({ pct, size = 88, stroke = 7, label }: { pct: number; size?: number; stroke?: number; label?: string }) {
  const r = (size - stroke) / 2, c = 2 * Math.PI * r
  return (
    <div className="ring" style={{ width: size, height: size }} aria-label={label}>
      <svg width={size} height={size}>
        <circle cx={size / 2} cy={size / 2} r={r} fill="none" stroke="var(--line-soft)" strokeWidth={stroke} />
        <circle cx={size / 2} cy={size / 2} r={r} fill="none" stroke="var(--caramel)" strokeWidth={stroke} strokeLinecap="round"
          strokeDasharray={c} strokeDashoffset={c * (1 - Math.min(100, pct) / 100)} style={{ transition: 'stroke-dashoffset .8s var(--ease)' }} />
      </svg>
      <b style={{ fontSize: size * 0.24 }}>{Math.round(pct)}%</b>
    </div>
  )
}

export function Avatar({ name, photo, lg }: { name: string; photo?: string; lg?: boolean }) {
  const ini = name.replace(/^(Dra?\.)\s*/, '').split(' ').map(p => p[0]).slice(0, 2).join('')
  return <span className={`avatar${lg ? ' lg' : ''}`} title={name}>{photo ? <img src={photo} alt="" /> : ini}</span>
}

export function Empty({ icon, children }: { icon: ReactNode; children: ReactNode }) {
  return <div className="empty">{icon}<div>{children}</div></div>
}

/** Skeleton breve na troca de módulo: dá ritmo sem atrasar a navegação. */
export function useSkeleton(key: string, ms = 260) {
  const [loading, setLoading] = useState(true)
  useEffect(() => { setLoading(true); const t = setTimeout(() => setLoading(false), ms); return () => clearTimeout(t) }, [key, ms])
  return loading
}
export function SkeletonPage() {
  return <div className="stack" style={{ gap: 16 }} aria-busy="true">
    <div className="sk" style={{ height: 180, borderRadius: 26 }} />
    <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit,minmax(220px,1fr))', gap: 16 }}>
      {[0, 1, 2].map(i => <div key={i} className="sk" style={{ height: 140, borderRadius: 26 }} />)}
    </div>
  </div>
}

/** Gráfico de área leve, sem biblioteca: cada ponto é clicável. */
export function AreaChart({ values, labels, onPick, height = 150, fmt }: { values: number[]; labels: string[]; onPick?: (i: number) => void; height?: number; fmt: (v: number) => string }) {
  const w = 520, h = height, pad = 18
  const max = Math.max(...values) * 1.15 || 1
  const pts = values.map((v, i) => [pad + i * (w - pad * 2) / (values.length - 1), h - 24 - (v / max) * (h - 44)])
  const line = pts.map((p, i) => `${i ? 'L' : 'M'}${p[0]},${p[1]}`).join(' ')
  const smooth = pts.reduce((acc, p, i, a) => {
    if (!i) return `M${p[0]},${p[1]}`
    const [x0, y0] = a[i - 1]; const cx = (x0 + p[0]) / 2
    return `${acc} C${cx},${y0} ${cx},${p[1]} ${p[0]},${p[1]}`
  }, '')
  const [hover, setHover] = useState<number | null>(null)
  return (
    <svg className="chart" viewBox={`0 0 ${w} ${h}`} role="img" aria-label="Evolução">
      <defs><linearGradient id="ga" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stopColor="#CD9365" stopOpacity=".28" /><stop offset="1" stopColor="#CD9365" stopOpacity="0" /></linearGradient></defs>
      <path d={`${smooth} L${pts.at(-1)![0]},${h - 24} L${pts[0][0]},${h - 24} Z`} fill="url(#ga)" />
      <path d={smooth} fill="none" stroke="#B9825A" strokeWidth="2" strokeLinecap="round" />
      <path d={line} fill="none" stroke="transparent" />
      {pts.map((p, i) => (
        <g key={i} onMouseEnter={() => setHover(i)} onMouseLeave={() => setHover(null)} onClick={() => onPick?.(i)} style={{ cursor: onPick ? 'pointer' : 'default' }}>
          <rect x={p[0] - 24} y={0} width={48} height={h} fill="transparent" />
          <circle cx={p[0]} cy={p[1]} r={hover === i ? 5 : 3} fill="#fff" stroke="#B9825A" strokeWidth="2" />
          <text x={p[0]} y={h - 6} textAnchor="middle">{labels[i]}</text>
          {hover === i && <text x={p[0]} y={p[1] - 12} textAnchor="middle" style={{ fill: 'var(--ink)', fontSize: 11, fontWeight: 600 }}>{fmt(values[i])}</text>}
        </g>
      ))}
    </svg>
  )
}
