// Tamara Chagas · golpe da falsa central + 3 perguntas rápidas (01/12/2026)
import React from "react";
import { AbsoluteFill, Easing, Img, OffthreadVideo, Sequence, interpolate, staticFile, useCurrentFrame } from "remotion";
import { Audio } from "@remotion/media";
import { loadFont } from "@remotion/google-fonts/Inter";
import dados from "./dados.json";

const { fontFamily } = loadFont("normal", { weights: ["200", "300", "400", "500", "600", "700"], subsets: ["latin", "latin-ext"] });
export const FPS = 30;
const fr = (s: number) => Math.round(s * FPS);
const cl = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const SUAVE = Easing.bezier(0.42, 0, 0.58, 1);
const EXPO = Easing.bezier(0.16, 1, 0.3, 1);
const CHAMPANHE = "#E6D3B8", GRAFITE = "#141414", TAUPE = "#8C7B6B";

type Palavra = [number, number, string];
type Clip = { de: number; ate: number; ini: number; palavras: Palavra[] };
type Video = { clips: Clip[]; dur: number };
const D = dados as unknown as Record<string, Video>;

const palavras = (v: Video): Palavra[] => {
  const out: Palavra[] = [];
  v.clips.forEach((c) => c.palavras.forEach((p) => {
    if (p[2].startsWith("-") && out.length) { const u = out[out.length - 1]; out[out.length - 1] = [u[0], p[1], u[2] + p[2]]; }
    else out.push([...p] as Palavra);
  }));
  return out;
};
const limpa = (s: string) => s.toLowerCase().replace(/[.,?!]/g, "");
const achaW = (P: Palavra[]) => (w: string, depois = 0) => {
  const p = P.find((x) => x[0] >= depois - 0.01 && limpa(x[2]) === limpa(w));
  if (!p) throw new Error("palavra não achada: " + w);
  return p[0];
};

/* ---------- vídeo cortado, com aproximação alternada a cada corte ---------- */
const Fala: React.FC<{ v: Video; src: string; zooms?: number[]; origem?: string }> = ({ v, src, zooms = [], origem = "50% 30%" }) => {
  const f = useCurrentFrame();
  return (
    <>
      {v.clips.map((c, i) => {
        const n = fr(c.ate - c.de);
        return (
          <Sequence key={i} from={fr(c.ini)} durationInFrames={n}>
            <Trecho src={src} de={c.de} n={n} base={i % 2 ? 1.09 : 1.0} zooms={zooms.map((z) => z - c.ini)} origem={origem} />
          </Sequence>
        );
      })}
    </>
  );
};
const Trecho: React.FC<{ src: string; de: number; n: number; base: number; zooms: number[]; origem: string }> = ({ src, de, n, base, zooms, origem }) => {
  const f = useCurrentFrame();
  const passos = zooms.filter((z) => z > 0 && fr(z) <= f).length; // "corte" de enquadramento dentro do plano único
  const k = (passos % 2 ? (base > 1 ? 1.0 : 1.09) : base) + 0.02 * interpolate(f, [0, n], [0, 1], cl);
  return (
    <AbsoluteFill style={{ backgroundColor: "#000" }}>
      <AbsoluteFill style={{ transform: `scale(${k})`, transformOrigin: origem }}>
        <OffthreadVideo src={staticFile(src)} startFrom={fr(de)} style={{ width: "100%", height: "100%", objectFit: "cover" }} />
      </AbsoluteFill>
      <AbsoluteFill style={{ background: "linear-gradient(180deg,rgba(0,0,0,.42) 0%,rgba(0,0,0,0) 20%,rgba(0,0,0,0) 58%,rgba(0,0,0,.55) 100%)" }} />
    </AbsoluteFill>
  );
};

