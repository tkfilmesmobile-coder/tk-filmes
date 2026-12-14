// Vídeo de OUTDOOR (painel de LED), 1920x1080, 15 s, sem som, em loop (pedido da Talyta, 2026-12-14).
// Linguagem das referências dela: lanche recortado enorme sobre cor chapada, letra gigante, camadas que montam,
// cortes secos. Tudo foto profissional e vídeo 4K do próprio cliente (scripts/outdoor). O último quadro emenda no primeiro.
import React from "react";
import { AbsoluteFill, Easing, Img, Sequence, interpolate, random, spring, staticFile, useCurrentFrame } from "remotion";
import { Video } from "@remotion/media";
import { loadFont } from "@remotion/google-fonts/Anton";
import { MARCA } from "./marca";

const { fontFamily } = loadFont("normal", { weights: ["400"], subsets: ["latin", "latin-ext"] });
export const FPS_OUTDOOR = 30;
export const DURACAO_OUTDOOR = 450;
const T = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const SAI = Easing.bezier(0.16, 1, 0.3, 1);
const ENTRA = Easing.bezier(0.7, 0, 0.84, 0);
const A = (n: string) => staticFile(`outdoor/${n}`);
const AMARELO = "#FFC223";
// altura ÷ largura de cada recorte
const PROP: Record<string, number> = { capiana: 1504 / 2041, salada: 1586 / 2069, file: 1685 / 2059, duplo: 1701 / 1987, passaporte: 2184 / 2003, bacon1: 268 / 870, bacon2: 443 / 588 };
const mola = (f: number, de = 0, stiffness = 170, damping = 13) => spring({ frame: f - de, fps: 30, config: { stiffness, damping, mass: 0.8 } });
const tremor = (f: number, em: number, forca = 16) => {
  const d = f - em;
  if (d < 0 || d > 10) return [0, 0] as const;
  const a = forca * Math.exp(-d / 3);
  return [Math.sin(d * 2.4) * a * 0.5, Math.cos(d * 2.9) * a] as const;
};

const Letra: React.FC<{ children: React.ReactNode; x: number; y: number; tam: number; cor: string; atraso?: number; de?: "esq" | "baixo"; origem?: "esq" | "centro" }> = ({ children, x, y, tam, cor, atraso = 0, de = "baixo", origem = "esq" }) => {
  const f = useCurrentFrame();
  const p = interpolate(f, [atraso, atraso + 9], [0, 1], { ...T, easing: SAI });
  // sobe de trás de uma máscara: a palavra aparece inteira e nítida, sem ficar meio transparente
  return (
    <div style={{ position: "absolute", left: x, top: y - tam * 0.17, overflow: "hidden", padding: "0 0.05em", transform: origem === "centro" ? "translateX(-50%)" : undefined }}>
      <div style={{ fontFamily, fontSize: tam, lineHeight: 1.36, color: cor, whiteSpace: "nowrap", textTransform: "uppercase", transform: de === "baixo" ? `translateY(${(1 - p) * 115}%)` : `translateX(${(1 - p) * -108}%)` }}>{children}</div>
    </div>
  );
};

const Lanche: React.FC<{ nome: string; x: number; y: number; larg: number; giro?: number; sx?: number; sy?: number; sombra?: number; desfoque?: number }> = ({ nome, x, y, larg, giro = 0, sx = 1, sy = 1, sombra = 0.4, desfoque = 0 }) => {
  const alt = larg * (PROP[nome] ?? 1);
  return (
    <Img src={A(`${nome}.png`)} style={{ position: "absolute", left: x - larg / 2, top: y - alt / 2, width: larg, height: alt, transformOrigin: "50% 100%", transform: `rotate(${giro}deg) scale(${sx},${sy})`, filter: `${desfoque ? `blur(${desfoque}px) ` : ""}drop-shadow(0 34px 30px rgba(50,14,0,${sombra}))` }} />
  );
};

