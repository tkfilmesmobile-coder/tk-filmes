#!/usr/bin/env node
/**
 * Remaneja a grade da TK (Instagram + TikTok) pra entrada dos 10 vlogs (aprovado pela Talyta em 22/11/2026).
 * Só muda a data (PUT com o post inteiro, igual ao reagendar-postforme.js). Nunca imprime tokens.
 * uso (raiz do sistema): node --env-file=.env tk-filmes/posts/2026-11/agenda/remanejar-vlogs.js [--dry-run]
 */
const fs = require("fs");
const path = require("path");
const API = "https://api.postforme.dev";
const KEY = (process.env.POSTFORME_API_KEY || "").trim();
const DRY = process.argv.includes("--dry-run");
const AG = path.join("tk-filmes", "posts", "2026-11", "agenda");
const h = { Authorization: `Bearer ${KEY}`, "Content-Type": "application/json" };
const dormir = (s) => new Promise((r) => setTimeout(r, s * 1000));

const tt = Object.fromEntries(fs.readFileSync(path.join(AG, "tiktok-agendados.jsonl"), "utf8").split("\n").filter(Boolean).map((l) => JSON.parse(l)).map((x) => [x.chave, x.id]));
const ref = {};
for (const l of fs.readFileSync(path.join(AG, "agendados-referencias.jsonl"), "utf8").split("\n").filter(Boolean)) { const x = JSON.parse(l); (ref[x.slug] ??= {})[x.rede] = x.id; }

// [nome, [ids IG/TT], data nova, hora]
const M = [
  ["tweet não sei falar", ["sp_8doUlovTrYaxiPSMSe7S", tt["11-26-tweet-nao-sei-falar"]], "2026-11-25", "12:00"],
  ["reel Barulho", ["sp_N0h8iW7t8Qoj0JtPbglQv", tt["11-23-reels-barulho"]], "2026-11-26", "14:00"],
  ["post Barulho", ["sp_uEwvyzZG7UhTDPD0gUfe", tt["11-24-post-barulho"]], "2026-11-27", "12:00"],
  ["Bastidor Anna pós", ["sp_u16X5pPgpOGJton9sOEz", tt["11-25-bastidor-anna-pos"]], "2026-11-30", "14:00"],
  ["conversa bombar", ["sp_hDqCfUHPez3Oc5Gx9AQzG", tt["11-27-conversa-bombar"]], "2026-12-01", "12:00"],
  ["frase boleto", ["sp_hTX6wHEESITR9T9S6bE4", tt["11-30-frase-boleto"]], "2026-12-03", "12:00"],
  ["conversa sarado", ["sp_o21G1UqD5r9ss9vTUukxb", tt["12-01-conversa-sarado"]], "2026-12-05", "12:00"],
  ["frase um pra cem", [ref["frase-um-pra-cem"].instagram, ref["frase-um-pra-cem"].tiktok], "2026-12-07", "12:00"],
  ["carrossel repetição", [ref["carrossel-repeticao"].instagram, ref["carrossel-repeticao"].tiktok], "2026-12-09", "12:00"],
  ["tweet coragem", [ref["tweet-coragem"].instagram, ref["tweet-coragem"].tiktok], "2026-12-11", "12:00"],
  ["frase dia bom", [ref["frase-dia-bom"].instagram, ref["frase-dia-bom"].tiktok], "2026-12-13", "12:00"],
  ["tweet malabarista", [ref["tweet-malabarista"].instagram, ref["tweet-malabarista"].tiktok], "2026-12-15", "12:00"],
  ["carrossel custa sozinho", [ref["carrossel-custa-sozinho"].instagram, ref["carrossel-custa-sozinho"].tiktok], "2026-12-16", "12:00"],
  ["tweet grama", [ref["tweet-grama-do-vizinho"].instagram, ref["tweet-grama-do-vizinho"].tiktok], "2026-12-17", "12:00"],
  ["tweet lembrado", [ref["tweet-lembrado"].instagram, ref["tweet-lembrado"].tiktok], "2026-12-18", "12:00"],
  ["frase talento", [ref["frase-talento-parado"].instagram, ref["frase-talento-parado"].tiktok], "2026-12-19", "12:00"],
  ["tweet regra", [ref["tweet-regra-aparecer"].instagram, ref["tweet-regra-aparecer"].tiktok], "2026-12-20", "12:00"],
  ["tweet videozinho", [ref["tweet-videozinho"].instagram, ref["tweet-videozinho"].tiktok], "2026-12-21", "12:00"],
  ["frase só postar", [ref["frase-so-postar"].instagram, ref["frase-so-postar"].tiktok], "2026-12-22", "12:00"],
  ["conversa viral", ["sp_e3heFboyPyFw6gFiAUif", "sp_wKvIo3cgKdsd7gv5k2h7"], "2026-12-23", "12:00"],
];

async function api(ep, opt = {}) {
  for (let t = 1; t <= 5; t++) {
    const r = await fetch(API + ep, { ...opt, headers: h });
    const txt = await r.text();
    if (r.status === 429) { await dormir(60); continue; }
    if (!r.ok) throw new Error(`API ${r.status} em ${ep}: ${txt.slice(0, 200)}`);
    return txt ? JSON.parse(txt) : {};
  }
  throw new Error(`429 repetido em ${ep}`);
}

(async () => {
  for (const [nome, ids, dia, hora] of M) {
    const quando = new Date(`${dia}T${hora}:00-03:00`).toISOString();
    for (const id of ids) {
      if (!id) { console.log(`!! ${nome}: id faltando`); continue; }
      const p = await api(`/v1/social-posts/${id}`);
      const rede = (p.social_accounts || []).map((s) => s.platform).join();
      if (p.status !== "scheduled") { console.log(`!! ${nome} ${rede}: status ${p.status}, não mexi`); continue; }
      if (DRY) { console.log(`DRY ${nome} ${rede}: ${p.scheduled_at} -> ${quando}`); continue; }
      const corpo = {
        caption: p.caption, social_accounts: (p.social_accounts || []).map((s) => s.id),
        media: (p.media || []).sort((a, b) => (a.index ?? 0) - (b.index ?? 0)).map((m) => ({ url: m.url, ...(m.thumbnail_url ? { thumbnail_url: m.thumbnail_url } : {}) })),
        platform_configurations: p.platform_configurations || {}, ...(p.account_configurations ? { account_configurations: p.account_configurations } : {}),
        scheduled_at: quando,
      };
      const n = await api(`/v1/social-posts/${id}`, { method: "PUT", body: JSON.stringify(corpo) });
      console.log(`ok ${nome} ${rede}: -> ${n.scheduled_at}`);
      await dormir(2);
    }
  }
})().catch((e) => { console.error(`Erro: ${e.message}`); process.exit(1); });