/* ---------- legenda palavra a palavra (frase curta, palavra falada em champanhe) ---------- */
const Legenda: React.FC<{ P: Palavra[]; fim: number }> = ({ P, fim }) => {
  const f = useCurrentFrame(), t = f / FPS;
  // frase a frase (quebra no ponto, na vírgula ou na pausa), cada frase dividida em pedaços equilibrados de até 6 palavras
  const blocos: Palavra[][] = []; let frase: Palavra[] = [];
  const fecha = () => {
    if (!frase.length) return;
    const n = Math.ceil(frase.length / 6), tam = Math.ceil(frase.length / n);
    for (let i = 0; i < frase.length; i += tam) blocos.push(frase.slice(i, i + tam));
    frase = [];
  };
  P.forEach((p, i) => {
    frase.push(p);
    const prox = P[i + 1];
    if (!prox || /[.?]$/.test(p[2]) || (/,$/.test(p[2]) && frase.length >= 3) || prox[0] - p[1] > 0.6) fecha();
  });
  const b = blocos.findIndex((bl, i) => t >= bl[0][0] - 0.05 && t < (blocos[i + 1] ? blocos[i + 1][0][0] - 0.05 : Math.min(bl[bl.length - 1][1] + 0.5, fim)));
  if (b < 0) return null;
  const bl = blocos[b];
  if (t > bl[bl.length - 1][1] + 0.7) return null;
  const o = interpolate(t, [bl[0][0] - 0.05, bl[0][0] + 0.07], [0, 1], cl);
  return (
    <div style={{ position: "absolute", left: 80, right: 80, top: 1470, fontFamily, textAlign: "center", fontSize: 52, lineHeight: 1.25, letterSpacing: "-0.01em",
      color: "#fff", fontWeight: 500, textShadow: "0 2px 18px rgba(0,0,0,.8), 0 0 3px rgba(0,0,0,.6)", opacity: o, transform: `translateY(${(1 - o) * 10}px)` }}>
      {bl.map((p, i) => {
        const ativa = t >= p[0] - 0.03;
        return <span key={i} style={{ color: ativa ? CHAMPANHE : "#fff", fontWeight: ativa ? 700 : 500 }}>{p[2]}{i < bl.length - 1 ? " " : ""}</span>;
      })}
    </div>
  );
};

/* ---------- selo do topo (assunto do trecho) ---------- */
const Selo: React.FC<{ texto: string; titulo?: string; dur: number }> = ({ texto, titulo, dur }) => {
  const f = useCurrentFrame(), n = fr(dur);
  const o = Math.min(interpolate(f, [0, 12], [0, 1], { ...cl, easing: SUAVE }), interpolate(f, [n - 10, n], [1, 0], { ...cl, easing: SUAVE }));
  const e = interpolate(f, [0, 18], [0, 1], { ...cl, easing: EXPO });
  return (
    <div style={{ position: "absolute", top: 150, left: 80, right: 80, textAlign: "center", fontFamily, opacity: o, color: "#fff", textShadow: "0 2px 16px rgba(0,0,0,.6)" }}>
      <div style={{ display: "inline-flex", alignItems: "center", gap: 16, fontSize: 26, letterSpacing: "0.32em", fontWeight: 600, color: CHAMPANHE }}>
        <span style={{ width: 40 * e, height: 2, background: CHAMPANHE, display: "inline-block" }} />{texto}<span style={{ width: 40 * e, height: 2, background: CHAMPANHE, display: "inline-block" }} />
      </div>
      {titulo && <div style={{ marginTop: 16, fontSize: 64, lineHeight: 1.05, letterSpacing: "-0.035em", fontWeight: 200, transform: `translateY(${(1 - e) * 20}px)` }}
        dangerouslySetInnerHTML={{ __html: titulo.replace(/<b>/g, '<b style="font-weight:700">') }} />}
    </div>
  );
};

