import {
  AbsoluteFill,
  Easing,
  Sequence,
  interpolate,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import { Audio, Video } from "@remotion/media";
import { loadFont } from "@remotion/google-fonts/Montserrat";
import { Bloco, LARGURA, SeloDeLocal } from "./Abertura";
import { Acabamento, FILTRO_DO_GRADE } from "./Acabamento";
import { Legendas } from "./Legendas";
import type { ZonaDeLegenda } from "./Legendas";
import { MARCA } from "./marca";
import { SomDaCasa } from "./Sons";
import edlLanche from "../public/legendas/1130-lanche-simples-edl.json";
import edlCliente from "../public/legendas/1130-cliente-dificil-edl.json";
import edlSegredo from "../public/legendas/1130-segredo-edl.json";
import edlChapinha from "../public/legendas/1130-chapinha-edl.json";
import edlDuvidas from "../public/legendas/1130-duvidas-edl.json";
import edlMontagem from "../public/legendas/1130-montagem-edl.json";

const { fontFamily } = loadFont("normal", { weights: ["700"], subsets: ["latin", "latin-ext"] });

// Diária de 2026-11-24 no Passaporte do Galeguinho: 6 vídeos do mesmo material (scripts/1130/trechos.py).
// O vídeo-base de cada um já vem cortado pelo scripts/1130/montar.py; aqui entra a linha visual do Galeguinho
// (skill video-galeguinho): grade, legenda com headlines, selo da casa, trilha de batida forte e sons.
export const FPS_1130 = 30;
type Imagem = { de: number; ate: number; fonte: string };
type Trecho = { id: string; de: number; ate: number; som: unknown; imagens: Imagem[] };
type Edl = { total: number; trechos: Trecho[] };
export const EDLS_1130: Record<string, Edl> = {
  "lanche-simples": edlLanche,
  "cliente-dificil": edlCliente,
  segredo: edlSegredo,
  chapinha: edlChapinha,
  duvidas: edlDuvidas,
  montagem: edlMontagem,
};
export const duracao1130 = (vid: string) => Math.round(EDLS_1130[vid].total * FPS_1130);

const TRAVA = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const SUAVE = Easing.bezier(0.16, 1, 0.3, 1);
const f = (s: number) => Math.round(s * FPS_1130);

// Ele fica sentado à mesa: rosto no terço de cima, o lanche e os molhos embaixo (y 1050 pra baixo).
// A legenda fica logo abaixo do queixo e a headline sobe junto, pra não cair em cima do lanche.
const PADRAO = { esquerda: 90, direita: 90, centro: 960, base: 1180, enfase: 96 };
// Close de lanche ou do cardápio (B-roll): o lanche ocupa o meio do quadro; o texto sobe pro alto, sobre os molhos e a luz.
const CLOSES = ["IMG_2180", "IMG_2181", "IMG_2185", "IMG_2186", "IMG_2188"];
const NO_ALTO = { centro: 330, base: 430, enfase: 96 };
// Zonas por vídeo e trecho (ajustadas por quadro em scripts/1130/REVISAR.md)
const AJUSTES: Record<string, Record<string, Partial<ZonaDeLegenda>>> = {
  // na prova ele levanta o lanche até o queixo: legenda e headline descem pros molhos, abaixo do lanche
  "lanche-simples": { prova: { centro: 1480, base: 1560 }, cenoura: { centro: 1480, base: 1560 } },
  // ele segura o lanche à esquerda: a headline fica na metade direita, sobre a camisa
  "cliente-dificil": { resposta: { headlineEsquerda: 430, headlineDireita: 60 } },
  montagem: { "*": NO_ALTO },
};

// Trilha: completa e alta nos respiros; sob a fala, só o grave (scripts/gerar-trilha-impacto.py).
// 0,055: a 0,08 a batida trocava palavra ("bacon" virou "beijo"); a voz desta diária é mais baixa que a da visita
const BAIXO = 0.055;
const ALTO = 0.36;
const RAMPA = 0.3;
// Palavra que a batida engole na transcrição do áudio final (com a voz sozinha ela é ouvida certo): a trilha some
// embaixo dela, como no "parceria topada" da visita ao Diniz. Segundos no vídeo final (scripts/1130/REVISAR.md).
const RESPIROS: Record<string, [number, number][]> = {
  "cliente-dificil": [[36.75, 37.75]], // "bacon"
  segredo: [[22.1, 23.0], [23.8, 24.6]], // "The Noite", "desenvolvi"
  chapinha: [[63.7, 64.75]], // "escrevi tudo"
};

const Horario: React.FC<{ duracao: number }> = ({ duracao }) => {
  const frame = useCurrentFrame();
  return (
    <div style={{ position: "absolute", left: 0, top: 0, width: LARGURA, display: "flex", justifyContent: "center" }}>
      <div
        style={{
          padding: "14px 30px",
          borderRadius: 40,
          backgroundColor: "rgba(14,10,5,0.78)",
          border: "1.5px solid rgba(255,176,31,0.42)",
          fontFamily,
          fontWeight: 700,
          fontSize: 27,
          color: MARCA.creme,
          opacity: interpolate(frame, [0, 6, duracao - 6, duracao], [0, 1, 1, 0], TRAVA),
          translate: interpolate(frame, [0, 12], ["0px -16px", "0px 0px"], { ...TRAVA, easing: SUAVE }),
        }}
      >
        de terça a domingo · <span style={{ color: MARCA.dourado }}>18h às 23h</span>
      </div>
    </div>
  );
};

export const Edicao1130: React.FC<{ vid: string }> = ({ vid }) => {
  const { fps, durationInFrames } = useVideoConfig();
  const edl = EDLS_1130[vid];
  const trecho = (id: string) => edl.trechos.find((t) => t.id === id)!;
  const falas = edl.trechos.filter((t) => t.som).map((t) => [t.de, t.ate] as const);
  const semFala = falas.length === 0;
  const pesoDaFala = (t: number) => {
    let p = 0;
    for (const [de, ate] of falas) {
      if (t >= de - RAMPA && t <= ate + RAMPA) {
        p = Math.max(
          p,
          t < de ? interpolate(t, [de - RAMPA, de], [0, 1], TRAVA) : t > ate ? interpolate(t, [ate, ate + RAMPA], [1, 0], TRAVA) : 1,
        );
      }
    }
    return p;
  };
  const total = durationInFrames / fps;
  const bordas = (t: number) =>
    interpolate(t, [0, 0.4], [0, 1], TRAVA) *
    interpolate(t, [total - 1.6, total], [1, 0], TRAVA) *
    (RESPIROS[vid] ?? []).reduce((v, [a, b]) => v * interpolate(t, [a - 0.08, a, b, b + 0.08], [1, 0, 0, 1], TRAVA), 1);
  const zonasDosCloses: ZonaDeLegenda[] = edl.trechos.flatMap((t) =>
    t.imagens
      .filter((im) => CLOSES.includes(im.fonte))
      .map((im) => ({ de: f(im.de) - 4, ate: f(im.ate), ...PADRAO, ...NO_ALTO })),
  );
  const zonas: ZonaDeLegenda[] = [
    ...zonasDosCloses,
    ...edl.trechos.map((t) => ({
      de: f(t.de),
      ate: f(t.ate),
      ...PADRAO,
      ...(AJUSTES[vid]?.["*"] ?? {}),
      ...(AJUSTES[vid]?.[t.id] ?? {}),
    })),
  ];
  const fecho = trecho("fecho");
  const respiros = edl.trechos.filter((t) => !t.som && t.id !== "fecho");

  return (
    <AbsoluteFill style={{ backgroundColor: MARCA.escuro }}>
      <Video
        name="Vídeo-base (cortado)"
        src={staticFile(`midia/1130-${vid}.mp4`)}
        volume={0.82}
        style={{ width: "100%", height: "100%", objectFit: "cover", filter: FILTRO_DO_GRADE }}
      />
      <Acabamento />

      <Audio
        name="Trilha completa (respiros)"
        src={staticFile("audio/trilha-impacto.wav")}
        volume={(fr) => ALTO * (1 - pesoDaFala(fr / fps)) * bordas(fr / fps)}
      />
      {!semFala && (
        <Audio
          name="Trilha abafada (sob a fala)"
          src={staticFile("audio/trilha-impacto-voz.wav")}
          volume={(fr) => BAIXO * pesoDaFala(fr / fps) * bordas(fr / fps)}
        />
      )}

      {/* "Aqui no Passaporte Galeguinho": o selo da casa logo na abertura */}
      {vid === "lanche-simples" && (
        <>
          <Sequence name="Selo da casa" from={8} durationInFrames={72}>
            <Bloco ancora={{ x: 540, topo: 1230 }}>
              <SeloDeLocal cidade="São José da Laje · AL" duracao={72} topoInterno={0} />
            </Bloco>
          </Sequence>
          <SomDaCasa nome="logo cai" em={8} som="estouro" volume={0.42} />
          <SomDaCasa nome="pílula abre" em={14} som="sopro" volume={0.28} />
          <SomDaCasa nome="nome aparece" em={21} som="toque" volume={0.26} />
        </>
      )}

      {/* respiros sem fala: pancada e sopro na troca de imagem */}
      {respiros.map((t) => (
        <SomDaCasa key={`s-${t.id}`} nome={`respiro ${t.id}`} em={f(t.de)} som="sopro" volume={0.3} />
      ))}
      {respiros.map((t) => (
        <SomDaCasa key={`p-${t.id}`} nome={`pancada ${t.id}`} em={f(t.de) + 3} som="impacto" volume={0.45} />
      ))}
      {/* montagem: o pedido aparece na mesa */}
      {vid === "montagem" && <SomDaCasa nome="o pedido chega" em={f(7.2)} som="impacto" volume={0.6} />}

      {/* fechamento: selo da casa e horário no alto */}
      <Sequence name="Selo final" from={f(fecho.de) + 3} durationInFrames={f(fecho.ate - fecho.de) - 3}>
        <Bloco ancora={{ x: 540, topo: 290 }}>
          <SeloDeLocal cidade="São José da Laje · AL" duracao={f(fecho.ate - fecho.de) - 3} topoInterno={0} />
        </Bloco>
      </Sequence>
      <SomDaCasa nome="selo final cai" em={f(fecho.de) + 3} som="estouro" volume={0.44} />
      <SomDaCasa nome="selo final assenta" em={f(fecho.de) + 5} som="impacto" volume={0.24} />
      <SomDaCasa nome="selo final nome" em={f(fecho.de) + 16} som="toque" volume={0.26} />
      <Sequence name="Horário" from={f(fecho.de) + 24} durationInFrames={f(fecho.ate - fecho.de) - 24}>
        <Bloco ancora={{ x: 540, topo: 415 }}>
          <Horario duracao={f(fecho.ate - fecho.de) - 24} />
        </Bloco>
      </Sequence>
      <SomDaCasa nome="horário" em={f(fecho.de) + 24} som="estouro" volume={0.3} />
      <SomDaCasa nome="horário brilha" em={f(fecho.de) + 26} som="brilho" volume={0.16} />

      <Legendas arquivo={`legendas/1130-${vid}.json`} zonas={zonas} />
    </AbsoluteFill>
  );
};
