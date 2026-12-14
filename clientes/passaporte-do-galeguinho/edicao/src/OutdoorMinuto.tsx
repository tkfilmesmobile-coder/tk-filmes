// OUTDOOR de 1 MINUTO (1920x1080, sem som, em loop), pedido da Talyta em 2026-12-14 depois de aprovar o de 15 s.
// 4 blocos; cada um termina na tela de contato e localização, que aparece 4 vezes com cor e lanche diferentes
// e sempre no mesmo desenho (quem passa na rua decora). Cenas do de 15 s reaproveitadas de Outdoor.tsx.
import React from "react";
import { AbsoluteFill, Img, Sequence, interpolate, random, useCurrentFrame } from "remotion";
import { MARCA } from "./marca";
import { A, AMARELO, Cardapio, Close, CloseDuplo, ENTRA, Fome, Lanche, Letra, Luz, Melhor, Migalhas, PROP, Parede, Queda, SAI, Sacola, T, fontFamily, mola, tremor } from "./Outdoor";

export const DURACAO_MINUTO = 1800;
const TIJOLO = "#C9420A";

// recorte leve (900 px) pras cenas com muitos lanches na tela
const Mini: React.FC<{ nome: string; x: number; y: number; larg: number; giro?: number; desfoque?: number }> = ({ nome, x, y, larg, giro = 0, desfoque = 0 }) => {
  const alt = larg * (PROP[nome] ?? 1);
  return <Img src={A(`m-${nome}.png`)} style={{ position: "absolute", left: x - larg / 2, top: y - alt / 2, width: larg, height: alt, transform: `rotate(${giro}deg)`, filter: `${desfoque ? `blur(${desfoque}px) ` : ""}drop-shadow(0 18px 16px rgba(50,14,0,0.35))` }} />;
};

// Contato e localização (4 vezes)
const Pino: React.FC<{ cor: string; furo: string }> = ({ cor, furo }) => (
  <svg viewBox="0 0 24 30" width={92} height={115}><path d="M12 0C5.4 0 0 5.2 0 11.8 0 20 12 30 12 30s12-10 12-18.2C24 5.2 18.6 0 12 0z" fill={cor} /><circle cx="12" cy="11.6" r="4.6" fill={furo} /></svg>
);
type Tema = { fundo: string; parede: string; a: string; b: string; fita: string; fitaTxt: string; lanche: string; larg: number };
const Contato: React.FC<{ dur: number; tema: Tema; fecha?: boolean }> = ({ dur, tema, fecha }) => {
  const f = useCurrentFrame();
  const p = mola(f, 2, 140, 12);
  const sai = fecha ? interpolate(f, [dur - 9, dur - 2], [0, 1], { ...T, easing: ENTRA }) : 0;
  const fita = interpolate(f, [9, 17], [0, 1], { ...T, easing: SAI });
  const pino = mola(f, 20, 200, 9);
  // o telefone dá uma "chamada" no meio da cena
  const toca = f > 56 && f < 74 ? Math.sin((f - 56) * 1.9) * 5 * (1 - (f - 56) / 18) : 0;
  return (
    <AbsoluteFill style={{ backgroundColor: tema.fundo, overflow: "hidden" }}>
      <Parede quadro={f - dur} cor={tema.parede} />
      <AbsoluteFill style={{ background: `linear-gradient(90deg, ${tema.fundo} 0%, ${tema.fundo} 58%, ${tema.fundo}00 76%)`, opacity: 1 - sai }} />
      <AbsoluteFill style={{ transform: `translateX(${-sai * 1500}px)` }}>
        <Letra x={64} y={38} tam={150} cor={tema.a} atraso={1}>Passaporte do</Letra>
        <Letra x={62} y={186} tam={226} cor={tema.b} atraso={3}>Galeguinho</Letra>
        <div style={{ position: "absolute", left: 74, top: 440, height: 134, width: 990, overflow: "hidden" }}>
          <div style={{ position: "absolute", inset: 0, backgroundColor: tema.fita, transformOrigin: "0 50%", transform: `scaleX(${fita})` }} />
          <Letra x={26} y={16} tam={102} cor={tema.fitaTxt} atraso={11}>Ter a dom · 18h às 23h</Letra>
        </div>
        <div style={{ position: "absolute", inset: 0, transform: `translateX(${toca}px)` }}>
          <Letra x={64} y={600} tam={178} cor={tema.a} atraso={14}>(82) 99197-9141</Letra>
        </div>
        <div style={{ position: "absolute", left: 76, top: 846, transformOrigin: "50% 100%", transform: `translateY(${(1 - pino) * -60}px) scale(${Math.min(1, f < 20 ? 0 : 0.4 + 0.6 * pino)})` }}><Pino cor={tema.b} furo={tema.fundo} /></div>
        <Letra x={190} y={820} tam={84} cor={tema.b} atraso={17}>Praça Clarício Valença, box 10</Letra>
        <Letra x={190} y={922} tam={84} cor={tema.a} atraso={19}>São José da Laje · AL</Letra>
      </AbsoluteFill>
      <Lanche nome={tema.lanche} x={1555 + sai * 1300} y={545 + Math.sin(f * 0.1) * 8} larg={tema.larg * (0.6 + 0.4 * p)} giro={(1 - p) * 30 + 4 + Math.sin(f * 0.07) * 1.6} />
    </AbsoluteFill>
  );
};
const LAR: Tema = { fundo: MARCA.laranja, parede: "#E57303", a: MARCA.escuro, b: MARCA.creme, fita: MARCA.escuro, fitaTxt: MARCA.dourado, lanche: "salada", larg: 730 };
const ESC: Tema = { fundo: "#0E0A05", parede: "#1F160A", a: MARCA.creme, b: MARCA.dourado, fita: MARCA.laranja, fitaTxt: "#0E0A05", lanche: "duplo", larg: 730 };
const AMA: Tema = { fundo: AMARELO, parede: "#F4B40F", a: MARCA.escuro, b: TIJOLO, fita: MARCA.escuro, fitaTxt: MARCA.dourado, lanche: "file", larg: 730 };

