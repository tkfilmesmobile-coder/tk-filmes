// Tamara Chagas · 25 de novembro, Dia Internacional pela Eliminação da Violência contra a Mulher (gravação da equipe, 24/11/2026).
// Direção da Talyta: abre direto na 1ª fala, cortes secos, trilha delicada e crescente, cor cinza e dramática,
// abertura com os vídeos dos machucados piscando com efeitos sonoros (referência: campanha "É problema meu"),
// aviso de imagem ilustrativa nessa parte, encerramento com todas dizendo "Por uma vida sem violência", tela final.
import React from "react";
import { AbsoluteFill, Img, OffthreadVideo, Sequence, interpolate, staticFile, useCurrentFrame } from "remotion";
import { Audio } from "@remotion/media";
import { loadFont } from "@remotion/google-fonts/Inter";

const { fontFamily } = loadFont("normal", { weights: ["200", "300", "500", "600", "700"], subsets: ["latin", "latin-ext"] });
export const FPS = 30;
const fr = (s: number) => Math.round(s * FPS);
const cl = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;

type W = [string, number]; // palavra, início (s, relativo ao corte)
type Seg = { src: string; dur: number; linhas: W[][]; forte?: string[]; zoom?: number };

// cortes já tratados (cor cinza) em public/c; tempos relativos ao início de cada corte
const FALAS: Seg[] = [
  { src: "f02", dur: 3.88, forte: ["ciúme", "controle."], linhas: [[["É", 0.0], ["quando", 0.22], ["o", 0.44], ["ciúme", 0.72]], [["deixa", 0.96], ["de", 1.28], ["ser", 1.5], ["cuidado", 1.68]], [["e", 2.28], ["se", 2.62], ["torna", 2.7], ["controle.", 3.02]]] },
  { src: "f03", dur: 4.72, forte: ["roupas,", "dinheiro", "escolhas."], linhas: [[["É", 0.12], ["quando", 0.78], ["controlam", 0.98]], [["suas", 1.64], ["roupas,", 1.9], ["seu", 2.78], ["dinheiro", 2.92]], [["e", 3.24], ["suas", 3.64], ["escolhas.", 3.86]]] },
  { src: "f04", dur: 4.57, forte: ["palavras", "medo"], linhas: [[["É", 0.12], ["quando", 0.7], ["você", 1.28], ["precisa", 1.52]], [["medir", 2.0], ["suas", 2.3], ["palavras", 2.48]], [["por", 2.96], ["medo", 3.24], ["da", 3.42], ["reação", 3.58], ["de", 4.0], ["alguém.", 4.16]]] },
  { src: "f05", dur: 3.8, forte: ["quem", "é"], linhas: [[["É", 0.0], ["quando", 0.54], ["você", 0.74], ["deixa", 1.04]], [["de", 1.26], ["ser", 1.44], ["quem", 1.64], ["é", 1.9]], [["para", 2.16], ["evitar", 2.46], ["uma", 2.82], ["discussão.", 3.0]]] },
  { src: "f06", dur: 3.71, forte: ["amor", "medo."], linhas: [[["Nenhuma", 0.13], ["mulher", 0.79], ["deveria", 1.13]], [["chamar", 1.55], ["de", 1.89], ["amor", 2.05]], [["aquilo", 2.49], ["que", 2.69], ["lhe", 2.85], ["causa", 2.93], ["medo.", 3.13]]] },
  { src: "f07", dur: 5.54, zoom: 1.08, forte: ["sair", "dela."], linhas: [[["Nenhuma", 0.12], ["mulher", 0.64], ["deveria", 1.04]], [["viver", 1.52], ["em", 1.76], ["uma", 2.04], ["relação", 2.18]], [["por", 2.86], ["não", 3.52], ["ter", 3.72], ["condições", 4.1]], [["de", 4.58], ["sair", 4.8], ["dela.", 5.02]]] },
  { src: "f08", dur: 4.0, forte: ["proteção,", "liberdade", "recomeço."], linhas: [[["Você", 0.14], ["tem", 0.46], ["direito", 0.7]], [["à", 0.94], ["proteção,", 1.18], ["liberdade", 2.06]], [["e", 2.62], ["a", 2.92], ["um", 3.02], ["recomeço.", 3.14]]] },
  { src: "f09", dur: 8.35, forte: ["compromisso", "violência"], linhas: [[["Hoje,", 0.2], ["como", 1.18], ["mulheres", 1.54]], [["e", 1.96], ["profissionais,", 2.16]], [["reafirmamos", 3.12], ["o", 3.96], ["nosso", 4.12], ["compromisso", 4.3]], [["em", 5.24], ["combate", 5.9], ["à", 6.46], ["violência", 6.6]], [["contra", 7.3], ["a", 7.78], ["mulher.", 7.92]]] },
];
// encerramento: todas dizem a mesma frase, uma depois da outra
const CORO: Seg[] = [
  { src: "e1", dur: 1.68, linhas: [[["Por", 0.12], ["uma", 0.38], ["vida", 0.54], ["sem", 0.8], ["violência.", 0.98]]] },
  { src: "e2", dur: 2.52, linhas: [[["Por", 0.06], ["uma", 0.82], ["vida", 0.96], ["sem", 1.3], ["violência.", 1.64]]] },
  { src: "e3", dur: 1.64, linhas: [[["Por", 0.12], ["uma", 0.28], ["vida", 0.38], ["sem", 0.6], ["violência.", 0.9]]] },
  { src: "e4", dur: 2.8, linhas: [[["Por", 0.12], ["uma", 0.76], ["vida", 0.96], ["sem", 1.34], ["violência.", 1.92]]] },
  { src: "e5", dur: 2.27, linhas: [[["Por", 0.12], ["uma", 0.34], ["vida", 0.5], ["sem", 0.9], ["violência.", 1.3]]] },
  { src: "e6", dur: 2.9, linhas: [[["Por", 0.13], ["uma", 0.46], ["vida", 0.6], ["sem", 0.9], ["violência.", 1.36]]] },
];
const ABERTURA = 3.7; // dura a 1ª fala (f01), por cima dos machucados
const ABERTURA_TXT: W[][] = [[["Violência", 0.15], ["não", 0.57], ["é", 0.79], ["só", 0.89]], [["quando", 1.11], ["deixa", 1.53]], [["marcas", 2.25], ["no", 2.67], ["corpo.", 2.91]]];
const FINAL = 6.0;
const tFalas = FALAS.reduce((a, s) => a + s.dur, 0);
const tCoro = CORO.reduce((a, s) => a + s.dur, 0);
export const DURACAO = fr(ABERTURA + tFalas + tCoro + FINAL);

