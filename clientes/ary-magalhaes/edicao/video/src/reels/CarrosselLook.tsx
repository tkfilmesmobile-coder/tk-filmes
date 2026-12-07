import { AbsoluteFill, Img, staticFile } from "remotion";
import { POPPINS } from "./marca";
import caixas from "../../public/carrossel-looks/caixas.json";

// Carrossel dos looks da Legbox (pedido da Talyta, 2026-11-22, referência "CONJUNTO HALTER").
// v3 (2026-11-22): fotos de trás menores (mais leve) e sombra suave na principal pra destacar.
// v2: só FOTOS tiradas na diária (nada de quadro de vídeo) e a foto principal com o FUNDO ORIGINAL.
// Camadas: foto principal inteira → close do conjunto cortado na lateral → a Ary de costas → o recorte da
// principal de novo por cima, no lugar exato (assim as outras ficam "atrás" dela) → nome do conjunto na vertical.
// Recortes em public/carrossel-looks (edicao/2026-11-22-carrossel-looks/recortar.py). Feed 1080x1350.
type Caixa = { w: number; h: number; fonteW: number; fonteH: number; x0: number; y0: number };
const CX = caixas as Record<string, Caixa>;
// camada extra: recorte, altura na arte, centro x e topo y (px)
type Camada = { img: string; h: number; cx: number; y: number; flip?: boolean };
// principal: foto inteira; zoom sobre o "cobrir", e o ponto (fx, fy) da foto original que vai pro centro da arte
type Principal = { img: string; zoom: number; fx: number; fy: number };
type Slide = { principal: Principal; extras: Camada[]; nome: string; lado: "esq" | "dir" };

const LOOKS: Record<string, Slide[]> = {
  nadador: [
    { nome: "CONJUNTO NADADOR", lado: "esq", principal: { img: "verm-main1", zoom: 1.0, fx: 1400, fy: 1400 },
      extras: [{ img: "verm-close", h: 1250, cx: 70, y: 140 }, { img: "verm-costas2", h: 1040, cx: 940, y: 340 }] },
    { nome: "CONJUNTO NADADOR", lado: "dir", principal: { img: "verm-main2", zoom: 1.0, fx: 1650, fy: 1400 },
      extras: [{ img: "verm-back3", h: 1040, cx: 150, y: 340 }] },
  ],
  // oncinha: não há foto tirada desse look (só vídeo); fica de fora até chegarem fotos (2026-11-22)
  bananinha: [
    { nome: "CONJUNTO BANANINHA", lado: "esq", principal: { img: "verde-main2", zoom: 1.0, fx: 2450, fy: 2300 },
      extras: [{ img: "verde-back2", h: 1100, cx: 170, y: 290 }] },
    { nome: "CONJUNTO BANANINHA", lado: "dir", principal: { img: "verde-back2", zoom: 1.0, fx: 1900, fy: 2300 },
      extras: [{ img: "verde-lado", h: 1100, cx: 920, y: 290 }] },
  ],
};
export const CARROSSEIS = Object.entries(LOOKS).map(([id, slides]) => ({ id, n: slides.length }));

const Extra: React.FC<{ c: Camada }> = ({ c }) => {
  const b = CX[c.img];
  const w = (c.h * b.w) / b.h;
  // recorte que encosta no topo da foto (cabelo cortado reto): o topo some num degradê, sem linha dura
  const corteTopo = b.y0 === 0;
  const mascara = corteTopo ? "linear-gradient(to bottom, transparent 0%, black 16%)" : undefined;
  return (
    <div style={{ position: "absolute", left: c.cx - w / 2, top: c.y, width: w, height: c.h, filter: "drop-shadow(0 18px 34px rgba(40,30,22,0.22))" }}>
      <Img
        src={staticFile(`carrossel-looks/${c.img}.png`)}
        style={{ width: w, height: c.h, transform: c.flip ? "scaleX(-1)" : undefined, maskImage: mascara, WebkitMaskImage: mascara }}
      />
    </div>
  );
};

export const CarrosselLook: React.FC<{ id: string; n: number }> = ({ id, n }) => {
  const s = LOOKS[id][n];
  const p = s.principal;
  const b = CX[p.img];
  // escala que cobre a arte inteira, vezes o zoom; posição com o ponto (fx, fy) no centro, sem mostrar borda
  const esc = Math.max(1080 / b.fonteW, 1350 / b.fonteH) * p.zoom;
  const ox = Math.min(0, Math.max(1080 - b.fonteW * esc, 540 - p.fx * esc));
  const oy = Math.min(0, Math.max(1350 - b.fonteH * esc, 675 - p.fy * esc));
  const esq = s.lado === "esq";
  return (
    <AbsoluteFill style={{ backgroundColor: "#E4DFDA", overflow: "hidden" }}>
      <Img src={staticFile(`carrossel-looks/fundo-${p.img}.jpg`)} style={{ position: "absolute", left: ox, top: oy, width: b.fonteW * esc, height: b.fonteH * esc }} />
      {s.extras.map((c, i) => <Extra key={i} c={c} />)}
      <Img
        src={staticFile(`carrossel-looks/${p.img}.png`)}
        style={{ position: "absolute", left: ox + b.x0 * esc, top: oy + b.y0 * esc, width: b.w * esc, height: b.h * esc,
          filter: "drop-shadow(0 0 34px rgba(25,16,10,0.42)) drop-shadow(0 18px 30px rgba(25,16,10,0.22))" }}
      />
      <div
        style={{
          position: "absolute", top: 675, left: esq ? 78 : 1002, width: 1300, marginLeft: -650, textAlign: "center",
          transform: `translateY(-50%) rotate(${esq ? -90 : 90}deg)`, fontFamily: POPPINS, fontWeight: 500, fontSize: 70,
          letterSpacing: 3, color: "#FFFFFF", textShadow: "0 0 26px rgba(40,28,20,0.25)", whiteSpace: "nowrap",
        }}
      >
        {s.nome}
      </div>
    </AbsoluteFill>
  );
};
