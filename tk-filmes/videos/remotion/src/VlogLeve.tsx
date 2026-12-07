import { AbsoluteFill, Audio, Easing, Img, OffthreadVideo, Sequence, interpolate, spring, staticFile, useCurrentFrame } from "remotion";
import { loadFont as loadSerif } from "@remotion/google-fonts/InstrumentSerif";
import { loadFont as loadSans } from "@remotion/google-fonts/InstrumentSans";
import { loadFont as loadMont } from "@remotion/google-fonts/Montserrat";
import { loadFont as loadLora } from "@remotion/google-fonts/Lora";

// Vlogs da TK (22/11/2026): o vídeo dela já vem editado; aqui entra só o que complementa a fala, sem pesar:
// tópico, frase, pílula do perfil do cliente, assets de valor (ícone/checklist) e, na Consciência Negra, hologramas.
// v2 (22/11, retorno da Talyta): entradas fluidas (mola + desfoque que vira foco), efeito sonoro em toda entrada,
// frases na serifa da marca (Instrument Serif), tópicos/listas em vidro fosco com Instrument Sans (sem caixa alta).
const serif = loadSerif("normal", { weights: ["400"], subsets: ["latin", "latin-ext"] }).fontFamily;
const sans = loadSans("normal", { weights: ["500", "600", "700"], subsets: ["latin", "latin-ext"] }).fontFamily;
const lora = loadLora("normal", { weights: ["600"], subsets: ["latin", "latin-ext"] }).fontFamily;
const mont = loadMont("normal", { weights: ["500", "600", "700"], subsets: ["latin", "latin-ext"] }).fontFamily;
export const FPS_VLOG = 30;
const CARAMELO = "#E0A577";
const TRAVA = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const VIDRO: React.CSSProperties = {
  background: "rgba(24,14,9,0.42)", backdropFilter: "blur(16px) saturate(1.2)", WebkitBackdropFilter: "blur(16px) saturate(1.2)",
  border: "1px solid rgba(255,255,255,0.22)", boxShadow: "0 10px 34px rgba(0,0,0,0.28)",
};

type Faixa = { de: number; ate: number };
type Lado = "esq" | "dir";
export type Icone = "alvo" | "roteiro" | "camera" | "calendario" | "grafico" | "coracao" | "relogio" | "estrela" | "celular" | "check";
export type VlogLeveProps = {
  src: string; dur: number;
  topicos: (Faixa & { texto: string })[];
  pilulas: (Faixa & { nome: string; arroba: string; foto?: string })[];
  headlines: (Faixa & { texto: string; y?: number })[];
  destaques?: (Faixa & { icone: Icone; texto: string; lado?: Lado; y?: number })[];
  listas?: (Faixa & { titulo?: string; itens: string[]; lado?: Lado; y?: number })[];
  hologramas?: (Faixa & { img: string; credito: string; lado?: Lado; y?: number; largura?: number })[];
  // v3 (22/11): legenda da fala, horário forte, serviços, especialista, teste com exemplos, contato (direct + link da bio)
  legendas?: { de: number; ate: number; palavras: { t: string; ini: number }[] }[];
  legendaY?: number;
  horas?: (Faixa & { hora: string; sub?: string })[];
  servicos?: (Faixa & { titulo: string; itens: { texto: string; icone: Icone; fala: number }[] })[];
  especialistas?: (Faixa & { rotulo: string; texto: string })[];
  testes?: (Faixa & { titulo?: string })[];
  contatos?: (Faixa & { arroba: string })[];
};

// entrada em mola (sem pulo exagerado) + desfoque que vira foco; saída em desfoque
const useMola = (D: number, atraso = 0) => {
  const f = useCurrentFrame();
  const e = spring({ frame: f - atraso, fps: FPS_VLOG, config: { damping: 16, stiffness: 120, mass: 0.7 } });
  const s = interpolate(f, [D - 9, D], [1, 0], { ...TRAVA, easing: Easing.in(Easing.cubic) });
  const v = Math.min(e, s);
  return { v, blur: (1 - v) * 14, e, s };
};
const Som: React.FC<{ s: string; vol?: number; de?: number }> = ({ s, vol = 0.55, de = 0 }) => (
  <Sequence from={de} durationInFrames={45}><Audio src={staticFile(`sfx/${s}.wav`)} volume={vol} /></Sequence>
);
const posLado = (lado: Lado = "dir") => (lado === "esq" ? { left: 60 } : { right: 60 });