/* ---------- cartão (lista, nota ou notícia oficial) ---------- */
type Chip = [string, number]; // texto, segundos depois da entrada do cartão
const Cartao: React.FC<{ dur: number; kicker: string; tag?: string; titulo?: string; texto?: string; chips?: Chip[]; linhas?: [string, string][]; fonte?: string; topo?: number }> =
  ({ dur, topo = 1010, kicker, tag, titulo, texto, chips = [], linhas = [], fonte }) => {
  const f = useCurrentFrame(), n = fr(dur);
  const e = interpolate(f, [0, 16], [0, 1], { ...cl, easing: EXPO });
  const s = interpolate(f, [n - 10, n], [1, 0], { ...cl, easing: SUAVE });
  const b = (h: string) => h.replace(/<b>/g, '<b style="font-weight:700">');
  return (
    <div style={{ position: "absolute", left: 70, right: 70, top: topo, fontFamily, opacity: Math.min(e, s), transform: `translateY(${(1 - e) * 50}px)` }}>
      <div style={{ background: "rgba(247,245,242,.97)", borderRadius: 28, padding: "28px 34px 26px", boxShadow: "0 24px 60px rgba(0,0,0,.35)", color: GRAFITE }}>
        <div style={{ display: "flex", alignItems: "center", gap: 14 }}>
          {tag && <div style={{ background: GRAFITE, color: "#fff", fontSize: 16, fontWeight: 700, letterSpacing: "0.18em", padding: "7px 12px", borderRadius: 8 }}>{tag}</div>}
          <div style={{ fontSize: 18, fontWeight: 600, letterSpacing: "0.16em", color: TAUPE }}>{kicker}</div>
        </div>
        {titulo && <div style={{ marginTop: 14, fontSize: 38, lineHeight: 1.18, fontWeight: 400, letterSpacing: "-0.02em" }} dangerouslySetInnerHTML={{ __html: b(titulo) }} />}
        {texto && <div style={{ marginTop: 12, fontSize: 25, lineHeight: 1.38, color: "#3a3734" }} dangerouslySetInnerHTML={{ __html: b(texto) }} />}
        {linhas.map(([de, para], i) => {
          const k = interpolate(f, [6 + i * 10, 20 + i * 10], [0, 1], { ...cl, easing: EXPO });
          return (
            <div key={i} style={{ marginTop: 16, opacity: k, transform: `translateX(${(1 - k) * 20}px)` }}>
              <div style={{ fontSize: 22, color: TAUPE, textDecoration: "line-through", textDecorationColor: "rgba(140,123,107,.6)" }}>{de}</div>
              <div style={{ fontSize: 33, fontWeight: 400, letterSpacing: "-0.015em", marginTop: 2 }} dangerouslySetInnerHTML={{ __html: b(para) }} />
            </div>
          );
        })}
        {chips.length > 0 && (
          <div style={{ marginTop: 18, display: "flex", flexWrap: "wrap", gap: 12 }}>
            {chips.map(([c, t], i) => { if (i > 0 && f < fr(t)) return null; /* sem vazio reservado */
              const k = interpolate(f, [fr(t), fr(t) + 10], [0, 1], { ...cl, easing: EXPO });
              return <div key={i} style={{ fontSize: 30, fontWeight: 600, padding: "10px 20px", borderRadius: 999, background: i === 0 ? GRAFITE : "#E9E4DD", color: i === 0 ? "#fff" : GRAFITE, opacity: k, transform: `scale(${0.85 + 0.15 * k})` }}>{c}</div>;
            })}
          </div>
        )}
        {fonte && <div style={{ marginTop: 18, paddingTop: 12, borderTop: "1px solid rgba(20,20,20,.12)", fontSize: 17, color: TAUPE }}>Fonte: {fonte}</div>}
      </div>
    </div>
  );
};

/* ---------- B-roll (foto do escritório, avanço suave) ---------- */
const BRoll: React.FC<{ src: string; dur: number }> = ({ src, dur }) => {
  const f = useCurrentFrame(), n = fr(dur);
  const o = Math.min(interpolate(f, [0, 8], [0, 1], cl), interpolate(f, [n - 8, n], [1, 0], cl));
  return (
    <AbsoluteFill style={{ opacity: o, backgroundColor: "#000" }}>
      <Img src={staticFile(src)} style={{ width: "100%", height: "100%", objectFit: "cover", transform: `scale(${1.04 + 0.08 * f / n})`, transformOrigin: "55% 40%" }} />
      <AbsoluteFill style={{ background: "linear-gradient(180deg,rgba(0,0,0,.42) 0%,rgba(0,0,0,0) 20%,rgba(0,0,0,0) 58%,rgba(0,0,0,.55) 100%)" }} />
    </AbsoluteFill>
  );
};

