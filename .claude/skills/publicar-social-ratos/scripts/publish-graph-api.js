const fs = require("fs");
const path = require("path");
const { execSync } = require("child_process");

function parseArgs() {
  const args = process.argv.slice(2);
  const opts = { images: [], video: "", caption: "", dryRun: false };
  for (let i = 0; i < args.length; i++) {
    if (args[i] === "--images") opts.images = args[++i].split(",").map(s => s.trim());
    else if (args[i] === "--video") opts.video = args[++i];
    else if (args[i] === "--caption") opts.caption = args[++i];
    else if (args[i] === "--dry-run") opts.dryRun = true;
    else if (args[i] === "--conta") opts.conta = args[++i];
    // TK Filmes: legenda de arquivo (evita briga de aspas no terminal), colaborador e stories
    else if (args[i] === "--caption-file") opts.caption = fs.readFileSync(args[++i], "utf8").trim();
    else if (args[i] === "--colaboradores") opts.colaboradores = args[++i].split(",").map(s => s.trim().replace(/^@/, "")).filter(Boolean);
    else if (args[i] === "--story") opts.story = true;
    // TK Filmes (28/10/2026): capa do reels (jpg 9:16). Sem ela o Instagram usa um quadro do vídeo.
    else if (args[i] === "--cover") opts.cover = args[++i];
  }
  return opts;
}
const OPTS = parseArgs();

// TK Filmes: várias contas no mesmo .env. --conta <nome> lê INSTAGRAM_ACCESS_TOKEN_<NOME>
// e INSTAGRAM_USER_ID_<NOME>. Sem --conta, cai nas variáveis sem sufixo (se existirem).
const CONTA = (parseArgs().conta || "").toUpperCase().replace(/[^A-Z0-9]/g, "_");
const SUF = CONTA ? `_${CONTA}` : "";
const TOKEN = process.env[`INSTAGRAM_ACCESS_TOKEN${SUF}`];
const USER_ID = process.env[`INSTAGRAM_USER_ID${SUF}`];
const GRAPH = "https://graph.instagram.com/v21.0";

// --- Upload do arquivo pra um link público (pomf2.lain.la, depois catbox.moe, depois uguu.se) ---
// TK Filmes (22/10/2026): a rede do escritório derruba envios às vezes ("Connection was reset").
// Repete o upload até 8 vezes antes de desistir.
function uploadFile(filePath) {
  let ultimo;
  for (let t = 1; t <= 8; t++) {
    try { return uploadFileUmaVez(filePath); }
    catch (e) { ultimo = e; console.log(`  upload falhou (tentativa ${t}/8), tentando de novo...`); execSync("ping -n 8 127.0.0.1 >NUL"); }
  }
  throw ultimo;
}
function uploadFileUmaVez(filePath) {
  const abs = path.resolve(filePath);
  if (!fs.existsSync(abs)) throw new Error(`Arquivo nao encontrado: ${abs}`);

  // TK Filmes (10/12/2026): desde 01/12 o catbox recusa ("Invalid uploader", HTTP 412) e o uguu não responde, e
  // toda publicação de dezembro falhou. O pomf2.lain.la devolve link direto (image/jpeg, video/mp4) e o Instagram
  // processou um reels de 44 MB por ele no teste (container FINISHED). tmpfiles.org NÃO serve: o link redireciona
  // pra uma página e o Instagram dá ERROR.
  try {
    const result = execSync(
      `curl -s --max-time 600 -F "files[]=@${abs}" "https://pomf2.lain.la/upload.php"`,
      { timeout: 620000 }
    ).toString().trim();
    const json = JSON.parse(result);
    if (json.success && json.files && json.files[0] && json.files[0].url) return json.files[0].url;
  } catch (e) { /* pomf2 falhou, tenta catbox */ }

  // Depois catbox
  try {
    const result = execSync(
      `curl -s --max-time 80 -F "reqtype=fileupload" -F "fileToUpload=@${abs}" "https://catbox.moe/user/api.php"`,
      { timeout: 90000 }  // TK Filmes (03/11/2026): catbox às vezes trava; desiste rápido e vai pro uguu
    ).toString().trim();
    if (result.startsWith("https://")) return result;
  } catch (e) { /* catbox falhou, tenta uguu */ }

  // Por último: uguu.se
  let result = "";
  try {
    result = execSync(
      `curl -s --max-time 120 -F "files[]=@${abs}" "https://uguu.se/upload"`,
      { timeout: 130000 }
    ).toString().trim();
    const json = JSON.parse(result);
    if (json.files && json.files[0] && json.files[0].url) return json.files[0].url;
  } catch (e) { /* parse falhou */ }
  throw new Error(`Upload falhou (pomf2 + catbox + uguu): ${result}`);
}