const Migalhas: React.FC<{ em: number; x: number; y: number; n?: number; cores?: string[]; forca?: number }> = ({ em, x, y, n = 34, cores = ["#8A4A1C", "#B8692B", "#5E2D12", "#E0A04A"], forca = 1 }) => {
  const f = useCurrentFrame() - em;
  if (f < 0 || f > 30) return null;
  return (
    <>
      {new Array(n).fill(0).map((_, i) => {
        const r = (k: string) => random(`${em}-${i}-${k}`);
        const ang = -Math.PI * (0.04 + 0.92 * r("a"));
        const v = (22 + 34 * r("v")) * forca;
        const t = 14 + 30 * r("t") ** 2;
        const px = x + (r("x") - 0.5) * 820 + Math.cos(ang) * v * f * 0.9;
        const py = y + Math.sin(ang) * v * f + 1.55 * f * f;
        return <div key={i} style={{ position: "absolute", left: px, top: py, width: t, height: t * (0.55 + 0.4 * r("h")), backgroundColor: cores[Math.floor(r("c") * cores.length)], borderRadius: `${30 + 40 * r("1")}% ${20 + 50 * r("2")}% ${30 + 40 * r("3")}% ${20 + 50 * r("4")}%`, transform: `rotate(${r("g") * 360 + f * (r("w") - 0.5) * 60}deg)` }} />;
      })}
    </>
  );
};

// Parede de letras andando (a da 1ª e da última cena é a mesma: é ela que fecha o loop)
const Parede: React.FC<{ quadro: number; cor: string; texto?: string; tam?: number }> = ({ quadro, cor, texto = "BATEU A FOME? ", tam = 250 }) => {
  const passo = tam * 1.02;
  return (
    <AbsoluteFill style={{ transform: "rotate(-5deg) scale(1.14)" }}>
      {[0, 1, 2, 3, 4].map((i) => (
        <div key={i} style={{ position: "absolute", left: -1500, top: -120 + i * passo, fontFamily, fontSize: tam, lineHeight: 1, color: cor, whiteSpace: "nowrap", transform: `translateX(${(i % 2 ? -1 : 1) * quadro * 3.2}px)` }}>{texto.repeat(6)}</div>
      ))}
    </AbsoluteFill>
  );
};