/* ---------- tela final ---------- */
const Final: React.FC<{ kicker: string; titulo: string; sub: string }> = ({ kicker, titulo, sub }) => {
  const f = useCurrentFrame();
  const a = (d: number) => interpolate(f, [d, d + 18], [0, 1], cl);
  const up = (d: number) => `translateY(${(1 - a(d)) * 16}px)`;
  return (
    <AbsoluteFill style={{ backgroundColor: "#0d0d0d", fontFamily, color: "#fff", alignItems: "center", justifyContent: "center", textAlign: "center", padding: "0 96px", opacity: interpolate(f, [0, 8], [0, 1], cl) }}>
      <div style={{ fontSize: 24, letterSpacing: "0.42em", fontWeight: 600, color: CHAMPANHE, opacity: a(2), transform: up(2) }}>{kicker}</div>
      <div style={{ width: 70, height: 2, background: CHAMPANHE, margin: "34px 0", opacity: a(6) }} />
      <div style={{ fontSize: 76, lineHeight: 1.1, letterSpacing: "-0.035em", fontWeight: 200, opacity: a(10), transform: up(10) }} dangerouslySetInnerHTML={{ __html: titulo.replace(/<b>/g, '<b style="font-weight:700">') }} />
      <div style={{ marginTop: 44, fontSize: 32, lineHeight: 1.4, fontWeight: 300, opacity: a(22), transform: up(22), maxWidth: 820 }}>{sub}</div>
      <Img src={staticFile("logo.png")} style={{ position: "absolute", bottom: 230, width: 230, opacity: a(30) * 0.95 }} />
    </AbsoluteFill>
  );
};

const Musica: React.FC<{ fala: number; final: number; leito: number }> = ({ fala, final, leito }) => (
  <Audio src={staticFile("piano.mp3")} loop volume={(x) => interpolate(x, [0, fr(1), fr(fala) - fr(0.2), fr(fala) + fr(0.6), fr(fala + final) - fr(0.8), fr(fala + final)], [0, leito, leito, 0.42, 0.42, 0], cl)} />
);

const Em: React.FC<{ de: number; ate: number; children: React.ReactNode }> = ({ de, ate, children }) => (
  <Sequence from={fr(de)} durationInFrames={Math.max(1, fr(ate) - fr(de))}>{children}</Sequence>
);

/* ---------- cartão menor, escuro e translúcido (Talyta, 01/12: "diminua esse card pra ficar mais agradável") ---------- */
const Mini: React.FC<{ dur: number; kicker: string; titulo?: string; chips?: [string, number][]; fonte?: string; base?: number }> = ({ dur, kicker, titulo, chips = [], fonte, base = 1415 }) => {
  const f = useCurrentFrame(), n = fr(dur);
  const e = interpolate(f, [0, 14], [0, 1], { ...cl, easing: EXPO }), s = interpolate(f, [n - 8, n], [1, 0], { ...cl, easing: SUAVE });
  const vis = chips.filter(([, t], i) => i === 0 || f >= fr(t));
  return (
    <div style={{ position: "absolute", left: 0, right: 0, bottom: 1920 - base, display: "flex", justifyContent: "center", fontFamily, opacity: Math.min(e, s), transform: `translateY(${(1 - e) * 26}px)` }}>
      <div style={{ maxWidth: 780, background: "rgba(18,18,18,.66)", border: "1px solid rgba(230,211,184,.28)", borderRadius: 22, padding: "16px 24px 18px", color: "#fff", textAlign: "center", boxShadow: "0 12px 34px rgba(0,0,0,.28)" }}>
        <div style={{ fontSize: 17, fontWeight: 600, letterSpacing: "0.22em", color: CHAMPANHE }}>{kicker}</div>
        {titulo && <div style={{ marginTop: 7, fontSize: 29, lineHeight: 1.25, fontWeight: 300, letterSpacing: "-0.01em" }} dangerouslySetInnerHTML={{ __html: titulo.replace(/<b>/g, '<b style="font-weight:700">') }} />}
        {vis.length > 0 && (
          <div style={{ marginTop: 11, display: "flex", flexWrap: "wrap", justifyContent: "center", gap: 9 }}>
            {vis.map(([c, t], i) => {
              const k = interpolate(f, [fr(t), fr(t) + 9], [0, 1], { ...cl, easing: EXPO });
              return <div key={c} style={{ fontSize: 24, fontWeight: 500, padding: "6px 15px", borderRadius: 999, background: "rgba(230,211,184,.16)", color: "#fff", opacity: i === 0 ? 1 : k, transform: `scale(${i === 0 ? 1 : 0.9 + 0.1 * k})` }}>{c}</div>;
            })}
          </div>
        )}
        {fonte && <div style={{ marginTop: 10, fontSize: 17, color: "rgba(255,255,255,.66)" }}>Fonte: {fonte}</div>}
      </div>
    </div>
  );
};

