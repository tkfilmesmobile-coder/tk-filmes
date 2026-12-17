# Monta a mídia do portfólio a partir do catálogo (catalogar.py) e da revisão (revisao.json).
# Uso: python montar.py            (só converte o que ainda não foi convertido)
# Saída em midia/ (fica no PC, fora do git):
#   v/<id>.mp4  trecho de 4 s em loop, mudo, 360x640 (as telas do corredor)
#   v/<id>.jpg  capa do trecho (a tela antes do vídeo tocar)
#   s/<id>.mp4  o vídeo com som, 480x854 (abre ao tocar na tela)
#   a/<id>.jpg  a arte, até 720 px
#   mosaico.mp4 / mosaico.jpg  o paredão de miniaturas da entrada
#   acervo.json o que o site lê: nichos, itens e a ordem de cada corredor
# Nada aqui publica: o publicar.py (tk-filmes/bio) copia midia/ pro pacote do site.
import json
import pathlib
import random
import re
import subprocess
import sys
import unicodedata

AQUI = pathlib.Path(__file__).resolve().parent
DRIVE = pathlib.Path(r"H:\Meu Drive")
MIDIA = AQUI / "midia"
FFMPEG = pathlib.Path.home() / "AppData/Local/Programs/Edvid/ffmpeg.exe"
MAX_SOM = 90          # segundos: vídeo mais longo que isso abre cortado, com fade no fim
GERAL_MAX = 48        # o corredor geral é uma seleção; os de nicho e o de artes levam tudo (pedido de 16/12)

# nicho da revisão -> (slug, nome no site, descrição da porta). O conteúdo da própria TK aparece como "Marca pessoal".
NICHOS = {
    "Casamento e eventos": ("casamento-e-eventos", "Casamento e eventos", "Cerimônia, festa e decoração contadas como filme."),
    "Gastronomia": ("gastronomia", "Gastronomia", "Comida que dá vontade pela tela: chapa, cardápio e bastidor de cozinha."),
    "Saúde": ("saude", "Saúde", "Clínicas e consultórios com autoridade e acolhimento."),
    "Beleza e estética": ("beleza-e-estetica", "Beleza e estética", "Procedimento, produto e rotina de quem cuida da imagem."),
    "Fitness": ("fitness", "Fitness", "Treino, aula e a energia de academia."),
    "Advocacia": ("advocacia", "Advocacia", "Direito explicado de um jeito que o cliente entende."),
    "Varejo e moda": ("varejo-e-moda", "Varejo e moda", "Oferta, data comemorativa e vitrine."),
    "Conteúdo da TK": ("marca-pessoal", "Marca pessoal", "Quem é a cara do próprio negócio: opinião, rotina e bastidor."),
}


def rodar(args, timeout=1800):
    r = subprocess.run([str(FFMPEG), "-v", "error", "-y", *map(str, args)], capture_output=True, text=True, timeout=timeout)
    if r.returncode:
        raise RuntimeError(r.stderr.strip()[-300:])


def pronto(p):  # arquivo vazio é sobra de conversão que falhou
    return p.exists() and p.stat().st_size > 0


def itens_aprovados():
    cat = json.loads((AQUI / "catalogo.json").read_text(encoding="utf-8"))
    rev = {r["id"]: r for r in json.loads((AQUI / "revisao.json").read_text(encoding="utf-8"))}
    saida = []
    for i, x in cat.items():
        r = rev.get(i)
        if not r or not r.get("entra") or r.get("duplicata_de") or x.get("erro"):
            continue
        if r.get("pessoas") in ("paciente", "criança"):
            continue
        nicho = r["nicho_ok"] if isinstance(r.get("nicho_ok"), str) else x["nicho"]
        if nicho not in NICHOS:
            continue
        it = {"id": i, "t": "v" if x["tipo"] == "video" else "a", "nicho": NICHOS[nicho][0], "desc": r.get("descricao", "").strip(),
              "dest": int(r.get("destaque", 1) or 1), "_cam": x["caminho"]}
        if it["t"] == "v":
            if x.get("duracao", 0) < 3:
                continue
            it["estilo"] = r.get("estilo", "")
        else:
            it["estilo"] = {"capa de carrossel": "Carrossel", "slide de carrossel": "Carrossel", "post único": "Post",
                            "story": "Story", "destaque/capa de perfil": "Capa de destaque"}.get(r.get("tipo", ""), "Arte")
            it["grupo"] = r.get("grupo") or i
            it["capa"] = r.get("tipo") != "slide de carrossel"
        saida.append((it, x))
    return saida


