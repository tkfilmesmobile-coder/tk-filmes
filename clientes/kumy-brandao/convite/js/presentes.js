/* Lista de presentes: monta a página a partir do config.js.
   Ordem: capa → orientação → inspirações → paleta → um bloco por ambiente → encerramento.
   Os fundos alternam papel claro e oliva (manual, seção 08), e cada bloco entra por baixo
   do anterior com uma borda de papel rasgado de verdade (img/rasgo-*.webp, com fibras). Ambientes vêm do array do config: incluir, tirar ou
   renomear lá muda a página sem tocar aqui.
   Reserva, seleção e pagamento ficam para depois: cada item já leva data-item
   (um identificador estável) para quando essa parte for definida. */
(function () {
  'use strict';

  const C = window.CONVITE || {};
  const P = C.presentes || {};
  const ca = C.casal || {};
  const O = window.Orn;
  const esc = O.esc;
  const TONS = ['claro', 'oliva'];

  const slug = (s) => String(s || '').toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, '').replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '');

  /* Bloco com borda rasgada no topo (menos o primeiro) */
  let n = 0;
  function bloco(tom, id, rotulo, miolo, extra) {
    /* cada borda mostra um trecho diferente da mesma tira: nunca o mesmo desenho duas vezes seguidas */
    const borda = n ? `<img class="rasgo" src="../img/rasgo-${tom}.webp" alt="" aria-hidden="true" style="object-position:${(n * 37) % 100}% 0">` : '';
    n++;
    return `<section class="sec ${tom} ${extra || ''}" id="${id}" aria-label="${esc(rotulo)}">${borda}${miolo}</section>`;
  }

  function montar() {
    O.aplicar();
    const partes = [];
    let t = 0;
    const proximo = () => TONS[(++t) % 2];

    /* Capa */
    const ini = ca.iniciais || ['', ''];
    partes.push(bloco('claro', 'topo', 'Capa', `
      <img class="orn orn-a" src="../img/canto-a.webp" alt="" aria-hidden="true">
      <img class="orn orn-b" src="../img/canto-b.webp" alt="" aria-hidden="true">
      <div class="monograma rev"><img src="../img/guirlanda.webp" alt=""><span class="ini ini-1">${esc(ini[0])}</span><span class="mono-e">&amp;</span><span class="ini ini-2">${esc(ini[1])}</span></div>
      <h1 class="titulo-capa rev">${esc(P.titulo || 'Lista de presentes')}</h1>
      <p class="nomes-capa rev">${esc(ca.nome1)} &amp; ${esc(ca.nome2)}</p>
      <p class="familia rev">${esc(ca.familia)}</p>`, 'capa'));

    /* Orientação */
    const ori = P.orientacao || {};
    partes.push(bloco(proximo(), 'orientacao', ori.titulo || 'Orientação', `
      <h2 class="titulo rev">${esc(ori.titulo || 'Para você')}</h2>
      <div class="texto">${(ori.textos || []).map((p) => `<p class="rev">${esc(p)}</p>`).join('')}</div>
      <span class="fio rev" aria-hidden="true"></span>`));

    /* Inspirações */
    if ((P.inspiracoes || []).length) {
      const pecas = P.inspiracoes.map((it, i) => {
        const arte = it.imagem
          ? `<img class="foto-recorte" src="${esc(it.imagem)}" alt="" loading="lazy" decoding="async" width="240" height="240">`
          : window.Ilustra.desenhar(it.objeto);
        return `<figure class="peca rev" style="--g:${[-4, 3, -2, 4, -3, 2][i % 6]}deg">${arte}<figcaption>${esc(it.nome)}</figcaption></figure>`;
      }).join('');
      partes.push(bloco(proximo(), 'inspiracoes', 'Inspirações', `
        <h2 class="titulo rev">Inspirações</h2>
        <p class="sub rev">Algumas ideias do estilo que gostamos.</p>
        <div class="painel">${pecas}</div>`));
    }

    /* Paleta */
    if ((P.paleta || []).length) {
      partes.push(bloco(proximo(), 'paleta', 'Paleta de cores', `
        <h2 class="titulo rev">Paleta de cores</h2>
        <p class="sub rev">As cores que escolhemos para a casa.</p>
        <ul class="paleta">${P.paleta.map((c) => `<li class="rev"><span class="amostra" style="background:${/^#[0-9a-f]{3,8}$/i.test(c.cor) ? c.cor : '#ccc'}"></span>${esc(c.nome)}</li>`).join('')}</ul>`));
    }

    /* Ambientes */
    (P.ambientes || []).forEach((amb) => {
      const id = 'amb-' + slug(amb.nome);
      const itens = (amb.itens || []).map((it) => {
        const nome = typeof it === 'string' ? it : it.nome;
        const obs = typeof it === 'object' && it.obs ? `<small>${esc(it.obs)}</small>` : '';
        return `<li data-item="${esc(slug(amb.nome) + '/' + slug(nome))}">${esc(nome)}${obs}</li>`;
      }).join('');
      partes.push(bloco(proximo(), id, amb.nome, `
        <h2 class="titulo rev">${esc(amb.nome)}</h2>
        <ul class="itens rev">${itens}</ul>`, 'ambiente'));
    });

    /* Encerramento */
    partes.push(bloco(proximo(), 'fim', 'Encerramento', `
      <p class="obrigada rev">${esc(P.agradecimento || '')}</p>
      <span class="fio rev" aria-hidden="true"></span>
      <p class="familia rev">${esc(ca.nome1)} &amp; ${esc(ca.nome2)}</p>
      <a class="bt cheio rev" href="../index.html">${O.icone.voltar}<span>Voltar ao convite</span></a>`, 'fim'));

    document.getElementById('caderno').innerHTML = partes.join('');

    /* Sumário de ambientes: atalho para quem já sabe o que procura */
    const amb = (P.ambientes || []);
    if (amb.length > 2) {
      const nav = document.createElement('nav');
      nav.className = 'atalhos rev';
      nav.setAttribute('aria-label', 'Ambientes');
      nav.innerHTML = amb.map((a) => `<a href="#amb-${slug(a.nome)}">${esc(a.nome)}</a>`).join('');
      const pal = document.getElementById('paleta') || document.getElementById('inspiracoes');
      if (pal) pal.appendChild(nav);
    }

    revelar();
  }

  /* Entrada suave de cada bloco ao aparecer na tela (some se a pessoa prefere menos movimento) */
  function revelar() {
    const els = document.querySelectorAll('.rev');
    if (!('IntersectionObserver' in window) || window.matchMedia('(prefers-reduced-motion: reduce)').matches) {
      els.forEach((e) => e.classList.add('vis'));
      return;
    }
    const obs = new IntersectionObserver((ents) => {
      ents.forEach((en) => { if (en.isIntersecting) { en.target.classList.add('vis'); obs.unobserve(en.target); } });
    }, { rootMargin: '0px 0px -8% 0px', threshold: 0.05 });
    els.forEach((e) => obs.observe(e));
  }

  montar();
})();