// --- Criar container de imagem (item de carrossel ou post unico) ---
async function createImageContainer(imageUrl, isCarouselItem = false) {
  const body = new URLSearchParams({
    image_url: imageUrl,
    access_token: TOKEN,
  });
  if (isCarouselItem) body.append("is_carousel_item", "true");
  const res = await fetch(`${GRAPH}/${USER_ID}/media`, { method: "POST", body });
  const json = await res.json();
  if (json.error) throw new Error(`Container: ${json.error.message}`);
  return json.id;
}

// --- Criar container de imagem unica com caption ---
async function createSingleImageContainer(imageUrl, caption) {
  const body = new URLSearchParams({
    image_url: imageUrl,
    caption,
    access_token: TOKEN,
  });
  if (OPTS.colaboradores && OPTS.colaboradores.length) body.append("collaborators", JSON.stringify(OPTS.colaboradores));
  const res = await fetch(`${GRAPH}/${USER_ID}/media`, { method: "POST", body });
  const json = await res.json();
  if (json.error) throw new Error(`Container: ${json.error.message}`);
  return json.id;
}

// --- Criar container de video (Reels) ---
async function createVideoContainer(videoUrl, caption, coverUrl) {
  const body = new URLSearchParams({
    media_type: "REELS",
    video_url: videoUrl,
    caption,
    access_token: TOKEN,
  });
  if (coverUrl) body.append("cover_url", coverUrl);
  if (OPTS.colaboradores && OPTS.colaboradores.length) body.append("collaborators", JSON.stringify(OPTS.colaboradores));
  const res = await fetch(`${GRAPH}/${USER_ID}/media`, { method: "POST", body });
  const json = await res.json();
  if (json.error) throw new Error(`Video container: ${json.error.message}`);
  return json.id;
}

// --- Criar container de carrossel ---
async function createCarousel(containerIds, caption) {
  const body = new URLSearchParams({
    media_type: "CAROUSEL",
    children: containerIds.join(","),
    caption,
    access_token: TOKEN,
  });
  if (OPTS.colaboradores && OPTS.colaboradores.length) body.append("collaborators", JSON.stringify(OPTS.colaboradores));
  const res = await fetch(`${GRAPH}/${USER_ID}/media`, { method: "POST", body });
  const json = await res.json();
  if (json.error) throw new Error(`Carousel: ${json.error.message}`);
  return json.id;
}

// --- Poll status do container ate FINISHED ---
async function pollStatus(containerId, timeoutMs = 60000) {
  const deadline = Date.now() + timeoutMs;
  while (Date.now() < deadline) {
    const res = await fetch(`${GRAPH}/${containerId}?fields=status_code&access_token=${TOKEN}`);
    const json = await res.json();
    if (json.status_code === "FINISHED") return;
    if (json.status_code === "ERROR") throw new Error(`Container ${containerId} com erro`);
    await new Promise(r => setTimeout(r, 3000));
  }
  throw new Error(`Timeout esperando container ${containerId}`);
}

// --- Publicar ---
async function publish(containerId) {
  const body = new URLSearchParams({ creation_id: containerId, access_token: TOKEN });
  const res = await fetch(`${GRAPH}/${USER_ID}/media_publish`, { method: "POST", body });
  const json = await res.json();
  if (json.error) throw new Error(`Publish: ${json.error.message}`);
  return json.id;
}

// --- Permalink ---
async function getPermalink(mediaId) {
  const res = await fetch(`${GRAPH}/${mediaId}?fields=permalink&access_token=${TOKEN}`);
  const json = await res.json();
  return json.permalink || "";
}

// =======================================================================