/* ---------- legenda: palavra a palavra, Inter fina com palavras fortes ---------- */
const Legenda: React.FC<{ linhas: W[][]; forte?: string[]; topo?: number }> = ({ linhas, forte = [], topo = 1380 }) => {
  const f = useCurrentFrame();
  return (
    <div style={{ position: "absolute", left: 80, right: 80, top: topo, fontFamily, textAlign: "center", color: "#fff", textShadow: "0 2px 16px rgba(0,0,0,.6)" }}>
      {linhas.map((l, i) => (
        <div key={i} style={{ fontSize: 58, lineHeight: 1.18, letterSpacing: "-0.02em" }}>
          {l.map(([w, t], j) => {
            const o = interpolate(f, [fr(t) - 2, fr(t) + 3], [0, 1], cl);
            const b = forte.includes(w);
            return <span key={j} style={{ opacity: o, fontWeight: b ? 700 : 300, marginRight: 14, display: "inline-block", transform: `translateY(${(1 - o) * 10}px)` }}>{w}</span>;
          })}
        </div>
      ))}
    </div>
  );
};

/* ---------- abertura: os machucados piscando, com pretos no meio e um impacto a cada corte ---------- */
// [corte, início no corte (s), início na timeline (quadros), duração (quadros)]
const FLASH: [string, number, number, number][] = [
  ["m_c", 0.3, 0, 9], ["m_b", 0.5, 11, 9], ["m_a", 1.2, 22, 9], ["m_c", 1.6, 33, 8], ["m_b", 2.0, 41, 8], ["m_a", 2.0, 49, 8], ["m_c", 2.6, 59, 7], ["m_a", 1.4, 68, 43],
];
const Abertura: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill style={{ backgroundColor: "#000" }}>
      {FLASH.map(([src, ini, t0, d], i) => (
        <Sequence key={i} from={t0} durationInFrames={d}>
          <AbsoluteFill style={{ transform: `scale(${1.04 + (i === FLASH.length - 1 ? 0.05 : 0.02) * interpolate(f - t0, [0, d], [0, 1], cl)})` }}>
            <OffthreadVideo src={staticFile(`c/${src}.mp4`)} startFrom={fr(ini)} muted style={{ width: "100%", height: "100%", objectFit: "cover" }} />
          </AbsoluteFill>
        </Sequence>
      ))}
      <div style={{ position: "absolute", top: 250, left: 0, right: 0, textAlign: "center", fontFamily, fontSize: 28, letterSpacing: "0.2em", fontWeight: 600, color: "rgba(255,255,255,.9)" }}>
        IMAGENS MERAMENTE ILUSTRATIVAS
        <div style={{ marginTop: 10, fontSize: 22, letterSpacing: "0.16em", fontWeight: 400 }}>CRIADAS COM MAQUIAGEM E EFEITOS</div>
      </div>
      <Legenda linhas={ABERTURA_TXT} forte={["marcas", "corpo."]} />
    </AbsoluteFill>
  );
};