def converter_video(it, x):
    src, dur = DRIVE / x["caminho"], x["duracao"]
    clip, capa, som = MIDIA / "v" / f"{it['id']}.mp4", MIDIA / "v" / f"{it['id']}.jpg", MIDIA / "s" / f"{it['id']}.mp4"
    ini = max(0.0, min(dur * 0.22, dur - 4.2))  # foge da abertura (título, logo) e pega a imagem
    quadro9x16 = "scale=360:640:force_original_aspect_ratio=increase,crop=360:640,setsar=1"
    if not pronto(clip):
        rodar(["-ss", f"{ini:.2f}", "-t", "4", "-i", src, "-vf", f"{quadro9x16},fps=30,format=yuv420p", "-an", "-map_metadata", "-1",
               "-c:v", "libx264", "-crf", "30", "-preset", "slow", "-movflags", "+faststart", clip])
    if not pronto(capa):
        rodar(["-i", clip, "-frames:v", "1", "-q:v", "6", capa])
    if not pronto(som):
        corte = min(dur, MAX_SOM)
        fade = f",fade=t=out:st={corte - 1.2:.2f}:d=1.2" if dur > MAX_SOM else ""
        afade = ["-af", f"afade=t=out:st={corte - 1.2:.2f}:d=1.2"] if dur > MAX_SOM else []
        wide = x.get("w", 0) > x.get("h", 0)
        esc = "scale=854:480:force_original_aspect_ratio=decrease:force_divisible_by=2" if wide else "scale=480:854:force_original_aspect_ratio=decrease:force_divisible_by=2"
        rodar(["-i", src, "-t", f"{corte:.2f}", "-vf", f"{esc},setsar=1,format=yuv420p{fade}", *afade, "-map_metadata", "-1",
               "-c:v", "libx264", "-crf", "28", "-maxrate", "1000k", "-bufsize", "2000k", "-preset", "medium",
               "-c:a", "aac", "-b:a", "80k", "-ac", "2", "-movflags", "+faststart", som])


def converter_arte(it, x):
    dst, mini = MIDIA / "a" / f"{it['id']}.jpg", MIDIA / "a" / f"{it['id']}-t.jpg"
    if not pronto(dst):
        rodar(["-i", DRIVE / x["caminho"], "-vf", "scale='min(720,iw)':-2", "-frames:v", "1", "-q:v", "4", dst])
    if not pronto(mini):  # a tela do corredor usa a pequena; a grande só abre no toque
        rodar(["-i", dst, "-vf", "scale=360:-2", "-frames:v", "1", "-q:v", "5", mini])
    w, h = x.get("w") or 1080, x.get("h") or 1350
    it["r"] = round(w / h, 3)


def intercalar(videos, artes, a_cada=3):
    """vídeo, vídeo, arte, vídeo, vídeo, arte... (as artes misturadas no meio)"""
    out, ia = [], 0
    for k, v in enumerate(videos, 1):
        out.append(v)
        if k % (a_cada - 1) == 0 and ia < len(artes):
            out.append(artes[ia]); ia += 1
    return out + artes[ia:]


def rodizio(grupos):
    """um de cada nicho por vez, pra variedade"""
    out, filas = [], [list(g) for g in grupos if g]
    while filas:
        for f in list(filas):
            out.append(f.pop(0))
            if not f:
                filas.remove(f)
    return out


def corredores(itens):
    rnd = random.Random(16122026)
    ordem = lambda L: sorted(L, key=lambda i: (-i["dest"], rnd.random()))
    vids = [i for i in itens if i["t"] == "v"]
    # artes: uma tela por carrossel (a capa, com os slides dentro, em "sl") + posts únicos
    grupos = {}
    for i in sorted((i for i in itens if i["t"] == "a"), key=lambda i: i["_cam"]):
        grupos.setdefault((i["nicho"], i["grupo"]), []).append(i)
    artes = []
    for g in grupos.values():
        capa = next((i for i in g if i["capa"]), g[0])
        if len(g) > 1 and any(not i["capa"] for i in g):
            capa["sl"] = [i["id"] for i in [capa] + [i for i in g if i is not capa]]
            capa["estilo"] = "Carrossel"
        artes.append(capa)
    slugs = [s for s, *_ in NICHOS.values()]
    cor = {}
    for s in slugs:
        v, a = ordem([i for i in vids if i["nicho"] == s]), ordem([i for i in artes if i["nicho"] == s])
        if v or a:
            cor[s] = [i["id"] for i in intercalar(v, a)]
    bons_v = rodizio([ordem([i for i in vids if i["nicho"] == s and i["dest"] >= 2]) for s in slugs])
    bons_a = rodizio([ordem([i for i in artes if i["nicho"] == s and i["dest"] >= 2]) for s in slugs])
    nv = round(GERAL_MAX * 2 / 3)
    cor["geral"] = [i["id"] for i in intercalar(bons_v[:nv], bons_a[:GERAL_MAX - nv])]
    cor["artes"] = [i["id"] for i in rodizio([ordem([i for i in artes if i["nicho"] == s]) for s in slugs])]
    return cor