// --- TK Filmes (23/10/2026): arquivo no Drive do cliente + registro de cada publicação ---
// Regra da Talyta: todo vídeo/arte que vai pras redes vai pro Drive do cliente, organizado por mês,
// e entra no registro que alimenta os relatórios mensal e trimestral.
// o Google Drive monta como G: num PC e H: no outro (12/11/2026): usa a letra em que a pasta existir
const MEU_DRIVE = ["G", "H", "I"].map((l) => `${l}:/Meu Drive`).find((p) => fs.existsSync(p)) || "G:/Meu Drive";
const CLIENTES = {
  TAMARACHAGAS_PREV: { drive: `${MEU_DRIVE}/Tamara Chagas/CONTEÚDO`, registro: "clientes/tamara-chagas/relatorios/publicacoes.csv" },
  DRA_TAMARACHAGAS_: { drive: `${MEU_DRIVE}/Tamara Chagas/CONTEÚDO`, registro: "clientes/tamara-chagas/relatorios/publicacoes.csv" },
};
const MESES = ["JANEIRO","FEVEREIRO","MARÇO","ABRIL","MAIO","JUNHO","JULHO","AGOSTO","SETEMBRO","OUTUBRO","NOVEMBRO","DEZEMBRO"];
function registrarPublicacao(tipo, arquivos, mediaId, link) {
  const c = CLIENTES[CONTA]; if (!c) return;
  const agora = new Date(); const ano = agora.getFullYear(), m = agora.getMonth();
  const mm = String(m + 1).padStart(2, "0");
  const dia = `${ano}-${mm}-${String(agora.getDate()).padStart(2, "0")}`;
  const pasta = path.join(c.drive, `${ano}-${mm} ${MESES[m]}`, tipo);
  try {
    fs.mkdirSync(pasta, { recursive: true });
    arquivos.forEach((a, i) => {
      const nome = `${dia}_${CONTA.toLowerCase()}_${arquivos.length > 1 ? String(i + 1).padStart(2, "0") + "_" : ""}${path.basename(a)}`;
      fs.copyFileSync(path.resolve(a), path.join(pasta, nome));
    });
    console.log(`  arquivado no Drive: ${pasta}`);
  } catch (e) { console.log(`  (não consegui copiar pro Drive: ${e.message})`); }
  try {
    const reg = path.resolve(c.registro); fs.mkdirSync(path.dirname(reg), { recursive: true });
    if (!fs.existsSync(reg)) fs.writeFileSync(reg, "data_hora;conta;tipo;media_id;link;arquivos" + "\n");
    fs.appendFileSync(reg, `${agora.toISOString()};${CONTA};${tipo};${mediaId || ""};${link || ""};${arquivos.map(a => path.basename(a)).join("|")}` + "\n");
  } catch (e) { console.log(`  (não consegui registrar: ${e.message})`); }
}

