// Mercadinho José Cristovão · vídeo 2 "Vitrine da Black da Economia" (bruto de 2026-11-27, 2min22).
// Estética da referência (vitrine de Black Friday de supermercado): abertura com texto em fogo, selo da Black no canto,
// nome do produto com peso e descrição em serifa itálica, etiqueta vermelha de preço batendo com "plim" de caixa,
// frases de impacto em itálico pesado com a palavra-chave em tarja vermelha, glitch e luz laranja nas viradas.
// REGRA: nada em cima do rosto. Rosto medido quadro a quadro (clientes/mercadinho-ze-cristovao/.../transcricoes/
// video2-rosto.json): fica entre y ~250 e ~950 → todo o texto mora na faixa de baixo (y 1080–1440) e o selo no canto
// direito alto (x > 840), fora do rosto.
import React from "react";
import { AbsoluteFill, Sequence, interpolate, random, spring, staticFile, useCurrentFrame, useVideoConfig, Easing } from "remotion";
import { Audio, Video } from "@remotion/media";
import { loadFont as loadAnton } from "@remotion/google-fonts/Anton";
import { loadFont as loadMont } from "@remotion/google-fonts/Montserrat";
import { loadFont as loadPlayfair } from "@remotion/google-fonts/PlayfairDisplay";

const anton = loadAnton("normal", { weights: ["400"], subsets: ["latin", "latin-ext"] }).fontFamily;
const mont = loadMont("normal", { weights: ["800", "900"], subsets: ["latin", "latin-ext"] }).fontFamily;
loadMont("italic", { weights: ["900"], subsets: ["latin", "latin-ext"] });
const playfair = loadPlayfair("normal", { weights: ["700"], subsets: ["latin", "latin-ext"] }).fontFamily;
loadPlayfair("italic", { weights: ["400"], subsets: ["latin", "latin-ext"] });

const FPS = 30;
const f = (t: number) => Math.round(t * FPS);
const VERMELHO = "#E3142B";
const FOGO = "linear-gradient(180deg, #FFE45C 0%, #FF9A1F 45%, #FF3D00 80%, #C21400 100%)";
const SOMBRA = "0 4px 0 rgba(0,0,0,0.35), 0 8px 24px rgba(0,0,0,0.55)";
const TOPO = 1085; // faixa de texto: abaixo do rosto
// Corte da fala repetida no fim (pedido de 2026-11-27): sai o take "Se fosse você, aproveitava tudo, não"
// (bruto 128,55–131,67 s, entre o fim do "quilo" e o take "Se eu fosse você, preparava o carrinho"). Depois do corte,
// todo tempo do bruto passa por T() pra virar tempo do editado.
const CORTE_INI = 128.55, CORTE_FIM = 131.67, DESLOC = CORTE_FIM - CORTE_INI;
const T = (t: number) => (t >= CORTE_FIM ? t - DESLOC : t);
export const DURACAO_VITRINE = f(142.27 - DESLOC);

