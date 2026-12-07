// Mercadinho José Cristovão · Black da Economia (gravações de 2026-11-27).
// Vídeo 3 "Investigação": ela chega pra investigar e vaza que a Black da Economia é amanhã (28/11).
//   Música da referência por baixo, legenda palavra a palavra, headlines fortes, peças de investigação
//   (fita de cena do crime, relatório datilografado, polaroid de evidência, jornal "edição extra", carimbos) e SFX.
// Vídeo 1 "Elogio": trend "Quando o cliente elogia meu atendimento:" com o áudio e os cortes da inspiração e o
//   final de tela branca com a logo crescendo.
// Mídia em public/mercadinho/ (fonte e scripts em clientes/mercadinho-ze-cristovao/edicao/2026-11-27-black-da-economia).
import React from "react";
import { AbsoluteFill, Img, Sequence, interpolate, random, spring, staticFile, useCurrentFrame, useVideoConfig, Easing } from "remotion";
import { Audio, Video } from "@remotion/media";
import { loadFont as loadAnton } from "@remotion/google-fonts/Anton";
import { loadFont as loadMont } from "@remotion/google-fonts/Montserrat";
import { loadFont as loadElite } from "@remotion/google-fonts/SpecialElite";
import { loadFont as loadMarker } from "@remotion/google-fonts/PermanentMarker";
import { loadFont as loadPoppins } from "@remotion/google-fonts/Poppins";

const anton = loadAnton("normal", { weights: ["400"], subsets: ["latin", "latin-ext"] }).fontFamily;
const mont = loadMont("normal", { weights: ["700", "800", "900"], subsets: ["latin", "latin-ext"] }).fontFamily;
const elite = loadElite("normal", { weights: ["400"], subsets: ["latin", "latin-ext"] }).fontFamily;
const marker = loadMarker("normal", { weights: ["400"], subsets: ["latin"] }).fontFamily;
const poppins = loadPoppins("normal", { weights: ["800"], subsets: ["latin", "latin-ext"] }).fontFamily;

const FPS = 30;
const f = (t: number) => Math.round(t * FPS);
const AMARELO = "#FFD60A", VERMELHO = "#E0182D", PAPEL = "#F1EAD9", TINTA = "#141414";

// ───────────────────────────── utilitários visuais ─────────────────────────────

// borda rasgada: polígono com pontas aleatórias (semente fixa) nas 4 bordas
const rasgado = (seed: string, amp = 1.6, passos = 26) => {
  const p: string[] = [];
  const r = (i: number) => random(`${seed}-${i}`) * amp;
  for (let i = 0; i <= passos; i++) p.push(`${(i / passos) * 100}% ${r(i)}%`);
  for (let i = 0; i <= passos; i++) p.push(`${100 - r(100 + i)}% ${(i / passos) * 100}%`);
  for (let i = passos; i >= 0; i--) p.push(`${(i / passos) * 100}% ${100 - r(200 + i)}%`);
  for (let i = passos; i >= 0; i--) p.push(`${r(300 + i)}% ${(i / passos) * 100}%`);
  return `polygon(${p.join(",")})`;
};

// filtros SVG usados pelos carimbos (tinta falhada) e pelo papel (grão)
const Filtros: React.FC = () => (
  <svg width={0} height={0} style={{ position: "absolute" }}>
    <defs>
      <filter id="tinta-falhada">
        <feTurbulence type="fractalNoise" baseFrequency="0.55" numOctaves={3} seed={4} result="n" />
        <feColorMatrix in="n" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  -3.2 0 0 0 2.45" result="m" />
        <feComposite in="SourceGraphic" in2="m" operator="in" />
      </filter>
      <filter id="grao-papel">
        <feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves={2} seed={8} />
        <feColorMatrix type="matrix" values="0 0 0 0 0.35  0 0 0 0 0.28  0 0 0 0 0.18  0 0 0 0.55 0" />
      </filter>
    </defs>
  </svg>
);
const Grao: React.FC<{ opacidade?: number }> = ({ opacidade = 0.35 }) => (
  <svg style={{ position: "absolute", inset: 0, width: "100%", height: "100%", opacity: opacidade, mixBlendMode: "multiply" }}>
    <rect width="100%" height="100%" filter="url(#grao-papel)" />
  </svg>
);