/* ---------- ícones desenhados em linha (assets do assunto) ---------- */
const IC: Record<string, string> = {
  telefone: "M30 20 h14 l7 18 -10 7 c4 10 14 20 24 24 l7 -10 18 7 v14 c0 5 -4 8 -8 8 C52 88 22 58 22 28 c0 -4 3 -8 8 -8 Z",
  desligar: "M18 62 c18 -18 46 -18 64 0 l-7 11 -15 -5 -1 -11 c-6 -2 -12 -2 -18 0 l-1 11 -15 5 Z M30 22 l8 8 M50 16 v12 M70 22 l-8 8",
  banco: "M18 42 L50 22 82 42 Z M26 46 v28 M42 46 v28 M58 46 v28 M74 46 v28 M18 80 h64",
  cartao: "M18 32 q0 -6 6 -6 h52 q6 0 6 6 v36 q0 6 -6 6 h-52 q-6 0 -6 -6 Z M18 42 h64 M28 60 h16",
  alerta: "M50 20 L84 78 H16 Z M50 42 v16 M50 67 v2",
  pix: "M50 18 L82 50 50 82 18 50 Z M34 50 l16 -16 16 16 -16 16 Z",
  celular: "M34 16 h32 q5 0 5 5 v58 q0 5 -5 5 h-32 q-5 0 -5 -5 v-58 q0 -5 5 -5 Z M46 74 h8 M50 32 v24 M41 48 l9 9 9 -9",
  codigo: "M16 36 h68 v28 h-68 Z M30 50 h1 M43 50 h1 M56 50 h1 M69 50 h1",
  cadeado: "M28 46 h44 v34 h-44 Z M37 46 v-10 q0 -14 13 -14 q13 0 13 14 v10 M50 59 v9",
  escudo: "M50 16 L80 27 v22 c0 18 -13 29 -30 36 c-17 -7 -30 -18 -30 -36 V27 Z M37 50 l9 10 18 -20",
  braco: "M24 26 l16 -8 14 34 24 6 q6 2 4 9 l-3 11 -38 -8 q-8 -2 -10 -10 Z M34 40 l14 -6 M54 53 l-4 14 M66 56 l-4 14",
  cruz: "M42 18 h16 v24 h24 v16 h-24 v24 h-16 v-24 h-24 v-16 h24 Z",
  ficha: "M28 18 h32 l14 14 v50 h-46 Z M60 18 v14 h14 M38 48 h26 M38 60 h26 M38 72 h16",
  calendario: "M20 28 h60 v52 h-60 Z M20 42 h60 M36 20 v14 M64 20 v14 M38 60 l8 8 16 -16",
  predio: "M22 82 V36 l28 -16 28 16 v46 Z M40 82 V64 h20 v18 M34 46 h6 M47 46 h6 M60 46 h6",
  esmalte: "M42 16 h16 v26 h-16 Z M34 48 q0 -6 6 -6 h20 q6 0 6 6 v28 q0 6 -6 6 h-20 q-6 0 -6 -6 Z M34 60 h32",
  bebe: "M50 22 a14 14 0 1 1 -0.1 0 M30 80 q0 -26 20 -26 q20 0 20 26 Z M45 36 h1 M55 36 h1",
  lista: "M24 30 l5 5 9 -10 M46 32 h30 M24 52 l5 5 9 -10 M46 54 h30 M24 74 l5 5 9 -10 M46 76 h30",
};
const Icone: React.FC<{ nome: string; dur: number; lado: "e" | "d"; y: number; rotulo?: string; pulsa?: boolean; cor?: string }> = ({ nome, dur, lado, y, rotulo, pulsa, cor = CHAMPANHE }) => {
  const f = useCurrentFrame(), n = fr(dur);
  const e = interpolate(f, [0, 14], [0, 1], { ...cl, easing: EXPO }), s = interpolate(f, [n - 8, n], [1, 0], { ...cl, easing: SUAVE });
  const traco = interpolate(f, [3, 24], [1, 0], { ...cl, easing: SUAVE }), bal = Math.sin(f / 16) * 5;
  const onda = (f % 36) / 36;
  return (
    <div style={{ position: "absolute", top: y, [lado === "e" ? "left" : "right"]: 46, width: 156, textAlign: "center", fontFamily, opacity: Math.min(e, s), transform: `translateY(${bal}px) scale(${0.75 + 0.25 * e})` }}>
      <div style={{ position: "relative", width: 124, height: 124, margin: "0 auto" }}>
        {pulsa && <div style={{ position: "absolute", inset: 0, borderRadius: 999, border: `3px solid ${cor}`, transform: `scale(${1 + 0.45 * onda})`, opacity: 0.6 * (1 - onda) }} />}
        <div style={{ position: "absolute", inset: 0, borderRadius: 999, background: "rgba(18,18,18,.62)", border: "1px solid rgba(230,211,184,.35)" }} />
        <svg viewBox="0 0 100 100" width={78} height={78} style={{ position: "absolute", left: 23, top: 23 }} fill="none" stroke={cor} strokeWidth={4.6} strokeLinecap="round" strokeLinejoin="round">
          <path d={IC[nome]} pathLength={1} strokeDasharray={traco > 0.001 ? 1 : undefined} strokeDashoffset={traco} />
        </svg>
      </div>
      {rotulo && <div style={{ marginTop: 10, fontSize: 24, lineHeight: 1.15, fontWeight: 600, color: "#fff", textShadow: "0 2px 10px rgba(0,0,0,.85), 0 0 3px rgba(0,0,0,.7)" }}>{rotulo}</div>}
    </div>
  );
};