type Produto = { de: number; ate: number; preco: number; peso?: string; titulo: string; desc?: string; valor: string; un?: string; selo?: [number, string] };
const PRODUTOS: Produto[] = [
  { de: 6.42, ate: 10.4, preco: 8.52, peso: "1 LITRO", titulo: "Água sanitária", desc: "Clorito", valor: "5 por R$10" },
  { de: 12.86, ate: 16.2, preco: 13.96, peso: "3 UNIDADES", titulo: "Sabão em pó", desc: "Ala", valor: "3 por R$10" },
  { de: 19.18, ate: 22.1, preco: 21.0, titulo: "Creme Skala", desc: "de hidratação", valor: "R$10,99" },
  { de: 26.28, ate: 31.35, preco: 29.44, peso: "250G", titulo: "Café Santa Clara", desc: "clássico", valor: "R$10,99" },
  { de: 38.48, ate: 43.25, preco: 41.5, peso: "200G", titulo: "Leite em pó", desc: "Camponesa", valor: "R$6,79" },
  { de: 46.24, ate: 53.38, preco: 50.46, peso: "CUSCUZ", titulo: "Flocão Coringa", desc: "fardo ou unidade", valor: "R$2,19" },
  { de: 58.1, ate: 64.5, preco: 62.92, peso: "37G", titulo: "Biscoito Treloso", desc: "recheado de chocolate", valor: "R$0,79" },
  { de: 66.94, ate: 72.9, preco: 71.1, titulo: "Cream Cracker", desc: "Pilar Premium", valor: "R$4,89" },
  { de: 78.22, ate: 82.95, preco: 81.42, titulo: "Massa parafuso", desc: "Brandini tradicional", valor: "R$3,99" },
  { de: 86.82, ate: 90.2, preco: 89.04, titulo: "Molho Julieta", desc: "tradicional", valor: "R$1,49" },
  { de: 96.06, ate: 103.75, preco: 102.22, peso: "30 UNIDADES", titulo: "Bandeja de ovos", desc: "tipo grande", valor: "R$11,99", selo: [99.86, "MENOR PREÇO DA REGIÃO"] },
  { de: 108.6, ate: 111.95, preco: 110.6, titulo: "Empanados", desc: "setor de frios", valor: "5 por R$10" },
  { de: 117.38, ate: 121.82, preco: 119.72, titulo: "Peito de frango", desc: "inteiro com osso", valor: "R$17,99", un: "/kg" },
  { de: 123.96, ate: 128.4, preco: 126.2, titulo: "Fígado bovino", desc: "fresco", valor: "R$16,99", un: "/kg" },
];

// frases de impacto (texto da fala, enxuto): [[palavra]] em tarja vermelha
type Frase = { de: number; ate: number; texto: string };
const FRASES: Frase[] = [
  { de: 10.44, ate: 12.8, texto: "É a black\nda [[economia]]" },
  { de: 16.22, ate: 19.1, texto: "Em todos\nos [[lugares]]" },
  { de: 22.14, ate: 23.55, texto: "Você não\nouviu [[errado]]" },
  { de: 23.6, ate: 26.2, texto: "Prepara\no [[fardo]]" },
  { de: 31.4, ate: 32.72, texto: "Não tô pra\n[[brincadeira]]" },
  { de: 32.76, ate: 35.5, texto: "Pra sair de\n[[carrinho cheio]]" },
  { de: 35.58, ate: 38.4, texto: "Um absurdo\nde [[barato]]" },
  { de: 43.28, ate: 46.15, texto: "O nosso\n[[queridinho]]" },
  { de: 53.42, ate: 58.0, texto: "A criançada\ntambém [[garantida]]" },
  { de: 72.98, ate: 78.15, texto: "Macarronada\ncom [[preço de black]]" },
  { de: 83.0, ate: 86.7, texto: "Naquele\n[[precinho]]" },
  { de: 90.26, ate: 92.3, texto: "Calma, não\n[[acaba aqui]]" },
  { de: 92.32, ate: 96.0, texto: "A promoção\n[[mais amada]]" },
  { de: 103.8, ate: 108.5, texto: "Chegou no\n[[setor de frios]]" },
  { de: 111.98, ate: 117.3, texto: "E não acaba\n[[por aí]]" },
  { de: T(131.72), ate: T(134.1), texto: "Prepara\no [[carrinho]]" },
];

// viradas de cena do bruto (glitch + luz laranja)
const VIRADAS = [6.0, 12.9, 16.27, 23.63, 32.77, 43.37, 53.53, 73.03, 104.3, T(131.67)];

// ───────────── peças ─────────────

