/* Som do convite: música ("Chegaste") + efeitos (laço/envelope e toque nos botões) + botão liga/desliga.
   - Abertura (tela "toque para começar", introdução, laço, revelação): refrão cantado (audio/refrao.mp3).
   - Rolagem do convite e lista de presentes: refrão instrumental em loop (audio/instrumental.mp3).
   - O celular só deixa tocar som depois de um toque: a música começa no primeiro toque.
   - Um único reprodutor de música, que troca de faixa: o iPhone só deixa tocar sem toque
     o mesmo elemento que já tocou depois de um toque (fim do refrão, rolagem).
   - O iPhone ignora volume pelo site: o volume ("médio pra baixo") já vem gravado nos arquivos
     (_fonte/musica.py e _fonte/sons.py). Esmaecer por volume só funciona fora do iPhone.
   Usado pelas duas páginas: window.KB_RAIZ = '' (convite) ou '../' (lista de presentes). */
(function () {
  'use strict';
  const C = (window.CONVITE && window.CONVITE.som) || {};
  const RAIZ = window.KB_RAIZ || '';
  const ler = (k) => { try { return sessionStorage.getItem(k); } catch (e) { return null; } };
  const gravar = (k, v) => { try { sessionStorage.setItem(k, v); } catch (e) { /* sem storage */ } };
  const naLista = RAIZ !== '';
  const FAIXAS = { abertura: C.refrao || '', rolagem: C.instrumental || '' };

  let ligado = ler('kb-som') !== '0';
  let destravado = false;
  /* na lista, ou voltando dela, já é a parte da rolagem */
  let faixa = (naLista || ler('kb-volta') === '1') ? 'rolagem' : 'abertura';
  if (!FAIXAS[faixa]) faixa = FAIXAS.rolagem ? 'rolagem' : 'abertura';

  function audio(src) {
    const a = new Audio();
    a.preload = 'auto';
    a.setAttribute('playsinline', '');
    if (src) a.src = RAIZ + src;
    return a;
  }
  const temMusica = !!(FAIXAS.abertura || FAIXAS.rolagem);
  const musica = temMusica ? audio(FAIXAS[faixa]) : null;
  if (musica) musica.loop = faixa === 'rolagem';
  const efeitos = {};
  if (C.efeitos !== false) { efeitos.laco = audio('audio/laco.mp3'); efeitos.toque = audio('audio/toque.mp3'); }
  const temSom = temMusica || !!efeitos.laco;

  function tocar(a) {
    try { const p = a.play(); if (p && p.catch) p.catch(() => { /* bloqueado: segue sem som */ }); } catch (e) { /* sem som */ }
  }

  /* posição do instrumental, para continuar ao ir e voltar da lista */
  function guardarPosicao() {
    if (musica && faixa === 'rolagem' && !musica.paused) gravar('kb-musica-t', musica.currentTime.toFixed(1));
  }
  function tocarMusica() {
    if (!musica || !ligado || !FAIXAS[faixa]) return;
    if (faixa === 'rolagem') {
      const t = +ler('kb-musica-t') || 0;
      if (t && musica.currentTime < 0.5 && musica.duration && t < musica.duration - 1) { try { musica.currentTime = t; } catch (e) { /* sem metadados ainda */ } }
    }
    tocar(musica);
  }

  /* refrão → instrumental: ao terminar o refrão, ou quando a pessoa começa a rolar o convite */
  let trocando = false;
  function paraRolagem() {
    if (!musica || faixa === 'rolagem' || trocando || !FAIXAS.rolagem) return;
    trocando = true;
    const fim = () => {
      faixa = 'rolagem';
      musica.pause();
      musica.loop = true;
      musica.src = RAIZ + FAIXAS.rolagem;
      musica.volume = 1;
      trocando = false;
      if (ligado && destravado) tocarMusica();
    };
    if (musica.paused) return fim();
    let v = 1;   /* esmaece em 0,8 s (no iPhone o volume não muda: a troca é direta) */
    const passo = setInterval(() => {
      v -= 0.1;
      try { musica.volume = Math.max(0, v); } catch (e) { /* sem volume */ }
      if (v <= 0) { clearInterval(passo); fim(); }
    }, 80);
  }
  if (musica) musica.addEventListener('ended', () => { if (faixa === 'abertura') paraRolagem(); });
  window.addEventListener('scroll', () => {
    if (faixa === 'abertura' && document.documentElement.dataset.estado === 'ativo' && window.scrollY > 40) paraRolagem();
  }, { passive: true });

  /* primeiro toque destrava o som (click/touchend contam como gesto no iPhone; pointerdown não) */
  function destravar(ev) {
    if (destravado) return;
    if (ev && ev.target && ev.target.closest && ev.target.closest('.som-botao')) return;   /* o botão decide sozinho */
    destravado = true;
    ['click', 'touchend', 'keydown'].forEach((e) => window.removeEventListener(e, destravar, true));
    tocarMusica();   /* os efeitos tocam sempre dentro de um toque (laço, botões) */
  }
  ['click', 'touchend', 'keydown'].forEach((e) => window.addEventListener(e, destravar, { capture: true, passive: true }));

  function efeito(nome) {
    const a = efeitos[nome];
    if (!a || !ligado) return;
    try { a.pause(); a.currentTime = 0; } catch (e) { /* ainda carregando */ }
    tocar(a);
  }

  /* ---- botão liga/desliga ---- */
  const ICONE_ON = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 9.5h3.2L11.5 6v12l-4.3-3.5H4z"/><path d="M15 9.2a4 4 0 0 1 0 5.6M17.6 6.8a7.4 7.4 0 0 1 0 10.4"/></svg>';
  const ICONE_OFF = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 9.5h3.2L11.5 6v12l-4.3-3.5H4z"/><path d="M15.5 9.5l5 5M20.5 9.5l-5 5"/></svg>';
  let botao = null;
  function desenhar() {
    if (!botao) return;
    botao.innerHTML = ligado ? ICONE_ON : ICONE_OFF;
    botao.setAttribute('aria-pressed', ligado ? 'true' : 'false');
    botao.setAttribute('aria-label', ligado ? 'Desligar o som' : 'Ligar o som');
    botao.classList.toggle('mudo', !ligado);
  }
  function alternar() {
    ligado = !ligado;
    gravar('kb-som', ligado ? '1' : '0');
    if (ligado) tocarMusica();
    else { guardarPosicao(); if (musica) musica.pause(); Object.values(efeitos).forEach((a) => a.pause()); }
    desenhar();
  }
  function montarBotao() {
    if (!temSom || botao) return;
    botao = document.createElement('button');
    botao.type = 'button';
    botao.className = 'som-botao';
    botao.addEventListener('click', (ev) => {
      ev.stopPropagation();
      if (!destravado) {           /* primeiro toque foi no próprio botão: liga (nada estava tocando) */
        destravado = true;
        ['click', 'touchend', 'keydown'].forEach((e) => window.removeEventListener(e, destravar, true));
        ligado = true; gravar('kb-som', '1'); tocarMusica(); desenhar();
        return;
      }
      alternar();
    });
    document.body.appendChild(botao);
    desenhar();
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', montarBotao); else montarBotao();

  /* toque nos acessos (WhatsApp, Localização, Lista, Confirmar) e nos botões da lista */
  document.addEventListener('click', (ev) => {
    const alvo = ev.target.closest && ev.target.closest('.acesso, .bt, .bt-confirmar, .confirmar-enviar');
    if (alvo && alvo.getAttribute('aria-disabled') !== 'true') efeito('toque');
  }, true);

  /* pausa com a aba escondida; guarda a posição ao sair */
  document.addEventListener('visibilitychange', () => {
    if (!musica) return;
    if (document.hidden) { guardarPosicao(); musica.pause(); } else if (destravado) tocarMusica();
  });
  window.addEventListener('pagehide', guardarPosicao);
  setInterval(guardarPosicao, 2000);

  window.Som = { efeito, alternar, paraRolagem, temSom, estaLigado: () => ligado, faixa: () => faixa, KB: { musica } };
})();