/* ---------- chamada falsa (genérica, sem marca de banco) ---------- */
const Chamada: React.FC<{ dur: number }> = ({ dur }) => {
  const f = useCurrentFrame(), n = fr(dur);
  const e = interpolate(f, [0, 16], [0, 1], { ...cl, easing: EXPO }), s = interpolate(f, [n - 8, n], [1, 0], { ...cl, easing: SUAVE });
  const t = f < 60 ? Math.sin(f * 1.3) * 3 : 0;
  return (
    <div style={{ position: "absolute", left: 0, right: 0, bottom: 1920 - 1415, display: "flex", justifyContent: "center", fontFamily, opacity: Math.min(e, s), transform: `translate(${t}px,${(1 - e) * 30}px)` }}>
      <div style={{ width: 720, display: "flex", alignItems: "center", gap: 20, background: "rgba(18,18,18,.74)", border: "1px solid rgba(230,211,184,.28)", borderRadius: 26, padding: "18px 22px", color: "#fff" }}>
        <svg viewBox="0 0 100 100" width={62} height={62} fill="none" stroke={CHAMPANHE} strokeWidth={5} strokeLinecap="round" strokeLinejoin="round"><path d={IC.banco} /></svg>
        <div style={{ flex: 1 }}>
          <div style={{ fontSize: 18, letterSpacing: "0.12em", color: "rgba(255,255,255,.7)", fontWeight: 500 }}>CHAMADA RECEBIDA</div>
          <div style={{ fontSize: 30, whiteSpace: "nowrap", fontWeight: 600, letterSpacing: "-0.01em" }}>“Central do seu banco”</div>
        </div>
        {[["desligar", "#B3261E"], ["telefone", "#2E7D4F"]].map(([i, c]) => (
          <div key={i} style={{ width: 60, height: 60, borderRadius: 99, background: c, display: "flex", alignItems: "center", justifyContent: "center" }}>
            <svg viewBox="0 0 100 100" width={36} height={36} fill="none" stroke="#fff" strokeWidth={7} strokeLinecap="round" strokeLinejoin="round"><path d={IC[i]} /></svg>
          </div>
        ))}
      </div>
    </div>
  );
};

const seq = (de: number, ate: number, el: (dur: number) => React.ReactNode, key?: string) => (
  <Sequence key={key} from={fr(de)} durationInFrames={Math.max(1, fr(ate) - fr(de))}>{el(ate - de)}</Sequence>
);
const card = (de: number, ate: number, p: Omit<React.ComponentProps<typeof Mini>, "dur">) => seq(de, ate, (d) => <Mini dur={d} {...p} />);
const ico = (de: number, ate: number, p: Omit<React.ComponentProps<typeof Icone>, "dur">) => seq(de, ate, (d) => <Icone dur={d} {...p} />);
const selo = (de: number, ate: number, p: { texto: string; titulo?: string }) => seq(de, ate, (d) => <Selo dur={d} {...p} />);

