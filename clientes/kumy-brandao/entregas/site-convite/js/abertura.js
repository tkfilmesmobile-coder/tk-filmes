/* Abertura com o vídeo do envelope (fita de cetim real, gerada no Gemini e aprovada pela cliente).
   - O vídeo é a camada "envelope + laço": toca uma vez, ao toque, e para no cartão.
   - No último quadro, a folha digital nasce exatamente sobre o cartão do vídeo e cresce
     até ocupar a tela: o cartão do vídeo "vira" o convite, sem corte.
   - Linha do tempo (relatório v1.1): toque e nó ~0–1,4 s · fita sai ~1,4–2,2 s ·
     abas ~2,2–3,9 s · cartão vira folha ~3,9–4,7 s · primeiros textos junto.
   - Falhou o vídeo (rede, formato, bloqueio): o toque abre direto, ninguém fica preso. */
(function () {
  'use strict';

  const $ = (s) => document.querySelector(s);
  const html = document.documentElement;
  /* Onde está o cartão no último quadro do vídeo (720 × 1280) */
  const CARTAO = { x: 95 / 720, y: 297 / 1280, w: 502 / 720, h: 690 / 1280 };
  let palco, video, folha, tl = null, comecou = false, revelou = false, aoFim = null, reduzir = false, seguranca = 0;

  function estado(nome) { html.dataset.estado = nome; }

  function montar() {
    const C = window.CONVITE || {};
    const ca = C.casal || {};
    const esc = window.Orn.esc;
    let para = '';
    try { para = (new URLSearchParams(location.search).get('para') || '').trim().slice(0, 40); } catch (e) { /* sem query */ }
    $('#camada-envelope').innerHTML =
      `<div class="palco">
<video class="filme" muted playsinline preload="auto" disablepictureinpicture poster="video/abertura-inicio.webp">
<source src="video/abertura.mp4" type="video/mp4"></video>
<div class="env-textos"><p class="env-para">${esc(para ? `Para ${para}` : (C.paraPadrao || ''))}</p>
<p class="env-nomes">${esc(ca.nome1)} <span>&amp;</span> ${esc(ca.nome2)}</p></div></div>`;
    palco = $('.palco');
    video = $('.filme');
    folha = $('#folha');
    gsap.set(folha, { autoAlpha: 0 });
    video.addEventListener('error', () => html.classList.add('sem-video'), true);
    try { video.load(); } catch (e) { /* segue com o pôster */ }
  }

  /* Introdução (vídeo do casal que termina no envelope fechado).
     Toca sozinha, sem som, assim que a página abre; qualquer toque, tecla ou rolagem pula para o
     envelope fechado; sem interação, termina no mesmo quadro do envelope.
     Quando o aparelho não deixa vídeo tocar sozinho (navegador dentro de app, iPhone em modo
     economia), fica a primeira imagem com "toque para assistir": o primeiro toque dá o play e,
     a partir daí, vale a regra de pular. O botão "pular introdução" sai direto. */
  /* Diagnóstico do iPhone (2026-12-10) retirado para a versão dos convidados; as chamadas diag() ficaram mudas. */
  function diag() {}

  function introducao(aoTerminar) {
    /* Com música: a introdução espera um toque ("toque para começar"), porque o celular só libera
       som depois de um toque; assim o refrão começa junto com o vídeo do casal. */
    const comPortao = !!(window.CONVITE && window.CONVITE.som && window.CONVITE.som.refrao && window.Som && window.Som.temSom);
    const camada = $('#camada-envelope');
    const caixa = document.createElement('div');
    caixa.className = 'intro';
    caixa.innerHTML = `<video class="intro-filme" muted playsinline webkit-playsinline ${comPortao ? '' : 'autoplay '}preload="auto" disablepictureinpicture poster="video/introducao-inicio.webp?v=3">
<source src="video/introducao.mp4?v=3" type="video/mp4"></video>
<p class="intro-dica" aria-live="polite">toque para pular</p>
<button class="intro-pular" type="button" hidden>pular introdução</button>`;
    camada.appendChild(caixa);
    const filme = caixa.querySelector('video');
    const dica = caixa.querySelector('.intro-dica');
    const botaoPular = caixa.querySelector('.intro-pular');
    filme.muted = true; filme.defaultMuted = true; filme.playsInline = true;
    const gestos = ['pointerdown', 'keydown', 'wheel', 'touchstart'];
    let acabou = false, espera = 0, aguardando = false;

    function sair(rapido, motivo) {
      if (acabou) return;
      acabou = true;
      diag('introSaiu', motivo || (rapido ? 'pulou' : 'terminou'));
      diag('introTempo', +filme.currentTime.toFixed(2));
      diag('introProntidao', filme.readyState);
      clearTimeout(espera);
      gestos.forEach((g) => window.removeEventListener(g, pularIntro, true));
      window.removeEventListener('click', tocarAoToque, true);
      let feito = false;
      const fim = () => {
        if (feito) return;
        feito = true;
        try { filme.pause(); } catch (e) { /* já parou */ }
        caixa.remove();
        aoTerminar();
      };
      const dur = rapido ? 0.35 : 0.5;
      gsap.to(caixa, { autoAlpha: 0, duration: dur, ease: 'power1.inOut', onComplete: fim });
      setTimeout(fim, dur * 1000 + 250);   /* garantia se a animação atrasar */
    }
    function pularIntro(ev) {
      if (ev.target && ev.target.closest && ev.target.closest('.som-botao')) return;   /* ligar o som não pula */
      if (ev.type === 'keydown' && ['Shift', 'Control', 'Alt', 'Meta', 'Tab'].includes(ev.key)) return;
      sair(true);
    }
    function armarPulo() {
      gestos.forEach((g) => window.addEventListener(g, pularIntro, { capture: true, passive: true }));
    }

    /* vídeo bloqueado: espera um toque para tocar */
    function pedirToque(texto) {
      if (acabou || aguardando || !filme.paused) return;
      aguardando = true;
      diag('intro', texto ? 'portão: ' + texto : 'bloqueado: pediu toque');
      clearTimeout(espera);
      gestos.forEach((g) => window.removeEventListener(g, pularIntro, true));
      caixa.classList.add('parada');
      if (texto) caixa.classList.add('portao');
      dica.textContent = texto || 'toque para assistir';
      botaoPular.hidden = false;
      window.addEventListener('click', tocarAoToque, true);
    }
    function tocarAoToque(ev) {
      if (ev.target === botaoPular) return;          /* o botão tem a própria ação */
      window.removeEventListener('click', tocarAoToque, true);
      aguardando = false;
      caixa.classList.remove('parada', 'portao');
      dica.textContent = 'toque para pular';
      botaoPular.hidden = true;
      let p;
      try { p = filme.play(); } catch (e) { return sair(true); }
      if (p && p.catch) p.catch((e) => sair(true, 'recusou mesmo com toque: ' + (e && e.name)));   /* nem com toque: segue pro envelope */
    }
    botaoPular.addEventListener('click', () => sair(true));

    filme.addEventListener('ended', () => sair(false), { once: true });
    filme.addEventListener('error', () => {
      const e = filme.error;
      diag('introErro', e ? ('código ' + e.code + (e.message ? ': ' + e.message : '')) : 'erro ao carregar o arquivo');
      sair(true, 'erro no vídeo');
    }, true);
    filme.addEventListener('playing', () => {
      clearTimeout(espera);
      if (!acabou) setTimeout(armarPulo, 120);       /* o toque que deu o play não pula */
      espera = setTimeout(() => sair(false), ((filme.duration || 18.4) - filme.currentTime + 3) * 1000);
    }, { once: true });

    if (comPortao) { pedirToque('toque para começar'); return; }

    armarPulo();
    /* não começou em 2,5 s: se já tem vídeo carregado, foi bloqueio → pede toque;
       se ainda está baixando, espera até 12 s antes de desistir */
    const checar = (t0) => {
      if (acabou || aguardando || !filme.paused) return;
      if (filme.readyState >= 2) return pedirToque();
      if (performance.now() - t0 > 12000) return sair(true, 'não carregou em 12 s');
      espera = setTimeout(() => checar(t0), 500);
    };
    const t0 = performance.now();
    espera = setTimeout(() => checar(t0), 2500);
    let pedido;
    diag('intro', 'pedindo para tocar');
    try { pedido = filme.play(); } catch (e) { pedido = null; diag('introPlay', 'falhou: ' + e.name); pedirToque(); }
    if (pedido && pedido.then) pedido.then(() => diag('introPlay', 'tocando'), (e) => { diag('introPlay', 'recusado: ' + (e && e.name)); pedirToque(); });
  }

  function abrir(reduz, aoTerminar) {
    if (comecou) return;                     /* bloqueia só o disparo duplicado */
    comecou = true; aoFim = aoTerminar; reduzir = reduz;
    estado('desatando');
    html.classList.add('abrindo');
    if (navigator.vibrate) { try { navigator.vibrate(12); } catch (e) { /* sem vibração */ } }
    gsap.to('.env-textos', { autoAlpha: 0, y: -10, duration: 0.45, ease: 'power1.in' });

    if (html.classList.contains('sem-video')) return revelar();   /* o vídeo do laço toca mesmo com "Reduzir movimento" */

    if (window.Som) window.Som.efeito('laco');   /* cetim deslizando + abas abrindo, no mesmo toque */
    let pedido;
    try { pedido = video.play(); } catch (e) { return revelar(); }
    if (pedido && pedido.catch) pedido.catch(() => revelar());
    video.addEventListener('timeupdate', () => { if (video && video.currentTime > 1.5 && html.dataset.estado === 'desatando') estado('abrindo'); });
    video.addEventListener('ended', revelar, { once: true });
    /* rede lenta ou vídeo travado: libera o convite mesmo assim */
    seguranca = setTimeout(revelar, ((video.duration || 4) + 2.5) * 1000);
  }

  function revelar() {
    if (revelou) return;
    revelou = true;
    clearTimeout(seguranca);
    estado('revelando');
    const sonda = $('.sonda');
    const FW = sonda.offsetWidth, FH = sonda.offsetHeight;
    const fim = { left: (innerWidth - FW) / 2, top: (innerHeight - FH) / 2, width: FW, height: FH };
    const capa = document.querySelectorAll('.cena:first-child .surge');
    tl = gsap.timeline({ onComplete: finalizar });

    if (reduzir || !palco) {
      tl.set(folha, { xPercent: 0, yPercent: 0, x: 0, y: 0, ...fim, zIndex: 60 })
        .to(palco, { autoAlpha: 0, duration: 0.4 })
        .to(folha, { autoAlpha: 1, duration: 0.4 }, 0.1)
        .to(capa, { opacity: 1, duration: 0.4 }, 0.3);
      return;
    }

    const r = palco.getBoundingClientRect();
    const inicio = { left: r.left + r.width * CARTAO.x, top: r.top + r.height * CARTAO.y, width: r.width * CARTAO.w, height: r.height * CARTAO.h };
    tl.set(folha, { xPercent: 0, yPercent: 0, x: 0, y: 0, ...inicio, zIndex: 60 })
      .to(folha, { autoAlpha: 1, duration: 0.3, ease: 'none' })
      .to(folha, { ...fim, duration: 0.85, ease: 'power3.inOut' }, 0.12)
      .to(palco, { autoAlpha: 0, duration: 0.5, ease: 'power1.in' }, 0.5)
      .to(capa, { opacity: 1, y: 0, duration: 0.6, stagger: 0.08, ease: 'power2.out' }, 0.55);
  }

  function finalizar() {
    descartar();
    html.classList.remove('abrindo');
    if (aoFim) aoFim();
  }

  /* Tira o vídeo de cena e devolve a folha ao tamanho natural (CSS) */
  function descartar() {
    clearTimeout(seguranca);
    if (video) { try { video.pause(); video.removeAttribute('src'); video.load(); } catch (e) { /* já saiu */ } }
    const camada = $('#camada-envelope');
    if (camada) camada.innerHTML = '';
    const fo = $('#folha');
    if (fo && window.gsap) gsap.set(fo, { clearProps: 'all' });
    palco = video = null;
  }

  /* Pular: abre (se ainda não abriu) e vai direto ao convite */
  function pular(disparar) {
    if (!comecou && disparar) disparar();
    if (video) { try { video.pause(); } catch (e) { /* sem vídeo */ } }
    revelar();
    if (tl) tl.progress(1);
  }

  window.Envelope = { montar, introducao, abrir, pular, descartar };
})();
