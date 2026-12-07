#!/usr/bin/env node
/**
 * Agenda os 10 vlogs da TK (aprovados em 22/11/2026) no Instagram (reels) e no TikTok, às 14h.
 * Cada vídeo sobe uma vez só; o mesmo endereço vai pros dois posts. Legenda: tk-filmes/posts/2026-11/vlogs/legendas.md.
 * Retoma de onde parou (agendados-vlogs.jsonl). Nunca imprime tokens.
 * uso (raiz do sistema): node --env-file=.env tk-filmes/posts/2026-11/agenda/agendar-vlogs.js [--dry-run]
 */
const fs = require("fs");
const path = require("path");
const API = "https://api.postforme.dev";
const KEY = (process.env.POSTFORME_API_KEY || "").trim();
const DRY = process.argv.includes("--dry-run");
const AG = path.join("tk-filmes", "posts", "2026-11", "agenda");
const LOG = path.join(AG, "agendados-vlogs.jsonl");
const OUT = path.join("tk-filmes", "videos", "remotion", "out", "vlogs");
const CONTA = { instagram: "spc_3o1UyIWZkCpXMV3jwRS41", tiktok: "spc_dzTk21vgIiyZyAYUjTDbg" };
const h = { Authorization: `Bearer ${KEY}`, "Content-Type": "application/json" };
const dormir = (s) => new Promise((r) => setTimeout(r, s * 1000));

const GRADE = [["2068", "2026-11-23"], ["2078", "2026-11-24"], ["2069", "2026-11-28"], ["2076", "2026-12-02"], ["2075", "2026-12-04"],
  ["2072", "2026-12-06"], ["2077", "2026-12-08"], ["2071", "2026-12-10"], ["2070", "2026-12-12"], ["2074", "2026-12-14"]];

const leg = {};
for (const b of fs.readFileSync(path.join("tk-filmes", "posts", "2026-11", "vlogs", "legendas.md"), "utf8").replace(/\r\n/g, "\n").split(/\n---\n/)) {
  const m = b.match(/^## (\d{4}) [^\n]*\n([\s\S]*)$/m);
  if (m) leg[m[1]] = m[2].trim();
}
async function api(ep, opt = {}) {
  for (let t = 1; t <= 5; t++) {
    const r = await fetch(API + ep, { ...opt, headers: h });
    const txt = await r.text();
    if (r.status === 429) { console.log("  429, esperando 90 s..."); await dormir(90); continue; }
    if (!r.ok) throw new Error(`API ${r.status} em ${ep}: ${txt.slice(0, 200)}`);
    return txt ? JSON.parse(txt) : {};
  }
  throw new Error(`429 repetido em ${ep}`);
}
(async () => {
  const feitos = new Set(fs.existsSync(LOG) ? fs.readFileSync(LOG, "utf8").split("\n").filter(Boolean).map((l) => { const x = JSON.parse(l); return `${x.vlog}|${x.rede}`; }) : []);
  let criados = 0;
  for (const [n, dia] of GRADE) {
    const cap = leg[n];
    if (!cap) throw new Error(`legenda do ${n} não achada`);
    if (cap.length > 2200) throw new Error(`legenda do ${n} longa demais`);
    const arq = path.join(OUT, `final-${n}.mp4`);
    if (!fs.existsSync(arq)) throw new Error(`vídeo não achado: ${arq}`);
    const quando = new Date(`${dia}T14:00:00-03:00`).toISOString();
    const falta = ["instagram", "tiktok"].filter((r) => !feitos.has(`${n}|${r}`));
    if (!falta.length) { console.log(`= ${n} já agendado`); continue; }
    if (DRY) { console.log(`DRY ${n} ${dia} 14h · ${falta.join("+")} · ${(fs.statSync(arq).size / 1048576).toFixed(0)} MB · "${cap.split("\n")[0].slice(0, 50)}"`); continue; }
    if (criados > 0) await dormir(75);
    const { upload_url, media_url } = await api("/v1/media/create-upload-url", { method: "POST", body: "{}" });
    const up = await fetch(upload_url, { method: "PUT", headers: { "Content-Type": "video/mp4" }, body: fs.readFileSync(arq) });
    if (!up.ok) throw new Error(`upload do ${n} falhou ${up.status}`);
    console.log(`  subiu ${n} (${(fs.statSync(arq).size / 1048576).toFixed(0)} MB)`);
    for (const rede of falta) {
      const corpo = { caption: cap, social_accounts: [CONTA[rede]], media: [{ url: media_url }], scheduled_at: quando,
        platform_configurations: rede === "instagram" ? { instagram: { placement: "reels" } } : { tiktok: { privacy_status: "public" } } };
      const p = await api("/v1/social-posts", { method: "POST", body: JSON.stringify(corpo) });
      fs.appendFileSync(LOG, JSON.stringify({ vlog: n, rede, id: p.id, quando }) + "\n");
      console.log(`ok ${p.id} · ${n} · ${rede} · ${dia} 14h`);
      criados++;
      await dormir(20);
    }
  }
  console.log(`fim: ${criados} criados`);
})().catch((e) => { console.error(`Erro: ${e.message}`); process.exit(1); });
