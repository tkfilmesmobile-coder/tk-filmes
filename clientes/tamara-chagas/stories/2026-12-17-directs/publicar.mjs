// publica os stories em ordem no @tamarachagas_prev pela Post for Me; não repete o que já saiu (publicado.json); para na 1ª falha
import fs from "fs"; import { execFileSync } from "child_process"; import path from "path"; import { fileURLToPath } from "url";
const D = path.dirname(fileURLToPath(import.meta.url)), R = path.resolve(D, "../../../.."), S = path.join(R, ".claude/skills/publicar-social-ratos/scripts/publish-postforme.js");
const L = JSON.parse(fs.readFileSync(path.join(D, "legendas.json"), "utf8"));
const J = path.join(D, "publicado.json"), feito = fs.existsSync(J) ? JSON.parse(fs.readFileSync(J)) : {};
const k = process.env.POSTFORME_API_KEY.trim(), g = (p) => fetch("https://api.postforme.dev/v1/" + p, { headers: { Authorization: "Bearer " + k } }).then((r) => r.json());
for (const f of fs.readdirSync(D).filter((x) => /^\d\d[a-z]?-.*\.jpg$/.test(x)).sort()) {
  if (feito[f]) { console.log(f, "já criado", feito[f].post); if (!feito[f].ok) process.exit(1); continue; }
  const out = execFileSync(process.execPath, [S, "--platform", "instagram", "--conta", "tamarachagas_prev", "--images", path.join(D, f), "--placement", "stories", "--caption", L[f]], { encoding: "utf8", env: process.env });
  const id = out.match(/Post criado: (\S+)/)[1]; feito[f] = { post: id, ok: false }; fs.writeFileSync(J, JSON.stringify(feito, null, 1));
  let r; for (let t = 0; t < 30; t++) { r = ((await g("social-post-results?post_id=" + id)).data || [])[0]; if (r) break; await new Promise((x) => setTimeout(x, 4000)); }
  feito[f] = { post: id, ok: !!r?.success, media: r?.platform_data?.id, quando: new Date().toISOString() }; fs.writeFileSync(J, JSON.stringify(feito, null, 1));
  console.log(f, r ? (r.success ? "ok " + r.platform_data?.id : "FALHOU " + JSON.stringify(r.error).slice(0, 300)) : "sem resultado ainda");
  if (!r?.success) process.exit(1);
}