// ── tópico: vidro fosco no alto, texto em Instrument Sans
const Topico: React.FC<{ texto: string; D: number }> = ({ texto, D }) => {
  const { v, blur } = useMola(D);
  return (
    <>
      <Som s="sopro" vol={0.45} />
      <div style={{ position: "absolute", top: 258, left: 0, right: 0, display: "flex", justifyContent: "center" }}>
        <div style={{ ...VIDRO, display: "flex", alignItems: "center", gap: 14, borderRadius: 999, padding: "14px 30px", opacity: v,
          filter: `blur(${blur}px)`, transform: `translateY(${(1 - v) * -26}px)`, fontFamily: sans, fontWeight: 600, fontSize: 32, color: "#FFF8F1", letterSpacing: "0.01em" }}>
          <span style={{ width: 10, height: 10, borderRadius: 99, background: CARAMELO, boxShadow: `0 0 12px ${CARAMELO}` }} />{texto}
        </div>
      </div>
    </>
  );
};

// ── frase: serifa da marca, palavra por palavra saindo do desfoque; [[destaque]] em caramelo
const Frase: React.FC<{ texto: string; y?: number; D: number }> = ({ texto, y = 1390, D }) => {
  const f = useCurrentFrame();
  const { s } = useMola(D);
  const palavras: { t: string; d: boolean }[] = [];
  texto.split(/(\[\[[^\]]+\]\])/).filter(Boolean).forEach((p) => {
    const d = p.startsWith("[["); (d ? p.slice(2, -2) : p).split(" ").filter(Boolean).forEach((t) => {
      // pontuação sozinha (ex.: o "." depois do destaque) gruda na palavra anterior
      if (/^[.,!?…:;]+$/.test(t) && palavras.length) palavras[palavras.length - 1].t += t; else palavras.push({ t, d });
    });
  });
  // sempre numa linha só: a letra diminui pra caber (Instrument Serif ~0,42 em por caractere)
  const chars = palavras.reduce((n, p) => n + p.t.length + 1, 0);
  const tam = Math.min(104, Math.floor(950 / (chars * 0.43)));
  return (
    <>
      <Som s="sopro" vol={0.55} />
      <div style={{ position: "absolute", top: y, left: 40, right: 40, textAlign: "center", whiteSpace: "nowrap", opacity: s, filter: `blur(${(1 - s) * 10}px)` }}>
        {palavras.map((p, i) => {
          const e = spring({ frame: f - 3 - i * 3, fps: FPS_VLOG, config: { damping: 18, stiffness: 110 } });
          return (
            <span key={i} style={{ display: "inline-block", margin: "0 0.12em", fontFamily: serif, fontSize: tam, lineHeight: 1.04, letterSpacing: "-0.015em",
              color: p.d ? CARAMELO : "#FFF8F1", opacity: e, filter: `blur(${(1 - e) * 12}px)`, transform: `translateY(${(1 - e) * 22}px)`,
              textShadow: "0 3px 22px rgba(0,0,0,0.55), 0 1px 3px rgba(0,0,0,0.4)" }}>{p.t}</span>
          );
        })}
      </div>
    </>
  );
};

