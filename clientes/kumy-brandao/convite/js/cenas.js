/* Cenas do convite: monta o conteúdo a partir do config.js e liga à rolagem.
   A rolagem é nativa: o progresso do dedo/mouse move uma linha do tempo
   (GSAP ScrollTrigger) que troca as cenas dentro da folha, sem encaixe forçado.
   Uma cena só começa a entrar depois que a anterior saiu: texto nunca sobrepõe texto. */
(function () {
  'use strict';

  const html = document.documentElement;
  const reduz = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  let lista = [], tl = null, st = null, atual = -1, salvarPos = 0;

  const esc = (v) => window.Orn.esc(v);
  const MESES = ['janeiro', 'fevereiro', 'março', 'abril', 'maio', 'junho', 'julho', 'agosto', 'setembro', 'outubro', 'novembro', 'dezembro'];
  const SEMANA = ['domingo', 'segunda', 'terça', 'quarta', 'quinta', 'sexta', 'sábado'];

  function lerData(txt) {
    const m = /^(\d{4})-(\d{2})-(\d{2})(?:T(\d{2}):(\d{2}))?/.exec(txt || '');
    if (!m) return null;
    return { d: new Date(+m[1], +m[2] - 1, +m[3]), hora: m[4] ? `${+m[4]}h${m[5] !== '00' ? m[5] : ''}` : '' };
  }

  /* Acesso circular (manual, seção 06). Sem link ainda: aparece, mas avisa "em breve" */
  function botao(href, icone, rotulo, classe, externo) {
    if (!href) {
      return `<span class="acesso surge" aria-disabled="true" role="link" aria-label="${esc(rotulo)}: em breve"><span class="roda">${icone}</span><span>${esc(rotulo)}<small>em breve</small></span></span>`;
    }
    const alvo = externo ? ' target="_blank" rel="noopener"' : '';
    return `<a class="acesso surge ${classe || ''}" href="${esc(href)}"${alvo}><span class="roda">${icone}</span><span>${esc(rotulo)}</span></a>`;
  }
  const FIO = '<span class="fio surge" aria-hidden="true"></span>';

  function cenasDoConfig() {
    const C = window.CONVITE || {};
    const ca = C.casal || {}, cv = C.convite || {}, lo = C.local || {}, wz = C.whatsapp || {}, pr = C.presentes || {};
    const ini = ca.iniciais || ['', ''];
    const I = window.Orn.icone;
    const out = [];

    out.push({
      id: 'inicio', nome: 'Início',
      html: `<div class="monograma surge"><img src="img/guirlanda.webp" alt="" decoding="async"><span class="ini ini-1">${esc(ini[0])}</span><span class="mono-e">&amp;</span><span class="ini ini-2">${esc(ini[1])}</span></div>
<h1 class="nomes surge"><span>${esc(ca.nome1)}</span><span class="amp">&amp;</span><span>${esc(ca.nome2)}</span></h1>
<p class="familia surge">${esc(ca.familia)}</p>`
    });

    out.push({
      id: 'convite', nome: 'Convite',
      html: `<p class="chamada surge">${esc(cv.abertura)}</p>${FIO}` +
        (cv.antes ? `<p class="texto antes surge">${esc(cv.antes)}</p>` : '') +
        (cv.evento ? `<h2 class="evento surge">${esc(cv.evento)}</h2>` : '') +
        `<p class="texto surge">${esc(cv.texto)}</p>`
    });

    const dt = lerData(C.evento && C.evento.data);
    out.push({
      id: 'quando', nome: 'Quando',
      html: dt
        ? `<p class="rotulo surge">Quando</p>
<div class="data surge"><span class="lado">${SEMANA[dt.d.getDay()]}</span><span class="dia">${dt.d.getDate()}</span><span class="lado">${esc(dt.hora) || '&nbsp;'}</span></div>
<p class="mes-ano surge">${MESES[dt.d.getMonth()]} · ${dt.d.getFullYear()}</p>`
        : `<p class="rotulo surge">Quando</p><p class="breve surge">Data em breve</p><p class="falta surge">Assim que estiver confirmada, ela aparece aqui.</p>`
    });

    out.push({
      id: 'onde', nome: 'Onde',
      html: lo.nome
        ? `<p class="rotulo surge">Onde</p><p class="local-nome surge">${esc(lo.nome)}</p>` +
          (lo.endereco || lo.cidade ? `<p class="endereco surge">${[lo.endereco, lo.cidade].filter(Boolean).flatMap((t) => t.split(' · ')).map(esc).join('<br>')}</p>` : '') +
          (C.traje ? `<p class="traje surge">Traje: ${esc(C.traje)}</p>` : '')
        : `<p class="rotulo surge">Onde</p><p class="breve surge">Local em breve</p>` + (C.traje ? `<p class="traje surge">Traje: ${esc(C.traje)}</p>` : '')
    });

    const num = String(wz.numero || '').replace(/\D/g, '');
    const hrefW = num ? `https://wa.me/${num}${wz.mensagem ? '?text=' + encodeURIComponent(wz.mensagem) : ''}` : '';
    const hrefM = lo.mapa || (lo.nome ? 'https://www.google.com/maps/search/?api=1&query=' + encodeURIComponent([lo.nome, lo.endereco, lo.cidade].filter(Boolean).join(', ')) : '');
    out.push({
      id: 'fim', nome: 'Presença',
      html: `<p class="recado surge">${esc(C.recado)}</p>
${FIO}
${C.confirmacao ? '<button type="button" class="bt-confirmar surge">Confirmar presença</button>' : ''}
<nav class="acessos" aria-label="Ações do convite">
${botao(hrefW, I.whatsapp, wz.rotulo || 'WhatsApp', '', true)}
${botao(hrefM, I.local, 'Localização', '', true)}
${botao(pr.link, I.presente, pr.rotulo || 'Lista de presentes', 'bt-presentes', false)}
</nav>
<p class="assina surge">${esc(ca.nome1)} &amp; ${esc(ca.nome2)}</p>`
    });
    return out;
  }

  function montar(semAnim) {
    lista = cenasDoConfig();
    const alvo = document.getElementById('camada-conteudo');
    alvo.innerHTML = lista.map((c) => `<section class="cena" id="cena-${c.id}" aria-label="${esc(c.nome)}">${c.html}</section>`).join('');
    lista.forEach((c) => { c.el = document.getElementById('cena-' + c.id); c.itens = c.el.querySelectorAll('.surge'); });
    if (!semAnim && window.gsap) gsap.set(alvo.querySelectorAll('.surge'), { opacity: 0 });

    const presentes = alvo.querySelector('a.bt-presentes');
    if (presentes) presentes.addEventListener('click', (ev) => {
      if (ev.metaKey || ev.ctrlKey || ev.shiftKey || !window.gsap) return;
      ev.preventDefault();
      guardarPosicao();
      try { sessionStorage.setItem('kb-volta', '1'); } catch (e) { /* sem storage */ }   /* só a volta da lista pula a introdução */
      gsap.to(alvo, { opacity: 0, y: -16, duration: 0.35, ease: 'power1.in', onComplete: () => { location.href = presentes.href; } });
    });
    /* Voltou pelo botão "voltar" do navegador (página restaurada do cache) */
    window.addEventListener('pageshow', (ev) => { if (ev.persisted && window.gsap) gsap.set(alvo, { opacity: 1, y: 0 }); });
  }

  function guardarPosicao() {
    try { sessionStorage.setItem('kb-pos', String(Math.round(window.scrollY))); } catch (e) { /* sem storage */ }
  }

  function marcar() {
    if (!tl) return;
    const t = tl.time();
    let idx = 0, melhor = Infinity;
    lista.forEach((c, i) => { const d = Math.abs(tl.labels[c.id] - t); if (d < melhor) { melhor = d; idx = i; } });
    if (idx !== atual) {
      atual = idx;
      lista.forEach((c, i) => c.el.classList.toggle('ativa', i === idx));
      document.querySelectorAll('.pontos button').forEach((b, i) => b.setAttribute('aria-current', i === idx ? 'true' : 'false'));
    }
    document.querySelector('.deslize').classList.toggle('ver', tl.progress() < 0.02);
    const agora = Date.now();
    if (agora - salvarPos > 400) { salvarPos = agora; guardarPosicao(); }
  }

  function irPara(id, suave) {
    if (!st) return;
    window.scrollTo({ top: st.labelToScroll(id), behavior: suave && !reduz ? 'smooth' : 'auto' });
  }

  /* Liga a rolagem. opcoes.posicao: volta ao ponto de leitura salvo */
  function ativar(opcoes) {
    opcoes = opcoes || {};
    html.classList.remove('fechado');
    html.classList.add('aberto');
    html.dataset.estado = 'ativo';
    const trilho = document.getElementById('trilho');
    trilho.style.setProperty('--n', lista.length);
    gsap.set(lista[0].itens, { opacity: 1, y: 0 });

    tl = gsap.timeline({ paused: true, onUpdate: marcar });
    tl.addLabel(lista[0].id).to({}, { duration: 0.5 });
    for (let i = 1; i < lista.length; i++) {
      tl.to(lista[i - 1].itens, { opacity: 0, y: reduz ? 0 : -24, duration: 0.4, stagger: 0.03, ease: 'power1.in' })
        .fromTo(lista[i].itens, { opacity: 0, y: reduz ? 0 : 30 }, { opacity: 1, y: 0, duration: 0.5, stagger: 0.06, ease: 'power2.out', immediateRender: false }, '+=0.05')
        .addLabel(lista[i].id)
        .to({}, { duration: 0.5 });
    }

    const pontos = document.querySelector('.pontos');
    pontos.innerHTML = lista.map((c) => `<button type="button" aria-label="Ir para: ${esc(c.nome)}"></button>`).join('');
    pontos.querySelectorAll('button').forEach((b, i) => b.addEventListener('click', () => irPara(lista[i].id, true)));

    st = ScrollTrigger.create({
      trigger: trilho, start: 'top top', end: 'bottom bottom',
      animation: tl, scrub: reduz ? true : 0.5,
      onRefresh: marcar
    });

    /* Teclado: ao focar algo de uma cena escondida, a rolagem vai até ela */
    document.getElementById('camada-conteudo').addEventListener('focusin', (ev) => {
      const cena = ev.target.closest('.cena');
      if (cena && !cena.classList.contains('ativa')) irPara(cena.id.replace('cena-', ''), false);
    });

    ScrollTrigger.refresh();
    if (opcoes.posicao) window.scrollTo(0, opcoes.posicao);
    marcar();
    gsap.to(pontos, { autoAlpha: 1, duration: 0.6, delay: 0.2 });
    const folha = document.getElementById('folha');
    if (folha && !opcoes.posicao) folha.focus({ preventScroll: true });
  }

  window.Cenas = { montar, ativar };
})();