const useEntrada = (dur: number, saida = 6) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const e = spring({ frame, fps, config: { damping: 15, stiffness: 210, mass: 0.6 } });
  const op = interpolate(frame, [0, 3, dur - saida, dur], [0, 1, 1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  return { e, op, frame };
};

// cabe numa largura: tamanho de fonte pelo número de letras (Montserrat 900 ≈ 0,74 em por letra em caixa alta)
const caber = (texto: string, largura: number, max: number) => Math.min(max, largura / (texto.length * 0.74));

const EtiquetaPreco: React.FC<{ valor: string; un?: string; tam?: number }> = ({ valor, un, tam = 92 }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const e = spring({ frame, fps, config: { damping: 9, stiffness: 260, mass: 0.6 } });
  const brilho = interpolate(frame, [0, 10], [1.6, 1], { extrapolateRight: "clamp" });
  return (
    <div style={{ position: "relative", display: "inline-flex", alignItems: "baseline", background: VERMELHO, borderRadius: 18, padding: "4px 30px 10px", boxShadow: "0 10px 26px rgba(0,0,0,0.5)", transform: `scale(${interpolate(e, [0, 1], [0.2, 1])}) rotate(${interpolate(e, [0, 1], [-14, -2])}deg)`, filter: `brightness(${brilho})` }}>
      <span style={{ position: "absolute", top: -14, left: "50%", width: 22, height: 22, marginLeft: -11, borderRadius: 11, background: "white", boxShadow: "0 2px 6px rgba(0,0,0,0.4)" }} />
      <span style={{ fontFamily: mont, fontWeight: 900, fontSize: tam, color: "white", letterSpacing: "-0.02em", lineHeight: 1.1 }}>{valor}</span>
      {un ? <span style={{ fontFamily: mont, fontWeight: 900, fontSize: tam * 0.42, color: "white", marginLeft: 6 }}>{un}</span> : null}
    </div>
  );
};

const CartaoProduto: React.FC<{ p: Produto }> = ({ p }) => {
  const dur = f(p.ate) - f(p.de);
  const { e, op, frame } = useEntrada(dur);
  const titulo = p.titulo.toUpperCase();
  const tamTitulo = caber(titulo, 960, 100);
  // título entra varrendo da esquerda e desfocado; peso e descrição chegam logo depois
  const varre = interpolate(frame, [0, 7], [0, 100], { extrapolateRight: "clamp", easing: Easing.out(Easing.cubic) });
  const borra = interpolate(frame, [0, 6], [10, 0], { extrapolateRight: "clamp" });
  const sobe = (atraso: number) => interpolate(frame, [atraso, atraso + 7], [24, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.out(Easing.cubic) });
  const aparece = (atraso: number) => interpolate(frame, [atraso, atraso + 5], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  return (
    <div style={{ position: "absolute", top: TOPO, left: 50, right: 50, opacity: op, transform: `translateY(${(1 - e) * 40}px)` }}>
      <div style={{ fontFamily: playfair, fontWeight: 700, fontSize: 44, fontVariantNumeric: "lining-nums", color: "white", textShadow: SOMBRA, height: 50, opacity: aparece(4), transform: `translateY(${sobe(4)}px)` }}>{p.peso ?? ""}</div>
      <div style={{ fontFamily: mont, fontWeight: 900, fontSize: tamTitulo, lineHeight: 1.04, color: "white", letterSpacing: "-0.015em", textShadow: SOMBRA, whiteSpace: "nowrap",
        clipPath: `inset(-20% ${100 - varre}% -20% 0)`, filter: `blur(${borra}px)` }}>{titulo}</div>
      {p.desc ? (
        <div style={{ fontFamily: playfair, fontStyle: "italic", fontWeight: 400, fontSize: 54, color: "white", textAlign: "right", marginTop: -4, marginRight: 6, textShadow: SOMBRA, textTransform: "uppercase", letterSpacing: "0.02em", opacity: aparece(7), transform: `translateY(${sobe(7)}px)` }}>{p.desc}</div>
      ) : null}
      <div style={{ marginTop: 22, display: "flex", alignItems: "center", gap: 22, minHeight: 120 }}>
        <Sequence from={f(p.preco) - f(p.de)} layout="none">
          <EtiquetaPreco valor={p.valor} un={p.un} />
        </Sequence>
        {p.selo ? (
          <Sequence from={f(p.selo[0]) - f(p.de)} layout="none">
            <SeloTexto texto={p.selo[1]} />
          </Sequence>
        ) : null}
      </div>
    </div>
  );
};

const SeloTexto: React.FC<{ texto: string }> = ({ texto }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const e = spring({ frame, fps, config: { damping: 10, stiffness: 220 } });
  return (
    <div style={{ background: "#FFD400", color: "#111", fontFamily: mont, fontWeight: 900, fontSize: 30, lineHeight: 1.1, padding: "10px 16px", borderRadius: 10, width: 280, textAlign: "center", transform: `scale(${e}) rotate(4deg)`, boxShadow: "0 8px 20px rgba(0,0,0,0.45)" }}>{texto}</div>
  );
};

// frase de impacto: itálico pesado branco, palavra-chave em tarja vermelha
const FraseImpacto: React.FC<{ fr: Frase }> = ({ fr }) => {
  const dur = f(fr.ate) - f(fr.de);
  const { e, op } = useEntrada(dur, 5);
  const linhas = fr.texto.split("\n");
  return (
    <div style={{ position: "absolute", top: TOPO + 40, left: 40, right: 40, display: "flex", flexDirection: "column", alignItems: "center", opacity: op }}>
      {linhas.map((l, i) => {
        const partes = l.split(/(\[\[[^\]]+\]\])/).filter(Boolean);
        const k = Math.min(1, Math.max(0, e * 1.4 - i * 0.25));
        // a palavra em tarja ganha ~32 px de folga: conta como 2 letras a mais
        const letras = l.replace(/\[\[|\]\]/g, "").length + (l.includes("[[") ? 2 : 0);
        return (
          <div key={i} style={{ fontFamily: mont, fontStyle: "italic", fontWeight: 900, fontSize: Math.min(92, 960 / (letras * 0.78)), lineHeight: 1.08, color: "white", textTransform: "uppercase", letterSpacing: "-0.02em", textShadow: SOMBRA, whiteSpace: "nowrap", transform: `translateX(${(1 - k) * (i % 2 ? 160 : -160)}px)`, opacity: k }}>
            {partes.map((p, j) => (p.startsWith("[[") ? (
              <span key={j} style={{ background: VERMELHO, padding: "0 16px", borderRadius: 8, textShadow: "none", display: "inline-block", transform: "rotate(-2deg)" }}>{p.slice(2, -2)}</span>
            ) : <span key={j}>{p}</span>))}
          </div>
        );
      })}
    </div>
  );
};

// texto em fogo (abertura e fechamento)
const Fogo: React.FC<{ texto: string; tam: number; atraso?: number }> = ({ texto, tam, atraso = 0 }) => {
  const frame = useCurrentFrame() - atraso;
  const { fps } = useVideoConfig();
  const e = spring({ frame, fps, config: { damping: 11, stiffness: 200, mass: 0.7 } });
  const tremula = 0.85 + Math.sin(frame / 2.3) * 0.15;
  return (
    <div style={{ position: "relative", fontFamily: mont, fontStyle: "italic", fontWeight: 900, fontSize: tam, lineHeight: 1.02, letterSpacing: "-0.025em", textTransform: "uppercase", whiteSpace: "nowrap", opacity: frame < 0 ? 0 : 1, transform: `scale(${interpolate(e, [0, 1], [1.6, 1])})` }}>
      <span style={{ position: "absolute", inset: 0, color: "#FF5A00", filter: `blur(${18 * tremula}px)`, opacity: 0.9 }}>{texto}</span>
      <span style={{ position: "relative", background: FOGO, WebkitBackgroundClip: "text", backgroundClip: "text", color: "transparent", WebkitTextStroke: "2px rgba(120,10,0,0.55)" }}>{texto}</span>
    </div>
  );
};
const Branco: React.FC<{ texto: string; tam: number; atraso?: number }> = ({ texto, tam, atraso = 0 }) => {
  const frame = useCurrentFrame() - atraso;
  const k = interpolate(frame, [0, 6], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.out(Easing.cubic) });
  return <div style={{ fontFamily: mont, fontStyle: "italic", fontWeight: 900, fontSize: tam, lineHeight: 1.04, color: "white", textTransform: "uppercase", letterSpacing: "-0.02em", textShadow: SOMBRA, whiteSpace: "nowrap", opacity: k, transform: `translateX(${(1 - k) * -120}px)` }}>{texto}</div>;
};