// The Big Bacon: meio lanche gigante entrando pela direita
const BigBacon: React.FC = () => {
  const f = useCurrentFrame();
  const p = interpolate(f, [0, 11], [1, 0], { ...T, easing: SAI });
  const [tx, ty] = tremor(f, 9, 14);
  const L = 1060 * (1 + f * 0.0011);
  return (
    <AbsoluteFill style={{ backgroundColor: MARCA.creme, overflow: "hidden" }}>
      <Parede quadro={f} cor="#F8EAD2" texto="BACON " tam={330} />
      <AbsoluteFill style={{ transform: `translate(${tx}px,${ty}px)` }}>
        <Letra x={62} y={236} tam={190} cor={MARCA.escuro} atraso={7}>The Big</Letra>
        <Letra x={58} y={424} tam={298} cor={TIJOLO} atraso={10}>Bacon</Letra>
        <Lanche nome="bacon1" x={560 + f * 1.2} y={-150 + f * 3.6} larg={300} giro={-30 + f * 2.2} sombra={0.2} desfoque={2} />
        <Lanche nome="bacon2" x={420 - f * 0.9} y={1250 - f * 3.6} larg={270} giro={40 - f * 2} sombra={0.2} desfoque={2} />
      </AbsoluteFill>
      <div style={{ position: "absolute", left: p * 1150, top: 0, width: 1920, height: 1080 }}>
        <Lanche nome="bigbacon" x={1922 - L / 2} y={548} larg={L} sombra={0.3} />
      </div>
    </AbsoluteFill>
  );
};

// Capiana com os ingredientes do cardápio, luz por trás
const Capiana: React.FC = () => {
  const f = useCurrentFrame();
  const p = mola(f, 0, 120, 12);
  const x = 2500 - 1130 * p;
  const ing = ["Pão australiano", "Queijo cheddar", "Bacon", "Cebola caramelizada"];
  return (
    <AbsoluteFill style={{ backgroundColor: MARCA.escuro, overflow: "hidden" }}>
      <AbsoluteFill style={{ opacity: interpolate(f, [4, 16], [0, 1], T), background: "radial-gradient(circle at 72% 52%, rgba(255,176,31,0.95) 0%, rgba(245,130,10,0.6) 26%, rgba(245,130,10,0.16) 46%, rgba(14,10,5,0) 62%)" }} />
      <Lanche nome="bacon1" x={1640 + f * 0.8} y={70 + f * 0.7} larg={330} giro={-20 + f * 1.3} sombra={0.2} desfoque={3} />
      <Letra x={60} y={120} tam={296} cor={MARCA.dourado} atraso={3}>Capiana</Letra>
      {ing.map((t, i) => {
        const b = interpolate(f, [16 + i * 7, 23 + i * 7], [0, 1], { ...T, easing: SAI });
        return (
          <React.Fragment key={t}>
            <div style={{ position: "absolute", left: 72, top: 500 + i * 122, width: 14, height: 88 * b, backgroundColor: MARCA.laranja }} />
            <Letra x={108} y={480 + i * 122} tam={94} cor={MARCA.creme} atraso={16 + i * 7} de="esq">{t}</Letra>
          </React.Fragment>
        );
      })}
      <Lanche nome="capiana" x={x} y={560 + Math.sin(f * 0.1) * 7} larg={960} giro={(1 - p) * 70 + Math.sin(f * 0.08)} sombra={0.6} />
    </AbsoluteFill>
  );
};