// entrada com "soco": escala grande → 1 com mola, e saída rápida nos últimos quadros
const useSoco = (dur: number, de = 1.5, saida = 5) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const e = spring({ frame, fps, config: { damping: 13, stiffness: 220, mass: 0.6 } });
  const escala = interpolate(e, [0, 1], [de, 1]);
  const op = interpolate(frame, [0, 2, dur - saida, dur], [0, 1, 1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const fim = interpolate(frame, [dur - saida, dur], [1, 0.85], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  return { escala: escala * fim, op, frame };
};

// ───────────────────────────── peças de investigação ─────────────────────────────

// Fita zebrada de cena do crime, entra deslizando e o texto corre devagar
const Fita: React.FC<{ y: number; ang: number; dir: 1 | -1; dur: number; texto?: string }> = ({ y, ang, dir, dur, texto = "CONFIDENCIAL  ●  NÃO ULTRAPASSE  ●  INVESTIGAÇÃO EM ANDAMENTO  ●  " }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const ent = spring({ frame, fps, config: { damping: 18, stiffness: 200 } });
  const sai = interpolate(frame, [dur - 7, dur], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.in(Easing.cubic) });
  const x = (1 - ent) * dir * 1900 - sai * dir * 1900;
  return (
    <div style={{ position: "absolute", left: -360, top: y, width: 1800, height: 86, transform: `translateX(${x}px) rotate(${ang}deg)`, background: "#F6C915", borderTop: "7px solid #111", borderBottom: "7px solid #111", overflow: "hidden", boxShadow: "0 14px 30px rgba(0,0,0,0.45)" }}>
      <div style={{ whiteSpace: "nowrap", fontFamily: mont, fontWeight: 900, fontSize: 40, letterSpacing: "0.06em", color: "#111", lineHeight: "72px", transform: `translateX(${-((frame * 3.2) % 900) * dir}px)` }}>
        {texto.repeat(5)}
      </div>
    </div>
  );
};

// Headline: tarjas pretas com texto branco (destaque [[assim]] em amarelo), rótulo vermelho opcional, fita nos cantos
type Head = { de: number; ate: number; texto: string; rotulo?: string; glitch?: boolean; tam?: number; top?: number };
const Headline: React.FC<{ h: Head }> = ({ h }) => {
  const dur = f(h.ate) - f(h.de);
  const { escala, op, frame } = useSoco(dur, 1.2);
  const linhas = h.texto.split("\n");
  const jitter = h.glitch && (frame < 10 || (frame % 23 < 3)) ? 1 : 0;
  const gx = jitter * (random(`gx${frame}`) - 0.5) * 34;
  const sombraGlitch = jitter ? `${-6 - random(`a${frame}`) * 6}px 0 0 rgba(255,0,60,0.85), ${6 + random(`b${frame}`) * 6}px 0 0 rgba(0,240,255,0.85)` : "none";
  const piscar = Math.floor(frame / 8) % 2 === 0;
  return (
    <div style={{ position: "absolute", top: h.top ?? 235, left: 50, right: 50, display: "flex", flexDirection: "column", alignItems: "center", opacity: op, transform: `translateX(${gx}px) scale(${escala}) rotate(-2deg)` }}>
      {h.rotulo ? (
        <div style={{ background: VERMELHO, color: "white", fontFamily: mont, fontWeight: 900, fontSize: 30, letterSpacing: "0.18em", padding: "8px 20px 8px 16px", marginBottom: 14, display: "flex", alignItems: "center", gap: 12, boxShadow: "0 8px 20px rgba(0,0,0,0.4)" }}>
          <span style={{ width: 18, height: 18, borderRadius: 9, background: "white", opacity: piscar ? 1 : 0.25 }} />
          {h.rotulo}
        </div>
      ) : null}
      {linhas.map((l, i) => {
        const partes = l.split(/(\[\[[^\]]+\]\])/).filter(Boolean);
        return (
          <div key={i} style={{ position: "relative", background: TINTA, padding: "6px 26px 10px", marginTop: i === 0 ? 0 : -4, transform: `rotate(${i % 2 ? 1.2 : -0.6}deg)`, boxShadow: "0 12px 28px rgba(0,0,0,0.45)" }}>
            <span style={{ fontFamily: anton, fontSize: h.tam ?? 112, lineHeight: 1.08, color: "white", textTransform: "uppercase", letterSpacing: "0.01em", textShadow: sombraGlitch }}>
              {partes.map((p, k) => (p.startsWith("[[") ? <span key={k} style={{ color: AMARELO }}>{p.slice(2, -2)}</span> : <span key={k}>{p}</span>))}
            </span>
          </div>
        );
      })}
    </div>
  );
};