const Abertura: React.FC<{ dur: number }> = ({ dur }) => {
  const frame = useCurrentFrame();
  const op = interpolate(frame, [dur - 5, dur], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  return (
    <div style={{ position: "absolute", top: TOPO - 10, left: 30, right: 30, display: "flex", flexDirection: "column", alignItems: "center", opacity: op }}>
      <Branco texto="A maior black" tam={104} />
      <Fogo texto="da economia" tam={118} atraso={8} />
      <Sequence from={f(2.9)} layout="none">
        <div style={{ marginTop: 18 }}><EtiquetaPreco valor="AMANHÃ · 28/11" tam={70} /></div>
      </Sequence>
      <Sequence from={f(4.78)} layout="none">
        <div style={{ marginTop: 14 }}><Branco texto="Todos os setores entram!" tam={50} /></div>
      </Sequence>
    </div>
  );
};

const Fechamento: React.FC = () => (
  <>
    <Sequence from={0} durationInFrames={f(137.3) - f(134.18)} layout="none">
      <div style={{ position: "absolute", top: TOPO + 10, left: 30, right: 30, display: "flex", flexDirection: "column", alignItems: "center" }}>
        <Fogo texto="Amanhã" tam={150} />
        <div style={{ marginTop: 10 }}><EtiquetaPreco valor="SÁBADO · 28/11" tam={78} /></div>
      </div>
    </Sequence>
    <Sequence from={f(137.32) - f(134.18)} layout="none">
      <div style={{ position: "absolute", top: TOPO - 10, left: 30, right: 30, display: "flex", flexDirection: "column", alignItems: "center" }}>
        <Branco texto="A maior black" tam={104} />
        <Fogo texto="da economia" tam={118} atraso={6} />
        <Sequence from={14} layout="none">
          <div style={{ marginTop: 16, fontFamily: playfair, fontStyle: "italic", fontSize: 54, color: "white", textShadow: SOMBRA, textTransform: "uppercase" }}>Mercadinho José Cristovão</div>
        </Sequence>
      </div>
    </Sequence>
  </>
);

// selo da Black no canto (fora do rosto: x > 840)
const SeloBlack: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const e = spring({ frame, fps, config: { damping: 10, stiffness: 160 } });
  const balanca = Math.sin(frame / 18) * 2.5;
  return (
    <div style={{ position: "absolute", left: 848, top: 168, width: 196, transform: `scale(${e}) rotate(${-6 + balanca}deg)`, transformOrigin: "center", filter: "drop-shadow(0 10px 16px rgba(0,0,0,0.5))" }}>
      <div style={{ background: "linear-gradient(160deg,#ff3045,#b0001a)", border: "6px solid #111", borderRadius: "26px 26px 40px 40px", padding: "12px 6px 16px", textAlign: "center" }}>
        <div style={{ fontFamily: mont, fontWeight: 900, fontSize: 22, color: "#FFD400", letterSpacing: "0.08em" }}>A MAIOR</div>
        <div style={{ fontFamily: anton, fontSize: 64, lineHeight: 0.95, color: "white", textShadow: "0 3px 0 #111" }}>BLACK</div>
        <div style={{ fontFamily: mont, fontWeight: 900, fontSize: 20, color: "white", letterSpacing: "0.02em" }}>DA ECONOMIA</div>
        <div style={{ display: "inline-block", marginTop: 8, background: "#111", color: "#FFD400", fontFamily: mont, fontWeight: 900, fontSize: 30, padding: "2px 14px", borderRadius: 20 }}>28/11</div>
      </div>
    </div>
  );
};