// Batata com cheddar e bacon: sobe de baixo, com farofa de bacon caindo
const Batata: React.FC = () => {
  const f = useCurrentFrame();
  const p = mola(f, 0, 150, 11);
  return (
    <AbsoluteFill style={{ backgroundColor: "#8F2406", overflow: "hidden" }}>
      <AbsoluteFill style={{ background: "radial-gradient(circle at 70% 54%, #F5820A 0%, #D65306 34%, #8F2406 74%)" }} />
      <Letra x={62} y={130} tam={300} cor={AMARELO} atraso={3}>Batata</Letra>
      <Letra x={62} y={446} tam={150} cor={MARCA.creme} atraso={7}>com cheddar</Letra>
      <Letra x={62} y={626} tam={262} cor={AMARELO} atraso={11}>e bacon</Letra>
      <Lanche nome="batata" x={1425} y={585 + (1 - p) * 900 + Math.sin(f * 0.1) * 6} larg={900 + f * 0.5} giro={(1 - p) * -14} sombra={0.55} />
      {new Array(30).fill(0).map((_, i) => {
        const r = (k: string) => random(`farofa-${i}-${k}`);
        const t = f - 8 - r("d") * 46;
        const alvo = 270 + r("y") * 130;
        const y = -60 + t * (16 + r("v") * 9) + t * t * 0.5;
        if (t < 0 || y > alvo) return null;
        const g = 14 + r("t") * 22;
        return <div key={i} style={{ position: "absolute", left: 1130 + r("x") * 540, top: y, width: g, height: g * 0.7, backgroundColor: ["#7A2E12", "#A8481C", "#5A1E0C"][i % 3], borderRadius: "38% 60% 45% 55%", transform: `rotate(${r("g") * 360 + f * 9}deg)` }} />;
      })}
    </AbsoluteFill>
  );
};

// A palavra é uma janela: a comida aparece dentro da letra, que encolhe de gigante até caber na tela
const Janela: React.FC<{ foto: string; texto: string; chapa: string; tam: number; foco?: string }> = ({ foto, texto, chapa, tam, foco = "50% 50%" }) => {
  const f = useCurrentFrame();
  const s = 1 + 8 * Math.exp(-f / 2.3) - f * 0.001;
  return (
    <AbsoluteFill style={{ overflow: "hidden", backgroundColor: chapa }}>
      <Img src={A(foto)} style={{ width: "100%", height: "100%", objectFit: "cover", objectPosition: foco, transform: `scale(${1.04 + f * 0.004})`, filter: "contrast(1.05) saturate(1.2) brightness(1.2)" }} />
      <svg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}>
        <mask id={`j-${texto}`}><rect width={1920} height={1080} fill="#fff" /><text x={960} y={540 + tam * 0.43} textAnchor="middle" fontFamily={fontFamily} fontSize={tam} fill="#000" transform={`translate(960 540) scale(${s}) translate(-960 -540)`}>{texto}</text></mask>
        <rect width={1920} height={1080} fill={chapa} mask={`url(#j-${texto})`} />
      </svg>
    </AbsoluteFill>
  );
};

// Duas esteiras de lanche em sentidos opostos
const TODOS = ["capiana", "salada", "file", "passaporte", "duplo", "batata"];
const Fila: React.FC<{ y: number; larg: number; passo: number; desl: number }> = ({ y, larg, passo, desl }) => {
  const volta = TODOS.length * passo;
  return <>{[...TODOS, ...TODOS].map((n, i) => {
    const x = ((((i * passo + desl) % (2 * volta)) + 2 * volta) % (2 * volta)) - passo;
    return x > 1920 + passo ? null : <Mini key={i} nome={n} x={x} y={y + Math.sin((desl + i * 90) * 0.02) * 8} larg={n === "passaporte" ? larg * 0.84 : larg} giro={Math.sin((desl + i * 140) * 0.012) * 5} />;
  })}</>;
};
const Esteira: React.FC = () => {
  const f = useCurrentFrame();
  const abre = interpolate(f, [5, 13], [0, 1], { ...T, easing: SAI });
  const corre = f * 11 + 260 * (1 - Math.exp(-f / 7));
  return (
    <AbsoluteFill style={{ backgroundColor: MARCA.laranja, overflow: "hidden" }}>
      <div style={{ position: "absolute", left: 0, top: 540, width: 1920, height: 540, backgroundColor: AMARELO }} />
      <Fila y={186} larg={440} passo={500} desl={-corre} />
      <Fila y={894} larg={440} passo={500} desl={corre} />
      <div style={{ position: "absolute", left: 0, top: 375, width: 1920, height: 330, overflow: "hidden", backgroundColor: MARCA.escuro, transform: `scaleY(${abre})` }}>
        <Letra x={960} y={18} tam={250} cor={MARCA.creme} atraso={9} origem="centro">Qual vai ser <span style={{ color: MARCA.dourado }}>o teu?</span></Letra>
      </div>
    </AbsoluteFill>
  );
};