// ── pílula: perfil do cliente no jeito do Instagram (foto, nome, @, Seguir)
const Pilula: React.FC<{ nome: string; arroba: string; foto?: string; D: number }> = ({ nome, arroba, foto, D }) => {
  const f = useCurrentFrame();
  const { v, blur } = useMola(D);
  // o dedo entra, toca no "Seguir" e o botão vira "Seguindo"
  const T = Math.min(30, Math.max(18, Math.floor(D * 0.35)));
  const dedo = interpolate(f, [T - 14, T - 2], [0, 1], { ...TRAVA, easing: Easing.bezier(0.16, 1, 0.3, 1) });
  const aperta = interpolate(f, [T - 2, T + 1, T + 5], [1, 0.82, 1], TRAVA);
  const seguiu = f >= T + 1;
  const onda = interpolate(f, [T, T + 14], [0, 1], TRAVA);
  const someDedo = interpolate(f, [T + 8, T + 16], [1, 0], TRAVA);
  return (
    <>
      <Som s="vidro" vol={0.5} />
      <Som s="tique" vol={0.9} de={T} />
      <div style={{ position: "absolute", top: 1330, left: 0, right: 0, display: "flex", justifyContent: "center" }}>
        <div style={{ display: "flex", alignItems: "center", gap: 20, background: "rgba(255,255,255,0.96)", borderRadius: 999, padding: "14px 34px 14px 14px",
          boxShadow: "0 12px 34px rgba(0,0,0,0.25)", opacity: v, filter: `blur(${blur}px)`, transform: `translateY(${(1 - v) * 40}px) scale(${0.9 + 0.1 * v})` }}>
          {foto ? <Img src={staticFile(foto)} style={{ width: 92, height: 92, borderRadius: 99, objectFit: "cover", border: `3px solid ${CARAMELO}` }} />
            : <div style={{ width: 92, height: 92, borderRadius: 99, background: CARAMELO }} />}
          <div style={{ fontFamily: mont, lineHeight: 1.15 }}>
            <div style={{ fontWeight: 700, fontSize: 36, color: "#111" }}>{nome}</div>
            <div style={{ fontWeight: 500, fontSize: 30, color: "#6B6B6B" }}>{arroba}</div>
          </div>
          <div style={{ position: "relative", marginLeft: 10 }}>
            <div style={{ background: seguiu ? "#EFEFEF" : "#0095F6", color: seguiu ? "#111" : "#fff", fontFamily: mont, fontWeight: 600, fontSize: 28, borderRadius: 14,
              padding: "11px 22px", transform: `scale(${aperta})`, minWidth: 150, textAlign: "center" }}>{seguiu ? "Seguindo" : "Seguir"}</div>
            {f >= T ? <div style={{ position: "absolute", left: "50%", top: "50%", width: 40 + onda * 120, height: 40 + onda * 120, marginLeft: -(20 + onda * 60), marginTop: -(20 + onda * 60),
              borderRadius: 999, border: "3px solid rgba(0,149,246,0.6)", opacity: 1 - onda }} /> : null}
            <div style={{ position: "absolute", left: 60 + (1 - dedo) * 120, top: 30 + (1 - dedo) * 140, width: 64, height: 64, borderRadius: 999,
              background: "rgba(255,255,255,0.85)", border: "3px solid rgba(0,0,0,0.25)", boxShadow: "0 6px 18px rgba(0,0,0,0.35)", opacity: dedo * someDedo,
              transform: `scale(${aperta})` }} />
          </div>
        </div>
      </div>
    </>
  );
};

// ── legenda da fala (Lora seminegrito, branca, sombra leve, 2 a 3 palavras), palavra acendendo quando é dita
const Legenda: React.FC<{ palavras: { t: string; ini: number }[]; de: number; y: number }> = ({ palavras, de, y }) => {
  const f = useCurrentFrame();
  return (
    <div style={{ position: "absolute", top: y, left: 60, right: 60, textAlign: "center", fontFamily: lora, fontWeight: 600, fontSize: 60, lineHeight: 1.15,
      color: "#fff", textShadow: "0 2px 12px rgba(0,0,0,0.65), 0 1px 3px rgba(0,0,0,0.6)" }}>
      {palavras.map((p, i) => {
        const fr = Math.round((p.ini - de) * FPS_VLOG);
        const e = interpolate(f, [fr - 2, fr + 3], [0, 1], TRAVA);
        return <span key={i} style={{ display: "inline-block", margin: "0 0.14em", opacity: 0.25 + 0.75 * e, transform: `translateY(${(1 - e) * 6}px)` }}>{p.t}</span>;
      })}
    </div>
  );
};