def mosaico(itens, col=10, lin=6, cw=144, ch=256, dur=10):
    """o paredão: col x lin trechos tocando juntos, cada um começando num ponto, com a emenda do loop disfarçada"""
    dst = MIDIA / "mosaico.mp4"
    vids = sorted((i for i in itens if i["t"] == "v"), key=lambda i: (-i["dest"], i["id"]))
    escolha = rodizio([[i for i in vids if i["nicho"] == s] for s, *_ in NICHOS.values()])[:col * lin]
    random.Random(7).shuffle(escolha)
    if len(escolha) < col * lin:
        escolha = (escolha * (col * lin // max(1, len(escolha)) + 1))[:col * lin]
    entradas, filtros = [], []
    for k, it in enumerate(escolha):
        entradas += ["-stream_loop", "-1", "-ss", f"{(k * 0.37) % 4:.2f}", "-t", str(dur + 1), "-i", MIDIA / "v" / f"{it['id']}.mp4"]
        filtros.append(f"[{k}:v]scale={cw}:{ch},setsar=1,fps=30,setpts=PTS-STARTPTS[c{k}]")
    lay = "|".join(f"{(k % col) * cw}_{(k // col) * ch}" for k in range(col * lin))
    filtros.append("".join(f"[c{k}]" for k in range(col * lin)) + f"xstack=inputs={col * lin}:layout={lay}:fill=black,split=3[m1][m2][m3]")
    filtros.append(f"[m1]trim=1:{dur},setpts=PTS-STARTPTS[a]")
    filtros.append(f"[m2]trim={dur}:{dur + 1},setpts=PTS-STARTPTS[b]")
    filtros.append("[m3]trim=0:1,setpts=PTS-STARTPTS[c]")
    filtros.append("[b][c]xfade=transition=fade:duration=1:offset=0[e]")
    filtros.append("[a][e]concat=n=2:v=1:a=0,format=yuv420p[o]")
    rodar([*entradas, "-filter_complex", ";".join(filtros), "-map", "[o]", "-an", "-c:v", "libx264", "-crf", "31", "-preset", "slow",
           "-movflags", "+faststart", dst], timeout=3600)
    rodar(["-i", dst, "-frames:v", "1", "-q:v", "5", MIDIA / "mosaico.jpg"])


def main():
    for d in ("v", "s", "a"):
        (MIDIA / d).mkdir(parents=True, exist_ok=True)
    pares = itens_aprovados()
    print(f"{len(pares)} aprovados ({sum(i['t'] == 'v' for i, _ in pares)} vídeos)", flush=True)
    feitos, falhas = [], []
    for n, (it, x) in enumerate(pares, 1):
        try:
            (converter_video if it["t"] == "v" else converter_arte)(it, x)
            feitos.append(it)
        except Exception as e:
            falhas.append((it["id"], str(e)[:160]))
        if n % 20 == 0:
            print(f"{n}/{len(pares)}", flush=True)
    for f in falhas:
        print("FALHOU", *f, flush=True)
    cor = corredores(feitos)
    usados = {i for L in cor.values() for i in L}
    itens = {i["id"]: {k: v for k, v in i.items() if k in ("t", "nicho", "estilo", "desc", "r", "sl")} for i in feitos if i["id"] in usados}
    nichos = [{"slug": s, "nome": nome, "desc": d, "n": len(cor[s])} for s, nome, d in NICHOS.values() if s in cor]
    total = len({i["id"] for i in feitos})
    (MIDIA / "acervo.json").write_text(json.dumps({"total": total, "nichos": nichos, "itens": itens, "corredores": cor},
                                                  ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    if "--sem-mosaico" not in sys.argv:
        mosaico(feitos)
    print("corredores:", {k: len(v) for k, v in cor.items()}, "| itens no site:", len(itens), flush=True)


if __name__ == "__main__":
    main()