// Cliente entregando o lanche pra câmera
const Oferta: React.FC = () => {
  const f = useCurrentFrame();
  const p = interpolate(f, [0, 9], [1, 0], { ...T, easing: SAI });
  return (
    <AbsoluteFill style={{ backgroundColor: MARCA.escuro, overflow: "hidden" }}>
      <Letra x={60} y={150} tam={238} cor={MARCA.creme} atraso={3}>Esse aqui</Letra>
      <Letra x={58} y={500} tam={420} cor={MARCA.dourado} atraso={7}>é teu</Letra>
      <div style={{ position: "absolute", left: 1050, top: 0, width: 870, height: 1080, overflow: "hidden", transform: `translateY(${p * -1080}px)` }}>
        <Img src={A("oferta.jpg")} style={{ width: "100%", height: "100%", objectFit: "cover", transformOrigin: "48% 72%", transform: `scale(${1.02 + f * 0.0035})`, filter: "contrast(1.05) saturate(1.1) brightness(1.15)" }} />
      </div>
    </AbsoluteFill>
  );
};

// Chuva de lanche: cai na tela toda e depois só do lado direito, com a frase entrando à esquerda
const Chuva: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill style={{ backgroundColor: AMARELO, overflow: "hidden" }}>
      <Letra x={62} y={210} tam={300} cor={MARCA.escuro} atraso={38}>Mata</Letra>
      <Letra x={62} y={520} tam={282} cor={TIJOLO} atraso={42}>essa fome</Letra>
      {new Array(34).fill(0).map((_, i) => {
        const r = (k: string) => random(`chuva-${i}-${k}`);
        const esq = i < 11;
        const perto = 0.55 + 0.45 * r("p");
        const x = esq ? 120 + (i % 4) * 330 + r("x") * 120 : 1640 + (r("x") - 0.5) * 200;
        const t = f - (esq ? -6 + Math.floor(i / 4) * 7 + r("d") * 3 : -6 + (i - 11) * 5);
        const y = -340 + t * (30 + 22 * perto) + t * t * 0.25;
        if (t < 0 || y > 1450) return null;
        return { y: perto, el: <Mini key={i} nome={TODOS[i % TODOS.length]} x={x} y={y} larg={480 * perto} giro={(r("g") - 0.5) * 110 + t * (r("w") - 0.5) * 9} desfoque={perto < 0.68 ? 2 : 0} /> };
      }).filter((v): v is { y: number; el: React.JSX.Element } => v !== null).sort((a, b) => a.y - b.y).map((v) => v.el)}
    </AbsoluteFill>
  );
};

// Um lanche atrás do outro voando pra cima da câmera
const VOO = 15;
const Voo: React.FC = () => {
  const f = useCurrentFrame();
  const i = Math.min(4, Math.floor(f / VOO));
  const t = f - i * VOO;
  const nome = ["file", "passaporte", "duplo", "salada", "capiana"][i];
  const k = 0.34 * Math.exp(t * 0.085) + 0.9 * (t / VOO) ** 5;
  return (
    <AbsoluteFill style={{ backgroundColor: [MARCA.laranja, AMARELO][i % 2], overflow: "hidden" }}>
      {[0, 1, 2].map((n) => {
        const z = ((t / VOO + n / 3) % 1) ** 2;
        return <div key={n} style={{ position: "absolute", left: 960 - 1500 * z, top: 540 - 1500 * z, width: 3000 * z, height: 3000 * z, borderRadius: "50%", border: `${90 * z}px solid ${["#FF9A2B", "#FFD258"][i % 2]}`, boxSizing: "border-box" }} />;
      })}
      <Lanche nome={nome} x={960} y={540 + 60 * k} larg={1100 * k} giro={-10 + t * 1.5} />
    </AbsoluteFill>
  );
};

