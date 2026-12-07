import { AbsoluteFill, interpolate, useCurrentFrame } from "remotion";
import { ALERTA, clamp, MONTSERRAT, PLAYFAIR, ROSE, ROSE_CLARO, Serifa, some, surge, SUAVE, Tag, Texto, VERDE_OK, Vidro } from "./Vidro";

// Assets dos vídeos das diárias de 19/11 e 03/12 (pedido de 2026-12-05: "mais assets e zooms"). Mesma linguagem
// de vidro escuro das animações de outubro. Ficam numa faixa que não cobre rosto: "baixo" (entre o peito e a
// legenda, y 960) nos vídeos falados; "alto" (y 170, parede) quando o rosto de alguém está embaixo (mesa com a menina).
// Todos recebem os tempos em segundos da montagem (t.de é o início da Sequence).
const FPS = 30;
const useS = (de: number) => useCurrentFrame() / FPS + de;
const visivel = (s: number, de: number, ate: number) => Math.min(surge(s, de, 0.5), some(s, ate, 0.4));
export const FAIXA_Y: Record<string, number> = { baixo: 990, alto: 170 };

type Marca = "num" | "ok" | "x" | "ponto";
const marcaDe = (m: Marca | undefined, i: number) =>
  m === "ok" ? { simbolo: "✓", cor: VERDE_OK } : m === "x" ? { simbolo: "✕", cor: ALERTA } : m === "ponto" ? { simbolo: "•", cor: ROSE_CLARO } : { simbolo: String(i + 1), cor: ROSE_CLARO };

// ---------- lista: itens entram no tempo em que ela fala ----------
export type TLista = { de: number; ate: number; tag: string; titulo?: string; pos?: string; marca?: Marca; itens: { em: number; texto: string; sub?: string; marca?: Marca }[] };
export const Lista: React.FC<{ t: TLista }> = ({ t }) => {
  const s = useS(t.de);
  const vis = visivel(s, t.de, t.ate);
  const y = FAIXA_Y[t.pos ?? "baixo"] ?? 960;
  return (
    <AbsoluteFill style={{ opacity: vis }}>
      <Vidro x={90} y={y} w={900} p={surge(s, t.de, 0.6)} destaque pad={30}>
        <Tag texto={t.tag} tamanho={20} />
        {t.titulo ? <Serifa texto={t.titulo} tamanho={50} style={{ marginTop: 6 }} /> : null}
        <div style={{ display: "flex", flexDirection: "column", gap: 10, marginTop: 18 }}>
          {t.itens.map((it, i) => {
            const p = surge(s, it.em, 0.45);
            const { simbolo, cor } = marcaDe(it.marca ?? t.marca, i);
            return (
              <div key={i} style={{ display: "flex", alignItems: "center", gap: 18, opacity: p, translate: `${(1 - p) * -22}px 0px` }}>
                <div style={{ flex: "0 0 auto", width: 46, height: 46, borderRadius: 23, border: `2px solid ${cor}`, background: `${cor}2a`, display: "flex", alignItems: "center", justifyContent: "center", fontFamily: PLAYFAIR, fontWeight: 600, fontSize: 26, color: cor }}>
                  {simbolo}
                </div>
                <div>
                  <div style={{ fontFamily: MONTSERRAT, fontWeight: 600, fontSize: 34, color: "#FFFFFF", whiteSpace: "nowrap" }}>{it.texto}</div>
                  {it.sub ? <Texto texto={it.sub} tamanho={25} style={{ whiteSpace: "nowrap" }} /> : null}
                </div>
              </div>
            );
          })}
        </div>
      </Vidro>
    </AbsoluteFill>
  );
};

// ---------- dente com a polpa: viva (rosé) → necrose (cinza) ----------
export type TDente = { de: number; ate: number; sensibilidade: number; necrose: number; pos?: string };
const CONTORNO =
  "M40 20 C20 20 10 45 14 80 C18 110 30 120 36 140 L52 235 C55 250 72 250 74 232 L88 160 C92 150 108 150 112 160 L126 232 C128 250 145 250 148 235 L164 140 C170 120 182 110 186 80 C190 45 180 20 160 20 C140 20 125 32 100 32 C75 32 60 20 40 20 Z";