// Carimbo de tinta (falhado), entra batendo
const Carimbo: React.FC<{ texto: string; sub?: string; x: number; y: number; ang: number; dur: number; cor?: string; tam?: number }> = ({ texto, sub, x, y, ang, dur, cor = VERMELHO, tam = 120 }) => {
  const frame = useCurrentFrame();
  const esc = interpolate(frame, [0, 4], [2.6, 1], { extrapolateRight: "clamp", easing: Easing.in(Easing.quad) });
  const op = interpolate(frame, [0, 3, dur - 4, dur], [0, 0.93, 0.93, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const tranco = frame >= 4 && frame < 9 ? Math.sin(frame * 3) * 3 : 0;
  return (
    <div style={{ position: "absolute", left: x, top: y, transform: `translate(-50%,-50%) rotate(${ang}deg) scale(${esc}) translateY(${tranco}px)`, opacity: op }}>
      <div style={{ filter: "url(#tinta-falhada)", border: `11px solid ${cor}`, outline: `4px solid ${cor}`, outlineOffset: 8, borderRadius: 16, padding: "4px 34px 10px", color: cor, textAlign: "center" }}>
        <div style={{ fontFamily: anton, fontSize: tam, lineHeight: 1.05, letterSpacing: "0.05em", textTransform: "uppercase" }}>{texto}</div>
        {sub ? <div style={{ fontFamily: mont, fontWeight: 900, fontSize: tam * 0.3, letterSpacing: "0.3em", marginTop: -4 }}>{sub}</div> : null}
      </div>
    </div>
  );
};

// Pedaço de fita crepe
const Durex: React.FC<{ x: number; y: number; ang: number; w?: number }> = ({ x, y, ang, w = 130 }) => (
  <div style={{ position: "absolute", left: x, top: y, width: w, height: 42, background: "rgba(232,220,180,0.82)", transform: `rotate(${ang}deg)`, boxShadow: "0 2px 6px rgba(0,0,0,0.25)", clipPath: rasgado(`durex${x}${y}`, 4, 8) }} />
);

// Alfinete vermelho
const Alfinete: React.FC<{ x: number; y: number }> = ({ x, y }) => (
  <div style={{ position: "absolute", left: x - 19, top: y - 19, width: 38, height: 38, borderRadius: 19, background: "radial-gradient(circle at 35% 30%, #ff8a8a, #d1121f 45%, #6e0008)", boxShadow: "4px 8px 10px rgba(0,0,0,0.5)" }} />
);

// Digital (impressão digital) desenhada com arcos
const Digital: React.FC<{ x: number; y: number; tam?: number; op?: number }> = ({ x, y, tam = 150, op = 0.5 }) => (
  <svg viewBox="-50 -60 100 120" style={{ position: "absolute", left: x, top: y, width: tam, height: tam * 1.2, opacity: op }}>
    {Array.from({ length: 9 }).map((_, i) => {
      const r = 6 + i * 5.2;
      const corte = 20 + random(`dig${i}`) * 70;
      return <path key={i} d={`M ${-r} ${4 + i * 0.6} A ${r} ${r * 1.25} 0 1 1 ${r * Math.cos((corte * Math.PI) / 180)} ${r * 1.25 * Math.sin((corte * Math.PI) / 180) + 4}`} fill="none" stroke="#2b2b2b" strokeWidth={2.6} strokeLinecap="round" strokeDasharray={i % 3 === 0 ? "14 5" : undefined} />;
    })}
  </svg>
);

// Lupa
const Lupa: React.FC<{ x: number; y: number; tam?: number; ang?: number }> = ({ x, y, tam = 190, ang = -30 }) => (
  <svg viewBox="0 0 100 100" style={{ position: "absolute", left: x, top: y, width: tam, height: tam, transform: `rotate(${ang}deg)`, filter: "drop-shadow(6px 10px 8px rgba(0,0,0,0.45))" }}>
    <circle cx={40} cy={40} r={26} fill="rgba(200,235,255,0.25)" stroke="#1d1d1d" strokeWidth={8} />
    <path d="M 26 30 A 16 16 0 0 1 40 22" stroke="white" strokeWidth={3} fill="none" opacity={0.8} />
    <rect x={58} y={56} width={14} height={40} rx={5} fill="#5a3a22" transform="rotate(-45 65 76)" />
  </svg>
);

// Placa de alerta
const Alerta: React.FC<{ x: number; y: number; tam?: number }> = ({ x, y, tam = 220 }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const e = spring({ frame, fps, config: { damping: 9, stiffness: 180 } });
  const pulso = 1 + Math.sin(frame / 2.2) * 0.04;
  return (
    <svg viewBox="0 0 100 90" style={{ position: "absolute", left: x, top: y, width: tam, height: tam * 0.9, transform: `scale(${e * pulso}) rotate(${(1 - e) * 40 + 8}deg)`, filter: "drop-shadow(0 10px 14px rgba(0,0,0,0.5))" }}>
      <path d="M50 4 L96 84 L4 84 Z" fill={VERMELHO} stroke="white" strokeWidth={5} strokeLinejoin="round" />
      <rect x={45} y={28} width={10} height={32} rx={4} fill="white" />
      <circle cx={50} cy={71} r={6} fill="white" />
    </svg>
  );
};

// Relatório datilografado (bloco de papel pautado)
const Relatorio: React.FC<{ dur: number; linhas: string[]; x: number; y: number }> = ({ dur, linhas, x, y }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const e = spring({ frame, fps, config: { damping: 14, stiffness: 160 } });
  const op = interpolate(frame, [dur - 6, dur], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const total = linhas.join("").length;
  const fimDig = Math.min(dur - 12, 10 + total * 1.05);
  let resta = Math.floor(interpolate(frame, [8, fimDig], [0, total], { extrapolateLeft: "clamp", extrapolateRight: "clamp" }));
  const lupaX = 730 + Math.sin(frame / 9) * 50, lupaY = 60 + Math.cos(frame / 11) * 30;
  return (
    <div style={{ position: "absolute", left: x, top: y, width: 960, height: 290, opacity: op, transform: `translateY(${(1 - e) * 700}px) rotate(${-2 + (1 - e) * -8}deg)` }}>
      <div style={{ position: "absolute", inset: 0, background: PAPEL, clipPath: rasgado("relatorio", 1.2), boxShadow: "0 18px 40px rgba(0,0,0,0.5)", overflow: "hidden",
        backgroundImage: "repeating-linear-gradient(180deg, transparent 0 51px, rgba(70,110,190,0.28) 51px 53px)" }}>
        <div style={{ position: "absolute", left: 64, top: 0, bottom: 0, width: 3, background: "rgba(220,40,40,0.5)" }} />
        <Grao opacidade={0.5} />
        <div style={{ position: "absolute", left: 84, top: 14, right: 24 }}>
          <div style={{ fontFamily: elite, fontSize: 34, color: TINTA, letterSpacing: "0.04em" }}>RELATÓRIO Nº 028 · <span style={{ color: VERMELHO }}>MISSÃO: DESCOBRIR TUDO</span></div>
          {linhas.map((l, i) => {
            const vis = l.slice(0, Math.max(0, resta)); resta -= l.length;
            const [rot, ...resto] = vis.split(":");
            return (
              <div key={i} style={{ fontFamily: elite, fontSize: 32, color: "#222", lineHeight: "53px", marginTop: i === 0 ? 22 : 0, whiteSpace: "nowrap" }}>
                {resto.length ? <><b style={{ color: VERMELHO }}>{rot}:</b>{resto.join(":")}</> : rot}
              </div>
            );
          })}
        </div>
        <Digital x={800} y={150} tam={110} op={0.35} />
      </div>
      <Durex x={400} y={-16} ang={-4} w={150} />
      <Lupa x={lupaX} y={lupaY} tam={200} />
      {Array.from({ length: Math.ceil(total / 2) }).map((_, i) => (
        <Sequence key={i} from={8 + Math.round(i * 2 * ((fimDig - 8) / total))} durationInFrames={4}><Audio src={staticFile("mercadinho/sfx/tecla.wav")} volume={0.35} /></Sequence>
      ))}
    </div>
  );
};

// Polaroid de evidência (quadro congelado do próprio vídeo) presa com alfinete
// (Freeze de vídeo dentro de Sequence tardia volta pro quadro 0 no @remotion/media: a foto é um still extraído pelo ffmpeg)
const Polaroid: React.FC<{ dur: number; x: number; y: number; ang: number; foto: string; legenda: string; pos?: string; escala?: number }> = ({ dur, x, y, ang, foto, legenda, pos = "50% 30%", escala = 1 }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const e = spring({ frame, fps, config: { damping: 12, stiffness: 170 } });
  const op = interpolate(frame, [dur - 6, dur], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  // a foto "revela": começa estourada e assenta
  const revela = interpolate(frame, [0, 16], [2.2, 1], { extrapolateRight: "clamp" });
  return (
    <div style={{ position: "absolute", left: x, top: y, width: 400, height: 480, opacity: op, transformOrigin: "top left", transform: `scale(${escala * interpolate(e, [0, 1], [1.3, 1])}) rotate(${ang + (1 - e) * 16}deg)` }}>
      <div style={{ position: "absolute", inset: 0, background: "#FBFAF6", boxShadow: "0 20px 40px rgba(0,0,0,0.55)", padding: 22 }}>
        <div style={{ width: 356, height: 356, overflow: "hidden", background: "#222", filter: `brightness(${revela}) contrast(1.08) saturate(0.85)` }}>
          <Img src={staticFile(foto)} style={{ width: "100%", height: "100%", objectFit: "cover", objectPosition: pos }} />
        </div>
        <div style={{ fontFamily: marker, fontSize: 36, color: "#1a1a1a", textAlign: "center", marginTop: 16, transform: "rotate(-2deg)" }}>{legenda}</div>
      </div>
      <Alfinete x={200} y={18} />
    </div>
  );
};

// Jornal "edição extra" rasgado
const Jornal: React.FC<{ dur: number }> = ({ dur }) => {
  const frame = useCurrentFrame();
  const esc = interpolate(frame, [0, 5], [1.25, 1], { extrapolateRight: "clamp", easing: Easing.in(Easing.quad) });
  const rot = interpolate(frame, [0, 6], [-14, -2.5], { extrapolateRight: "clamp" });
  const sai = interpolate(frame, [dur - 7, dur], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.in(Easing.cubic) });
  // fica todo acima da cabeça dela (rosto começa em y ~500 nesse trecho)
  return (
    <div style={{ position: "absolute", left: 60, top: 140, width: 960, height: 330, transformOrigin: "50% 0%", transform: `translateX(${sai * -1300}px) scale(${esc}) rotate(${rot}deg)`, opacity: interpolate(frame, [0, 2], [0, 1], { extrapolateRight: "clamp" }) }}>
      <div style={{ position: "absolute", inset: 0, background: "#EEE6D3", clipPath: rasgado("jornal", 1.4, 34), boxShadow: "0 24px 50px rgba(0,0,0,0.6)", padding: "26px 44px", overflow: "hidden" }}>
        <Grao opacidade={0.55} />
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", borderBottom: "4px double #222", paddingBottom: 8 }}>
          <div style={{ background: VERMELHO, color: "white", fontFamily: anton, fontSize: 38, padding: "2px 16px", letterSpacing: "0.06em" }}>EDIÇÃO EXTRA</div>
          <div style={{ fontFamily: elite, fontSize: 26, color: "#333" }}>O INFORMANTE · 27/11/2026</div>
        </div>
        <div style={{ fontFamily: anton, fontSize: 88, lineHeight: 1.0, color: TINTA, marginTop: 10, textTransform: "uppercase", letterSpacing: "0.005em" }}>
          A maior <span style={{ background: AMARELO, padding: "0 10px" }}>Black</span><br />da economia
        </div>
        <div style={{ fontFamily: mont, fontWeight: 800, fontSize: 30, color: "#222", marginTop: 10 }}>Mercadinho José Cristovão confirma: é amanhã</div>
      </div>
      <Durex x={-30} y={30} ang={-38} />
      <Durex x={870} y={-8} ang={32} />
    </div>
  );
};

// ───────────────────────────── legenda ─────────────────────────────

type Palavra = [string, number, number, 0 | 1 | 2]; // texto, início, fim, destaque (1 amarelo, 2 vermelho)
const LEGENDA3: Palavra[][] = [
  [["ACABEI", 0, 0.66, 0], ["DE", 0.66, 0.78, 0], ["CHEGAR", 0.78, 0.96, 0], ["AQUI", 0.96, 1.18, 0]],
  [["NO", 1.18, 1.3, 0], ["MERCADINHO", 1.3, 1.68, 1]],
  [["JOSÉ", 1.68, 1.84, 1], ["CRISTOVÃO,", 1.84, 2.38, 1]],
  [["VOU", 2.4, 2.5, 0], ["COLHER", 2.5, 2.78, 0], ["O", 2.78, 2.84, 0], ["MÁXIMO", 2.84, 3.14, 0]],
  [["DE", 3.14, 3.36, 0], ["INFORMAÇÕES", 3.36, 3.72, 1]],
  [["E", 3.72, 3.96, 0], ["PASSAR", 3.96, 4.12, 0], ["TUDO", 4.12, 4.34, 0], ["PRA", 4.34, 4.5, 0], ["VOCÊS.", 4.5, 4.82, 0]],
  [["E", 5.1, 5.38, 0], ["EU", 5.38, 5.5, 0], ["NÃO", 5.5, 5.58, 0], ["TÔ", 5.58, 5.78, 0], ["EXAGERANDO", 5.78, 6.26, 1]],
  [["NÃO,", 6.26, 6.46, 0], ["VIU?", 6.52, 6.68, 0]],
  [["COISA", 6.82, 7.22, 0], ["DE", 7.22, 7.32, 0], ["LOUCO", 7.32, 7.6, 1]],
  [["VAI", 7.6, 7.7, 0], ["ACONTECER", 7.7, 8.02, 0], ["POR", 8.02, 8.26, 0], ["AQUI.", 8.26, 8.48, 0]],
  [["FICA", 8.6, 8.82, 0], ["LIGADO", 8.82, 9.22, 1]],
  [["QUE", 9.22, 9.32, 0], ["JÁ", 9.32, 9.44, 0], ["TE", 9.44, 9.54, 0], ["PASSO", 9.54, 9.78, 0]],
  [["MAIS", 9.78, 9.96, 0], ["INFORMAÇÕES.", 9.96, 10.32, 1]],
  [["E", 10.7, 10.8, 0], ["EU", 10.8, 10.88, 0], ["ACABEI", 10.88, 11.38, 0], ["DE", 11.38, 11.46, 0], ["SABER", 11.46, 11.66, 0]],
  [["POR", 11.66, 11.84, 0], ["AQUI", 11.84, 12.06, 0], ["QUE", 12.06, 12.18, 0], ["A", 12.18, 12.24, 0]],
  [["MAIOR", 12.24, 12.44, 1], ["BLACK", 12.44, 12.78, 1]],
  [["DA", 12.78, 12.98, 1], ["ECONOMIA", 12.98, 13.44, 1]],
  [["DO", 13.44, 13.54, 0], ["MERCADINHO", 13.54, 13.94, 1]],
  [["JOSÉ", 13.94, 14.08, 1], ["CRISTOVÃO", 14.08, 14.56, 1]],
  [["ACONTECE", 14.56, 14.8, 0], ["AMANHÃ,", 14.8, 15.42, 1]],
  [["DIA", 15.42, 15.58, 0], ["28/11", 15.58, 16.36, 1]],
  [["A", 16.64, 16.82, 0], ["INFORMAÇÃO", 16.82, 17.18, 0], ["ERA", 17.18, 17.78, 0]],
  [["CONFIDENCIAL,", 17.78, 18.44, 2]],
  [["MAS", 18.44, 18.68, 0], ["JÁ", 18.68, 18.8, 0], ["QUE", 18.8, 18.94, 0], ["VAZOU,", 18.94, 19.4, 2]],
  [["ESPALHA", 19.44, 19.96, 1], ["PRA", 19.96, 20.04, 0], ["TODO", 20.04, 20.2, 0], ["MUNDO.", 20.2, 20.5, 0]],
  [["TODO", 20.5, 20.8, 1], ["MUNDO", 20.8, 21.12, 1], ["TEM", 21.12, 21.26, 0], ["QUE", 21.26, 21.3, 0]],
  [["FICAR", 21.3, 21.44, 0], ["SABENDO.", 21.44, 21.86, 0]],
];

const Legenda: React.FC<{ blocos: Palavra[][]; top?: number }> = ({ blocos, top = 1205 }) => {
  const frame = useCurrentFrame();
  const t = frame / FPS;
  const idx = blocos.findIndex((b, i) => {
    const ini = b[0][1];
    const prox = blocos[i + 1]?.[0][1] ?? Infinity;
    const fim = Math.min(prox, b[b.length - 1][2] + 0.35);
    return t >= ini - 0.03 && t < fim;
  });
  if (idx < 0) return null;
  const bloco = blocos[idx];
  const desde = frame - f(bloco[0][1] - 0.03);
  const pop = interpolate(desde, [0, 4], [0.82, 1], { extrapolateRight: "clamp", easing: Easing.out(Easing.back(2)) });
  return (
    <div style={{ position: "absolute", top, left: 60, right: 60, display: "flex", flexWrap: "wrap", justifyContent: "center", alignItems: "center", gap: "4px 18px", transform: `scale(${pop})` }}>
      {bloco.map(([p, ini, fim, d], k) => {
        const ativa = t >= ini - 0.03 && t < Math.max(fim, ini + 0.12);
        const cor = d === 2 ? "#FF3B4E" : d === 1 ? AMARELO : "white";
        return (
          <span key={k} style={{ fontFamily: mont, fontWeight: 900, fontSize: 74, lineHeight: 1.1, letterSpacing: "-0.01em", color: ativa ? TINTA : cor,
            background: ativa ? (d === 2 ? "#FF3B4E" : AMARELO) : "transparent", padding: "0 12px", borderRadius: 10,
            transform: `scale(${ativa ? 1.08 : 1}) rotate(${ativa ? -2 : 0}deg)`,
            WebkitTextStroke: ativa ? "0px" : "3px #000", paintOrder: "stroke fill",
            textShadow: ativa ? "none" : "0 6px 0 #000, 0 0 18px rgba(0,0,0,0.55)" }}>
            {p}
          </span>
        );
      })}
    </div>
  );
};

// ───────────────────────────── vídeo 3: Investigação ─────────────────────────────

const FIM_VIDEO3 = 664; // último quadro do bruto (22,15 s)
const SEGURA_FIM = 46; // cartão final com o quadro congelado
export const DURACAO_INVESTIGACAO = FIM_VIDEO3 + SEGURA_FIM;

// Posições a partir do rosto medido quadro a quadro (scripts/rosto.py → transcricoes/video3-rosto.json):
//   0–5,2 s (fachada, de perfil) o rosto ocupa y ~150–870 → headline na faixa do tronco (top 850);
//   5,2–21 s o rosto começa em y ~470–580 → headlines no alto, terminando antes de y ~450;
//   21–22 s ela sobe na tela (rosto y ~230–650) → "espalha" vai pra faixa de baixo.
const HEADS: Head[] = [
  { de: 0.05, ate: 2.38, rotulo: "URGENTE", texto: "O que estão escondendo\nno [[mercadinho]]?", tam: 84, top: 850 },
  { de: 5.22, ate: 6.78, texto: "[[Não]] é exagero!", tam: 112, top: 165 },
  { de: 6.8, ate: 8.56, rotulo: "ALERTA", texto: "Coisa de [[louco]]\nvai acontecer", glitch: true, tam: 88, top: 150 },
  { de: 8.58, ate: 10.6, texto: "Fica [[ligado]]", tam: 120, top: 165 },
  { de: 10.62, ate: 12.22, rotulo: "NOVA INFORMAÇÃO", texto: "Acabou de [[vazar]]...", tam: 100, top: 160, glitch: true },
  { de: 16.5, ate: 18.92, rotulo: "SIGILO", texto: "Informação\n[[confidencial]]", tam: 88, top: 140 },
  { de: 18.94, ate: 19.42, texto: "[[Vazou!]]", tam: 170, top: 150, glitch: true },
  { de: 19.44, ate: 21.98, rotulo: "COMPARTILHA", texto: "Espalha pra\n[[todo mundo]]!", tam: 100, top: 830 },
];
type Som = [string, number, number]; // arquivo, segundo, volume
const SONS3: Som[] = [
  ["fita", 0.0, 0.55], ["alerta", 0.05, 0.22], ["whoosh", 0.05, 0.5],
  ["whoosh", 2.38, 0.45], ["whoosh", 5.2, 0.45], ["pino", 5.28, 0.6],
  ["glitch", 6.8, 0.45], ["alerta", 6.85, 0.25],
  ["flash", 8.58, 0.7], ["pino", 8.95, 0.6],
  ["glitch", 10.62, 0.35], ["whoosh", 10.6, 0.35],
  ["boom", 12.2, 0.6],
  ["carimbo", 15.55, 0.65],
  ["whoosh", 16.42, 0.45], ["whoosh", 16.5, 0.3],
  ["carimbo", 17.82, 0.7],
  ["fita", 18.92, 0.6], ["glitch", 18.94, 0.45],
  ["whoosh", 19.42, 0.4],
  ["whoosh", 21.98, 0.5], ["carimbo", 22.55, 0.7],
];

const CartaoFinal: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const e = spring({ frame, fps, config: { damping: 14, stiffness: 170 } });
  return (
    <AbsoluteFill style={{ alignItems: "center", justifyContent: "center" }}>
      <div style={{ position: "relative", width: 900, transform: `translateY(${100 + (1 - e) * 1100}px) rotate(${-3 + (1 - e) * 10}deg)` }}>
        <div style={{ width: 300, height: 56, background: "#C9A463", borderRadius: "14px 14px 0 0", marginLeft: 40, fontFamily: elite, fontSize: 28, color: "#3a2a10", display: "flex", alignItems: "center", justifyContent: "center" }}>CASO Nº 028</div>
        <div style={{ position: "relative", background: "#D9B877", padding: "40px 46px 46px", boxShadow: "0 30px 60px rgba(0,0,0,0.6)", borderRadius: "0 14px 14px 14px", overflow: "hidden" }}>
          <Grao opacidade={0.5} />
          <div style={{ fontFamily: elite, fontSize: 34, color: "#3a2a10" }}>ARQUIVO: BLACK DA ECONOMIA</div>
          <div style={{ fontFamily: anton, fontSize: 150, lineHeight: 1, color: TINTA, marginTop: 16 }}>SÁBADO</div>
          <div style={{ display: "inline-block", background: TINTA, color: AMARELO, fontFamily: anton, fontSize: 210, lineHeight: 1.05, padding: "0 26px", marginTop: 6 }}>28/11</div>
          <div style={{ fontFamily: mont, fontWeight: 900, fontSize: 46, color: TINTA, marginTop: 22 }}>Mercadinho José Cristovão</div>
          <Digital x={670} y={330} tam={160} op={0.4} />
        </div>
        <Sequence from={17}>
          <Carimbo texto="Confirmado" x={680} y={225} ang={-12} dur={40} tam={64} />
        </Sequence>
      </div>
    </AbsoluteFill>
  );
};

export const Investigacao: React.FC = () => {
  const frame = useCurrentFrame();
  // tremida de câmera na revelação (boom) e no carimbo de confidencial
  const treme = (ini: number, forca: number) => {
    const d = frame - f(ini);
    if (d < 0 || d > 12) return [0, 0];
    const k = forca * (1 - d / 12);
    return [(random(`tx${frame}`) - 0.5) * k, (random(`ty${frame}`) - 0.5) * k];
  };
  const [ax, ay] = treme(12.2, 34), [bx, by] = treme(17.82, 18), [cx, cy] = treme(18.94, 16);
  const zoomBoom = interpolate(frame, [f(12.2), f(12.5), f(16.4)], [1.05, 1.02, 1.0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const zoom = frame >= f(12.2) && frame < f(16.4) ? zoomBoom : 1;
  // vinheta vermelha pulsando no "coisa de louco" e no "vazou"
  const vinheta = (frame >= f(6.8) && frame < f(8.56)) || (frame >= f(18.94) && frame < f(19.9)) ? 0.55 + Math.sin(frame / 2) * 0.35 : 0;
  // música: 0 → 19,6 s; depois volta pro trecho de 7,01 s (mesma batida) até o fim, mais alta no cartão final
  const volMusica = (fr: number, base: number) => interpolate(fr, [0, 4, f(21.9) - base, f(22.3) - base], [0, 0.13, 0.13, 0.42], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const CORTE_MUSICA = f(19.6);
  return (
    <AbsoluteFill style={{ background: "black" }}>
      <Filtros />
      <AbsoluteFill style={{ transform: `translate(${ax + bx + cx}px, ${ay + by + cy}px) scale(${zoom})` }}>
        <Sequence durationInFrames={FIM_VIDEO3}>
          <Video src={staticFile("mercadinho/video3.mp4")} objectFit="cover" style={{ width: "100%", height: "100%" }} volume={1} />
        </Sequence>
        <Sequence from={FIM_VIDEO3}>
          <Img src={staticFile("mercadinho/v3-fim.jpg")} style={{ width: "100%", height: "100%", objectFit: "cover", filter: "blur(5px) brightness(0.45)" }} />
        </Sequence>
      </AbsoluteFill>
      <AbsoluteFill style={{ boxShadow: `inset 0 0 260px rgba(224,24,45,${vinheta})`, pointerEvents: "none" }} />

      {/* fitas de abertura e do "vazou" */}
      <Sequence from={0} durationInFrames={f(2.38)}>
        <Fita y={30} ang={-7} dir={1} dur={f(2.38)} />
        <Fita y={1480} ang={5} dir={-1} dur={f(2.38)} />
      </Sequence>
      <Sequence from={f(18.92)} durationInFrames={f(21.98) - f(18.92)}>
        <Fita y={30} ang={-7} dir={-1} dur={f(21.98) - f(18.92)} texto="VAZOU  ●  VAZOU  ●  INFORMAÇÃO CONFIDENCIAL  ●  " />
        <Fita y={1480} ang={5} dir={1} dur={f(21.98) - f(18.92)} texto="VAZOU  ●  VAZOU  ●  INFORMAÇÃO CONFIDENCIAL  ●  " />
      </Sequence>

      {/* relatório datilografado na missão */}
      <Sequence from={f(2.4)} durationInFrames={f(4.6) - f(2.4)}>
        <Relatorio dur={f(4.6) - f(2.4)} x={60} y={880} linhas={["LOCAL: Mercadinho José Cristovão", "SUSPEITA: preço baixo demais", "STATUS: investigando..."]} />
      </Sequence>

      {/* placa de alerta no "não é exagero" e no "coisa de louco" */}
      <Sequence from={f(5.22)} durationInFrames={f(8.56) - f(5.22)}>
        <Alerta x={800} y={780} tam={220} />
      </Sequence>

      {/* flash + polaroid de evidência */}
      <Sequence from={f(8.58)} durationInFrames={7}>
        <FlashBranco />
      </Sequence>
      <Sequence from={f(8.62)} durationInFrames={f(10.75) - f(8.62)}>
        <Polaroid dur={f(10.75) - f(8.62)} x={735} y={560} escala={0.75} ang={6} foto="mercadinho/v3-polaroid.jpg" legenda="LOCAL DO CASO" pos="45% 40%" />
      </Sequence>

      {/* revelação: jornal + carimbo da data */}
      <Sequence from={f(12.2)} durationInFrames={f(16.48) - f(12.2)}>
        <Jornal dur={f(16.48) - f(12.2)} />
      </Sequence>
      <Sequence from={f(15.55)} durationInFrames={f(16.48) - f(15.55)}>
        <Carimbo texto="Amanhã" sub="SÁBADO · 28/11" x={810} y={290} ang={-9} dur={f(16.48) - f(15.55)} tam={66} />
      </Sequence>

      {/* carimbo de confidencial */}
      <Sequence from={f(17.82)} durationInFrames={f(18.92) - f(17.82)}>
        <Carimbo texto="Confidencial" x={540} y={1000} ang={-10} dur={f(18.92) - f(17.82)} tam={110} />
      </Sequence>

      {HEADS.map((h, i) => (
        <Sequence key={i} from={f(h.de)} durationInFrames={f(h.ate) - f(h.de)}>
          <Headline h={h} />
        </Sequence>
      ))}

      <Sequence durationInFrames={FIM_VIDEO3}>
        <Legenda blocos={LEGENDA3} />
      </Sequence>

      <Sequence from={FIM_VIDEO3 - 4}>
        <CartaoFinal />
      </Sequence>

      {/* trilha */}
      <Sequence durationInFrames={CORTE_MUSICA + 6}>
        <Audio src={staticFile("mercadinho/musica3.wav")} volume={(fr) => volMusica(fr, 0) * interpolate(fr, [CORTE_MUSICA - 2, CORTE_MUSICA + 6], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" })} />
      </Sequence>
      <Sequence from={CORTE_MUSICA - 2}>
        <Audio src={staticFile("mercadinho/musica3.wav")} trimBefore={f(7.01) - 2} volume={(fr) => volMusica(fr + CORTE_MUSICA - 2, 0) * interpolate(fr, [0, 6, DURACAO_INVESTIGACAO - CORTE_MUSICA - 14, DURACAO_INVESTIGACAO - CORTE_MUSICA], [0, 1, 1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" })} />
      </Sequence>
      {SONS3.map(([s, t, v], i) => (
        <Sequence key={`s${i}`} from={f(t)} durationInFrames={f(1.5)}>
          <Audio src={staticFile(`mercadinho/sfx/${s}.wav`)} volume={v} />
        </Sequence>
      ))}
    </AbsoluteFill>
  );
};

const FlashBranco: React.FC = () => {
  const frame = useCurrentFrame();
  return <AbsoluteFill style={{ background: "white", opacity: interpolate(frame, [0, 1, 7], [0.2, 1, 0], { extrapolateRight: "clamp" }) }} />;
};

// ───────────────────────────── vídeo 1: Elogio ─────────────────────────────
// Cortes da inspiração: 0–2,733 s · 2,733–4,5 s · 4,5–7,067 s · tela branca com logo até o fim do áudio (9,08 s).
const CORTES1: { de: number; dur: number; fonte: number }[] = [
  { de: 0, dur: 2.733, fonte: 0.55 },
  { de: 2.733, dur: 1.767, fonte: 5.3 },
  { de: 4.5, dur: 2.567, fonte: 9.25 },
];
const INICIO_LOGO = 7.067;
export const DURACAO_ELOGIO = f(9.1);

const LogoFinal: React.FC<{ logo?: string }> = ({ logo }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const dur = DURACAO_ELOGIO - f(INICIO_LOGO);
  const e = spring({ frame, fps, config: { damping: 11, stiffness: 160, mass: 0.7 } });
  const entra = interpolate(e, [0, 1], [0.62, 1]);
  // no fim a logo encolhe e desfoca, e a tela apaga
  const sai = interpolate(frame, [dur - 10, dur - 3], [1, 0.86], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const borra = interpolate(frame, [dur - 9, dur - 3], [0, 6], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const preto = interpolate(frame, [dur - 4, dur - 2], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  return (
    <AbsoluteFill style={{ background: "white", alignItems: "center", justifyContent: "center" }}>
      <div style={{ transform: `scale(${entra * sai})`, filter: `blur(${borra}px)`, opacity: interpolate(frame, [0, 2], [0, 1], { extrapolateRight: "clamp" }) }}>
        {logo ? (
          <Img src={staticFile(logo)} style={{ width: 620 }} />
        ) : (
          // logo provisória (texto) até chegar a logo oficial do mercadinho
          <div style={{ textAlign: "center" }}>
            <div style={{ fontFamily: mont, fontWeight: 800, fontSize: 40, letterSpacing: "0.42em", color: "#1F4FA3", marginRight: -16 }}>MERCADINHO</div>
            <div style={{ fontFamily: anton, fontSize: 128, lineHeight: 1.0, color: "#1F4FA3" }}>JOSÉ CRISTOVÃO</div>
            <div style={{ width: 520, height: 8, background: "#E0182D", margin: "18px auto 0", borderRadius: 4 }} />
          </div>
        )}
      </div>
      <AbsoluteFill style={{ background: "black", opacity: preto }} />
    </AbsoluteFill>
  );
};

export const Elogio: React.FC<{ logo?: string }> = ({ logo }) => (
  <AbsoluteFill style={{ background: "black" }}>
    {CORTES1.map((c, i) => (
      <Sequence key={i} from={f(c.de)} durationInFrames={f(c.de + c.dur) - f(c.de)}>
        <Video src={staticFile("mercadinho/video1.mp4")} trimBefore={f(c.fonte)} muted objectFit="cover" style={{ width: "100%", height: "100%" }} />
      </Sequence>
    ))}
    <Sequence durationInFrames={f(INICIO_LOGO)}>
      <AbsoluteFill style={{ alignItems: "center" }}>
        <div style={{ marginTop: 158, textAlign: "center", fontFamily: poppins, fontWeight: 800, fontSize: 56, lineHeight: 1.14, color: "#D9F51C", letterSpacing: "-0.005em",
          textShadow: "0 0 3px #0d3b12, 0 3px 0 #0d3b12, 2px 2px 0 #0d3b12, -2px 2px 0 #0d3b12, 2px -1px 0 #0d3b12, -2px -1px 0 #0d3b12, 0 6px 16px rgba(0,0,0,0.35)" }}>
          Quando o cliente<br />elogia meu atendimento:
        </div>
      </AbsoluteFill>
    </Sequence>
    <Sequence from={f(INICIO_LOGO)}>
      <LogoFinal logo={logo} />
    </Sequence>
    <Audio src={staticFile("mercadinho/audio1.wav")} />
  </AbsoluteFill>
);