// ── horário forte: relógio desenhado + números grandes subindo um a um
const Hora: React.FC<{ hora: string; sub?: string; D: number }> = ({ hora, sub, D }) => {
  const f = useCurrentFrame();
  const { v, blur } = useMola(D);
  return (
    <>
      <Som s="impacto" vol={0.55} />
      <div style={{ position: "absolute", top: 1150, left: 0, right: 0, display: "flex", justifyContent: "center", opacity: v, filter: `blur(${blur}px)`,
        transform: `scale(${0.8 + 0.2 * v})` }}>
        <div style={{ ...VIDRO, borderRadius: 44, padding: "26px 46px 30px", display: "flex", alignItems: "center", gap: 30 }}>
          <IconeDesenhado icone="relogio" tam={150} />
          <div>
            <div style={{ display: "flex", fontFamily: sans, fontWeight: 700, fontSize: 190, lineHeight: 0.95, color: "#FFF8F1", letterSpacing: "-0.03em" }}>
              {hora.split("").map((c, i) => {
                const e = spring({ frame: f - 4 - i * 3, fps: FPS_VLOG, config: { damping: 14, stiffness: 150 } });
                return <span key={i} style={{ display: "inline-block", transform: `translateY(${(1 - e) * 60}px)`, opacity: e, color: c === "h" ? CARAMELO : undefined }}>{c}</span>;
              })}
            </div>
            {sub ? <div style={{ fontFamily: serif, fontSize: 54, color: CARAMELO, marginTop: 4 }}>{sub}</div> : null}
          </div>
        </div>
      </div>
    </>
  );
};

// ── serviços: lista forte com ícone, cada serviço entra quando é dito
const Servicos: React.FC<{ titulo: string; itens: { texto: string; icone: Icone; fala: number }[]; de: number; D: number }> = ({ titulo, itens, de, D }) => {
  const f = useCurrentFrame();
  const { v, blur } = useMola(D);
  return (
    <>
      <Som s="sopro" vol={0.5} />
      {itens.map((it, i) => <Som key={i} s="tique" vol={0.7} de={Math.max(0, Math.round((it.fala - de) * FPS_VLOG))} />)}
      <div style={{ ...VIDRO, position: "absolute", top: 1100, left: 60, right: 60, borderRadius: 36, padding: "30px 36px", opacity: v, filter: `blur(${blur}px)`,
        transform: `translateY(${(1 - v) * 40}px)` }}>
        <div style={{ fontFamily: serif, fontSize: 58, color: CARAMELO, lineHeight: 1, marginBottom: 20 }}>{titulo}</div>
        {itens.map((it, i) => {
          const fr = Math.round((it.fala - de) * FPS_VLOG);
          const e = spring({ frame: f - fr, fps: FPS_VLOG, config: { damping: 16, stiffness: 140 } });
          return (
            <div key={i} style={{ display: "flex", alignItems: "center", gap: 20, marginTop: i ? 14 : 0, opacity: e, transform: `translateX(${(1 - e) * 40}px)` }}>
              <div style={{ width: 64, height: 64, borderRadius: 18, background: "rgba(224,165,119,0.22)", display: "flex", alignItems: "center", justifyContent: "center" }}>
                <Sequence from={fr} layout="none"><IconeDesenhado icone={it.icone} tam={42} /></Sequence>
              </div>
              <span style={{ fontFamily: sans, fontWeight: 600, fontSize: 40, color: "#FFF8F1" }}>{it.texto}</span>
            </div>
          );
        })}
      </div>
    </>
  );
};

// ── especialista: selo forte, rótulo pequeno + título grande na serifa, filete caramelo crescendo
const Especialista: React.FC<{ rotulo: string; texto: string; D: number }> = ({ rotulo, texto, D }) => {
  const f = useCurrentFrame();
  const { v, blur } = useMola(D);
  const fio = interpolate(f, [8, 26], [0, 1], { ...TRAVA, easing: Easing.bezier(0.16, 1, 0.3, 1) });
  return (
    <>
      <Som s="impacto" vol={0.6} />
      <Som s="brilho" vol={0.35} de={8} />
      <div style={{ position: "absolute", top: 1180, left: 0, right: 0, display: "flex", justifyContent: "center", opacity: v, filter: `blur(${blur}px)`, transform: `scale(${0.85 + 0.15 * v})` }}>
        <div style={{ ...VIDRO, borderRadius: 40, padding: "26px 50px 30px", textAlign: "center", border: `2px solid ${CARAMELO}` }}>
          <div style={{ display: "flex", alignItems: "center", justifyContent: "center", gap: 14, fontFamily: sans, fontWeight: 700, fontSize: 28, letterSpacing: "0.22em", color: CARAMELO }}>
            <IconeDesenhado icone="estrela" tam={40} />{rotulo.toUpperCase()}
          </div>
          <div style={{ fontFamily: serif, fontSize: 96, lineHeight: 1.02, color: "#FFF8F1", whiteSpace: "nowrap", marginTop: 6 }}>{texto}</div>
          <div style={{ width: 260 * fio, height: 4, background: CARAMELO, borderRadius: 2, margin: "14px auto 0" }} />
        </div>
      </div>
    </>
  );
};

