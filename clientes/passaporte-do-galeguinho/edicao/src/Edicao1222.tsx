import { AbsoluteFill, Easing, Sequence, interpolate, random, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { Audio, Video } from "@remotion/media";
import { loadFont as loadGreatVibes } from "@remotion/google-fonts/GreatVibes";
import { loadFont as loadMontserrat } from "@remotion/google-fonts/Montserrat";
import { Bloco, SeloDeLocal } from "./Abertura";
import { Acabamento } from "./Acabamento";
import { Legendas } from "./Legendas";
import type { ZonaDeLegenda } from "./Legendas";
import { MARCA, VIDRO } from "./marca";
import { SomDaCasa } from "./Sons";
import { loadFont as loadAnton } from "@remotion/google-fonts/Anton";
import edlNatal from "../public/legendas/1222-natal-edl.json";
import edlRecesso from "../public/legendas/1222-recesso-edl.json";
import edlAnoNovo from "../public/legendas/1222-ano-novo-edl.json";

const { fontFamily: anton } = loadAnton("normal", { weights: ["400"], subsets: ["latin", "latin-ext"] });

const { fontFamily: manuscrito } = loadGreatVibes("normal", { weights: ["400"], subsets: ["latin", "latin-ext"] });
const { fontFamily: montserrat } = loadMontserrat("normal", { weights: ["700"], subsets: ["latin", "latin-ext"] });

// Gravação de 2026-12-22 (Natal, recesso e Ano Novo). Cortes em scripts/1222/trechos.py.
// Natal: mensagem de gratidão, então o som é outro: "Noite Feliz" em caixinha de música e nada de pancada nas headlines.
export const FPS_1222 = 30;
type Imagem = { de: number; ate: number; fonte: string };
type Trecho = { id: string; de: number; ate: number; som: unknown; imagens: Imagem[] };
type Edl = { total: number; trechos: Trecho[] };
export const EDLS_1222: Record<string, Edl> = { natal: edlNatal, recesso: edlRecesso, "ano-novo": edlAnoNovo };
export const duracao1222 = (vid: string) => Math.round(EDLS_1222[vid].total * FPS_1222);

const TRAVA = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const SUAVE = Easing.bezier(0.16, 1, 0.3, 1);
// A luz da noite já deixa a pele rosada: o grade da casa (saturate 1.16) avermelhava. Mesmo clima, menos cor.
const GRADE = "contrast(1.08) saturate(1.02) brightness(1.03) sepia(0.05)";
const CLOSES = ["IMG_2180", "IMG_2181", "IMG_1332"];
const f = (s: number) => Math.round(s * FPS_1222);

// Onde o texto fica em cada clipe: sempre abaixo do queixo (medido com grade em analise/folhas/zonas.jpg).
const LADOS = { esquerda: 90, direita: 90, enfase: 104 };
const ZONAS: Record<string, Omit<ZonaDeLegenda, "de" | "ate">> = {
  IMG_3481: { ...LADOS, centro: 960, base: 1200 },
  IMG_3495: { ...LADOS, centro: 990, base: 1230 },
  IMG_2186: { ...LADOS, centro: 1420, base: 1500 }, // mesa: embaixo do pedido, na madeira
  IMG_2201: { ...LADOS, centro: 880, base: 1000 },
  IMG_1332: { ...LADOS, centro: 330, base: 470 },
  IMG_3486: { ...LADOS, centro: 960, base: 1160 },
  IMG_3489: { ...LADOS, centro: 990, base: 1220 },
  IMG_3490: { ...LADOS, centro: 1240, base: 1460 },
  IMG_3492: { ...LADOS, centro: 1130, base: 1360 },
  IMG_3482: { ...LADOS, centro: 1370, base: 1490 }, // equipe no balcão: o texto desce pro tampo escuro
  IMG_2180: { ...LADOS, centro: 330, base: 430 }, // lanche de perto: o texto sobe
  IMG_2181: { ...LADOS, centro: 330, base: 430 },
};

// recesso e Ano Novo: trilha de batida forte da casa, nas doses da diária de 24/11
const TRILHA: Record<string, { cheia: string; voz: string; alto: number; baixo: number }> = {
  natal: { cheia: "trilha-natal", voz: "trilha-natal-voz", alto: 0.5, baixo: 0.13 },
};
const DA_CASA = { cheia: "trilha-impacto", voz: "trilha-impacto-voz", alto: 0.36, baixo: 0.055 };
const RAMPA = 0.4;

// Luzinhas douradas fora de foco, só nas bordas (nunca no miolo, onde fica o rosto).
const Luzes: React.FC<{ duracao: number; forca: number }> = ({ duracao, forca }) => {
  const frame = useCurrentFrame();
  return (
    <AbsoluteFill
      style={{ mixBlendMode: "screen", opacity: forca * interpolate(frame, [0, 14, duracao - 16, duracao], [0, 1, 1, 0], TRAVA) }}
    >
      {Array.from({ length: 30 }, (_, i) => {
        const lado = i % 3; // 0 esquerda, 1 direita, 2 alto
        const r = 14 + random(`r${i}`) * 34;
        const x = lado === 0 ? random(`x${i}`) * 150 : lado === 1 ? 930 + random(`x${i}`) * 150 : random(`x${i}`) * 1080;
        const y = lado === 2 ? random(`y${i}`) * 230 : random(`y${i}`) * 1920;
        const pisca = 0.55 + 0.45 * Math.sin(frame / (14 + random(`p${i}`) * 16) + i);
        return (
          <div
            key={i}
            style={{
              position: "absolute",
              left: x - r + Math.sin(frame / 50 + i) * 10,
              top: y - r + ((frame * (0.25 + random(`v${i}`) * 0.4)) % 200),
              width: r * 2,
              height: r * 2,
              borderRadius: "50%",
              opacity: pisca * (0.35 + random(`o${i}`) * 0.45),
              background: "radial-gradient(circle, rgba(255,214,130,0.95) 0%, rgba(255,176,31,0.5) 55%, rgba(255,176,31,0) 74%)",
            }}
          />
        );
      })}
    </AbsoluteFill>
  );
};

const Votos: React.FC<{ duracao: number; titulo: string; frase: string }> = ({ duracao, titulo, frase }) => {
  const frame = useCurrentFrame();
  return (
    <AbsoluteFill>
      <AbsoluteFill
        style={{
          background: "linear-gradient(180deg, rgba(14,10,5,0.82) 0%, rgba(14,10,5,0.5) 45%, rgba(14,10,5,0.78) 100%)",
          opacity: interpolate(frame, [0, 14], [0, 1], TRAVA),
        }}
      />
      <div style={{ position: "absolute", left: 60, right: 60, top: 640, textAlign: "center" }}>
        <div
          style={{
            fontFamily: manuscrito,
            fontSize: 210,
            lineHeight: 1.1,
            color: MARCA.dourado,
            padding: "0 30px",
            textShadow: `0 0 ${interpolate(frame, [6, 26, 60], [0, 60, 30], TRAVA)}px rgba(255,176,31,0.6), 0 4px 18px rgba(14,10,5,0.8)`,
            clipPath: `inset(-20% ${interpolate(frame, [4, 34], [100, -5], { ...TRAVA, easing: Easing.inOut(Easing.cubic) })}% -20% -5%)`,
          }}
        >
          {titulo}
        </div>
        <div
          style={{
            marginTop: 26,
            fontFamily: montserrat,
            fontWeight: 700,
            fontSize: 38,
            letterSpacing: "-0.01em",
            color: MARCA.creme,
            opacity: interpolate(frame, [26, 38], [0, 1], TRAVA),
            translate: interpolate(frame, [26, 42], ["0px 14px", "0px 0px"], { ...TRAVA, easing: SUAVE }),
          }}
        >
          {frase}
        </div>
      </div>
      <Sequence name="Selo final" from={34} durationInFrames={duracao - 34} layout="none">
        <Bloco ancora={{ x: 540, topo: 1260 }}>
          <SeloDeLocal cidade="São José da Laje · AL" duracao={duracao + 30} topoInterno={0} />
        </Bloco>
      </Sequence>
    </AbsoluteFill>
  );
};

// Folha de calendário: o dia grande, no vidro da casa. Aparece quando ele diz a data.
const Folha: React.FC<{ topo: string; dia: string; pe: string; em: number; duracao: number }> = ({ topo, dia, pe, em, duracao }) => {
  const frame = useCurrentFrame() - em;
  return (
    <div
      style={{
        ...VIDRO,
        width: 316,
        borderRadius: 30,
        overflow: "hidden",
        textAlign: "center",
        opacity: interpolate(frame, [0, 5, duracao - em - 8, duracao - em], [0, 1, 1, 0], TRAVA),
        translate: interpolate(frame, [0, 14], ["0px 50px", "0px 0px"], { ...TRAVA, easing: SUAVE }),
        scale: interpolate(frame, [0, 12], [0.86, 1], { ...TRAVA, easing: Easing.bezier(0.34, 1.56, 0.64, 1) }),
      }}
    >
      <div style={{ backgroundColor: MARCA.laranja, color: MARCA.creme, fontFamily: montserrat, fontWeight: 700, fontSize: 31, padding: "9px 0" }}>{topo}</div>
      <div style={{ fontFamily: anton, fontSize: 138, lineHeight: 1.08, color: MARCA.dourado }}>{dia}</div>
      <div style={{ fontFamily: montserrat, fontWeight: 700, fontSize: 31, color: MARCA.creme, paddingBottom: 18 }}>{pe}</div>
    </div>
  );
};

const LINHAS = [
  { rotulo: "aberto até", valor: "29 de dezembro" },
  { rotulo: "recesso a partir de", valor: "30 de dezembro" },
  { rotulo: "a gente volta entre", valor: "15 e 20 de janeiro" },
];
const QuadroRecesso: React.FC<{ duracao: number }> = ({ duracao }) => {
  const frame = useCurrentFrame();
  return (
    <AbsoluteFill>
      <AbsoluteFill style={{ backgroundColor: "rgba(14,10,5,0.84)", opacity: interpolate(frame, [0, 10], [0, 1], TRAVA) }} />
      <div style={{ position: "absolute", left: 90, right: 90, top: 420, textAlign: "center" }}>
        {LINHAS.map((l, i) => {
          const q = frame - 4 - i * 14;
          return (
            <div
              key={l.valor}
              style={{
                marginBottom: 44,
                opacity: interpolate(q, [0, 6], [0, 1], TRAVA),
                translate: interpolate(q, [0, 14], ["0px 30px", "0px 0px"], { ...TRAVA, easing: SUAVE }),
              }}
            >
              <div style={{ fontFamily: montserrat, fontWeight: 700, fontSize: 40, color: MARCA.creme }}>{l.rotulo}</div>
              <div style={{ fontFamily: anton, fontSize: 112, lineHeight: 1.1, color: MARCA.dourado, textTransform: "uppercase" }}>{l.valor}</div>
            </div>
          );
        })}
      </div>
      <Sequence name="Selo final" from={46} durationInFrames={duracao - 46} layout="none">
        <Bloco ancora={{ x: 540, topo: 1190 }}>
          <SeloDeLocal cidade="São José da Laje · AL" duracao={duracao + 30} topoInterno={0} />
        </Bloco>
      </Sequence>
    </AbsoluteFill>
  );
};

// Passagem de luz quente numa emenda do mesmo take (o "Feliz 2027").
const Clarao: React.FC = () => {
  const frame = useCurrentFrame();
  return <AbsoluteFill style={{ backgroundColor: "#FFE3AE", mixBlendMode: "screen", opacity: interpolate(frame, [0, 3, 14], [0, 0.85, 0], TRAVA) }} />;
};

export const Edicao1222: React.FC<{ vid: string }> = ({ vid }) => {
  const { fps, durationInFrames } = useVideoConfig();
  const edl = EDLS_1222[vid];
  const trecho = (id: string) => edl.trechos.find((t) => t.id === id)!;
  const falas = edl.trechos.filter((t) => t.som);
  const pesoDaFala = (t: number) =>
    Math.max(...falas.map((x) => interpolate(t, [x.de - RAMPA, x.de, x.ate, x.ate + RAMPA], [0, 1, 1, 0], TRAVA)));
  const total = durationInFrames / fps;
  const bordas = (t: number) => interpolate(t, [0, 0.3], [0, 1], TRAVA) * interpolate(t, [total - 0.5, total], [1, 0], TRAVA);
  const zonas: ZonaDeLegenda[] = edl.trechos.flatMap((t) =>
    t.imagens.map((im) => ({ de: f(im.de) - 1, ate: f(im.ate) - 1, ...ZONAS[im.fonte] })),
  );
  const fecho = trecho("fecho");
  const durFecho = durationInFrames - f(fecho.de);
  const trilha = TRILHA[vid] ?? DA_CASA;
  // "Passaporte Galeguinho" na fala: entra o selo da casa
  const selo = vid === "natal" ? f(trecho("gratidao").de + 9.3) : vid === "ano-novo" ? f(9.2) : null;
  const luzesEm = vid === "natal" ? f(trecho("feliz").de + 10.4) : vid === "ano-novo" ? f(trecho("feliz").de) : null;
  const datas = vid === "recesso" ? trecho("datas").de : 0;

  return (
    <AbsoluteFill style={{ backgroundColor: MARCA.escuro }}>
      <Video
        name="Vídeo-base (cortado)"
        src={staticFile(`midia/1222-${vid}.mp4`)}
        volume={0.82}
        style={{ width: "100%", height: "100%", objectFit: "cover", filter: GRADE }}
      />
      <Acabamento />
      {/* sombra no alto dos closes de lanche: a legenda fica em cima dos rótulos claros */}
      {edl.trechos.flatMap((t) => t.imagens).filter((im) => CLOSES.includes(im.fonte)).map((im) => (
        <Sequence key={im.de} name="Sombra da legenda" from={f(im.de)} durationInFrames={f(im.ate) - f(im.de)}>
          <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(14,10,5,0.86) 0%, rgba(14,10,5,0.7) 22%, rgba(14,10,5,0) 42%)" }} />
        </Sequence>
      ))}
      <Audio name="Trilha (respiros)" src={staticFile(`audio/${trilha.cheia}.wav`)} volume={(fr) => trilha.alto * (1 - pesoDaFala(fr / fps)) * bordas(fr / fps)} />
      <Audio name="Trilha (sob a fala)" src={staticFile(`audio/${trilha.voz}.wav`)} volume={(fr) => trilha.baixo * pesoDaFala(fr / fps) * bordas(fr / fps)} />

      {vid === "natal" && (
        <Sequence name="Luzes da abertura" durationInFrames={f(trecho("abre").ate)}>
          <Luzes duracao={f(trecho("abre").ate)} forca={0.7} />
        </Sequence>
      )}
      {luzesEm !== null && (
        <Sequence name="Luzes dos votos" from={luzesEm}>
          <Luzes duracao={durationInFrames - luzesEm + 16} forca={0.75} />
        </Sequence>
      )}
      {vid === "ano-novo" && (
        <Sequence name="Clarão do 2027" from={f(trecho("feliz").de) - 3} durationInFrames={15}>
          <Clarao />
        </Sequence>
      )}

      {/* recesso: a data aparece quando ele fala */}
      {vid === "recesso" && (
        <>
          <Sequence name="Datas 29 e 30" from={f(datas + 1.15)} durationInFrames={f(4.6)}>
            <div style={{ position: "absolute", left: 0, right: 0, top: 1100, display: "flex", justifyContent: "center", gap: 28 }}>
              <Folha topo="terça" dia="29" pe="aberto até" em={0} duracao={f(4.6)} />
              <Folha topo="quarta" dia="30" pe="recesso" em={f(1.35)} duracao={f(4.6)} />
            </div>
          </Sequence>
          <SomDaCasa nome="dia 29" em={f(datas + 1.15)} som="estouro" volume={0.3} />
          <SomDaCasa nome="dia 30" em={f(datas + 2.5)} som="estouro" volume={0.3} />
          <Sequence name="Volta" from={f(datas + 17.7)} durationInFrames={f(trecho("datas").ate) - f(datas + 17.7)}>
            <div style={{ position: "absolute", left: 0, right: 0, top: 1100, display: "flex", justifyContent: "center", gap: 28 }}>
              <Folha topo="janeiro" dia="15" pe="a gente volta" em={0} duracao={f(4.66)} />
              <Folha topo="janeiro" dia="20" pe="até" em={f(3.2)} duracao={f(4.66)} />
            </div>
          </Sequence>
          <SomDaCasa nome="dia 15" em={f(datas + 17.7)} som="estouro" volume={0.3} />
        </>
      )}

      {selo !== null && (
        <>
          <Sequence name="Selo da casa" from={selo} durationInFrames={vid === "natal" ? 78 : 54}>
            <Bloco ancora={{ x: 540, topo: 1270 }}>
              <SeloDeLocal cidade="São José da Laje · AL" duracao={vid === "natal" ? 78 : 54} topoInterno={0} />
            </Bloco>
          </Sequence>
          <SomDaCasa nome="selo abre" em={selo + 6} som="sopro" volume={0.12} />
        </>
      )}

      <Sequence name="Fecho" from={f(fecho.de)}>
        {vid === "recesso" ? (
          <QuadroRecesso duracao={durFecho} />
        ) : vid === "natal" ? (
          <Votos duracao={durFecho} titulo="Feliz Natal" frase="da nossa família para a sua" />
        ) : (
          <Votos duracao={durFecho} titulo="Feliz 2027" frase="obrigado por mais um ano com a gente" />
        )}
      </Sequence>
      <SomDaCasa nome="Feliz Natal brilha" em={f(fecho.de) + 10} som="brilho" volume={0.22} />

      <Legendas arquivo={`legendas/1222-${vid}.json`} zonas={zonas} som={vid === "natal" ? "suave" : "casa"} />
    </AbsoluteFill>
  );
};