const Fala: React.FC<{ s: Seg }> = ({ s }) => (
  <AbsoluteFill style={{ backgroundColor: "#000" }}>
    <AbsoluteFill style={{ transform: `scale(${s.zoom ?? 1})`, transformOrigin: "50% 35%" }}>
      <OffthreadVideo src={staticFile(`c/${s.src}.mp4`)} volume={1} style={{ width: "100%", height: "100%", objectFit: "cover" }} />
    </AbsoluteFill>
    <Legenda linhas={s.linhas} forte={s.forte} />
  </AbsoluteFill>
);

/* ---------- tela final ---------- */
const Final: React.FC = () => {
  const f = useCurrentFrame();
  const a = (d: number) => interpolate(f, [d, d + 18], [0, 1], cl);
  const up = (d: number) => `translateY(${(1 - a(d)) * 16}px)`;
  return (
    <AbsoluteFill style={{ backgroundColor: "#0d0d0d", fontFamily, color: "#fff", alignItems: "center", justifyContent: "center", textAlign: "center", padding: "0 96px" }}>
      <div style={{ fontSize: 26, letterSpacing: "0.42em", fontWeight: 600, color: "#E6D3B8", opacity: a(4), transform: up(4) }}>25 DE NOVEMBRO</div>
      <div style={{ width: 70, height: 2, background: "#E6D3B8", margin: "34px 0", opacity: a(8) }} />
      <div style={{ fontSize: 76, lineHeight: 1.12, letterSpacing: "-0.035em", fontWeight: 200, opacity: a(12), transform: up(12) }}>
        Ser mulher não deveria significar <b style={{ fontWeight: 700 }}>viver com medo.</b>
      </div>
      <div style={{ marginTop: 44, fontSize: 30, lineHeight: 1.4, fontWeight: 300, color: "rgba(255,255,255,.82)", opacity: a(26), transform: up(26) }}>
        Dia Internacional pela Eliminação<br />da Violência contra a Mulher
      </div>
      <div style={{ marginTop: 56, fontSize: 40, fontWeight: 600, letterSpacing: "0.02em", opacity: a(38), transform: up(38) }}>
        Ligue <span style={{ color: "#E6D3B8" }}>180</span> · Emergências <span style={{ color: "#E6D3B8" }}>190</span>
      </div>
      <Img src={staticFile("logo.png")} style={{ position: "absolute", bottom: 230, width: 230, opacity: a(50) * 0.95 }} />
    </AbsoluteFill>
  );
};

const S = (t: number, nome: string, v: number) => <Sequence from={t}><Audio src={staticFile(`sfx/${nome}.wav`)} volume={v} /></Sequence>;

export const Violencia: React.FC = () => {
  let t = fr(ABERTURA);
  const falas = FALAS.map((s, i) => { const el = <Sequence key={`f${i}`} from={t} durationInFrames={fr(s.dur)}><Fala s={s} /></Sequence>; t += fr(s.dur); return el; });
  const tCoroIni = t;
  const coro = CORO.map((s, i) => { const el = <Sequence key={`c${i}`} from={t} durationInFrames={fr(s.dur)}><Fala s={s} /></Sequence>; t += fr(s.dur); return el; });
  const tFinal = t;
  const hits = ["impact", "thump2", "thump", "impact", "thump2", "thump", "glitch", "boom"];
  return (
    <AbsoluteFill style={{ backgroundColor: "#000" }}>
      <Sequence durationInFrames={fr(ABERTURA)}><Abertura /></Sequence>
      {/* 1ª fala (só o som) por baixo dos machucados */}
      <Sequence durationInFrames={fr(ABERTURA)}><OffthreadVideo src={staticFile("c/f01.mp4")} style={{ opacity: 0 }} /></Sequence>
      {falas}
      {coro}
      <Sequence from={tFinal}><Final /></Sequence>
      {FLASH.map(([, , t0], i) => <React.Fragment key={`h${i}`}>{S(t0, hits[i], i === FLASH.length - 1 ? 0.5 : 0.32)}</React.Fragment>)}
      {/* trilha: entra baixinha, cresce e fica firme no coro e na tela final */}
      <Audio src={staticFile("trilha.wav")} volume={(f) => interpolate(f, [0, fr(ABERTURA), tCoroIni, tFinal, tFinal + fr(1.5), DURACAO - fr(1.2), DURACAO], [0.1, 0.16, 0.24, 0.34, 0.6, 0.6, 0], cl)} />
    </AbsoluteFill>
  );
};