// ── teste com exemplos: três formatos, o alcance de cada um sobe e o melhor ganha o selo
const Teste: React.FC<{ titulo?: string; D: number }> = ({ titulo = "Testa, estuda, ajusta", D }) => {
  const f = useCurrentFrame();
  const { v, blur } = useMola(D);
  const cards: { nome: string; icone: Icone; nota: number }[] = [
    { nome: "Reels", icone: "camera", nota: 0.92 }, { nome: "Carrossel", icone: "roteiro", nota: 0.58 }, { nome: "Foto", icone: "estrela", nota: 0.36 }];
  const sobe = interpolate(f, [14, 60], [0, 1], { ...TRAVA, easing: Easing.bezier(0.16, 1, 0.3, 1) });
  const vence = f > 66;
  return (
    <>
      <Som s="sopro" vol={0.5} />
      <Som s="positivo" vol={0.55} de={66} />
      <div style={{ ...VIDRO, position: "absolute", top: 1060, left: 60, right: 60, borderRadius: 36, padding: "26px 30px 30px", opacity: v, filter: `blur(${blur}px)`,
        transform: `translateY(${(1 - v) * 40}px)` }}>
        <div style={{ fontFamily: serif, fontSize: 54, color: CARAMELO, textAlign: "center", marginBottom: 18 }}>{titulo}</div>
        <div style={{ display: "flex", gap: 22, justifyContent: "center", alignItems: "flex-end" }}>
          {cards.map((c, i) => {
            const ganhou = vence && i === 0;
            return (
              <div key={i} style={{ width: 270, borderRadius: 24, padding: "18px 16px", background: "rgba(255,255,255,0.08)", border: `2px solid ${ganhou ? CARAMELO : "rgba(255,255,255,0.18)"}`,
                transform: `scale(${ganhou ? 1.05 : 1})`, textAlign: "center" }}>
                <IconeDesenhado icone={c.icone} tam={60} />
                <div style={{ fontFamily: sans, fontWeight: 600, fontSize: 32, color: "#FFF8F1", margin: "6px 0 12px" }}>{c.nome}</div>
                <div style={{ height: 130, display: "flex", alignItems: "flex-end", justifyContent: "center" }}>
                  <div style={{ width: 70, height: 130 * c.nota * sobe, borderRadius: 12, background: ganhou ? CARAMELO : "rgba(255,248,241,0.55)" }} />
                </div>
                <div style={{ fontFamily: sans, fontWeight: 600, fontSize: 24, color: ganhou ? CARAMELO : "rgba(255,248,241,0.7)", marginTop: 10 }}>
                  {ganhou ? "✓ mais resultado" : `alcance ${Math.round(c.nota * 100 * sobe)}%`}</div>
              </div>
            );
          })}
        </div>
      </div>
    </>
  );
};

