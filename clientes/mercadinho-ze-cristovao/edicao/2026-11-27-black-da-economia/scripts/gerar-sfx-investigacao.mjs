// Efeitos sonoros do clima "investigação" (Mercadinho Zé Cristovão, Black da Economia), sintetizados aqui:
//   carimbo · batida grave de carimbo + estalo de papel
//   flash   · obturador de câmera (clique-clique) + sopro curto
//   tecla   · tecla de máquina de escrever
//   whoosh  · passagem de ar (entrada de headline)
//   alerta  · dois bipes de alarme
//   glitch  · chiado digital picotado
//   fita    · fita adesiva sendo puxada
//   boom    · impacto grave da revelação
//   pino    · alfinete espetando no quadro
// Uso: node gerar-sfx-investigacao.mjs <pasta de saída>
import fs from "fs";
import path from "path";

const saida = process.argv[2];
const sr = 48000;
let semente = 29;
const ruido = () => ((semente = (semente * 16807) % 2147483647) / 2147483647) * 2 - 1;
const bandpass = (q) => {
  let x1 = 0, x2 = 0, y1 = 0, y2 = 0;
  return (x, fc) => {
    const w = (2 * Math.PI * fc) / sr, alpha = Math.sin(w) / (2 * q), a0 = 1 + alpha;
    const y = (alpha * x - alpha * x2 + 2 * Math.cos(w) * y1 - (1 - alpha) * y2) / a0;
    x2 = x1; x1 = x; y2 = y1; y1 = y;
    return y;
  };
};
const passaBaixa = (fc) => { let y = 0; const a = 1 - Math.exp((-2 * Math.PI * fc) / sr); return (x) => (y += a * (x - y)); };
const seno = (f, t) => Math.sin(2 * Math.PI * f * t);
const novo = (d) => new Float32Array(Math.round(sr * d));
const grava = (nome, a, ganho = 0.85) => {
  // pequena rampa no fim pra não estalar
  const r = Math.min(a.length, Math.round(sr * 0.01));
  for (let i = 0; i < r; i++) a[a.length - 1 - i] *= i / r;
  const pico = a.reduce((m, v) => Math.max(m, Math.abs(v)), 1e-6);
  const n = a.length, buf = Buffer.alloc(44 + n * 2);
  buf.write("RIFF", 0); buf.writeUInt32LE(36 + n * 2, 4); buf.write("WAVEfmt ", 8); buf.writeUInt32LE(16, 16);
  buf.writeUInt16LE(1, 20); buf.writeUInt16LE(1, 22); buf.writeUInt32LE(sr, 24); buf.writeUInt32LE(sr * 2, 28);
  buf.writeUInt16LE(2, 32); buf.writeUInt16LE(16, 34); buf.write("data", 36); buf.writeUInt32LE(n * 2, 40);
  for (let i = 0; i < n; i++) buf.writeInt16LE(Math.round(Math.max(-1, Math.min(1, (a[i] / pico) * ganho)) * 32767), 44 + i * 2);
  fs.mkdirSync(saida, { recursive: true });
  fs.writeFileSync(path.join(saida, `${nome}.wav`), buf);
  console.log(`${nome}.wav ${(n / sr).toFixed(2)}s`);
};

