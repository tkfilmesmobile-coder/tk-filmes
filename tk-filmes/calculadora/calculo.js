// O cérebro da calculadora: o que cada serviço pergunta e como a conta é feita.
// Não mexe na tela. A página do cliente e o painel usam este mesmo arquivo, então os dois sempre dão o mesmo valor.
// Preço nenhum mora aqui: todos vêm do precos.json.

export const TRILHAS = {
  avulso: {
    nome: 'Conteúdo avulso',
    resumo: 'Vídeos e artes por quantidade, sem contrato mensal.',
    controles: [
      { id: 'videos', tipo: 'barra', rotulo: 'Vídeos para Reels ou TikTok', min: 0, max: 20, passo: 1, un: ['vídeo', 'vídeos'] },
      { id: 'artes', tipo: 'barra', rotulo: 'Artes ou carrosséis', min: 0, max: 20, passo: 1, un: ['arte', 'artes'] },
      { id: 'gravar', tipo: 'escolha', rotulo: 'Precisa de gravação presencial?', opcoes: ['Não, eu envio os arquivos', 'Sim, gravar no local'] },
      { id: 'horas', tipo: 'barra', rotulo: 'Horas de gravação no local', min: 1, max: 12, passo: 1, un: ['hora', 'horas'], so: 'gravar' },
      { id: 'local', tipo: 'texto', rotulo: 'Onde vai ser a gravação?', ajuda: 'Cidade ou bairro. A taxa de locomoção depende do local.', so: 'gravar' },
    ],
  },
  evento: {
    nome: 'Cobertura de evento',
    resumo: 'Stories e vídeos entregues enquanto o evento acontece.',
    controles: [
      { id: 'horas', tipo: 'barra', rotulo: 'Duração da cobertura', min: 2, max: 12, passo: 1, un: ['hora', 'horas'] },
      { id: 'videos', tipo: 'barra', rotulo: 'Vídeos editados na hora', min: 1, max: 10, passo: 1, un: ['vídeo', 'vídeos'] },
      { id: 'fora', tipo: 'escolha', rotulo: 'Onde vai ser?', opcoes: ['Em União dos Palmares', 'Em outra cidade da região'] },
    ],
  },
  mensal: {
    nome: 'Gestão mensal',
    resumo: 'Seu Instagram com conteúdo todo mês, do planejamento à postagem.',
    porMes: true,
    controles: [
      { id: 'videos', tipo: 'barra', rotulo: 'Vídeos por mês', min: 4, max: 30, passo: 2, un: ['vídeo', 'vídeos'] },
      { id: 'artes', tipo: 'barra', rotulo: 'Artes ou carrosséis por mês', min: 0, max: 30, passo: 2, un: ['arte', 'artes'] },
      { id: 'diarias', tipo: 'barra', rotulo: 'Visitas para gravar no mês', min: 0, max: 4, passo: 1, un: ['visita', 'visitas'] },
    ],
  },
};

// Perguntas de um serviço, com os extras que estiverem ligados no painel.
export function controlesDe(cfg, trilha) {
  const extras = (cfg.extras || []).filter((x) => x.ativo && x.trilhas.includes(trilha));
  return [
    ...TRILHAS[trilha].controles,
    ...extras.map((x) => ({ id: 'extra_' + x.id, tipo: 'escolha', rotulo: x.nome, opcoes: ['Não', 'Sim'], extra: x })),
  ];
}

// Tudo começa no menor valor de cada barra, com as escolhas na primeira opção e os textos vazios.
export function escolhasIniciais(cfg, trilha) {
  return Object.fromEntries(controlesDe(cfg, trilha).map((c) => [c.id, c.tipo === 'barra' ? c.min : c.tipo === 'texto' ? '' : 0]));
}

// Evento. Até 4 horas, vale o que for menor: hora a hora ou a diária. Depois da quarta, soma por hora.
export function precoHoras(cfg, h) {
  const { hora, diaria4h } = cfg.captacao;
  return h <= 4 ? Math.min(h * hora, diaria4h) : diaria4h + (h - 4) * hora;
}

// Gravação avulsa: a primeira hora é barata e o valor sobe por igual até a diária de 4 horas. Depois, soma por hora.
export function precoGravacao(cfg, h) {
  const { hora, diaria4h } = cfg.captacao, primeira = cfg.avulso.primeiraHora;
  return h <= 4 ? primeira + ((h - 1) * (diaria4h - primeira)) / 3 : diaria4h + (h - 4) * hora;
}

