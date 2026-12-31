/* Ornamentos: ramos de oliveira, guirlanda do monograma, divisores, grão do papel,
   borda de papel rasgado e ícones de traço fino. Tudo desenhado em SVG no navegador:
   nenhuma imagem para baixar, nitidez em qualquer tela. */
(function () {
  'use strict';

  const f = (n) => Math.round(n * 10) / 10;

  function semente(s) {
    s = s % 2147483647 || 1;
    return () => (s = (s * 16807) % 2147483647, (s - 1) / 2147483646);
  }

  function esc(v) {
    return String(v == null ? '' : v).replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  }

  function folhaPath(l) {
    const w = l * 0.22;
    return `<path class="fl-l" d="M0 0C${f(l * .3)} ${f(-w)} ${f(l * .72)} ${f(-w)} ${f(l)} 0C${f(l * .72)} ${f(w)} ${f(l * .3)} ${f(w)} 0 0Z"/>` +
      `<path class="nerv" d="M${f(l * .1)} 0L${f(l * .86)} 0"/>`;
  }

  /* Um ramo: haste curva (quadrática) com folhas alternadas e, às vezes, azeitonas. */
  function ramo(o) {
    const r = semente(o.seed || 7);
    const a = o.ang * Math.PI / 180;
    const P0 = [o.x, o.y];
    const P2 = [o.x + Math.cos(a) * o.len, o.y + Math.sin(a) * o.len];
    const nx = -Math.sin(a), ny = Math.cos(a);
    const C = [(P0[0] + P2[0]) / 2 + nx * o.curv, (P0[1] + P2[1]) / 2 + ny * o.curv];
    const B = (t) => [(1 - t) ** 2 * P0[0] + 2 * (1 - t) * t * C[0] + t * t * P2[0], (1 - t) ** 2 * P0[1] + 2 * (1 - t) * t * C[1] + t * t * P2[1]];
    const D = (t) => [2 * (1 - t) * (C[0] - P0[0]) + 2 * t * (P2[0] - C[0]), 2 * (1 - t) * (C[1] - P0[1]) + 2 * t * (P2[1] - C[1])];
    let s = `<path class="haste" d="M${f(P0[0])} ${f(P0[1])}Q${f(C[0])} ${f(C[1])} ${f(P2[0])} ${f(P2[1])}"/>`;
    const n = o.n || 8;
    for (let i = 0; i < n; i++) {
      const t = 0.08 + 0.86 * i / Math.max(1, n - 1);
      const p = B(t), d = D(t);
      const ang = Math.atan2(d[1], d[0]) * 180 / Math.PI;
      const lado = i % 2 ? 1 : -1;
      const l = o.folha * (1 - t * 0.38) * (0.85 + r() * 0.3);
      const g = ang + lado * (36 + r() * 20);
      s += `<g transform="translate(${f(p[0])} ${f(p[1])}) rotate(${f(g)})">${folhaPath(l)}</g>`;
      if (o.bagas && r() < o.bagas) {
        const ba = (ang - lado * 62) * Math.PI / 180;
        s += `<circle class="baga" cx="${f(p[0] + Math.cos(ba) * l * 0.34)}" cy="${f(p[1] + Math.sin(ba) * l * 0.34)}" r="${f(o.folha * 0.1)}"/>`;
      }
    }
    const dt = D(1);
    s += `<g transform="translate(${f(P2[0])} ${f(P2[1])}) rotate(${f(Math.atan2(dt[1], dt[0]) * 180 / Math.PI)})">${folhaPath(o.folha * 0.55)}</g>`;
    return s;
  }

  function canto(extra) {
    return `<svg viewBox="0 0 200 200" overflow="visible" aria-hidden="true" ${extra || ''}>` +
      ramo({ x: 8, y: 24, ang: -3, len: 176, curv: -7, n: 10, folha: 19, seed: 3, bagas: .28 }) +
      ramo({ x: 24, y: 8, ang: 87, len: 176, curv: 7, n: 10, folha: 19, seed: 11, bagas: .28 }) +
      ramo({ x: 12, y: 12, ang: 45, len: 50, curv: 4, n: 5, folha: 13, seed: 5 }) +
      `</svg>`;
  }

  function guirlanda(extra) {
    return `<svg viewBox="0 0 200 200" overflow="visible" aria-hidden="true" ${extra || ''}>` +
      ramo({ x: 94, y: 188, ang: -101, len: 167, curv: -64, n: 12, folha: 17, seed: 21, bagas: .25 }) +
      ramo({ x: 106, y: 188, ang: -79, len: 167, curv: 64, n: 12, folha: 17, seed: 34, bagas: .25 }) +
      `</svg>`;
  }

  function divisor(extra) {
    return `<svg class="divisor-svg" viewBox="0 0 140 18" aria-hidden="true" ${extra || ''}>` +
      `<path class="haste" d="M2 9H50"/><path class="haste" d="M90 9H138"/>` +
      `<g transform="translate(70 9)"><g transform="rotate(-150)">${folhaPath(15)}</g><g transform="rotate(-30)">${folhaPath(15)}</g><circle class="baga" r="2"/></g>` +
      `</svg>`;
  }

  /* Ladrilho do forro do envelope: um raminho dourado repetido. */
  function forroDado() {
    const svg = `<svg xmlns="http://www.w3.org/2000/svg" width="56" height="56" viewBox="0 0 56 56">` +
      `<style>.haste{fill:none;stroke:#b49668;stroke-width:.9}.fl-l{fill:rgba(86,96,63,.16);stroke:#7d8661;stroke-width:.6}.nerv{stroke:#7d8661;stroke-width:.4}.baga{fill:#7d8661}</style>` +
      ramo({ x: 10, y: 40, ang: -42, len: 30, curv: 4, n: 5, folha: 8, seed: 9 }) +
      `</svg>`;
    return `data:image/svg+xml,${encodeURIComponent(svg)}`;
  }

  /* Grão de papel: um quadrado de ruído desenhado uma vez em canvas. */
  function ruidoURL() {
    try {
      const c = document.createElement('canvas');
      c.width = c.height = 160;
      const x = c.getContext('2d');
      const img = x.createImageData(160, 160);
      for (let i = 0; i < img.data.length; i += 4) {
        const v = 110 + Math.random() * 90;
        img.data[i] = v; img.data[i + 1] = v * 0.96; img.data[i + 2] = v * 0.86;
        img.data[i + 3] = 6 + Math.random() * 20;
      }
      x.putImageData(img, 0, 0);
      return c.toDataURL('image/png');
    } catch (e) { return ''; }
  }

  /* Borda de papel rasgado: devolve um <svg> que preenche com "cor" a faixa
     entre a seção de cima e a de baixo, com fibras claras na beirada. */
  function rasgado(cor, seed, virar) {
    const r = semente(seed || 3);
    const W = 1200, H = 40;
    const pts = [];
    let y = 18;
    for (let x = 0; x <= W; x += 6 + r() * 10) {
      y += (r() - 0.5) * 7;
      y = Math.max(8, Math.min(30, y));
      pts.push([f(x), f(y)]);
    }
    pts.push([W, f(y)]);
    const linha = pts.map((p, i) => (i ? 'L' : 'M') + p[0] + ' ' + p[1]).join('');
    const fibra = pts.map((p, i) => (i ? 'L' : 'M') + p[0] + ' ' + f(p[1] - 1.6 - r() * 1.4)).join('');
    const tr = virar ? ` transform="translate(0 ${H}) scale(1 -1)"` : '';
    return `<svg class="rasgo" viewBox="0 0 ${W} ${H}" preserveAspectRatio="none" aria-hidden="true">` +
      `<g${tr}><path d="${fibra}L${W} ${H}L0 ${H}Z" fill="rgba(255,255,255,.55)"/>` +
      `<path d="${linha}L${W} ${H}L0 ${H}Z" fill="${cor}"/></g></svg>`;
  }

  /* Ícones de traço fino, no mesmo peso das ilustrações */
  const icone = {
    whatsapp: '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4.5 19.5l1.2-3.6A8 8 0 1 1 8.4 18.6z"/><path d="M9.2 8.6c.3-.6.7-.6 1-.5l.6 1.5c.1.3 0 .5-.2.7l-.4.5c.6 1.2 1.5 2.1 2.7 2.7l.5-.4c.2-.2.5-.3.7-.2l1.5.6c.2.3.1.7-.5 1-.9.5-2.3.3-4-1-1.6-1.3-2.6-3.1-2-4.4z"/></svg>',
    local: '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 21s-6.5-6-6.5-11a6.5 6.5 0 0 1 13 0c0 5-6.5 11-6.5 11z"/><circle cx="12" cy="10" r="2.4"/></svg>',
    presente: '<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="4" y="9" width="16" height="11" rx="1"/><path d="M3 9h18M12 9v11"/><path d="M12 9c-1.5-3.5-5-4-5-1.5S10 9 12 9zM12 9c1.5-3.5 5-4 5-1.5S14 9 12 9z"/></svg>',
    voltar: '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M15 5l-7 7 7 7"/></svg>'
  };

  /* Aplica grão e forro como variáveis CSS e desenha os cantos da folha */
  function aplicar() {
    const raiz = document.documentElement.style;
    const ru = ruidoURL();
    if (ru) raiz.setProperty('--ruido', `url(${ru})`);
    const fo = forroDado();
    raiz.setProperty('--forro', `url("${fo}")`);
    window.Orn.grao = ru;
    window.Orn.forroDado = fo;
    document.querySelectorAll('[data-orn]').forEach((el) => {
      const tipo = el.dataset.orn;
      if (tipo === 'canto') el.innerHTML = canto();
      else if (tipo === 'guirlanda') el.innerHTML = guirlanda();
      else if (tipo === 'divisor') el.innerHTML = divisor();
    });
    return ru;
  }

  window.Orn = { ramo, canto, guirlanda, divisor, rasgado, icone, aplicar, esc, semente, f };
})();
