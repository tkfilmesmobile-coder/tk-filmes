// Mercadinho José Cristóvão · "5 produtos que vão salvar a sua ceia de Natal" (23/12/2026)
// Estilo da inspiração: um corte por produto, título creme com estrelinhas, giro borrado no corte, luzes de festa.
import React from "react";
import { AbsoluteFill, Composition, Easing, Sequence, interpolate, random, registerRoot, spring, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { Audio, Video } from "@remotion/media";
import { loadFont } from "@remotion/google-fonts/InterTight";

const fonte = loadFont("normal", { weights: ["700"], subsets: ["latin", "latin-ext"] }).fontFamily;
const FPS = 30, f = (t: number) => Math.round(t * FPS);
const CREME = "#FFF6C2";
const COR = "contrast(1.08) saturate(1.1)";

type Cena = { arq: string; de: number; dur: number; texto: string; tam: number; fala?: boolean; semGiro?: boolean };
const CENAS: Cena[] = [
  { arq: "6453", de: 0.45, dur: 3.5, texto: "5 produtos\nque vão salvar a\nsua ceia de Natal", tam: 92, fala: true },
  { arq: "6454", de: 0.05, dur: 2, texto: "1 - Frango", tam: 118 },
  { arq: "6455", de: 0.5, dur: 2, texto: "2 - Frutas", tam: 118 },
  { arq: "6456", de: 0.6, dur: 2, texto: "3 - Lasanha", tam: 118 },
  { arq: "6458", de: 0.7, dur: 2, texto: "4 - Batata palha", tam: 112 },
  { arq: "6463", de: 0.2, dur: 2, texto: "5 - Leite condensado", tam: 98 },
  { arq: "6463", de: 2.2, dur: 3, texto: "Tudo pra sua ceia no\nMercadinho\nJosé Cristóvão", tam: 88, semGiro: true },
];
const INI = CENAS.map((_, i) => CENAS.slice(0, i).reduce((s, c) => s + f(c.dur), 0));
const TOTAL = CENAS.reduce((s, c) => s + f(c.dur), 0);

const Estrela: React.FC<{ x: number; y: number; tam: number; i: number }> = ({ x, y, tam, i }) => {
  const fr = useCurrentFrame(); const { fps } = useVideoConfig();
  const e = spring({ frame: fr - 3 - i * 2, fps, config: { damping: 9, stiffness: 190 } });
  const pisca = 1 + Math.sin(fr / 5 + i * 1.9) * 0.14;
  return (
    <svg viewBox="-50 -50 100 100" style={{ position: "absolute", left: x - tam / 2, top: y - tam / 2, width: tam, height: tam, transform: `scale(${e * pisca}) rotate(${Math.sin(fr / 14 + i) * 12}deg)`, filter: "drop-shadow(0 2px 6px rgba(0,0,0,.45))" }}>
      <polygon fill={CREME} points={Array.from({ length: 10 }, (_, k) => { const r = k % 2 ? 20 : 48, a = (Math.PI * k) / 5 - Math.PI / 2; return `${r * Math.cos(a)},${r * Math.sin(a)}`; }).join(" ")} />
    </svg>
  );
};

const Titulo: React.FC<{ texto: string; tam: number }> = ({ texto, tam }) => {
  const fr = useCurrentFrame(); const { fps } = useVideoConfig();
  const e = spring({ frame: fr - 1, fps, config: { damping: 12, stiffness: 200, mass: 0.6 } });
  const linhas = texto.split("\n"); const alt = linhas.length * tam * 1.02;
  // área útil: x 60–920; centro do bloco em y 1390 (abaixo dos produtos, fim antes de 1560)
  return (
    <div style={{ position: "absolute", left: 60, width: 860, top: 1390 - alt / 2, height: alt }}>
      <div style={{ textAlign: "center", fontFamily: fonte, fontWeight: 700, fontSize: tam, lineHeight: 1.02, letterSpacing: "-0.045em", color: CREME, whiteSpace: "nowrap", opacity: Math.min(1, e * 1.4), transform: `translateY(${(1 - e) * 60}px) scale(${0.8 + 0.2 * e})`, textShadow: "0 3px 10px rgba(0,0,0,.6), 0 0 34px rgba(0,0,0,.45)" }}>
        {linhas.map((l) => <div key={l}>{l}</div>)}
      </div>
      <Estrela i={0} x={70} y={-52} tam={64} />
      <Estrela i={1} x={690} y={-46} tam={42} />
      <Estrela i={2} x={20} y={-4} tam={32} />
      <Estrela i={3} x={200} y={alt + 52} tam={60} />
      <Estrela i={4} x={770} y={alt + 42} tam={50} />
    </div>
  );
};

// plano com zoom leve e giro borrado na entrada e na saída
const Plano: React.FC<{ c: Cena; i: number }> = ({ c, i }) => {
  const fr = useCurrentFrame(); const d = f(c.dur);
  const lim = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
  const ent = i === 0 || c.semGiro ? 0 : interpolate(fr, [0, 6], [1, 0], { ...lim, easing: Easing.out(Easing.cubic) });
  const prox = CENAS[i + 1];
  const sai = !prox || prox.semGiro ? 0 : interpolate(fr, [d - 4, d], [0, 1], { ...lim, easing: Easing.in(Easing.cubic) });
  const g = Math.max(ent, sai), x = ent * 260 - sai * 260;
  const soco = c.semGiro ? interpolate(fr, [0, 7], [0, 0.1], { ...lim, easing: Easing.out(Easing.cubic) }) : 0;
  const z = 1.02 + (fr / d) * 0.05 + soco + g * 0.5;
  return (
    <AbsoluteFill style={{ overflow: "hidden", background: "#000" }}>
      <svg width={0} height={0}><filter id={`m${i}`} x="-10%" width="120%"><feGaussianBlur stdDeviation={`${g * 55} ${g * 5}`} /></filter></svg>
      <AbsoluteFill style={{ transform: `translateX(${x}px) scale(${z})`, transformOrigin: "50% 35%", filter: `${COR}${g > 0.01 ? ` url(#m${i})` : ""}` }}>
        <Video src={staticFile(`midia/${c.arq}.mp4`)} trimBefore={f(c.de)} muted={!c.fala} volume={(q) => (c.fala ? 1.0 * interpolate(q, [0, 3, d - 4, d], [0, 1, 1, 0], lim) : 0)} style={{ width: "100%", height: "100%", objectFit: "cover" }} />
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

// luzes de festa: bolinhas desfocadas subindo + brilho quente nas bordas
const Luzes: React.FC = () => {
  const fr = useCurrentFrame();
  return (
    <AbsoluteFill style={{ mixBlendMode: "screen" }}>
      <AbsoluteFill style={{ opacity: 0.2 + 0.1 * Math.sin(fr / 22), background: `radial-gradient(circle at ${95 + 8 * Math.sin(fr / 40)}% 8%, #ff7a3c, transparent 38%), radial-gradient(circle at 0% 96%, #ff4a3c, transparent 34%)` }} />
      {Array.from({ length: 22 }, (_, i) => {
        const t = 10 + random(`t${i}`) * 26, vel = 1.2 + random(`v${i}`) * 2.2;
        const y = 1960 - ((random(`y${i}`) * 2000 + fr * vel) % 2000), x = random(`x${i}`) * 1080 + Math.sin(fr / 24 + i) * 26;
        return <div key={i} style={{ position: "absolute", left: x, top: y, width: t, height: t, borderRadius: t, background: "#ffdf9a", filter: "blur(2px)", opacity: 0.18 + 0.32 * Math.abs(Math.sin(fr / 13 + i * 2)) }} />;
      })}
    </AbsoluteFill>
  );
};

const Ceia: React.FC = () => {
  const lim = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      {CENAS.map((c, i) => <Sequence key={i} from={INI[i]} durationInFrames={f(c.dur)}><Plano c={c} i={i} /></Sequence>)}
      <Luzes />
      {CENAS.map((c, i) => <Sequence key={i} from={INI[i]} durationInFrames={f(c.dur)}><Titulo texto={c.texto} tam={c.tam} /></Sequence>)}
      {/* música baixa durante a fala, sobe no primeiro produto */}
      <Audio src={staticFile("trilha.wav")} volume={(q) => interpolate(q, [INI[1] - 6, INI[1] + 2], [0.16, 0.7], lim)} />
      {CENAS.slice(1, 6).map((_, k) => (
        <React.Fragment key={k}>
          <Sequence from={INI[k + 1] - 4}><Audio src={staticFile("sfx/sopro.wav")} volume={0.75} /></Sequence>
          <Sequence from={INI[k + 1]}><Audio src={staticFile("sfx/impacto.wav")} volume={0.45} /></Sequence>
        </React.Fragment>
      ))}
      <Sequence from={INI[6]}><Audio src={staticFile("sfx/impacto.wav")} volume={0.6} /><Audio src={staticFile("sfx/brilho.wav")} volume={0.4} /></Sequence>
    </AbsoluteFill>
  );
};

registerRoot(() => <Composition id="Ceia" component={Ceia} durationInFrames={TOTAL} fps={FPS} width={1080} height={1920} />);
