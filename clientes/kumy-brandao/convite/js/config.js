/* =====================================================================
   DADOS DO CONVITE · Família Kumy Brandão
   Tudo o que aparece escrito no convite sai daqui. Para trocar um texto,
   uma data ou um link, mexa só neste arquivo.
   Campos vazios ('' ou null) somem do convite sozinhos ou viram "em breve".
   ===================================================================== */
window.CONVITE = {
  casal: {
    nome1: 'Talyta',
    nome2: 'Fernanda',
    iniciais: ['T', 'F'],
    familia: 'Família Kumy Brandão'
  },

  /* Texto do envelope quando o link não traz o nome do convidado.
     Link personalizado: index.html?para=Maria  →  "Para Maria" */
  paraPadrao: 'Para você',

  convite: {
    abertura: 'Com muita alegria,',
    antes: 'convidamos você para o nosso',
    evento: 'Chá de Casa Nova',
    texto: 'feito para prestigiar a presença de pessoas especiais e apresentar o nosso lar, que é a resposta de muitas orações.'
  },

  evento: {
    /* PREENCHER: 'AAAA-MM-DDTHH:MM', ex.: '2027-05-15T19:00'. Enquanto null, aparece "Data em breve". */
    data: '2027-02-27T14:00'
  },

  local: {
    /* PREENCHER: enquanto o nome estiver vazio, aparece "Local em breve" e o botão de mapa fica desligado. */
    nome: 'Nossa casa',
    endereco: 'Rua sem saída logo após a AABB, à direita · Nº 44A, primeiro andar, cinza',
    cidade: 'Centro, União dos Palmares (AL)',
    /* Link exato do Google Maps (o pino da casa), quando tiverem. Por enquanto o botão leva até a
       AABB de União dos Palmares, a referência do endereço; daí o texto acima guia até a casa. */
    mapa: 'https://www.google.com/maps/search/?api=1&query=' + encodeURIComponent('AABB, União dos Palmares - AL')
  },

  traje: '',

  recado: 'Esperamos você para celebrar com a gente.',

  som: {
    /* Música "Chegaste" (arquivos enviados pela Talyta; cortes e volume em _fonte/musica.py).
       Refrão cantado na abertura; refrão instrumental em loop na rolagem e na lista de presentes.
       Vazio = sem aquela parte. O volume vem gravado no arquivo (o iPhone ignora volume pelo site). */
    refrao: 'audio/refrao.mp3',
    instrumental: 'audio/instrumental.mp3?v=2',   /* parte romântica do karaokê (opção B) */
    /* Efeitos do laço/envelope e do toque nos botões (audio/laco.mp3 e audio/toque.mp3) */
    efeitos: true
  },

  confirmacao: {
    rotulo: 'Confirmar presença',
    /* Para onde vão as confirmações (o convidado digita o nome completo e toca em Confirmar):
       endereco: link que recebe e guarda a lista (quando o site estiver no endereço próprio);
       porWhatsapp: true → abre o WhatsApp do número abaixo com a mensagem pronta.
       Os dois vazios: a janela abre, mas avisa que as confirmações ainda não estão sendo recebidas. */
    endereco: '',
    porWhatsapp: true,   /* escolhido pela Talyta em 2026-12-10; precisa de whatsapp.numero */
    mensagem: 'Confirmo minha presença no Chá de Casa Nova: {nome}'
  },

  whatsapp: {
    /* PREENCHER: número pessoal autorizado, com DDI e DDD, só dígitos (ex.: '5582999999999').
       Enquanto vazio, o botão aparece desligado ("em breve"). */
    numero: '5582991208015',
    mensagem: 'Olá! Recebi o convite da Família Kumy Brandão.',
    rotulo: 'WhatsApp'
  },

  /* ------------------------------------------------------------------
     LISTA DE PRESENTES (presentes.html)
     Tudo abaixo é EXEMPLO até o casal mandar a lista real.
     Ambientes: inclua, tire ou renomeie à vontade; a página se monta
     sozinha a partir deste array, na ordem em que estiver aqui.
     ------------------------------------------------------------------ */
  presentes: {
    link: 'presentes/index.html',
    rotulo: 'Lista de presentes',
    titulo: 'Lista de presentes',

    orientacao: {
      titulo: 'Para você',
      textos: [
        'Estamos montando a nossa casa com muito carinho, e cada detalhe dela vai guardar um pouco de quem esteve com a gente nesse começo.',
        'Separamos aqui algumas ideias, as cores que escolhemos e a lista por ambiente. Fique à vontade para se inspirar: o mais importante é a sua presença.'
      ]
    },

    /* imagem: caminho de uma foto recortada (PNG/WebP com fundo transparente).
       Sem imagem, a página desenha a ilustração do "objeto" (veja js/ilustracoes.js). */
    inspiracoes: [
      { objeto: 'bule',    nome: 'Bule de cerâmica' },
      { objeto: 'xicara',  nome: 'Xícaras com pires' },
      { objeto: 'panela',  nome: 'Panela esmaltada' },
      { objeto: 'taca',    nome: 'Taças de cristal' },
      { objeto: 'vaso',    nome: 'Vaso de barro' },
      { objeto: 'jarra',   nome: 'Jarra de vidro' },
      { objeto: 'tabua',   nome: 'Tábua de madeira' },
      { objeto: 'toalhas', nome: 'Toalhas de algodão' },
      { objeto: 'cesto',   nome: 'Cesto de fibra' }
    ],

    paleta: [
      { nome: 'Oliva',        cor: '#56603f' },
      { nome: 'Sálvia',       cor: '#9aa58a' },
      { nome: 'Linho',        cor: '#e7dfd0' },
      { nome: 'Off-white',    cor: '#f8f4ea' },
      { nome: 'Madeira clara', cor: '#c8a57a' },
      { nome: 'Ouro antigo',  cor: '#a8875a' }
    ],

    ambientes: [
      { nome: 'Cozinha', icone: 'panela', itens: [
        'Jogo de panelas antiaderentes', 'Panela de pressão', 'Frigideira de ferro',
        'Jogo de facas com cepo', 'Tábuas de madeira', 'Liquidificador',
        'Batedeira', 'Air fryer', 'Jogo de pratos (12 peças)', 'Jogo de talheres',
        'Copos de vidro', 'Potes herméticos', 'Escorredor de louça', 'Jogo de utensílios de silicone'
      ] },
      { nome: 'Sala', icone: 'vaso', itens: [
        'Manta de tricô', 'Almofadas', 'Tapete', 'Vasos decorativos',
        'Porta-retratos', 'Luminária de piso', 'Bandeja de madeira', 'Jogo de taças'
      ] },
      { nome: 'Quarto', icone: 'travesseiro', itens: [
        'Jogo de cama queen (algodão)', 'Edredom', 'Travesseiros', 'Cobre-leito',
        'Protetor de colchão', 'Abajur', 'Cabides de madeira', 'Organizadores de gaveta'
      ] },
      { nome: 'Banheiro', icone: 'toalhas', itens: [
        'Jogo de toalhas de banho', 'Toalhas de rosto', 'Tapete de banheiro',
        'Kit de bancada', 'Cesto de roupa', 'Roupão'
      ] },
      { nome: 'Lavanderia', icone: 'cesto', itens: [
        'Ferro de passar a vapor', 'Tábua de passar', 'Varal de chão',
        'Cestos organizadores', 'Prendedores de madeira', 'Aspirador de pó'
      ] }
    ],

    agradecimento: 'Obrigada por fazer parte do nosso começo.'
  }
};