// glitch da virada: tarjas coloridas deslocadas + luz laranja
const Glitch: React.FC<{ semente: number }> = ({ semente }) => {
  const frame = useCurrentFrame();
  const forca = interpolate(frame, [0, 7], [1, 0], { extrapolateRight: "clamp" });
  const vaz = interpolate(frame, [0, 3, 14], [0, 0.75, 0], { extrapolateRight: "clamp" });
  return (
    <AbsoluteFill style={{ pointerEvents: "none" }}>
      {frame < 7 ? Array.from({ length: 7 }).map((_, i) => {
        const r = (k: string) => random(`${semente}-${frame}-${i}-${k}`);
        return <div key={i} style={{ position: "absolute", left: 0, right: 0, top: r("y") * 1920, height: 18 + r("h") * 120, background: i % 2 ? "rgba(0,255,240,0.35)" : "rgba(255,0,90,0.38)", transform: `translateX(${(r("x") - 0.5) * 260 * forca}px)`, mixBlendMode: "screen" }} />;
      }) : null}
      <AbsoluteFill style={{ background: "radial-gradient(circle at 15% 20%, rgba(255,140,20,0.95), rgba(255,60,0,0.4) 45%, transparent 75%)", opacity: vaz, mixBlendMode: "screen" }} />
    </AbsoluteFill>
  );
};