// ── contato: mensagem chegando no direct e o "link na bio" sendo tocado
const Contato: React.FC<{ arroba: string; D: number }> = ({ arroba, D }) => {
  const f = useCurrentFrame();
  const { v, blur } = useMola(D);
  const msg = "Oi, Talyta! Quero um orçamento.";
  const digita = Math.floor(interpolate(f, [10, 44], [0, msg.length], TRAVA));
  const enviou = f > 50;
  const link = spring({ frame: f - 64, fps: FPS_VLOG, config: { damping: 15, stiffness: 140 } });
  const toque = interpolate(f, [80, 84, 90], [1, 0.85, 1], TRAVA);
  return (
    <>
      <Som s="sopro" vol={0.45} />
      <Som s="vidro" vol={0.55} de={50} />
      <Som s="tique" vol={0.9} de={82} />
      <div style={{ position: "absolute", top: 1050, left: 70, right: 70, opacity: v, filter: `blur(${blur}px)`, transform: `translateY(${(1 - v) * 40}px)` }}>
        <div style={{ background: "#fff", borderRadius: 34, padding: "22px 26px", boxShadow: "0 14px 40px rgba(0,0,0,0.3)" }}>
          <div style={{ display: "flex", alignItems: "center", gap: 16, paddingBottom: 16, borderBottom: "1px solid #eee" }}>
            <Img src={staticFile("vlogs/perfis/tk.jpg")} style={{ width: 64, height: 64, borderRadius: 99, objectFit: "cover" }} />
            <div style={{ fontFamily: mont, lineHeight: 1.1 }}>
              <div style={{ fontWeight: 700, fontSize: 30, color: "#111" }}>Talyta Kumy</div>
              <div style={{ fontWeight: 500, fontSize: 24, color: "#777" }}>{arroba} · Direct</div>
            </div>
          </div>
          <div style={{ display: "flex", justifyContent: "flex-end", marginTop: 18 }}>
            <div style={{ background: enviou ? "#3797F0" : "#EFEFEF", color: enviou ? "#fff" : "#222", fontFamily: mont, fontWeight: 500, fontSize: 32,
              borderRadius: 26, padding: "14px 22px", maxWidth: 720 }}>{msg.slice(0, digita)}{!enviou && f % 10 < 5 ? "|" : ""}</div>
          </div>
        </div>
        <div style={{ display: "flex", justifyContent: "center", marginTop: 22, opacity: link, transform: `translateY(${(1 - link) * 20}px) scale(${toque})` }}>
          <div style={{ ...VIDRO, borderRadius: 999, padding: "14px 30px", fontFamily: sans, fontWeight: 600, fontSize: 34, color: "#FFF8F1", display: "flex", gap: 12, alignItems: "center" }}>
            <span style={{ width: 12, height: 12, borderRadius: 99, background: CARAMELO, boxShadow: `0 0 12px ${CARAMELO}` }} /> link na bio
          </div>
        </div>
      </div>
    </>
  );
};

// ── ícones desenhados (traço que se completa)
const PATHS: Record<Icone, string[]> = {
  alvo: ["M50 10a40 40 0 1 0 0.01 0", "M50 26a24 24 0 1 0 0.01 0", "M50 42a8 8 0 1 0 0.01 0", "M50 50L84 16", "M76 16h8v8"],
  roteiro: ["M24 10h40l14 14v66H24z", "M64 10v14h14", "M34 40h34", "M34 52h34", "M34 64h22"],
  camera: ["M12 30h56v44H12z", "M68 44l22-12v40L68 60", "M26 40h12"],
  calendario: ["M16 22h68v62H16z", "M16 38h68", "M32 12v18", "M68 12v18", "M30 54h10", "M46 54h10", "M62 54h10", "M30 68h10"],
  grafico: ["M14 86h74", "M14 86V14", "M22 70l18-18 14 12 28-32", "M70 32h12v12"],
  coracao: ["M50 84C18 62 10 44 18 30c8-14 26-14 32 2c6-16 24-16 32-2c8 14 0 32-32 54z"],
  relogio: ["M50 12a38 38 0 1 0 0.01 0", "M50 28v24l16 10"],
  estrela: ["M50 10l11 26 28 2-21 18 7 28-25-15-25 15 7-28-21-18 28-2z"],
  celular: ["M32 8h36v84H32z", "M44 80h12", "M38 18h24v52H38z"],
  check: ["M50 10a40 40 0 1 0 0.01 0", "M30 52l14 14 28-30"],
};
const IconeDesenhado: React.FC<{ icone: Icone; tam: number }> = ({ icone, tam }) => {
  const f = useCurrentFrame();
  const t = interpolate(f, [4, 30], [0, 1], { ...TRAVA, easing: Easing.bezier(0.16, 1, 0.3, 1) });
  return (
    <svg width={tam} height={tam} viewBox="0 0 100 100" style={{ overflow: "visible" }}>
      {PATHS[icone].map((d, i) => (
        <path key={i} d={d} fill="none" stroke={i === PATHS[icone].length - 1 ? CARAMELO : "#FFF8F1"} strokeWidth={5.5} strokeLinecap="round" strokeLinejoin="round"
          pathLength={1} strokeDasharray={1} strokeDashoffset={1 - Math.min(1, Math.max(0, t * 1.4 - i * 0.12))} />
      ))}
    </svg>
  );
};