async function main() {
  const opts = parseArgs();
  if (!TOKEN || !USER_ID) {
    console.error(`Faltam variaveis no .env (INSTAGRAM_ACCESS_TOKEN${SUF}, INSTAGRAM_USER_ID${SUF}). Use --conta <nome>.`);
    process.exit(1);
  }

  const isVideo = !!opts.video;
  const isCarousel = opts.images.length >= 2;
  const isSingleImage = opts.images.length === 1;

  if (!isVideo && !isCarousel && !isSingleImage) {
    console.error("Use --images (1 ou mais imagens) ou --video (um video)");
    process.exit(1);
  }

  if (isCarousel && opts.images.length > 10) {
    console.error("Instagram aceita no maximo 10 imagens por carrossel");
    process.exit(1);
  }

  if (opts.caption.length > 2200) {
    console.error("Legenda max 2200 caracteres");
    process.exit(1);
  }

  // --- VIDEO (Reels) ---
  if (isVideo) {
    console.log(`Fazendo upload do video pro catbox...`);
    const videoUrl = uploadFile(opts.video);
    console.log(`  OK: ${videoUrl}`);
    let coverUrl = "";
    if (opts.cover && !opts.story) {
      coverUrl = uploadFile(opts.cover);
      console.log(`  capa OK: ${path.basename(opts.cover)}`);
    }

    if (opts.dryRun) {
      console.log(`\nDRY RUN — video pronto mas nao publicado`);
      return;
    }

    // TK Filmes: --story com --video publica story em vídeo (até 60s)
    if (opts.story) {
      const body = new URLSearchParams({ video_url: videoUrl, media_type: "STORIES", access_token: TOKEN });
      const res = await fetch(`${GRAPH}/${USER_ID}/media`, { method: "POST", body });
      const json = await res.json();
      if (json.error) throw new Error(`Story video container: ${json.error.message}`);
      await pollStatus(json.id, 180000);
      let mediaId;
      for (let t = 1; t <= 6; t++) {
        await new Promise(r => setTimeout(r, 5000));
        try { mediaId = await publish(json.id); break; }
        catch (e) { if (t === 6 || !/not available/i.test(e.message)) throw e; }
      }
      console.log(`\nStory em video publicado! (media ${mediaId})`);
      registrarPublicacao("STORIES", [opts.video], mediaId, "");
      return;
    }

    console.log(`\nCriando container de video...`);
    let containerId;
    try { containerId = await createVideoContainer(videoUrl, opts.caption, coverUrl); }
    catch (e) {
      if (!coverUrl) throw e;
      console.log(`  a capa foi recusada (${e.message}); sigo sem capa`);
      containerId = await createVideoContainer(videoUrl, opts.caption, "");
    }
    console.log(`  Container: ${containerId}`);

    console.log(`Aguardando processamento (pode levar alguns minutos)...`);
    // TK Filmes (06/11/2026): reels de 2 min 30 s passa dos 3 min de processamento; espera até 10 min
    await pollStatus(containerId, 600000);

    console.log(`Publicando...`);
    const mediaId = await publish(containerId);
    const link = await getPermalink(mediaId);
    console.log(`\nPublicado como Reels!`);
    if (link) console.log(`Link: ${link}`);
    registrarPublicacao("REELS", [opts.video], mediaId, link);
    return;
  }

  // --- STORY (imagem 1080x1920) ---
  if (opts.story && isSingleImage) {
    console.log(`Fazendo upload do story...`);
    const imageUrl = uploadFile(opts.images[0]);
    if (opts.dryRun) { console.log(`\nDRY RUN — story pronto mas nao publicado`); return; }
    const body = new URLSearchParams({ image_url: imageUrl, media_type: "STORIES", access_token: TOKEN });
    const res = await fetch(`${GRAPH}/${USER_ID}/media`, { method: "POST", body });
    const json = await res.json();
    if (json.error) throw new Error(`Story container: ${json.error.message}`);
    await pollStatus(json.id);
    // story às vezes diz FINISHED antes de liberar a publicação ("Media ID is not available")
    let mediaId;
    for (let t = 1; t <= 6; t++) {
      await new Promise(r => setTimeout(r, 5000));
      try { mediaId = await publish(json.id); break; }
      catch (e) { if (t === 6 || !/not available/i.test(e.message)) throw e; }
    }
    console.log(`\nStory publicado! (media ${mediaId})`);
    registrarPublicacao("STORIES", [opts.images[0]], mediaId, "");
    return;
  }

  // --- IMAGEM UNICA ---
  if (isSingleImage) {
    console.log(`Fazendo upload da imagem pro catbox...`);
    const imageUrl = uploadFile(opts.images[0]);
    console.log(`  OK: ${path.basename(opts.images[0])}`);

    if (opts.dryRun) {
      console.log(`\nDRY RUN — imagem pronta mas nao publicada`);
      return;
    }

    console.log(`\nCriando container...`);
    const containerId = await createSingleImageContainer(imageUrl, opts.caption);
    await pollStatus(containerId);

    console.log(`Publicando...`);
    const mediaId = await publish(containerId);
    const link = await getPermalink(mediaId);
    console.log(`\nPublicado!`);
    if (link) console.log(`Link: ${link}`);
    registrarPublicacao("FEED", [opts.images[0]], mediaId, link);
    return;
  }

  // --- CARROSSEL (2-10 imagens) ---
  console.log(`Fazendo upload de ${opts.images.length} imagens pro catbox...`);
  const imageUrls = [];
  for (const img of opts.images) {
    const url = uploadFile(img);
    console.log(`  OK: ${path.basename(img)}`);
    imageUrls.push(url);
  }

  if (opts.dryRun) {
    console.log(`\nDRY RUN — ${opts.images.length} imagens prontas mas nao publicadas`);
    return;
  }

  console.log(`\nCriando containers no Instagram...`);
  const containerIds = [];
  for (const url of imageUrls) {
    const id = await createImageContainer(url, true);
    await pollStatus(id);
    console.log(`  OK: ${id}`);
    containerIds.push(id);
  }

  console.log(`\nMontando carrossel...`);
  const carouselId = await createCarousel(containerIds, opts.caption);
  await pollStatus(carouselId);

  console.log(`\nPublicando...`);
  const mediaId = await publish(carouselId);
  const link = await getPermalink(mediaId);
  console.log(`\nPublicado!`);
  if (link) console.log(`Link: ${link}`);
  registrarPublicacao("FEED", opts.images, mediaId, link);
}

main().catch(e => { console.error(e.message); process.exit(1); });