// carimbo: grave 95→55 Hz com decaimento + estalo de papel (ruído médio 25 ms) + "tac" agudo
{
  const a = novo(0.45), bp = bandpass(0.9), lp = passaBaixa(4000);
  let fase = 0;
  for (let i = 0; i < a.length; i++) {
    const t = i / sr, f = 55 + 40 * Math.exp(-t / 0.04);
    fase += (2 * Math.PI * f) / sr;
    a[i] += Math.sin(fase) * Math.exp(-t / 0.11) * 1.0;
    a[i] += lp(bp(ruido(), 900)) * Math.exp(-t / 0.025) * 2.2;
    a[i] += ruido() * Math.exp(-t / 0.004) * 0.35;
  }
  grava("carimbo", a, 0.9);
}
// flash: clique de obturador (2 cliques), um sopro agudo curto e o "piiu" de recarga bem baixo
{
  const a = novo(0.55), bp = bandpass(2.5), bp2 = bandpass(0.8);
  for (let i = 0; i < a.length; i++) {
    const t = i / sr;
    for (const t0 of [0, 0.075]) {
      const tt = t - t0;
      if (tt >= 0) a[i] += bp(ruido(), 3800) * Math.exp(-tt / 0.006) * 1.4 + seno(1200, tt) * Math.exp(-tt / 0.01) * 0.3;
    }
    a[i] += bp2(ruido(), 6000) * (t < 0.25 ? Math.sin((Math.PI * t) / 0.25) : 0) * 0.12;
    const tc = t - 0.12;
    if (tc > 0) a[i] += seno(2500 + 3000 * tc, tc) * Math.exp(-tc / 0.15) * 0.05;
  }
  grava("flash", a);
}
// tecla de máquina de escrever: estalo seco + corpo metálico curto
{
  const a = novo(0.09), bp = bandpass(3);
  for (let i = 0; i < a.length; i++) {
    const t = i / sr;
    a[i] += bp(ruido(), 2800) * Math.exp(-t / 0.004) * 1.5;
    a[i] += seno(420, t) * Math.exp(-t / 0.018) * 0.4 + seno(1900, t) * Math.exp(-t / 0.008) * 0.2;
  }
  grava("tecla", a, 0.8);
}
// whoosh: ruído filtrado com o filtro subindo e descendo, volume em sino
{
  const d = 0.5, a = novo(d), bp = bandpass(1.6);
  for (let i = 0; i < a.length; i++) {
    const t = i / sr, x = t / d;
    const fc = 350 + 2600 * Math.sin(Math.PI * Math.min(1, x * 1.15));
    a[i] = bp(ruido(), fc) * Math.sin(Math.PI * x) ** 1.6;
  }
  grava("whoosh", a, 0.8);
}
// alerta: dois bipes (960/720 Hz) com harmônicos, como sirene curtinha
{
  const a = novo(0.62);
  for (let i = 0; i < a.length; i++) {
    const t = i / sr;
    for (const [t0, f] of [[0, 960], [0.3, 720]]) {
      const tt = t - t0;
      if (tt >= 0 && tt < 0.26) {
        const env = Math.min(1, tt / 0.01) * Math.min(1, (0.26 - tt) / 0.03);
        a[i] += (seno(f, tt) + 0.35 * seno(2 * f, tt) + 0.18 * seno(3 * f, tt)) * env;
      }
    }
  }
  grava("alerta", a, 0.6);
}
// glitch: rajadas de ruído "picotado" (sample and hold) e chirps digitais
{
  const a = novo(0.42);
  let seg = 0, val = 0, liga = true;
  for (let i = 0; i < a.length; i++) {
    const t = i / sr;
    if (i % 2400 === 0) liga = ruido() > -0.3;
    if (seg-- <= 0) { val = ruido(); seg = 6 + Math.floor((ruido() + 1) * 30); }
    const chirp = seno(300 + 4000 * ((t * 13) % 1), t) * 0.4;
    a[i] = liga ? (val * 0.7 + chirp) * Math.exp(-t / 0.35) : 0;
  }
  grava("glitch", a, 0.6);
}
// fita: fita adesiva puxada (crepitar em pulsos rápidos sobre ruído agudo)
{
  const a = novo(0.42), bp = bandpass(1.2);
  for (let i = 0; i < a.length; i++) {
    const t = i / sr;
    const pulso = Math.abs(Math.sin(2 * Math.PI * (55 + 50 * t) * t)) ** 8;
    const env = Math.min(1, t / 0.02) * Math.exp(-Math.max(0, t - 0.25) / 0.05);
    a[i] = bp(ruido(), 2200) * (0.25 + pulso) * env;
  }
  grava("fita", a, 0.7);
}
// boom: impacto grave da revelação (sub descendo + corpo de ruído grave + cauda)
{
  const a = novo(1.4), lp = passaBaixa(300), lp2 = passaBaixa(1800);
  let fase = 0;
  for (let i = 0; i < a.length; i++) {
    const t = i / sr, f = 38 + 70 * Math.exp(-t / 0.07);
    fase += (2 * Math.PI * f) / sr;
    a[i] += Math.sin(fase) * Math.exp(-t / 0.45) * 1.0;
    a[i] += lp(ruido()) * Math.exp(-t / 0.3) * 1.6;
    a[i] += lp2(ruido()) * Math.exp(-t / 0.02) * 0.6;
  }
  grava("boom", a, 0.95);
}
// caixa: "plim" de caixa registradora (sino em duas notas + chocalho de moedas) pra etiqueta de preço
{
  const a = novo(0.75), bp = bandpass(3);
  for (let i = 0; i < a.length; i++) {
    const t = i / sr;
    a[i] += ruido() * Math.exp(-t / 0.003) * 0.6;
    for (const [t0, f, g] of [[0.0, 2093, 0.5], [0.07, 3136, 0.6]]) {
      const tt = t - t0;
      if (tt >= 0) a[i] += (seno(f, tt) + 0.3 * seno(f * 2.76, tt)) * Math.exp(-tt / 0.28) * g;
    }
    const tm = t - 0.05;
    if (tm >= 0 && tm < 0.25) a[i] += bp(ruido(), 6500) * Math.abs(Math.sin(tm * 160)) ** 6 * Math.exp(-tm / 0.1) * 0.9;
  }
  grava("caixa", a, 0.75);
}
// pino: alfinete espetando (toque curto, metálico e abafado)
{
  const a = novo(0.15), bp = bandpass(4);
  for (let i = 0; i < a.length; i++) {
    const t = i / sr;
    a[i] = bp(ruido(), 1500) * Math.exp(-t / 0.006) * 1.2 + seno(2600, t) * Math.exp(-t / 0.02) * 0.25 + seno(180, t) * Math.exp(-t / 0.03) * 0.5;
  }
  grava("pino", a, 0.7);
}
