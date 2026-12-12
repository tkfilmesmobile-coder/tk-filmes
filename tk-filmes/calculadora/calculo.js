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
      { id: 'horas', tipo: 'barra', rotulo: 'Horas de gravação no local', min: 1, max: 12, passo: 1, un: ['hora', 'horas'], so: (e) => !!e.gravar },
      { id: 'local', tipo: 'texto', rotulo: 'Onde vai ser a gravação?', ajuda: 'Cidade ou bairro. A taxa de locomoção depende do local.', so: (e) => !!e.gravar },
    ],
  },
  evento: {
    nome: 'Cobertura de evento',
    resumo: 'Story Maker ao vivo, vídeo para o feed ou os dois.',
    controles: [
      { id: 'servico', tipo: 'escolha', rotulo: 'O que você precisa no evento?', semPadrao: true, opcoes: [
        ['Só vídeo para o feed', 'Gravação do evento e vídeo editado com trilha, cortes e tratamento de cor. Fica no seu perfil depois que o evento passa.'],
        ['Só Story Maker', 'Stories gravados e publicados ao vivo no seu perfil, durante o evento. Quem não foi acompanha em tempo real.'],
        ['Os dois serviços', 'Stories ao vivo durante o evento e vídeo editado para o feed.'],
      ] },
      { id: 'horas', tipo: 'barra', rotulo: 'Duração da cobertura', min: 2, max: 12, passo: 1, un: ['hora', 'horas'] },
      { id: 'videos', tipo: 'barra', rotulo: 'Vídeos para o feed', min: 1, max: 10, passo: 1, un: ['vídeo', 'vídeos'], so: (e) => e.servico === 0 || e.servico === 2 },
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

// Tudo começa no menor valor de cada barra, com as escolhas na primeira opção e os textos vazios. No evento, o serviço começa sem escolha.
export function escolhasIniciais(cfg, trilha) {
  return Object.fromEntries(controlesDe(cfg, trilha).map((c) => [c.id, c.tipo === 'barra' ? c.min : c.tipo === 'texto' ? '' : c.semPadrao ? null : 0]));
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
  // texto: como aparece na tela e no WhatsApp. linha: [serviço, detalhe, quantidade] da tabela do PDF.
  // de e ate: o menor e o maior valor do item. Sem eles, vale a faixa geral em volta do valor.
  const itens = [];
  const por = (texto, valor, linha, de, ate) => itens.push({ texto, valor, linha,
    de: de ?? valor * (1 - cfg.faixa.menos / 100), ate: ate ?? valor * (1 + cfg.faixa.mais / 100) });
  let descontoPct = 0;

  // Vídeos e artes têm desconto por quantidade, cada um pela sua própria quantidade. Hora, visita e deslocamento não.
  const porUnidade = (n, preco, un, unCurta, servico, detalhe = '', ate) => {
    if (!n) return;
    const pct = pctDesconto(cfg, n), k = n * (1 - pct / 100);
    descontoPct = Math.max(descontoPct, pct);
    const linha = [servico, [detalhe, pct && `${pct}% de desconto pela quantidade`].filter(Boolean).join(' · '), conta(n, unCurta)];
    if (ate === undefined) por(conta(n, un), k * preco, linha);
    else por(conta(n, un), (k * (preco + ate)) / 2, linha, k * preco, k * ate);
  };
  const V = ['vídeo', 'vídeos'], A = ['arte', 'artes'], H = ['hora', 'horas'];

  if (trilha === 'avulso') {
    const un = ['vídeo editado', 'vídeos editados'], servico = 'Edição de vídeo para Reels ou TikTok';
    // arquivo enviado pelo cliente: o preço vai da edição mais simples à mais elaborada
    if (e.gravar) porUnidade(e.videos, p.video, un, V, servico, 'Com as imagens gravadas no local');
    else porUnidade(e.videos, p.edicaoDe, un, V, servico, 'Com os arquivos que você envia', p.edicaoAte);
    porUnidade(e.artes, p.arte, ['arte ou carrossel', 'artes ou carrosséis'], A, 'Arte ou carrossel');
    const local = e.local?.trim();
    if (e.gravar) {
      por(`${conta(e.horas, H)} de gravação no local`, precoGravacao(cfg, e.horas), ['Gravação no local', local ? `Em ${local}` : 'Local a combinar', conta(e.horas, H)]);
      if (local) por(`Gravação em: ${local}`, 0);
      por('', 0, ['Taxa de locomoção', 'Depende do local da gravação', 'À parte']);
    } else if (e.videos) por('Edição com os arquivos que você envia', 0);
  }
  if (trilha === 'evento') {
    const feed = e.servico === 0 || e.servico === 2, stories = e.servico === 1 || e.servico === 2;
    const onde = e.fora ? 'Em outra cidade da região, com deslocamento' : 'Em União dos Palmares, sem taxa de deslocamento';
    por(`${conta(e.horas, H)} de cobertura`, precoHoras(cfg, e.horas), ['Cobertura do evento', onde, conta(e.horas, H)]);
    // sozinho, o Story Maker é a própria hora de cobertura; junto com o vídeo, soma um valor fixo
    if (stories) por('Story Maker: stories ao vivo durante o evento', feed ? p.stories : 0, ['Story Maker', 'Stories gravados e publicados ao vivo durante o evento', conta(e.horas, H)]);
    if (feed) porUnidade(e.videos, p.video, ['vídeo editado para o feed', 'vídeos editados para o feed'], V, 'Vídeo para o feed', 'Editado com trilha, cortes e tratamento de cor');
    por(onde, e.fora ? p.deslocamento : 0);
  }
  if (trilha === 'mensal') {
    porUnidade(e.videos, p.video, ['vídeo por mês', 'vídeos por mês'], V, 'Vídeos do mês');
    porUnidade(e.artes, p.arte, ['arte ou carrossel por mês', 'artes ou carrosséis por mês'], A, 'Artes ou carrosséis do mês');
    if (e.diarias) por(`${conta(e.diarias, ['visita', 'visitas'])} para gravar no mês`, e.diarias * p.diaria, ['Visitas para gravar no mês', '', conta(e.diarias, ['visita', 'visitas'])]);
    else por('Sem visita: você envia as gravações', 0, ['Gravações', 'Você envia os arquivos', 'Sem visita']);
    por('', p.gestao || 0);
  }
  for (const c of controlesDe(cfg, trilha)) {
    if (c.extra && e[c.id]) por(c.extra.nome, c.extra.preco, [c.extra.nome, '', 'Incluído']);
  }

  const soma = (k) => itens.reduce((s, i) => s + i[k], 0), total = soma('valor');
  return {
    itens: itens.map((i) => i.texto).filter(Boolean),
    linhas: itens.map((i) => i.linha).filter(Boolean),
    total,
    // a faixa arredonda pra dezena: pra baixo no começo, pra cima no fim
    de: Math.floor(soma('de') / 10 + 1e-9) * 10,
    ate: Math.ceil(soma('ate') / 10 - 1e-9) * 10,
    descontoPct,
    // com 1 vídeo ou 1 arte já pode pedir; o mínimo só segura gravação sozinha. No evento, falta escolher o serviço.
    liberado: trilha === 'evento' ? e.servico !== null : e.videos > 0 || e.artes > 0 || (total > 0 && total >= cfg.minimo),
    porMes: !!TRILHAS[trilha].porMes,
    locomocao: trilha === 'avulso' && !!e.gravar, // não entra na conta: varia conforme o lugar
    porEdicao: trilha === 'avulso' && !e.gravar && e.videos > 0, // a faixa vem do tipo de edição
  };
}

export const reais = (v) => 'R$ ' + Math.round(v).toLocaleString('pt-BR');

// O pedido inteiro cabe no endereço do PDF, depois do #: nada fica guardado em servidor nenhum.
export function escreverPedido(cfg, trilha, e, data) {
  const q = new URLSearchParams({ t: trilha });
  for (const c of controlesDe(cfg, trilha)) if (e[c.id] !== null && e[c.id] !== '' && (!c.so || c.so(e))) q.set(c.id, e[c.id]);
  q.set('d', data);
  return q.toString();
}

// Lê de volta, sem confiar no que veio: número fora da barra é trazido pro limite, serviço que não existe devolve null.
export function lerPedido(cfg, texto) {
  const q = new URLSearchParams(texto), trilha = q.get('t');
  if (!Object.hasOwn(TRILHAS, trilha)) return null;
  const e = escolhasIniciais(cfg, trilha);
  for (const c of controlesDe(cfg, trilha)) {
    const v = q.get(c.id);
    if (v === null) continue;
    if (c.tipo === 'texto') e[c.id] = v.slice(0, 60);
    else if (/^\d{1,3}$/.test(v)) {
      const [min, max] = c.tipo === 'barra' ? [c.min, c.max] : [0, c.opcoes.length - 1];
      e[c.id] = Math.min(max, Math.max(min, +v));
    }
  }
  return { trilha, e, data: /^\d{4}-\d{2}-\d{2}$/.test(q.get('d')) ? q.get('d') : null };
}

export function linkWhatsApp(cfg, trilha, r, linkPdf) {
  const texto = [
    'Oi! Acabei de fazer uma simulação e gostaria de finalizar o meu orçamento.',
    '',
    `*${TRILHAS[trilha].nome}*`,
    ...r.itens.map((i) => `• ${i}`),
    '',
    `Média: de ${reais(r.de)} a ${reais(r.ate)}${r.porMes ? ' por mês' : ''}${r.locomocao ? ', mais a taxa de locomoção' : ''}`,
    ...(linkPdf ? ['', `Orçamento em PDF: ${linkPdf}`] : []),
  ].join('\n');
  return `https://wa.me/${cfg.whatsapp}?text=${encodeURIComponent(texto)}`;
}