const Destaque: React.FC<{ icone: Icone; texto: string; lado?: Lado; y?: number; D: number }> = ({ icone, texto, lado, y = 980, D }) => {
  const { v, blur } = useMola(D);
  const r = useMola(D, 6);
  return (
    <>
      <Som s="sopro" vol={0.5} />
      <div style={{ position: "absolute", top: y, ...posLado(lado), display: "flex", flexDirection: "column", alignItems: "center", gap: 16,
        opacity: v, filter: `blur(${blur}px)`, transform: `translateY(${(1 - v) * 30}px) scale(${0.85 + 0.15 * v})` }}>
        <div style={{ ...VIDRO, width: 184, height: 184, borderRadius: 999, display: "flex", alignItems: "center", justifyContent: "center" }}>
          <IconeDesenhado icone={icone} tam={110} />
        </div>
        <div style={{ ...VIDRO, borderRadius: 999, padding: "11px 26px", fontFamily: sans, fontWeight: 600, fontSize: 31, color: "#FFF8F1", maxWidth: 440,
          textAlign: "center", opacity: r.v, transform: `translateY(${(1 - r.v) * 12}px)` }}>{texto}</div>
      </div>
    </>
  );
};

const Lista: React.FC<{ titulo?: string; itens: string[]; lado?: Lado; y?: number; D: number }> = ({ titulo, itens, lado, y = 980, D }) => {
  const f = useCurrentFrame();
  const { v, blur } = useMola(D);
  const passo = Math.max(9, Math.min(20, Math.floor((D * 0.55) / itens.length)));
  return (
    <>
      <Som s="sopro" vol={0.45} />
      {itens.map((_, i) => <Som key={i} s="tique" vol={0.6} de={10 + i * passo} />)}
      <div style={{ ...VIDRO, position: "absolute", top: y, ...posLado(lado), borderRadius: 30, padding: "26px 32px", minWidth: 400,
        opacity: v, filter: `blur(${blur}px)`, transform: `translateX(${(1 - v) * (lado === "esq" ? -40 : 40)}px)` }}>
        {titulo ? <div style={{ fontFamily: serif, fontSize: 40, color: CARAMELO, marginBottom: 12, lineHeight: 1 }}>{titulo}</div> : null}
        {itens.map((it, i) => {
          const e = spring({ frame: f - 10 - i * passo, fps: FPS_VLOG, config: { damping: 16, stiffness: 140 } });
          return (
            <div key={i} style={{ display: "flex", alignItems: "center", gap: 16, marginTop: i ? 12 : 0, fontFamily: sans, fontWeight: 600, fontSize: 34, color: "#FFF8F1",
              opacity: 0.3 + 0.7 * e, transform: `translateX(${(1 - e) * 16}px)` }}>
              <div style={{ width: 36, height: 36, borderRadius: 10, border: `2.5px solid ${CARAMELO}`, background: e > 0.5 ? CARAMELO : "transparent", display: "flex", alignItems: "center", justifyContent: "center" }}>
                <svg width={24} height={24} viewBox="0 0 26 26"><path d="M5 13l5 5 11-11" fill="none" stroke="#2A1A12" strokeWidth={3.6} strokeLinecap="round" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - e} /></svg>
              </div>
              <span>{it}</span>
            </div>
          );
        })}
      </div>
    </>
  );
};