/* ===== golpe da falsa central (só banco, sem INSS; sem o trecho da responsabilidade do banco) ===== */
const PG = palavras(D.golpe), g = achaW(PG), FG = D.golpe.dur, FIMG = 4.2;
export const DURG = fr(FG + FIMG);
export const Golpe: React.FC = () => {
  const eles = g("Eles") - 0.2, falam = g("falam") - 0.3, real = g("realmente") - 0.2, pede = g("Pede") - 0.2, achando = g("achando") - 0.2, entrega = g("entregando") - 0.3, banco = g("Banco", g("golpista")) - 0.2, receb = g("Recebeu") - 0.2, desl = g("Desliga") - 0.15;
  const com = g("compra") - 0.1, pix = g("Pix") - 0.1, ace = g("acessar") - 0.1, app = g("aplicativo") - 0.1, tra = g("transferência") - 0.1, ins = g("instalar") - 0.1, cod = g("código") - 0.1;
  const p2 = g("Pix", banco) - 0.1, se = g("senha", banco) - 0.1, c2 = g("código", banco) - 0.1, inv = g("invadida") - 0.3, cui = g("cuidado") - 0.1;
  return (
    <AbsoluteFill style={{ backgroundColor: "#000" }}>
      <Sequence durationInFrames={fr(FG)}><Fala v={D.golpe} src="golpe.mp4" zooms={[eles, pede, receb]} origem="50% 38%" /></Sequence>
      {selo(0, eles, { texto: "ALERTA · GOLPE", titulo: "Te ligaram <b>“do banco”?</b>" })}
      {selo(eles, pede, { texto: "COMO ELES CHEGAM" })}
      {selo(pede, banco, { texto: "O QUE ELES PEDEM" })}
      {selo(banco, receb, { texto: "O QUE O BANCO NÃO PEDE" })}
      {selo(receb, FG, { texto: "O QUE FAZER" })}
      {seq(0.3, cui, (d) => <Chamada dur={d} />)}
      {ico(0.6, inv, { nome: "telefone", lado: "e", y: 335, pulsa: true })}
      {ico(inv, cui, { nome: "cadeado", lado: "d", y: 335, rotulo: "conta invadida?" })}
      {ico(cui, eles, { nome: "alerta", lado: "e", y: 335, pulsa: true, rotulo: "cuidado" })}
      {ico(com, falam, { nome: "cartao", lado: "e", y: 335, rotulo: "compra suspeita" })}
      {ico(pix, falam, { nome: "pix", lado: "d", y: 335, rotulo: "Pix que você não fez" })}
      {ico(ace, falam, { nome: "celular", lado: "e", y: 585, rotulo: "acesso à conta" })}
      {ico(real, pede, { nome: "banco", lado: "d", y: 335, rotulo: "parece o seu banco" })}
      {ico(app, achando, { nome: "celular", lado: "e", y: 335, rotulo: "abrir o app" })}
      {ico(tra, achando, { nome: "pix", lado: "d", y: 335, rotulo: "transferir" })}
      {ico(ins, achando, { nome: "alerta", lado: "e", y: 585, rotulo: "instalar algo" })}
      {ico(cod, achando, { nome: "codigo", lado: "d", y: 585, rotulo: "passar código" })}
      {ico(entrega, banco, { nome: "alerta", lado: "d", y: 335, pulsa: true, cor: "#E58A7F" })}
      {card(p2, receb, { kicker: "O BANCO NÃO PEDE", chips: [["Pix pra “conta segura”", 0], ["Senha", se - p2], ["Código de segurança", c2 - p2]], fonte: "Febraban, “Golpe da falsa central” (01/07/2026)" })}
      {ico(se, receb, { nome: "cadeado", lado: "e", y: 335 })}
      {ico(c2, receb, { nome: "codigo", lado: "d", y: 335 })}
      {ico(receb, desl, { nome: "telefone", lado: "e", y: 335, pulsa: true })}
      {ico(desl, FG, { nome: "desligar", lado: "e", y: 335, cor: "#E58A7F", rotulo: "desligue" })}
      {ico(g("orientações") - 0.8, FG, { nome: "escudo", lado: "d", y: 335, rotulo: "proteja-se" })}
      <Sequence durationInFrames={fr(FG)}><Legenda P={PG} fim={FG} /></Sequence>
      <Sequence from={fr(FG)}><Final kicker="GOLPE DA FALSA CENTRAL" titulo="Desligue.<br/><b>Confira.</b>" sub="Fale com o banco pelo aplicativo ou pelo número atrás do cartão." /></Sequence>
      <Musica fala={FG} final={FIMG} leito={0.05} />
    </AbsoluteFill>
  );
};

