/* Ilustrações dos objetos da lista de presentes.
   Todas no mesmo tratamento: formas chapadas nas cores da paleta, um brilho suave
   e o filtro "recorte" (borda branca de papel recortado + sombra), definido na página.
   São provisórias: quando o casal mandar fotos recortadas, basta pôr o caminho em
   "imagem" no config.js e a foto entra no lugar do desenho. */
(function () {
  'use strict';

  const brilho = (d) => `<path d="${d}" fill="none" stroke="#fff" stroke-width="3" stroke-linecap="round" opacity=".4"/>`;

  const OBJ = {
    bule: `<path d="M28 62c0-14 14-22 32-22s32 8 32 22c0 18-12 30-32 30S28 80 28 62z" fill="#9aa58a"/>
<path d="M31 65c-8-2-13-9-17-19l5-2c4 7 8 11 14 12z" fill="#8a967a"/>
<path d="M91 52c13 0 15 21 0 27" fill="none" stroke="#8a967a" stroke-width="6" stroke-linecap="round"/>
<path d="M40 42c0-6 9-10 20-10s20 4 20 10z" fill="#8a967a"/><circle cx="60" cy="29" r="4.5" fill="#a8875a"/>
<path d="M29 66c10 3 52 3 62 0" fill="none" stroke="#f8f4ea" stroke-width="2.2" opacity=".75"/>
<rect x="45" y="90" width="30" height="5" rx="2.5" fill="#8a967a"/>${brilho('M40 55c3-6 9-9 15-10')}`,

    xicara: `<ellipse cx="60" cy="89" rx="41" ry="8" fill="#e9e0cd"/><ellipse cx="60" cy="87" rx="41" ry="7" fill="#f8f4ea" stroke="#a8875a" stroke-width="1.2"/>
<path d="M83 57c11 0 12 15 0 17" fill="none" stroke="#efe7d6" stroke-width="5.5" stroke-linecap="round"/>
<path d="M32 50h52c0 22-10 36-26 36S32 72 32 50z" fill="#f8f4ea"/>
<path d="M35 63c8 3 38 3 46 0" fill="none" stroke="#9aa58a" stroke-width="3.2"/>
<path d="M71 55c0 14-4 24-12 30" fill="none" stroke="rgba(60,50,30,.07)" stroke-width="9"/>
<ellipse cx="58" cy="50" rx="26" ry="5" fill="#e7dfd0" stroke="#a8875a" stroke-width="1.2"/>`,

    panela: `<rect x="9" y="56" width="18" height="7" rx="3.5" fill="#c8a57a"/><rect x="93" y="56" width="18" height="7" rx="3.5" fill="#c8a57a"/>
<rect x="24" y="47" width="72" height="44" rx="10" fill="#56603f"/>
<path d="M26 47c4-11 18-15 34-15s30 4 34 15z" fill="#4a5336"/><rect x="53" y="24" width="14" height="9" rx="3.5" fill="#c8a57a"/>
<rect x="21" y="44" width="78" height="6" rx="3" fill="#4a5336"/>
<path d="M32 58v24" stroke="#fff" stroke-width="4" opacity=".18" stroke-linecap="round"/>`,

    taca: `<g transform="translate(14 6) scale(.9)" opacity=".85"><path d="M42 22h36c0 24-6 40-18 42-12-2-18-18-18-42z" fill="rgba(215,226,220,.6)" stroke="#9aa58a" stroke-width="1.5"/>
<path d="M44 38h32c-1 14-6 22-16 24-10-2-15-10-16-24z" fill="#c8a57a" opacity=".55"/><path d="M60 64v26" stroke="#9aa58a" stroke-width="2.4"/>
<ellipse cx="60" cy="92" rx="16" ry="3.5" fill="rgba(215,226,220,.8)" stroke="#9aa58a" stroke-width="1.5"/></g>
<g transform="translate(-14 2)"><path d="M42 22h36c0 24-6 40-18 42-12-2-18-18-18-42z" fill="rgba(215,226,220,.65)" stroke="#9aa58a" stroke-width="1.5"/>
<path d="M44 38h32c-1 14-6 22-16 24-10-2-15-10-16-24z" fill="#c8a57a" opacity=".6"/><path d="M60 64v26" stroke="#9aa58a" stroke-width="2.4"/>
<ellipse cx="60" cy="92" rx="16" ry="3.5" fill="rgba(215,226,220,.85)" stroke="#9aa58a" stroke-width="1.5"/>
<path d="M48 28c0 10 2 18 5 24" fill="none" stroke="#fff" stroke-width="2.5" stroke-linecap="round" opacity=".85"/></g>`,

    vaso: () => `<g class="ilu-ramo">${window.Orn.ramo({ x: 60, y: 42, ang: -100, len: 34, curv: -5, n: 6, folha: 11, seed: 4, bagas: .3 })}${window.Orn.ramo({ x: 60, y: 42, ang: -62, len: 30, curv: 6, n: 5, folha: 10, seed: 8 })}</g>
<path d="M44 52c-10 8-14 18-12 28 2 12 14 16 28 16s26-4 28-16c2-10-2-20-12-28z" fill="#c09468"/>
<path d="M46 40h28l-2 12H48z" fill="#ad8659"/><rect x="42" y="37" width="36" height="5" rx="2.5" fill="#c9a074"/>
<path d="M36 74c8 4 40 4 48 0" fill="none" stroke="#f8f4ea" stroke-width="1.6" opacity=".6"/>${brilho('M40 64c1-5 4-9 8-12')}`,

    jarra: `<path d="M78 42c15 2 15 31 2 35" fill="none" stroke="#9aa58a" stroke-width="4.5" stroke-linecap="round"/>
<path d="M40 30h38l-2 6c6 10 8 30 6 52-1 6-6 8-22 8s-21-2-22-8c-2-22 0-42 6-52z" fill="rgba(215,228,224,.55)" stroke="#9aa58a" stroke-width="1.5"/>
<path d="M41 56c8 3 26 3 36 0 1 12 1 22 0 32-1 5-5 6-18 6s-17-1-18-6c-1-10-1-20 0-32z" fill="#b7c0a6" opacity=".6"/>
<path d="M40 30l-7-5" stroke="#9aa58a" stroke-width="1.6" stroke-linecap="round"/>
<path d="M47 40c-3 10-4 26-2 40" fill="none" stroke="#fff" stroke-width="2.6" stroke-linecap="round" opacity=".8"/>`,

    tabua: `<rect x="40" y="30" width="56" height="62" rx="12" fill="#b8925f" transform="rotate(8 68 61)"/>
<path d="M51 36v-14a8 8 0 0 1 16 0v14z" fill="#c8a57a"/><rect x="31" y="34" width="56" height="62" rx="12" fill="#c8a57a"/>
<circle cx="59" cy="23" r="3.6" fill="#a9845a"/>
<path d="M39 50c10 2 26-2 40 2M39 64c12-2 26 2 40-1M39 80c10 2 28-2 40 1" fill="none" stroke="#a9845a" stroke-width="1.3" opacity=".6"/>`,

    toalhas: `<rect x="24" y="74" width="72" height="18" rx="6" fill="#e7dfd0"/><path d="M90 74v18" stroke="#d2c6b0" stroke-width="3"/>
<rect x="26" y="57" width="68" height="18" rx="6" fill="#9aa58a"/><rect x="26" y="68" width="68" height="3" fill="#56603f" opacity=".75"/><path d="M88 57v18" stroke="#87937a" stroke-width="3"/>
<rect x="28" y="40" width="64" height="18" rx="6" fill="#f8f4ea"/><path d="M86 40v18" stroke="#e2d8c4" stroke-width="3"/>
<path d="M34 46h40" stroke="#fff" stroke-width="2.5" stroke-linecap="round" opacity=".8"/>`,

    cesto: `<path d="M34 50c0-18 52-18 52 0" fill="none" stroke="#b8925f" stroke-width="4.5" stroke-linecap="round"/>
<path d="M40 48c6-8 30-10 40 0z" fill="#f8f4ea"/>
<path d="M26 52h68l-8 38c-1 4-4 6-8 6H42c-4 0-7-2-8-6z" fill="#c8a57a"/>
<path d="M29 62h62M31 71h58M33 80h54M35 89h50" stroke="#a9845a" stroke-width="1.4" opacity=".7"/>
<path d="M44 54l2 40M60 54v42M76 54l-2 40" stroke="#a9845a" stroke-width="1.2" opacity=".5"/>
<rect x="22" y="47" width="76" height="8" rx="4" fill="#b8925f"/>`,

    travesseiro: `<path d="M30 40c12-6 62-6 74 0 4 11 4 23 0 34-12 6-62 6-74 0-4-11-4-23 0-34z" fill="#9aa58a"/>
<path d="M16 50c12-6 64-6 76 0 4 12 4 24 0 36-12 6-64 6-76 0-4-12-4-24 0-36z" fill="#f8f4ea" stroke="#d8cdb8" stroke-width="1.5"/>
<path d="M22 56c12-4 52-4 64 0M22 80c12 4 52 4 64 0" fill="none" stroke="#d2c6b0" stroke-width="1.2" stroke-dasharray="2 3"/>`
  };

  /* Devolve o SVG do objeto com o filtro de recorte. */
  function desenhar(nome, rotulo) {
    let corpo = OBJ[nome];
    if (typeof corpo === 'function') corpo = corpo();
    if (!corpo) corpo = OBJ.cesto;
    const acc = rotulo ? `role="img" aria-label="${window.Orn.esc(rotulo)}"` : 'aria-hidden="true"';
    return `<svg viewBox="0 0 120 120" ${acc}><g filter="url(#recorte)">${corpo}</g></svg>`;
  }

  window.Ilustra = { desenhar, nomes: Object.keys(OBJ) };
})();