const POLPA =
  "M62 60 C62 50 80 52 100 56 C120 52 138 50 138 60 C140 85 130 105 122 118 L128 205 C129 212 122 214 120 206 L106 140 C103 132 97 132 94 140 L80 206 C78 214 71 212 72 205 L78 118 C70 105 60 85 62 60 Z";
const mistura = (a: [number, number, number], b: [number, number, number], k: number) => `rgb(${a.map((v, i) => Math.round(v + (b[i] - v) * k)).join(",")})`;
export const DentePolpa: React.FC<{ t: TDente }> = ({ t }) => {
  const s = useS(t.de);
  const vis = visivel(s, t.de, t.ate);
  const y = FAIXA_Y[t.pos ?? "baixo"] ?? 960;
  const sens = surge(s, t.sensibilidade, 0.5);
  const nec = interpolate(s, [t.necrose, t.necrose + 1.0], [0, 1], { ...clamp, easing: SUAVE });
  const pulso = 0.5 + 0.5 * Math.sin(s * 6);
  const corPolpa = mistura([229, 154, 166], [92, 84, 88], nec);
  return (
    <AbsoluteFill style={{ opacity: vis }}>
      <Vidro x={90} y={y} w={900} h={370} p={surge(s, t.de, 0.6)} destaque pad={28}>
        <div style={{ display: "flex", alignItems: "center", gap: 34, height: "100%" }}>
          <svg width={230} height={300} viewBox="0 0 200 260" style={{ flex: "0 0 auto" }}>
            <path d={CONTORNO} fill="rgba(255,255,255,0.92)" stroke="rgba(255,255,255,1)" strokeWidth={3} />
            <path d={POLPA} fill={corPolpa} style={{ filter: nec < 0.5 ? `drop-shadow(0 0 ${6 + 8 * pulso * sens}px rgba(229,154,166,0.9))` : undefined }} />
          </svg>
          <div style={{ display: "flex", flexDirection: "column", gap: 26 }}>
            <div style={{ opacity: sens * (1 - 0.6 * nec) }}>
              <Tag texto="Sensibilidade" tamanho={20} cor={VERDE_OK} />
              <Serifa texto="melhora com o tempo" tamanho={44} style={{ marginTop: 4 }} />
            </div>
            <div style={{ opacity: surge(s, t.necrose, 0.5), translate: `0px ${(1 - surge(s, t.necrose, 0.5)) * 12}px` }}>
              <Tag texto="Necrose pulpar" tamanho={20} cor={ALERTA} />
              <Serifa texto="o nervo perdeu a vida" tamanho={44} style={{ marginTop: 4 }} />
            </div>
          </div>
        </div>
      </Vidro>
    </AbsoluteFill>
  );
};

// ---------- comparativo em dois cartões (ex.: extrair × tratar o canal) ----------
type Lado = { tag: string; titulo: string; em: number; itens: { em: number; texto: string }[]; bom?: boolean };
export type TComparativo = { de: number; ate: number; esq: Lado; dir: Lado; pos?: string };
export const Comparativo: React.FC<{ t: TComparativo }> = ({ t }) => {
  const s = useS(t.de);
  const vis = visivel(s, t.de, t.ate);
  const y = FAIXA_Y[t.pos ?? "baixo"] ?? 960;
  const cartao = (x: number, l: Lado) => (
    <Vidro x={x} y={y} w={445} h={370} p={surge(s, l.em, 0.6)} destaque={l.bom} pad={28} style={l.bom ? undefined : { border: "1.5px solid rgba(255,140,140,0.6)" }}>
      <Tag texto={l.tag} tamanho={19} cor={l.bom ? VERDE_OK : ALERTA} />
      <Serifa texto={l.titulo} tamanho={46} style={{ marginTop: 6 }} />
      <div style={{ display: "flex", flexDirection: "column", gap: 10, marginTop: 18 }}>
        {l.itens.map((it, i) => {
          const p = surge(s, it.em, 0.45);
          return (
            <div key={i} style={{ display: "flex", alignItems: "center", gap: 12, opacity: p, translate: `${(1 - p) * -16}px 0px` }}>
              <span style={{ fontFamily: PLAYFAIR, fontWeight: 600, fontSize: 28, color: l.bom ? VERDE_OK : ALERTA }}>{l.bom ? "✓" : "✕"}</span>
              <span style={{ fontFamily: MONTSERRAT, fontWeight: 600, fontSize: 25, color: "#FFFFFF", whiteSpace: "nowrap" }}>{it.texto}</span>
            </div>
          );
        })}
      </div>
    </Vidro>
  );
  return (
    <AbsoluteFill style={{ opacity: vis }}>
      {cartao(80, t.esq)}
      {cartao(555, t.dir)}
    </AbsoluteFill>
  );
};