/* ===== perguntas rápidas (a caixinha já vem no vídeo) ===== */
const FIMP = 2.8;
const Pergunta: React.FC<{ id: string; extra?: React.ReactNode }> = ({ id, extra }) => {
  const v = D[id], P = palavras(v);
  return (
    <AbsoluteFill style={{ backgroundColor: "#000" }}>
      <Sequence durationInFrames={fr(v.dur)}><Fala v={v} src={`${id}.mp4`} origem="50% 30%" /></Sequence>
      {extra}
      <Sequence durationInFrames={fr(v.dur)}><Legenda P={P} fim={v.dur} /></Sequence>
      <Sequence from={fr(v.dur)}><Final kicker="CONTEÚDO INFORMATIVO" titulo="Cada caso<br/>é <b>único</b>." sub="Na dúvida, procure orientação profissional." /></Sequence>
      <Musica fala={v.dur} final={FIMP} leito={0.05} />
    </AbsoluteFill>
  );
};
export const durP = (id: string) => fr(D[id].dur + FIMP);
export const Nasce: React.FC = () => <Pergunta id="nasce" />;
export const Braco: React.FC = () => {
  const w = achaW(palavras(D.braco)), F = D.braco.dur, q = w("qualidade") - 0.2, d = w("documentos") - 0.2, b = w("benefício") - 0.3, at = w("atestados") - 0.2;
  return <Pergunta id="braco" extra={<>
    {ico(w("quebrei") - 0.2, w("Oh") - 0.1, { nome: "braco", lado: "e", y: 640, pulsa: true, rotulo: "quebrei o braço" })}
    {ico(w("Oh"), b, { nome: "cruz", lado: "d", y: 640, rotulo: "se cuide" })}
    {ico(b, q, { nome: "lista", lado: "e", y: 640, rotulo: "requisitos" })}
    {ico(q, F, { nome: "escudo", lado: "e", y: 640, rotulo: "qualidade de segurado" })}
    {ico(at, F, { nome: "ficha", lado: "d", y: 640, rotulo: "atestados" })}
    {ico(d, F, { nome: "cruz", lado: "e", y: 880, rotulo: "documentos médicos" })}
    {card(q, F, { kicker: "EM REGRA", titulo: "incapacidade por <b>mais de 15 dias</b> seguidos", fonte: "Lei nº 8.213/1991, art. 59" })}
  </>} />;
};
export const Manicure: React.FC = () => {
  const w = achaW(palavras(D.manicure)), F = D.manicure.dur, pr = w("prefeitura") - 0.2, ma = w("manicure") - 0.3, t = w("Tem", 5) - 0.1, c = w("comprovar") - 0.2, tr = w("trabalho", c) - 0.2, sa = w("salário", tr) - 0.3;
  return <Pergunta id="manicure" extra={<>
    {ico(pr, t, { nome: "predio", lado: "e", y: 640, rotulo: "prefeitura" })}
    {ico(ma, t, { nome: "esmalte", lado: "d", y: 640, rotulo: "manicure" })}
    {ico(w("maternidade") - 0.4, t, { nome: "bebe", lado: "e", y: 880 })}
    {ico(c, sa, { nome: "lista", lado: "e", y: 640, rotulo: "comprovar" })}
    {ico(tr, F, { nome: "esmalte", lado: "d", y: 640, rotulo: "segunda atividade" })}
    {ico(sa, F, { nome: "bebe", lado: "e", y: 640, rotulo: "salário-maternidade" })}
    {card(c, F, { kicker: "DEPENDE DO CASO", titulo: "requisitos conferidos em <b>cada atividade</b>", fonte: "Decreto nº 3.048/1999, art. 98" })}
  </>} />;
};