// Delivery: o número do tamanho da tela
const Delivery: React.FC = () => {
  const f = useCurrentFrame();
  const abre = interpolate(f, [4, 12], [0, 1], { ...T, easing: SAI });
  const toque = (em: number) => (f > em && f < em + 16 ? Math.sin((f - em) * 2.1) * (1 - (f - em) / 16) : 0);
  const g = toque(22) + toque(52);
  return (
    <AbsoluteFill style={{ backgroundColor: MARCA.laranja, overflow: "hidden" }}>
      <Letra x={960} y={44} tam={206} cor={MARCA.creme} atraso={1} origem="centro">Pede no delivery</Letra>
      <div style={{ position: "absolute", left: 0, top: 300, width: 1920, height: 360, backgroundColor: MARCA.escuro, transform: `scaleX(${abre})` }} />
      <div style={{ position: "absolute", inset: 0, transform: `rotate(${g * 1.1}deg) scale(${1 + Math.abs(g) * 0.02})`, transformOrigin: "960px 480px" }}>
        <Letra x={960} y={318} tam={284} cor={MARCA.dourado} atraso={8} origem="centro">(82) 99197-9141</Letra>
      </div>
      <Fila y={872} larg={400} passo={460} desl={-f * 9} />
    </AbsoluteFill>
  );
};

// Os três juntos, com a luz atrás
const Trio: React.FC = () => {
  const f = useCurrentFrame();
  const s = (d: number) => (1 - mola(f, d, 130, 12)) * 900;
  return (
    <AbsoluteFill style={{ overflow: "hidden" }}>
      <Luz x={960} y={690} f={f} />
      <Letra x={960} y={20} tam={270} cor={MARCA.escuro} atraso={6} origem="centro">Vem provar</Letra>
      <Lanche nome="capiana" x={395} y={730 + s(3)} larg={700} giro={-5} />
      <Lanche nome="file" x={1530} y={730 + s(6)} larg={690} giro={5} />
      <Lanche nome="salada" x={960} y={715 + s(0) + Math.sin(f * 0.11) * 6} larg={800 + f * 0.5} />
      <Migalhas em={8} x={960} y={1000} n={30} />
    </AbsoluteFill>
  );
};

const CT = 140;
const CENAS: [React.FC, number][] = [
  // bloco 1
  [Fome, 52],
  [CloseDuplo, 17],
  [() => <Close foto="close-bacon.jpg" dur={15} de={[30, 0, 1.05]} ate={[-40, 0, 1.14]} />, 15],
  [() => <Close foto="close-salada.jpg" dur={15} de={[-40, 10, 1.14]} ate={[30, 0, 1.05]} />, 15],
  [Queda, 77],
  [BigBacon, 72],
  [() => <Contato dur={CT} tema={LAR} />, CT],
  // bloco 2
  [() => <Cardapio passo={43} />, 129],
  [Capiana, 98],
  [Batata, 90],
  [() => <Contato dur={CT} tema={ESC} />, CT],
  // bloco 3
  [() => <Janela foto="close-bacon.jpg" texto="CROCANTE" chapa={MARCA.creme} tam={500} />, 32],
  [() => <Janela foto="close-salada2.jpg" texto="DERRETE" chapa={MARCA.escuro} tam={590} foco="50% 70%" />, 32],
  [() => <Janela foto="close-file.jpg" texto="SUCULENTO" chapa={MARCA.creme} tam={450} />, 32],
  [Esteira, 83],
  [Oferta, 63],
  [Melhor, 57],
  [() => <Contato dur={CT} tema={AMA} />, CT],
  // bloco 4
  [Voo, 75],
  [Trio, 65],
  [Chuva, 92],
  [() => <Close foto="close-passaporte.jpg" dur={17} de={[0, 30, 1.2]} ate={[0, -20, 1.06]} />, 17],
  [() => <Close foto="close-file.jpg" dur={17} de={[40, 0, 1.06]} ate={[-40, 0, 1.15]} />, 17],
  [Delivery, 80],
  [Sacola, 30],
  [() => <Contato dur={CT} tema={LAR} fecha />, CT],
];
const soma = CENAS.reduce((s, c) => s + c[1], 0);
if (soma !== DURACAO_MINUTO) throw new Error(`OutdoorMinuto soma ${soma}, devia ser ${DURACAO_MINUTO}`);

export const OutdoorMinuto: React.FC = () => {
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