// ── holograma: imagem projetada (ciano, varredura, brilho, tremulação, cone de luz), crédito pequeno embaixo
const Holograma: React.FC<{ img: string; credito: string; lado?: Lado; y?: number; largura?: number; D: number }> = ({ img, credito, lado, y = 520, largura = 430, D }) => {
  const f = useCurrentFrame();
  const { v } = useMola(D);
  const liga = interpolate(f, [0, 16], [0, 1], { ...TRAVA, easing: Easing.bezier(0.16, 1, 0.3, 1) });
  const treme = 0.86 + 0.1 * Math.sin(f * 1.7) + (f % 23 === 0 ? -0.35 : 0);
  const flutua = Math.sin(f / 18) * 8;
  return (
    <>
      <Som s="brilho" vol={0.5} />
      <div style={{ position: "absolute", top: y + flutua, ...posLado(lado), width: largura, opacity: v * treme, mixBlendMode: "screen" }}>
        <div style={{ position: "relative", width: largura, transform: `scaleY(${liga})`, transformOrigin: "bottom",
          WebkitMaskImage: "radial-gradient(ellipse 70% 72% at 50% 46%, #000 55%, transparent 100%)", maskImage: "radial-gradient(ellipse 70% 72% at 50% 46%, #000 55%, transparent 100%)" }}>
          <Img src={staticFile(img)} style={{ width: "100%", display: "block", filter: "grayscale(1) contrast(1.25) brightness(1.15) sepia(1) hue-rotate(150deg) saturate(3.2)" }} />
          <div style={{ position: "absolute", inset: 0, background: "repeating-linear-gradient(0deg, rgba(0,0,0,0.35) 0 2px, transparent 2px 6px)", backgroundPositionY: `${f * 2}px` }} />
          <div style={{ position: "absolute", inset: 0, background: "linear-gradient(180deg, rgba(120,240,255,0.18), rgba(120,240,255,0.05))" }} />
        </div>
        <div style={{ height: 70, margin: "0 auto", width: largura * 0.8, background: "linear-gradient(0deg, rgba(120,240,255,0.55), transparent)", clipPath: "polygon(35% 100%, 65% 100%, 100% 0, 0 0)", opacity: liga }} />
        <div style={{ margin: "-4px auto 0", width: largura * 0.36, height: 14, borderRadius: 99, background: "rgba(150,245,255,0.9)", boxShadow: "0 0 24px 6px rgba(120,240,255,0.7)" }} />
        <div style={{ marginTop: 10, textAlign: "center", fontFamily: sans, fontWeight: 500, fontSize: 17, color: "rgba(220,250,255,0.85)" }}>{credito}</div>
      </div>
    </>
  );
};

const F = (s: number) => Math.round(s * FPS_VLOG);
const Faixas = <T extends Faixa>(lista: T[] | undefined, chave: string, R: (x: T, D: number) => React.ReactNode) =>
  (lista ?? []).map((x, i) => <Sequence key={`${chave}${i}`} from={F(x.de)} durationInFrames={F(x.ate) - F(x.de)}>{R(x, F(x.ate) - F(x.de))}</Sequence>);
export const VlogLeve: React.FC<VlogLeveProps> = (pr) => {
  const { src, topicos, pilulas, headlines, destaques, listas, hologramas, legendas, legendaY = 1190, horas, servicos, especialistas, testes, contatos } = pr;
  // a legenda some enquanto houver arte no centro (frase, horário, especialista, teste, contato)
  const ocupado = [...headlines, ...(horas ?? []), ...(especialistas ?? []), ...(testes ?? []), ...(contatos ?? []), ...(servicos ?? [])];
  const livre = (a: number, b: number) => !ocupado.some((o) => a < o.ate && b > o.de);
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      <OffthreadVideo src={staticFile(src)} />
      {(legendas ?? []).filter((l) => livre(l.de, l.ate)).map((l, i) => (
        <Sequence key={`g${i}`} from={F(l.de)} durationInFrames={Math.max(1, F(l.ate) - F(l.de))}><Legenda palavras={l.palavras} de={l.de} y={legendaY} /></Sequence>))}
      {Faixas(hologramas, "o", (h, D) => <Holograma {...h} D={D} />)}
      {Faixas(destaques, "d", (d, D) => <Destaque {...d} D={D} />)}
      {Faixas(listas, "l", (l, D) => <Lista {...l} D={D} />)}
      {Faixas(servicos, "s", (s, D) => <Servicos {...s} D={D} />)}
      {Faixas(topicos, "t", (t, D) => <Topico texto={t.texto} D={D} />)}
      {Faixas(horas, "r", (h, D) => <Hora hora={h.hora} sub={h.sub} D={D} />)}
      {Faixas(headlines, "h", (h, D) => <Frase texto={h.texto} y={h.y} D={D} />)}
      {Faixas(especialistas, "e", (e, D) => <Especialista rotulo={e.rotulo} texto={e.texto} D={D} />)}
      {Faixas(testes, "x", (x, D) => <Teste titulo={x.titulo} D={D} />)}
      {Faixas(contatos, "c", (c, D) => <Contato arroba={c.arroba} D={D} />)}
      {Faixas(pilulas, "p", (p, D) => <Pilula nome={p.nome} arroba={p.arroba} foto={p.foto} D={D} />)}
    </AbsoluteFill>
  );
};