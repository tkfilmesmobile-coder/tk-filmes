import { useState } from 'react'
import { ShieldCheck, Plug, RefreshCcw } from 'lucide-react'
import { useStore } from '../data/store'
import { ROLE_LABEL } from '../domain/permissions'
import { Avatar, Field, Note, Seg, Simulated, SkeletonPage, useSkeleton } from '../ui'
import { replayEvent, toggleAvailability, updateConfig } from '../api/actions'

const POLICIES: [string, string, string][] = [
  ['D01', 'Catálogo e preço', 'Serviços, pacotes e preços configuráveis. Proposta só com versão e preço definidos.'],
  ['D02', 'Revisões', '2 rodadas por material como padrão, configurável no contrato. Erro da equipe não consome.'],
  ['D03', 'Descontos', 'Somente a administração autoriza. Comercial pode solicitar.'],
  ['D04', 'Ciclo e sobra', 'Tratamento do saldo não usado definido em cada contrato. Omisso: administração decide.'],
  ['D05', 'Excedentes e cortesias', 'Saldo nunca negativo. Extra só aprovado; cortesia separada.'],
  ['D06', 'Primeira resposta', '30 minutos úteis para resposta humana, no horário comercial configurado.'],
  ['D07', 'Distribuição', 'Automática entre disponíveis, com atribuição manual e fila.'],
  ['D08', 'Aprovações', '2 dias úteis para o cliente. Silêncio não aprova.'],
  ['D09', 'Inadimplência', 'Alerta e análise administrativa. Nada é suspenso automaticamente.'],
  ['D10', 'Cancelamento e reembolso', 'Análise com checklist. Reembolso só autorizado e conciliado.'],
  ['D11', 'Renovação', 'Automática só com cláusula expressa. Alertas 15/7/3 dias.'],
  ['D12', 'Pagamento e rateio', 'Confirmação manual no MVP. Comprovante não quita.'],
  ['D13', 'Arquivos e privacidade', 'Armazenamento privado, permissões individuais e links controlados.'],
  ['D14', 'Ativos digitais', 'Controle de domínio, hospedagem, vencimentos e acessos.'],
  ['D15', 'Acesso e recuperação', 'MFA para administradores, permissões por função e marca, backups.'],
  ['D16', 'Infra, IA e integrações', 'Implementação gradual, com operação independente de serviços externos.'],
  ['D17', 'Escopo do MVP', 'Construção por fases, preservando todas as funcionalidades.'],
]
const DAYS = ['Dom', 'Seg', 'Ter', 'Qua', 'Qui', 'Sex', 'Sáb']

