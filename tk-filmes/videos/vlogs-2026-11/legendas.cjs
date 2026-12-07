// Gera as legendas (2 a 3 palavras por vez) dos vlogs a partir das palavras do faster-whisper, com as correções conferidas.
// Grava em remotion/src/vlogs-2026-11.json (campo "legendas"). uso: node legendas.cjs
const fs = require("fs");
const path = require("path");
const A = path.join(__dirname, "analise");
const J = path.join(__dirname, "..", "remotion", "src", "vlogs-2026-11.json");
const vlogs = JSON.parse(fs.readFileSync(J, "utf8"));

// correções em qualquer vlog (palavra sem a pontuação → certa)
const GERAL = { thalita: "Talyta", alexa: "Alexia", blizz: "Bliss", galerginho: "Galeguinho", "guinço": "guincho", bureaus: "b-rolls", ferreira: "ferreiro", espeta: "espeto" };
// correções por posição (índice da palavra no json)
const POS = {
  2068: { 96: "moto" },
  2069: { 44: "Kumy," },
  2072: { 46: "em sã", 85: "pro feed.", 274: "pique" },
  2077: { 61: "", 62: "" }, // "tudo pra chin": a transcrição não pegou a palavra; fica só "tudo"
};

for (const n of Object.keys(vlogs)) {
  const f = path.join(A, `IMG_${n}-palavras.json`);
  if (!fs.existsSync(f)) continue;
  const P = JSON.parse(fs.readFileSync(f, "utf8")).map((p, i) => {
    let t = p.texto;
    if (POS[n] && i in POS[n]) t = POS[n][i];
    else {
      const m = t.match(/^([^\p{L}\p{N}]*)([\p{L}\p{N}\-]+)(.*)$/u);
      if (m && GERAL[m[2].toLowerCase()]) t = m[1] + GERAL[m[2].toLowerCase()] + m[3];
    }
    return { t, ini: p.ini, fim: p.fim };
  }).filter((p) => p.t);
  const L = [];
  let cur = [];
  const fecha = (prox) => {
    if (!cur.length) return;
    const de = cur[0].ini, fimUlt = cur[cur.length - 1].fim;
    const ate = Math.min(fimUlt + 0.3, prox ? prox.ini : fimUlt + 0.3, de + 3.5);
    L.push({ de: +de.toFixed(2), ate: +Math.max(ate, de + 0.4).toFixed(2), palavras: cur.map((p) => ({ t: p.t, ini: p.ini })) });
    cur = [];
  };
  P.forEach((p, i) => {
    const ant = cur[cur.length - 1];
    if (cur.length && (cur.length >= 3 || p.ini - ant.fim > 0.35 || /[.,!?…:;]$/.test(ant.t))) fecha(p);
    cur.push(p);
    if (i === P.length - 1) fecha(null);
  });
  vlogs[n].legendas = L;
  console.log(n, L.length, "legendas");
}
fs.writeFileSync(J, JSON.stringify(vlogs, null, 1));