// ---------- dezembro: o recesso no fim do mês e o "marque antes" ----------
export type TCalendario = { de: number; ate: number; recesso: number; marque: number; itens?: { em: number; texto: string }[]; pos?: string };
export const Calendario: React.FC<{ t: TCalendario }> = ({ t }) => {
  const s = useS(t.de);
  const vis = visivel(s, t.de, t.ate);
  const y = FAIXA_Y[t.pos ?? "baixo"] ?? 960;
  const INICIO = 2; // 1º de dezembro de 2026 é terça (coluna 2 com domingo na 0)
  const celulas = Array.from({ length: 35 }, (_, i) => i - INICIO + 1);
  const marque = surge(s, t.marque, 0.6);
  return (
    <AbsoluteFill style={{ opacity: vis }}>
      <Vidro x={90} y={y} w={900} h={380} p={surge(s, t.de, 0.6)} destaque pad={26}>
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "baseline" }}>
          <Tag texto="Dezembro" tamanho={20} />
          <div style={{ display: "flex", gap: 18, fontFamily: MONTSERRAT, fontWeight: 600, fontSize: 19, letterSpacing: 2 }}>
            <span style={{ color: ROSE_CLARO, opacity: marque }}>● MARQUE ANTES</span>
            <span style={{ color: "rgba(255,255,255,0.6)", opacity: surge(s, t.recesso, 0.5) }}>▨ RECESSO</span>
          </div>
        </div>
        <div style={{ display: "grid", gridTemplateColumns: "repeat(7, 1fr)", gap: 8, marginTop: 16 }}>
          {celulas.map((d, i) => {
            const valido = d >= 1 && d <= 31;
            const rec = valido && d >= 21 ? surge(s, t.recesso + (d - 21) * 0.06, 0.4) : 0;
            const ant = valido && d >= 7 && d <= 18 ? surge(s, t.marque + (d - 7) * 0.05, 0.4) : 0;
            return (
              <div key={i} style={{ height: 36, borderRadius: 10, display: "flex", alignItems: "center", justifyContent: "center", fontFamily: MONTSERRAT, fontWeight: 600, fontSize: 19, color: valido ? `rgba(255,255,255,${0.85 - 0.45 * rec})` : "transparent", background: rec > 0 ? `repeating-linear-gradient(135deg, rgba(255,255,255,${0.16 * rec}) 0 6px, rgba(255,255,255,0) 6px 12px)` : ant > 0 ? `rgba(229,154,166,${0.38 * ant})` : "rgba(255,255,255,0.05)", border: ant > 0.5 ? `1.5px solid ${ROSE_CLARO}` : "1px solid rgba(255,255,255,0.08)", textDecoration: rec > 0.6 ? "line-through" : undefined }}>
                {valido ? d : ""}
              </div>
            );
          })}
        </div>
        <div style={{ display: "flex", gap: 14, marginTop: 14 }}>
          {(t.itens ?? []).map((it, i) => {
            const p = surge(s, it.em, 0.45);
            return (
              <span key={i} style={{ opacity: p, translate: `0px ${(1 - p) * 10}px`, padding: "8px 18px", borderRadius: 20, background: ROSE, fontFamily: MONTSERRAT, fontWeight: 600, fontSize: 21, letterSpacing: 1, color: "#FFFFFF", textTransform: "uppercase" }}>
                {it.texto}
              </span>
            );
          })}
        </div>
      </Vidro>
    </AbsoluteFill>
  );
};