export default function Config() {
  const s = useStore(x => x)
  const loading = useSkeleton('config')
  const [tab, setTab] = useState<'regras' | 'horario' | 'equipe' | 'politicas' | 'integracoes'>('regras')
  const [holiday, setHoliday] = useState('')
  const cfg = s.cfg
  if (loading) return <SkeletonPage />
  const num = (label: string, hint: string, value: number, set: (n: number) => void, min = 1, max = 120) => (
    <Field label={label} hint={hint}><input className="input" type="number" min={min} max={max} value={value} onChange={e => { const n = Number(e.target.value); if (n >= min && n <= max) set(n) }} /></Field>
  )

  return (
    <div className="page">
      <div className="page-head">
        <Seg label="Seção" value={tab} onChange={setTab} options={[{ v: 'regras', l: 'Regras' }, { v: 'horario', l: 'Horário comercial' }, { v: 'equipe', l: 'Equipe e acessos' }, { v: 'politicas', l: 'Políticas V4.1' }, { v: 'integracoes', l: 'Integrações' }]} />
      </div>

      {tab === 'regras' && <div className="card">
        <div className="card-head"><h2>Parâmetros das políticas</h2><span className="faint" style={{ fontSize: 12 }}>Salvo automaticamente · vale para novos registros</span></div>
        <div className="form-grid">
          {num('Rodadas de revisão (padrão)', 'D02 · cada contrato pode definir outro número', cfg.revisionRounds, n => updateConfig(c => { c.revisionRounds = n }), 0, 10)}
          {num('Prazo de aprovação (dias úteis)', 'D08 · vencido só alerta, nunca aprova', cfg.approvalBusinessDays, n => updateConfig(c => { c.approvalBusinessDays = n }), 1, 15)}
          {num('Primeira resposta (minutos úteis)', 'D06 · resposta automática não conta', cfg.firstResponseMinutes, n => updateConfig(c => { c.firstResponseMinutes = n }), 5, 240)}
          <Field label="Distribuição de leads" hint="D07 · automática com atribuição manual autorizada"><select className="select" value={cfg.distribution} onChange={e => updateConfig(c => { c.distribution = e.target.value as 'auto' | 'manual' })}><option value="auto">Automática (revezamento)</option><option value="manual">Manual</option></select></Field>
          <Field label="Alertas de renovação (dias antes)" hint="D11" full><input className="input" value={cfg.renewalAlertDays.join(', ')} onChange={e => { const v = e.target.value.split(',').map(x => parseInt(x)).filter(n => n > 0); if (v.length) updateConfig(c => { c.renewalAlertDays = v.sort((a, b) => b - a) }) }} /></Field>
        </div>
        <div style={{ marginTop: 16 }}><Note>Confirmação de pagamentos é sempre manual nesta fase (D12) e não pode ser desligada.</Note></div>
      </div>}

      {tab === 'horario' && <div className="card">
        <div className="card-head"><h2>Calendário de atendimento</h2>
          <label className="check"><input type="checkbox" checked={cfg.calendar.configured} onChange={e => updateConfig(c => { c.calendar.configured = e.target.checked })} />Calendário configurado</label></div>
        {!cfg.calendar.configured && <div style={{ marginBottom: 16 }}><Note tone="bad">Sem calendário, o prazo de primeira resposta aparece como “SLA indisponível” e os casos vão para a administração.</Note></div>}
        <div className="chips" style={{ marginBottom: 20 }}>{DAYS.map((d, i) => <button key={d} className={`chip${cfg.calendar.days.includes(i) ? ' on' : ''}`} aria-pressed={cfg.calendar.days.includes(i)} onClick={() => updateConfig(c => { c.calendar.days = c.calendar.days.includes(i) ? c.calendar.days.filter(x => x !== i) : [...c.calendar.days, i].sort() })}>{d}</button>)}</div>
        <div className="form-grid">
          <Field label="Início do expediente"><input className="input" type="time" value={cfg.calendar.start} onChange={e => updateConfig(c => { c.calendar.start = e.target.value })} /></Field>
          <Field label="Fim do expediente"><input className="input" type="time" value={cfg.calendar.end} onChange={e => updateConfig(c => { c.calendar.end = e.target.value })} /></Field>
          <Field label="Início do intervalo"><input className="input" type="time" value={cfg.calendar.breakStart} onChange={e => updateConfig(c => { c.calendar.breakStart = e.target.value })} /></Field>
          <Field label="Fim do intervalo"><input className="input" type="time" value={cfg.calendar.breakEnd} onChange={e => updateConfig(c => { c.calendar.breakEnd = e.target.value })} /></Field>
          <Field label="Fuso horário" full><input className="input" value={cfg.calendar.timezone} readOnly /></Field>
        </div>
        <h3 style={{ margin: '22px 0 10px' }}>Feriados</h3>
        <div className="chips" style={{ marginBottom: 12 }}>{cfg.calendar.holidays.map(h => <button key={h} className="chip" title="Remover" onClick={() => updateConfig(c => { c.calendar.holidays = c.calendar.holidays.filter(x => x !== h) })}>{new Date(h + 'T12:00').toLocaleDateString('pt-BR')} ×</button>)}</div>
        <div className="row" style={{ maxWidth: 360 }}><input className="input" type="date" value={holiday} onChange={e => setHoliday(e.target.value)} aria-label="Novo feriado" /><button className="btn" onClick={() => { if (holiday) { updateConfig(c => { c.calendar.holidays = [...new Set([...c.calendar.holidays, holiday])].sort() }); setHoliday('') } }}>Adicionar</button></div>
      </div>}

      {tab === 'equipe' && <div className="card">
        <div className="card-head"><h2>Equipe</h2><Simulated>Convites e MFA dependem do backend</Simulated></div>
        <div className="list">{s.users.map(u => (
          <div key={u.id} className="item">
            <Avatar name={u.name} photo={u.photo} />
            <div className="grow"><div className="item-title">{u.name}</div><div className="item-sub">{u.roles.map(r => ROLE_LABEL[r]).join(' · ')}{u.roles.includes('AUT') ? ' · MFA obrigatório' : ''}</div></div>
            {!u.roles.includes('CR') && !u.roles.includes('CC') && <label className="check" style={{ alignItems: 'center' }}><input type="checkbox" checked={u.available} onChange={() => toggleAvailability(u.id)} />Disponível para leads</label>}
          </div>))}
        </div>
      </div>}

      {tab === 'politicas' && <div className="card">
        <div className="card-head"><h2>17 políticas aprovadas · V4.1</h2><span className="badge good">Aprovadas em 31/12/2026</span></div>
        <div className="list">{POLICIES.map(([id, name, rule]) => (
          <div key={id} className="item" style={{ alignItems: 'flex-start' }}><ShieldCheck size={17} color="var(--success)" style={{ marginTop: 2, flex: 'none' }} />
            <div className="grow"><div className="item-title">{id} · {name}</div><div className="item-sub">{rule}</div></div></div>))}
        </div>
        <p className="faint" style={{ fontSize: 12, marginTop: 12 }}>Vigência operacional após configuração e homologação.</p>
      </div>}

      {tab === 'integracoes' && <div className="grid g-2">
        {[['WhatsApp Business', 'Entrada de leads e mensagens'], ['Instagram', 'Leads de formulário e métricas'], ['Google Agenda', 'Sincronização de compromissos'], ['Gateway de pagamento', 'Baixa automática (após o MVP)'], ['Google Drive', 'Arquivos de entrega'], ['IA', 'Resumos e sugestões']].map(([n, d]) => (
          <div key={n} className="card"><div className="row"><div className="tile"><Plug /></div><div className="grow"><h3>{n}</h3><div className="item-sub">{d}</div></div><span className="badge plain">Não conectado</span></div></div>))}
        <div className="card span-2">
          <div className="row"><div className="tile"><RefreshCcw /></div><div className="grow"><h3>Fila de eventos (Outbox)</h3><div className="item-sub">Reprocessar um evento já processado não repete o efeito.</div></div>
            <button className="btn sm" onClick={() => replayEvent('lead.received:o1')}>Reprocessar evento de teste</button></div>
        </div>
      </div>}
    </div>
  )
}