type Som = [string, number, number];
const SONS: Som[] = [
  ["boom", 0.0, 0.5], ["whoosh", 0.25, 0.4], ["caixa", 2.9, 0.45],
  ...VIRADAS.map((t) => ["glitch", t - 0.03, 0.3] as Som),
  ...PRODUTOS.flatMap((p) => [["whoosh", p.de - 0.05, 0.32] as Som, ["caixa", p.preco, 0.5] as Som]),
  ...FRASES.map((fr) => ["whoosh", fr.de - 0.03, 0.22] as Som),
  ["boom", T(134.18), 0.5], ["caixa", T(134.5), 0.4], ["boom", T(137.32), 0.55],
];

export const Vitrine: React.FC = () => {
  const frame = useCurrentFrame();
  // soco de zoom no preço (8 quadros) e tremida na virada
  const socoPreco = PRODUTOS.reduce((z, p) => {
    const d = frame - f(p.preco);
    return d >= 0 && d < 10 ? Math.max(z, interpolate(d, [0, 2, 10], [1, 1.06, 1])) : z;
  }, 1);
  const virada = VIRADAS.find((v) => frame >= f(v) && frame < f(v) + 7);
  const jx = virada !== undefined ? (random(`jx${frame}`) - 0.5) * 40 : 0;
  const filtroVirada = virada !== undefined ? `saturate(1.8) contrast(1.25) hue-rotate(${(random(`h${frame}`) - 0.5) * 60}deg)` : "none";
  const volTrilha = interpolate(frame, [0, 10, DURACAO_VITRINE - 30, DURACAO_VITRINE], [0, 0.085, 0.085, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  return (
    <AbsoluteFill style={{ background: "black" }}>
      <AbsoluteFill style={{ transform: `translateX(${jx}px) scale(${socoPreco})`, filter: filtroVirada }}>
        <Sequence durationInFrames={f(CORTE_INI)}>
          <Video src={staticFile("mercadinho/video2.mp4")} objectFit="cover" style={{ width: "100%", height: "100%" }} volume={1} />
        </Sequence>
        <Sequence from={f(CORTE_INI)}>
          <Video src={staticFile("mercadinho/video2.mp4")} trimBefore={f(CORTE_FIM)} objectFit="cover" style={{ width: "100%", height: "100%" }} volume={1} />
        </Sequence>
      </AbsoluteFill>
      {/* leve escurecida embaixo pra leitura do texto (não chega no rosto) */}
      <AbsoluteFill style={{ background: "linear-gradient(180deg, transparent 52%, rgba(0,0,0,0.38) 68%, rgba(0,0,0,0.38) 80%, transparent 92%)" }} />

      <Sequence durationInFrames={f(5.95)}><Abertura dur={f(5.95)} /></Sequence>
      {PRODUTOS.map((p, i) => (
        <Sequence key={`p${i}`} from={f(p.de)} durationInFrames={f(p.ate) - f(p.de)}><CartaoProduto p={p} /></Sequence>
      ))}
      {FRASES.map((fr, i) => (
        <Sequence key={`f${i}`} from={f(fr.de)} durationInFrames={f(fr.ate) - f(fr.de)}><FraseImpacto fr={fr} /></Sequence>
      ))}
      <Sequence from={f(T(134.18))}><Fechamento /></Sequence>
      <Sequence from={f(6.0)} durationInFrames={f(128.45) - f(6.0)}><SeloBlack /></Sequence>
      {VIRADAS.map((v, i) => (
        <Sequence key={`g${i}`} from={f(v)} durationInFrames={15}><Glitch semente={i} /></Sequence>
      ))}

      <Audio src={staticFile("mercadinho/trilha2.wav")} volume={volTrilha} />
      {SONS.map(([s, tt, v], i) => (
        <Sequence key={`s${i}`} from={Math.max(0, f(tt))} durationInFrames={f(1.5)}>
          <Audio src={staticFile(`mercadinho/sfx/${s}.wav`)} volume={v} />
        </Sequence>
      ))}
    </AbsoluteFill>
  );
};
