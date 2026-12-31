/* Envelope e fita.
   - O envelope é feito de 3 peças independentes (traseira, bolso, aba) + selo de cera.
   - A fita é desenhada em SVG a cada quadro: faixas, alças, pontas e nó são curvas
     calculadas, então ela dobra, balança e escorrega em vez de só sumir.
   - Linha do tempo (relatório v1.1, seção 08): toque 0–0,2 s · nó 0,15–1,15 · fita
     0,65–1,6 · aba 1,35–2,3 · cartão 2,0–2,9 · primeiros textos 2,5–3,3. */
(function () {
  'use strict';

  const $ = (s) => document.querySelector(s);
  const html = document.documentElement;
  const st = { tug: 0, pl: 0, pr: 0, kn: 1, r: 0 };
  let traseira, frente, aba, sombraAba, folha, svg, grupo, pecas = {}, no;
  let vivo = false, tl = null;

  /* ---------- desenho do envelope ---------- */

  function grao(w, h) {
    return window.Orn.grao ? `<image href="${window.Orn.grao}" x="0" y="0" width="${w}" height="${h}" preserveAspectRatio="none" opacity=".5" style="mix-blend-mode:multiply"/>` : '';
  }

  function svgFrente() {
    return `<svg viewBox="0 0 100 140" preserveAspectRatio="none"><defs>
<linearGradient id="eLado" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#4c5636"/><stop offset="1" stop-color="#5a6443"/></linearGradient>
<linearGradient id="eLado2" x1="1" y1="0" x2="0" y2="0"><stop offset="0" stop-color="#4a5435"/><stop offset="1" stop-color="#566040"/></linearGradient>
<linearGradient id="eBase" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="#57613e"/><stop offset="1" stop-color="#69744f"/></linearGradient>
<filter id="eBlur" x="-20%" y="-20%" width="140%" height="160%"><feGaussianBlur stdDeviation="2"/></filter>
<clipPath id="eBolso"><path d="M0 0L50 74L100 0V140H0Z"/></clipPath></defs>
<g clip-path="url(#eBolso)">
<path d="M0 0L50 74L100 0V140H0Z" fill="#525c3b"/>
<path d="M0 0L50 76L0 140Z" fill="url(#eLado)"/>
<path d="M100 0L50 76L100 140Z" fill="url(#eLado2)"/>
<path d="M0 140L49 79Q50 78 51 79L100 140Z" fill="url(#eBase)"/>
<path d="M0 140L49 79Q50 78 51 79L100 140" fill="none" stroke="rgba(255,255,255,.16)" stroke-width="1" vector-effect="non-scaling-stroke"/>
<path class="sombra-aba" d="M0 0H100L52 85Q50 88 48 85Z" fill="#141709" opacity=".38" filter="url(#eBlur)"/>
${grao(100, 140)}</g></svg>`;
  }

  function svgAbaFora() {
    return `<svg viewBox="0 0 100 81.2" preserveAspectRatio="none"><defs>
<linearGradient id="aFora" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#5b6544"/><stop offset="1" stop-color="#68724d"/></linearGradient>
<clipPath id="aClip"><path d="M0 0H100L53.5 77Q50 81.2 46.5 77Z"/></clipPath></defs>
<g clip-path="url(#aClip)"><path d="M0 0H100L53.5 77Q50 81.2 46.5 77Z" fill="url(#aFora)"/>${grao(100, 81.2)}</g>
<path d="M0 0L46.5 77Q50 81.2 53.5 77L100 0" fill="none" stroke="rgba(255,255,255,.2)" stroke-width="1" vector-effect="non-scaling-stroke"/></svg>`;
  }

  function svgAbaDentro() {
    const forro = window.Orn.forroDado || '';
    return `<svg viewBox="0 0 100 81.2" preserveAspectRatio="none"><defs>
<pattern id="pForro" width="14" height="14" patternUnits="userSpaceOnUse"><image href="${forro}" width="14" height="14"/></pattern></defs>
<path d="M0 81.2H100L53.5 4.2Q50 0 46.5 4.2Z" fill="#464f33"/>
<path d="M6 81.2H94L52.2 12Q50 9 47.8 12Z" fill="#f3ecdc"/>
<path d="M6 81.2H94L52.2 12Q50 9 47.8 12Z" fill="url(#pForro)"/></svg>`;
  }

  function svgSelo(ini) {
    const r = window.Orn.semente(17);
    const pts = [];
    for (let i = 0; i < 30; i++) {
      const a = i / 30 * Math.PI * 2;
      const rad = 44 + (r() - 0.5) * 4.5 + (i % 7 === 0 ? 2.2 : 0);
      pts.push([50 + Math.cos(a) * rad, 50 + Math.sin(a) * rad]);
    }
    const letras = `${window.Orn.esc(ini[0])}<tspan dx="3">${window.Orn.esc(ini[1])}</tspan>`;
    return `<svg viewBox="0 0 100 100"><defs>
<radialGradient id="sCera" cx=".38" cy=".32" r=".78"><stop offset="0" stop-color="#d8bb83"/><stop offset=".45" stop-color="#b08d57"/><stop offset="1" stop-color="#77592f"/></radialGradient>
<filter id="sBlur" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="2.4"/></filter></defs>
<ellipse cx="51" cy="55" rx="43" ry="42" fill="rgba(20,15,5,.4)" filter="url(#sBlur)"/>
<path d="${curvaFechada(pts)}" fill="url(#sCera)"/>
<circle cx="50" cy="50" r="31" fill="none" stroke="rgba(70,50,20,.4)" stroke-width="2.2"/>
<circle cx="49.2" cy="49.2" r="31" fill="none" stroke="rgba(255,240,205,.32)" stroke-width="1"/>
<text x="49.2" y="59.2" text-anchor="middle" font-family="Cormorant Garamond, Georgia, serif" font-style="italic" font-weight="500" font-size="29" fill="rgba(255,240,205,.45)">${letras}</text>
<text x="50" y="60" text-anchor="middle" font-family="Cormorant Garamond, Georgia, serif" font-style="italic" font-weight="500" font-size="29" fill="#6a4f27">${letras}</text></svg>`;
  }

  /* ---------- curvas ---------- */

  const f = (n) => Math.round(n * 10) / 10;

  function curva(p) {
    let d = `M${f(p[0][0])} ${f(p[0][1])}`;
    for (let i = 0; i < p.length - 1; i++) {
      const p0 = p[i - 1] || p[i], p1 = p[i], p2 = p[i + 1], p3 = p[i + 2] || p2;
      d += `C${f(p1[0] + (p2[0] - p0[0]) / 6)} ${f(p1[1] + (p2[1] - p0[1]) / 6)} ${f(p2[0] - (p3[0] - p1[0]) / 6)} ${f(p2[1] - (p3[1] - p1[1]) / 6)} ${f(p2[0])} ${f(p2[1])}`;
    }
    return d;
  }

  function curvaFechada(p) {
    const n = p.length;
    let d = `M${f(p[0][0])} ${f(p[0][1])}`;
    for (let i = 0; i < n; i++) {
      const p0 = p[(i - 1 + n) % n], p1 = p[i], p2 = p[(i + 1) % n], p3 = p[(i + 2) % n];
      d += `C${f(p1[0] + (p2[0] - p0[0]) / 6)} ${f(p1[1] + (p2[1] - p0[1]) / 6)} ${f(p2[0] - (p3[0] - p1[0]) / 6)} ${f(p2[1] - (p3[1] - p1[1]) / 6)} ${f(p2[0])} ${f(p2[1])}`;
    }
    return d + 'Z';
  }

  const suave = (a, b, x) => { const t = Math.min(1, Math.max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t); };

  /* ---------- fita ---------- */

  const NOMES = ['hL', 'hR', 'cL', 'cR', 'aL', 'aR'];
  const SVGNS = 'http://www.w3.org/2000/svg';

  function montarFita() {
    svg.innerHTML = `<defs><linearGradient id="gSeda" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="54" y2="34" spreadMethod="reflect">
<stop offset="0" stop-color="#f7f0e1"/><stop offset=".4" stop-color="#e2cfab"/><stop offset=".62" stop-color="#fcf8ef"/><stop offset="1" stop-color="#d2bb8f"/></linearGradient></defs>`;
    grupo = document.createElementNS(SVGNS, 'g');
    svg.appendChild(grupo);
    NOMES.forEach((n) => {
      const g = document.createElementNS(SVGNS, 'g');
      const camadas = ['sombra', 'base', 'face', 'brilho'].map((c) => {
        const p = document.createElementNS(SVGNS, 'path');
        p.setAttribute('fill', 'none');
        p.setAttribute('stroke-linejoin', 'round');
        p.setAttribute('stroke', { sombra: 'rgba(25,20,8,.24)', base: '#b5965f', face: 'url(#gSeda)', brilho: 'rgba(255,255,255,.45)' }[c]);
        g.appendChild(p);
        return p;
      });
      grupo.appendChild(g);
      pecas[n] = { g, camadas };
    });
    no = document.createElementNS(SVGNS, 'g');
    no.innerHTML = '<rect class="ns" fill="rgba(25,20,8,.25)"/><rect class="nb" fill="url(#gSeda)" stroke="#b5965f"/><path class="nd" fill="none" stroke="rgba(150,120,70,.45)"/>';
    grupo.appendChild(no);
  }

  function pintar(nome, d, w, alfa) {
    const p = pecas[nome];
    if (!d || alfa <= 0.01) { p.g.style.display = 'none'; return; }
    p.g.style.display = '';
    p.g.setAttribute('opacity', alfa.toFixed(3));
    const [s, b, fa, br] = p.camadas;
    s.setAttribute('d', d); s.setAttribute('stroke-width', f(w * 1.08)); s.setAttribute('transform', `translate(0 ${f(w * 0.14)})`);
    b.setAttribute('d', d); b.setAttribute('stroke-width', f(w));
    fa.setAttribute('d', d); fa.setAttribute('stroke-width', f(w * 0.84));
    br.setAttribute('d', d); br.setAttribute('stroke-width', f(w * 0.09));
  }

  function geo() {
    const b = traseira.getBoundingClientRect();
    return { x: b.left, y: b.top, w: b.width, h: b.height };
  }

  /* Faixa reta que, ao soltar, escorrega para fora ondulando */
  function faixa(nome, a, b, dx, dy, onda, fase, t, w, alfa) {
    const pts = [];
    const vx = b[0] - a[0], vy = b[1] - a[1], len = Math.hypot(vx, vy) || 1;
    const nx = -vy / len, ny = vx / len;
    for (let i = 0; i <= 10; i++) {
      const s = i / 10;
      const off = onda * Math.sin(s * Math.PI * 2.2 - t * 6 + fase) * Math.sin(s * Math.PI);
      pts.push([a[0] + vx * s + nx * off + dx, a[1] + vy * s + ny * off + dy]);
    }
    pintar(nome, curva(pts), w, alfa);
  }

  /* Ponta solta: balança com atraso ao longo do comprimento (mais na ponta) */
  function cauda(nome, K, ang, len, t, fase, lado, cai, w, E, alfa, onda) {
    const a = ang * Math.PI / 180, ux = Math.cos(a), uy = Math.sin(a), nx = -uy, ny = ux;
    const pts = [];
    for (let i = 0; i <= 9; i++) {
      const s = i / 9;
      const bal = Math.sin(s * 2.6 - t * 1.8 + fase) * w * 0.34 * s + Math.sin(s * 5 - t * 7 + fase) * onda * 0.5 * s;
      pts.push([
        K[0] + ux * len * s + nx * bal + lado * E.w * 0.38 * cai * (0.4 + s * 0.6),
        K[1] + uy * len * s + ny * bal + E.h * 0.85 * cai
      ]);
    }
    pintar(nome, curva(pts), w, alfa);
  }

  /* Alça do laço: uma gota de fita que sai e volta ao nó */
  function alca(nome, K, ang, L, abre, dx, dy, w, alfa) {
    if (L < 1.5) { pintar(nome, null, w, 0); return; }
    const a = ang * Math.PI / 180, ux = Math.cos(a), uy = Math.sin(a), nx = -uy, ny = ux;
    const P = (x, y) => `${f(x + dx)} ${f(y + dy)}`;
    const T = [K[0] + ux * L, K[1] + uy * L];
    const d = `M${P(K[0], K[1])}` +
      `C${P(K[0] + ux * L * .35 + nx * L * abre, K[1] + uy * L * .35 + ny * L * abre)} ${P(T[0] + nx * L * abre * .65, T[1] + ny * L * abre * .65)} ${P(T[0], T[1])}` +
      `C${P(T[0] - nx * L * abre * .65, T[1] - ny * L * abre * .65)} ${P(K[0] + ux * L * .35 - nx * L * abre, K[1] + uy * L * .35 - ny * L * abre)} ${P(K[0], K[1])}`;
    pintar(nome, d, w, alfa);
  }

  function desenhar(t) {
    const E = geo();
    if (!E.w) return;
    const w = E.w * 0.08;
    const K = [E.x + E.w / 2, E.y + E.h * 0.56 + st.tug * 2.5];
    const r = st.r, e = r * r;
    const onda = w * 1.1 * Math.sin(Math.PI * Math.min(1, r * 1.15));
    const alfa = 1 - suave(0.4, 1, r);
    const esc = 1 + 0.06 * st.tug;

    faixa('hL', K, [E.x - w * 0.2, K[1]], -E.w * 1.05 * e, E.h * 0.1 * e, onda, 0.6, t, w, alfa);
    faixa('hR', K, [E.x + E.w + w * 0.2, K[1]], E.w * 1.05 * e, E.h * 0.1 * e, onda, 2.3, t, w, alfa);

    const Lt = E.w * 0.34 * esc;
    cauda('cL', K, 116, Lt + st.pl * E.w * 0.12, t, 0, -1, e, w, E, alfa, onda);
    cauda('cR', K, 64, Lt, t, 1.3, 1, e, w, E, alfa, onda);

    const L = E.w * 0.27 * esc;
    const balanco = Math.sin(t * 1.2) * 2;
    alca('aL', K, 200 + balanco, L * (1 - st.pl), 0.62 * (1 - st.pl), -E.w * 0.3 * e, E.h * 0.85 * e, w, alfa);
    alca('aR', K, -20 + 84 * st.pr - balanco, L * (1 + 0.3 * st.pr), 0.62 * (1 - 0.85 * st.pr), E.w * 0.3 * e, E.h * 0.85 * e, w, alfa);

    const k = st.kn;
    if (k > 0.02) {
      no.style.display = '';
      no.setAttribute('transform', `translate(${f(K[0])} ${f(K[1])}) rotate(-4) scale(${k.toFixed(3)})`);
      const nw = w * 1.25, nh = w * 1.1;
      const [ns, nb, nd] = no.children;
      [ns, nb].forEach((el) => { el.setAttribute('x', f(-nw / 2)); el.setAttribute('y', f(-nh / 2)); el.setAttribute('width', f(nw)); el.setAttribute('height', f(nh)); el.setAttribute('rx', f(w * 0.3)); });
      ns.setAttribute('transform', `translate(0 ${f(w * 0.15)})`);
      nb.setAttribute('stroke-width', f(w * 0.08));
      nd.setAttribute('d', `M${f(-nw * .18)} ${f(-nh * .38)}Q${f(-nw * .05)} 0 ${f(-nw * .16)} ${f(nh * .38)}M${f(nw * .2)} ${f(-nh * .36)}Q${f(nw * .08)} 0 ${f(nw * .18)} ${f(nh * .36)}`);
      nd.setAttribute('stroke-width', f(w * 0.06));
    } else {
      no.style.display = 'none';
    }
  }

  function tick() { if (vivo) desenhar(performance.now() / 1000); }

  /* ---------- posição do cartão dentro do envelope ---------- */

  function posicionarFolha() {
    const E = geo();
    gsap.set(folha, { left: '50%', top: '50%', xPercent: -50, yPercent: -50, x: 0, y: E.h * 0.05, width: E.w * 0.9, height: E.h * 0.86 });
  }

  function aoRedimensionar() {
    if (html.dataset.estado === 'fechado') posicionarFolha();
  }

  /* ---------- API ---------- */

  function montar() {
    const C = window.CONVITE || {};
    const ini = (C.casal && C.casal.iniciais) || ['', ''];
    const camada = $('#camada-envelope');
    camada.innerHTML =
      `<div class="env env-traseira"></div>` +
      `<div class="env env-frente">${svgFrente()}<p class="para"></p></div>` +
      `<div class="env env-aba"><div class="aba-face aba-fora">${svgAbaFora()}</div><div class="aba-face aba-dentro">${svgAbaDentro()}</div><div class="selo">${svgSelo(ini)}</div></div>`;
    let para = '';
    try { para = (new URLSearchParams(location.search).get('para') || '').trim().slice(0, 40); } catch (e) { /* sem query */ }
    camada.querySelector('.para').textContent = para ? `Para ${para}` : (C.paraPadrao || '');

    traseira = camada.querySelector('.env-traseira');
    frente = camada.querySelector('.env-frente');
    aba = camada.querySelector('.env-aba');
    sombraAba = camada.querySelector('.sombra-aba');
    folha = $('#folha');
    svg = $('#camada-animacao');

    montarFita();
    posicionarFolha();
    gsap.set(aba, { transformPerspective: 1100 });
    window.addEventListener('resize', aoRedimensionar);
    vivo = true;
    gsap.ticker.add(tick);
  }

  function estado(nome) { html.dataset.estado = nome; }

  function abrir(reduz, aoTerminar) {
    if (tl) return;                       /* bloqueia só o disparo duplicado */
    estado('desatando');
    html.classList.add('abrindo');
    if (navigator.vibrate) { try { navigator.vibrate(12); } catch (e) { /* sem vibração */ } }

    const E = geo();
    const sonda = $('.sonda');
    const FW = sonda.offsetWidth, FH = sonda.offsetHeight;
    const envs = [traseira, frente, aba];
    const capa = document.querySelectorAll('.cena:first-child .surge');
    tl = gsap.timeline({ onComplete: () => finalizar(aoTerminar) });

    if (reduz) {
      tl.to([svg, ...envs], { opacity: 0, duration: 0.4 })
        .set(folha, { width: FW, height: FH, y: 0, opacity: 0, zIndex: 60 })
        .to(folha, { opacity: 1, duration: 0.4 })
        .to(capa, { opacity: 1, duration: 0.4 }, '<');
      return;
    }

    tl.to(st, { tug: 1, duration: 0.12, ease: 'power2.out' }, 0)
      .to(st, { tug: 0, duration: 0.25, ease: 'power2.inOut' }, 0.12)
      .to(st, { pl: 1, duration: 0.6, ease: 'power2.in' }, 0.15)
      .to(st, { pr: 1, duration: 0.6, ease: 'power2.inOut' }, 0.45)
      .to(st, { kn: 0, duration: 0.3, ease: 'power2.in' }, 0.85)
      .to(st, { r: 1, duration: 0.95, ease: 'power1.in' }, 0.65)
      .to(envs, { scale: 1.012, duration: 0.22, yoyo: true, repeat: 1, ease: 'sine.inOut' }, 0.9)
      .call(estado, ['abrindo'], 1.35)
      .to(sombraAba, { opacity: 0, duration: 0.5 }, 1.35)
      .to(aba, { rotationX: 180, duration: 0.95, ease: 'power2.inOut' }, 1.35)
      .set(aba, { zIndex: 15 }, 1.83)                 /* passou de 90°: aba vai para trás do cartão */
      .call(estado, ['revelando'], 2.0)
      .to(folha, { y: -E.h * 0.3, duration: 0.6, ease: 'power2.out' }, 2.0)
      .to(envs, { y: E.h * 0.75, duration: 0.6, ease: 'power2.inOut' }, 2.05)
      .set(folha, { zIndex: 60 }, 2.62)               /* cartão já saiu do bolso: vem para a frente */
      .to(envs, { y: '+=' + window.innerHeight, opacity: 0, duration: 0.7, ease: 'power2.in' }, 2.62)
      .to(folha, { width: FW, height: FH, y: 0, duration: 0.75, ease: 'power3.inOut' }, 2.55)
      .to(capa, { opacity: 1, y: 0, duration: 0.6, stagger: 0.08, ease: 'power2.out' }, 2.5);
  }

  function finalizar(aoTerminar) {
    descartar();
    html.classList.remove('abrindo');
    if (aoTerminar) aoTerminar();
  }

  /* Tira envelope e fita de cena e devolve a folha ao tamanho natural (CSS) */
  function descartar() {
    vivo = false;
    if (window.gsap) gsap.ticker.remove(tick);
    window.removeEventListener('resize', aoRedimensionar);
    const camada = $('#camada-envelope');
    if (camada) camada.innerHTML = '';
    const s = $('#camada-animacao');
    if (s) s.innerHTML = '';
    const fo = $('#folha');
    if (fo && window.gsap) gsap.set(fo, { clearProps: 'all' });
  }

  /* Pular: abre (se ainda não abriu) e leva a animação direto ao fim */
  function pular(disparar) {
    if (!tl && disparar) disparar();
    if (tl) tl.progress(1);
  }

  window.Envelope = { montar, abrir, pular, descartar, linha: () => tl };
})();