// Cada desconto vale "acima de N unidades"; pega o da maior quantidade alcançada.
export function pctDesconto(cfg, n) {
  return [...cfg.descontos].sort((a, b) => a.acima - b.acima).reduce((pct, d) => (n > d.acima ? d.pct : pct), 0);
}

export function proximoDesconto(cfg, n) {
  return [...cfg.descontos].sort((a, b) => a.acima - b.acima).find((d) => n <= d.acima) || null;
}

const conta = (n, [um, varios]) => `${n} ${n === 1 ? um : varios}`;

export function calcular(cfg, trilha, e) {
  const p = cfg[trilha];
  const itens = []; // { texto, valor }
  let descontoPct = 0;

  // Vídeos e artes têm desconto por quantidade, cada um pela sua própria quantidade. Hora, visita e deslocamento não.
  const porUnidade = (n, preco, un) => {
    if (!n) return;
    const pct = pctDesconto(cfg, n);
    descontoPct = Math.max(descontoPct, pct);
    itens.push({ texto: conta(n, un), valor: n * preco * (1 - pct / 100) });
  };

  if (trilha === 'avulso') {
    porUnidade(e.videos, p.video, ['vídeo editado', 'vídeos editados']);
    porUnidade(e.artes, p.arte, ['arte ou carrossel', 'artes ou carrosséis']);
    if (e.gravar) {
      itens.push({ texto: `${conta(e.horas, ['hora', 'horas'])} de gravação no local`, valor: precoGravacao(cfg, e.horas) });
      if (e.local?.trim()) itens.push({ texto: `Gravação em: ${e.local.trim()}`, valor: 0 });
    } else if (e.videos) itens.push({ texto: 'Edição com os arquivos que você envia', valor: 0 });
  }
  if (trilha === 'evento') {
    itens.push({ texto: `${conta(e.horas, ['hora', 'horas'])} de cobertura`, valor: precoHoras(cfg, e.horas) });
    porUnidade(e.videos, p.video, ['vídeo editado na hora', 'vídeos editados na hora']);
    itens.push(e.fora
      ? { texto: 'Em outra cidade da região, com deslocamento', valor: p.deslocamento }
      : { texto: 'Em União dos Palmares, sem taxa de deslocamento', valor: 0 });
  }
  if (trilha === 'mensal') {
    porUnidade(e.videos, p.video, ['vídeo por mês', 'vídeos por mês']);
    porUnidade(e.artes, p.arte, ['arte ou carrossel por mês', 'artes ou carrosséis por mês']);
    itens.push(e.diarias
      ? { texto: `${conta(e.diarias, ['visita', 'visitas'])} para gravar no mês`, valor: e.diarias * p.diaria }
      : { texto: 'Sem visita: você envia as gravações', valor: 0 });
    itens[0].valor += p.gestao || 0;
  }
  for (const c of controlesDe(cfg, trilha)) {
    if (c.extra && e[c.id]) itens.push({ texto: c.extra.nome, valor: c.extra.preco });
  }

  const total = itens.reduce((s, i) => s + i.valor, 0);
  return {
    itens: itens.map((i) => i.texto),
    total,
    // a faixa arredonda pra dezena: pra baixo no começo, pra cima no fim
    de: Math.floor((total * (1 - cfg.faixa.menos / 100)) / 10 + 1e-9) * 10,
    ate: Math.ceil((total * (1 + cfg.faixa.mais / 100)) / 10 - 1e-9) * 10,
    descontoPct,
    // com 1 vídeo ou 1 arte já pode pedir; o mínimo só segura gravação sozinha, sem nada pra editar
    liberado: e.videos > 0 || e.artes > 0 || (total > 0 && total >= cfg.minimo),
    porMes: !!TRILHAS[trilha].porMes,
    locomocao: trilha === 'avulso' && !!e.gravar, // não entra na conta: varia conforme o lugar
  };
}

export const reais = (v) => 'R$ ' + Math.round(v).toLocaleString('pt-BR');

export function linkWhatsApp(cfg, trilha, r) {
  const texto = [
    'Oi, Talyta! Fiz um orçamento na calculadora da TK Filmes.',
    '',
    `*${TRILHAS[trilha].nome}*`,
    ...r.itens.map((i) => `• ${i}`),
    '',
    `Média: de ${reais(r.de)} a ${reais(r.ate)}${r.porMes ? ' por mês' : ''}${r.locomocao ? ', mais a taxa de locomoção' : ''}`,
  ].join('\n');
  return `https://wa.me/${cfg.whatsapp}?text=${encodeURIComponent(texto)}`;
}