// 1 · "Bateu a fome?": o Capiana cai e amassa
const Fome: React.FC = () => {
  const f = useCurrentFrame();
  const bate = 7;
  const y = interpolate(f, [0, bate], [-620, 560], { ...T, easing: Easing.in(Easing.quad) });
  const m = f < bate ? 0 : Math.exp(-(f - bate) / 5) * Math.cos((f - bate) * 0.85);
  const [tx, ty] = tremor(f, bate, 26);
  const sai = interpolate(f, [48, 54], [1, 1.35], { ...T, easing: ENTRA });
  return (
    <AbsoluteFill style={{ backgroundColor: MARCA.laranja, overflow: "hidden" }}>
      <Parede quadro={f} cor="#E57303" />
      <AbsoluteFill style={{ transform: `translate(${tx}px,${ty}px) scale(${sai * (1 + f * 0.0006)})` }}>
        <Letra x={62} y={188} tam={350} cor={MARCA.creme} atraso={8}>Bateu</Letra>
        <Letra x={62} y={552} tam={252} cor={MARCA.escuro} atraso={11}>a fome?</Letra>
        <Migalhas em={bate} x={1330} y={930} n={46} />
        <Lanche nome="capiana" x={1425} y={y} larg={1030} giro={interpolate(f, [0, bate, 54], [-14, -3, -1], T)} sx={1 + 0.13 * m} sy={1 - 0.17 * m} desfoque={f < bate ? 5 : 0} />
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

// 2 · três closes de tela cheia: só comida
const Close: React.FC<{ foto: string; dur: number; de: [number, number, number]; ate: [number, number, number] }> = ({ foto, dur, de, ate }) => {
  const f = useCurrentFrame();
  const p = interpolate(f, [0, dur], [0, 1], T);
  const soco = 0.1 * Math.exp(-f / 2.6);
  const v = (i: number) => de[i] + (ate[i] - de[i]) * p;
  const est: React.CSSProperties = { width: "100%", height: "100%", objectFit: "cover", transform: `translate(${v(0)}px,${v(1)}px) scale(${v(2) + soco})` };
  return (
    <AbsoluteFill style={{ backgroundColor: "#000", overflow: "hidden" }}>
      <Img src={A(foto)} style={{ ...est, filter: "contrast(1.06) saturate(1.14) brightness(1.1)" }} />
    </AbsoluteFill>
  );
};

// o 1º close divide a tela: vídeo 4K do lanche na mesa + foto do Capiana
const CloseDuplo: React.FC = () => {
  const f = useCurrentFrame();
  const z = 1.02 + 0.1 * Math.exp(-f / 2.6) + f * 0.002;
  const p = interpolate(f, [0, 5], [1, 0], { ...T, easing: SAI });
  return (
    <AbsoluteFill style={{ backgroundColor: MARCA.dourado, overflow: "hidden" }}>
      <div style={{ position: "absolute", left: 0, top: 0, width: 1112, height: 1080, overflow: "hidden", transform: `translateY(${p * 60}%)` }}>
        <Video src={A("v-queijo.mp4")} muted style={{ position: "absolute", left: -15, top: 0, width: 1142, height: 1080, transform: `scale(${z})` }} />
      </div>
      <div style={{ position: "absolute", left: 1128, top: 0, width: 792, height: 1080, overflow: "hidden", transform: `translateY(${p * -60}%)` }}>
        <Img src={A("close-queijo.jpg")} style={{ width: "100%", height: "100%", objectFit: "cover", transform: `scale(${z})`, filter: "contrast(1.06) saturate(1.14) brightness(1.1)" }} />
      </div>
    </AbsoluteFill>
  );
};
// 3 · X-Salada: as camadas caem, flutuam abertas e batem fechando
const Camadas: React.FC = () => {
  const f = useCurrentFrame();
  const L = 1000;
  const alt = L * PROP.salada;
  const fecha = 44;
  const abre = interpolate(f, [fecha - 5, fecha], [74, 0], { ...T, easing: ENTRA }) + (f > fecha ? 26 * Math.exp(-(f - fecha) / 4) * Math.sin((f - fecha) * 0.95) : 0);
  const vai = interpolate(f, [fecha + 3, fecha + 13], [0, 1], { ...T, easing: SAI });
  const cx = 960 + 470 * vai;
  const [tx, ty] = tremor(f, fecha, 30);
  const m = f < fecha ? 0 : Math.exp(-(f - fecha) / 4.5) * Math.cos((f - fecha) * 0.9);
  const rot = [
    { t: ["Pão", "brioche"], x: 70, y: 110, de: 13, tam: 128 },
    { t: ["Alface", "e tomate"], x: 1480, y: 250, de: 18, tam: 108 },
    { t: ["Queijo", "prato"], x: 70, y: 500, de: 22, tam: 128 },
    { t: ["Blend", "160 g"], x: 1480, y: 690, de: 26, tam: 138 },
  ];
  return (
    <AbsoluteFill style={{ backgroundColor: AMARELO, overflow: "hidden" }}>
      <AbsoluteFill style={{ transform: `translate(${tx}px,${ty}px)` }}>
        {f < fecha - 1 && rot.map((r, i) => (
          <React.Fragment key={i}>
            <Letra x={r.x} y={r.y} tam={r.tam} cor={MARCA.escuro} atraso={r.de}>{r.t[0]}</Letra>
            <Letra x={r.x} y={r.y + r.tam * 0.99} tam={r.tam} cor="#C9420A" atraso={r.de + 2}>{r.t[1]}</Letra>
          </React.Fragment>
        ))}
        {f > fecha && (
          <>
            <Letra x={58} y={414} tam={232} cor="#B93405" atraso={fecha + 4}>X-Salada</Letra>
          </>
        )}
        <div style={{ position: "absolute", left: 0, top: 0, width: 1920, height: 1080, transformOrigin: `${cx}px 930px`, transform: `scale(${1 + 0.1 * m},${1 - 0.13 * m})` }}>
          {[4, 3, 2, 1].map((n) => {
            const i = 4 - n; // a de baixo chega primeiro
            const p = mola(f, i * 4 - 3, 190, 16);
            const flut = f < fecha - 5 ? Math.sin(f * 0.13 + n * 1.3) * 5 : 0;
            return <Img key={n} src={A(`s${n}.png`)} style={{ position: "absolute", left: cx - L / 2, top: 540 - alt / 2 + (n - 2.5) * abre + (1 - p) * -900 + flut, width: L, height: alt, filter: "drop-shadow(0 20px 16px rgba(70,25,0,0.38))", transform: `rotate(${(1 - p) * (n % 2 ? 16 : -16)}deg)` }} />;
          })}
        </div>
        <Migalhas em={fecha} x={960} y={760} n={54} forca={1.15} cores={["#B8692B", "#E0A04A", "#6FA022", "#8A4A1C", "#FFF6E9"]} />
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

// 4 · os campeões, um por tela, passando num trilho com borrão de velocidade
const ITENS = [
  { nome: "duplo", linhas: ["Duplo"], tams: [350], fundo: MARCA.escuro, cor: MARCA.dourado, larg: 1060, y: 545, lado: 1 },
  { nome: "file", linhas: ["Filé", "mignon"], tams: [470, 256], fundo: MARCA.creme, cor: "#C9420A", larg: 1060, y: 545, lado: -1 },
  { nome: "passaporte", linhas: ["o clássico", "Passa", "porte"], tams: [130, 345, 345], fundo: MARCA.laranja, cor: MARCA.creme, larg: 900, y: 548, lado: 1 },
];
const PASSO = 33;
const Cardapio: React.FC = () => {
  const f = useCurrentFrame();
  const pos = interpolate(f, [0, 29, 36, 62, 69, 99], [0, 0, 1, 1, 2, 2], { ...T, easing: Easing.bezier(0.6, 0, 0.2, 1) });
  const ant = interpolate(f - 1, [0, 29, 36, 62, 69, 99], [0, 0, 1, 1, 2, 2], { ...T, easing: Easing.bezier(0.6, 0, 0.2, 1) });
  const b = Math.min(70, Math.abs(pos - ant) * 1920 * 0.16);
  return (
    <AbsoluteFill style={{ overflow: "hidden", backgroundColor: MARCA.escuro }}>
      <svg width="0" height="0" style={{ position: "absolute" }}><filter id="vel" x="-10%" width="120%"><feGaussianBlur stdDeviation={`${b} 0`} /></filter></svg>
      <div style={{ position: "absolute", left: -pos * 1920, top: 0, width: 5760, height: 1080, filter: b > 2 ? "url(#vel)" : undefined }}>
        {ITENS.map((it, i) => {
          const de = i === 0 ? 0 : i * PASSO - 1;
          const p = mola(f, de, 150, 11);
          const vivo = Math.sin((f - de) * 0.11) * 1.1;
          const cx = it.lado > 0 ? 1405 : 555;
          const tx = it.lado > 0 ? 58 : 1118;
          const total = it.tams.reduce((s, t) => s + t, 0);
          return (
            <div key={it.nome} style={{ position: "absolute", left: i * 1920, top: 0, width: 1920, height: 1080, overflow: "hidden", backgroundColor: it.fundo }}>
              {i === 0 && <AbsoluteFill style={{ background: "radial-gradient(circle at 71% 52%, rgba(245,130,10,0.85) 0%, rgba(245,130,10,0.28) 34%, rgba(14,10,5,0) 60%)" }} />}
              {i === 0 && (
                <>
                  <Lanche nome="bacon1" x={900 - (f - 10) * 2.2} y={150 + f * 1.1} larg={430} giro={-24 + f * 1.1} sombra={0.2} desfoque={3} />
                  <Lanche nome="bacon2" x={860 - f * 1.5} y={960 - f * 1.4} larg={330} giro={38 - f * 1.4} sombra={0.2} desfoque={5} />
                </>
              )}
              {it.linhas.map((l, k) => (
                <Sequence key={k} from={de} layout="none">
                  <Letra x={tx} y={540 - total / 2 + it.tams.slice(0, k).reduce((s, t) => s + t, 0)} tam={it.tams[k]} cor={(k === 1 && i === 1) || (k === 0 && i === 2) ? MARCA.escuro : it.cor} atraso={2 + k * 3} de="baixo">{l}</Letra>
                </Sequence>
              ))}
              <Lanche nome={it.nome} x={cx} y={it.y} larg={it.larg * (0.72 + 0.28 * p)} giro={(1 - p) * 12 * it.lado + vivo} sombra={i === 0 ? 0.6 : 0.36} />
            </div>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};

// 5 · gente comendo: o melhor da cidade
const Melhor: React.FC = () => {
  const f = useCurrentFrame();
  const p1 = interpolate(f, [0, 9], [1, 0], { ...T, easing: SAI });
  const p2 = interpolate(f, [21, 28], [1, 0], { ...T, easing: SAI });
  const z = 1.04 + f * 0.0012;
  return (
    <AbsoluteFill style={{ backgroundColor: MARCA.escuro, overflow: "hidden" }}>
      <Letra x={58} y={150} tam={140} cor={MARCA.laranja} atraso={9}>Desde 2011</Letra>
      <Letra x={56} y={322} tam={238} cor={MARCA.creme} atraso={1}>O melhor</Letra>
      <Letra x={56} y={574} tam={232} cor={MARCA.dourado} atraso={4}>da cidade</Letra>
      <div style={{ position: "absolute", left: 1000, top: 0, width: 920, height: 1080, overflow: "hidden", transform: `translateY(${p1 * 1080}px)` }}>
        {["galera.jpg", "molho.jpg"].map((n, k) => (
          <Img key={n} src={A(n)} style={{ position: "absolute", left: 0, top: 0, width: 920, height: 1080, objectFit: "cover", transform: `translateY(${k ? p2 * 112 : 0}%) scale(${z})`, filter: "contrast(1.05) saturate(1.1) brightness(1.12)" }} />
        ))}
      </div>
    </AbsoluteFill>
  );
};
// 6 · a logo de verdade, na sacola: a câmera desce dela pro Capiana
const Sacola: React.FC = () => {
  const f = useCurrentFrame();
  const y = interpolate(f, [0, 9, 21, 30], [-20, -60, -1130, -1175], { ...T, easing: Easing.bezier(0.5, 0, 0.2, 1) });
  return (
    <AbsoluteFill style={{ overflow: "hidden", backgroundColor: "#111" }}>
      <Img src={A("sacola.jpg")} style={{ position: "absolute", left: -10, top: y, width: 1940, filter: "contrast(1.08) saturate(1.16) brightness(1.18)" }} />
    </AbsoluteFill>
  );
};

// 7 · quem é, quando e como; no fim tudo sai e volta a parede laranja do começo
const Final: React.FC = () => {
  const f = useCurrentFrame();
  const DUR = 105;
  const p = mola(f, 2, 140, 12);
  const sai = interpolate(f, [DUR - 9, DUR - 2], [0, 1], { ...T, easing: ENTRA });
  const fita = interpolate(f, [9, 17], [0, 1], { ...T, easing: SAI });
  return (
    <AbsoluteFill style={{ backgroundColor: MARCA.laranja, overflow: "hidden" }}>
      <Parede quadro={f - DUR} cor="#E57303" />
      <AbsoluteFill style={{ background: "linear-gradient(90deg, #F5820A 0%, #F5820A 56%, rgba(245,130,10,0) 74%)", opacity: 1 - sai }} />
      <AbsoluteFill style={{ transform: `translateX(${-sai * 1500}px)` }}>
        <Letra x={64} y={58} tam={180} cor={MARCA.escuro} atraso={1}>Passaporte do</Letra>
        <Letra x={62} y={238} tam={236} cor={MARCA.creme} atraso={4}>Galeguinho</Letra>
        <div style={{ position: "absolute", left: 74, top: 506, height: 146, width: 1046, overflow: "hidden" }}>
          <div style={{ position: "absolute", inset: 0, backgroundColor: MARCA.escuro, transformOrigin: "0 50%", transform: `scaleX(${fita})` }} />
          <Letra x={26} y={18} tam={108} cor={MARCA.dourado} atraso={13}>Ter a dom · 18h às 23h</Letra>
        </div>
        <Letra x={64} y={672} tam={170} cor={MARCA.escuro} atraso={16}>(82) 99197-9141</Letra>
        <Letra x={66} y={862} tam={122} cor={MARCA.creme} atraso={19}>São José da Laje · AL</Letra>
      </AbsoluteFill>
      <Lanche nome="salada" x={1522 + sai * 1300} y={550 + Math.sin(f * 0.1) * 8} larg={790 * (0.6 + 0.4 * p)} giro={(1 - p) * 30 + 5 + Math.sin(f * 0.07) * 1.6} />
    </AbsoluteFill>
  );
};

const CENAS: [React.FC, number][] = [
  [Fome, 54],
  [CloseDuplo, 17],
  [() => <Close foto="close-bacon.jpg" dur={14} de={[30, 0, 1.05]} ate={[-40, 0, 1.14]} />, 14],
  [() => <Close foto="close-salada.jpg" dur={14} de={[-40, 10, 1.14]} ate={[30, 0, 1.05]} />, 14],
  [Camadas, 73],
  [Cardapio, 99],
  [Melhor, 44],
  [Sacola, 30],
  [Final, 105],
];

export const Outdoor: React.FC = () => {
  let de = 0;
  return (
    <AbsoluteFill style={{ backgroundColor: MARCA.laranja }}>
      {CENAS.map(([C, d], i) => {
        const s = <Sequence key={i} from={de} durationInFrames={d}><C /></Sequence>;
        de += d;
        return s;
      })}
    </AbsoluteFill>
  );
};