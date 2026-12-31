"""Vídeos de fim de ano da equipe da Tamara (lote do Drive de 21/12/2026), no formato das 3 inspirações (inspiracoes.md):
  A · "Se você pudesse definir 2026 em uma palavra"   B · "Pelo que você é grato este ano?"   C · "Para 2027, eu desejo..."
Gravado na horizontal → sai na HORIZONTAL (1920x1080), regra da Talyta de 21/12. Brutos SDR (bt709), sem rotação.
Curadoria (AGENTS.md): só fala aprovada; cortes no silêncio (volume em fatias de 50 ms, conferido à mão em analise/medium);
sem emenda dentro da frase; cada trecho cortado é re-transcrito com o whisper medium (conferencia.txt) pra legenda e checagem.
Fora: 3089 "dona Rosemary" (cliente), 3097 "captar novos clientes" (OAB). Talyta (21/12): "faltou pessoas" → todo
mundo entrevistado aparece nos 3 vídeos. Uso: python montar.py [A|B|C ...]"""
import json, os, pathlib, subprocess, sys, difflib, re, unicodedata
import numpy as np, imageio_ffmpeg
from PIL import Image, ImageFilter
from playwright.sync_api import sync_playwright

FF = imageio_ffmpeg.get_ffmpeg_exe(); AQUI = pathlib.Path(__file__).parent; Q = AQUI / "_q" / "mont"; Q.mkdir(parents=True, exist_ok=True)
D = pathlib.Path("G:/Meu Drive/Tamara Chagas"); MARCA = AQUI.parent.parent / "marca"
MUSICA = MARCA / "audio" / "piano-02-modern-atlasaudio.mp3"; LOGO = MARCA / "logo-escuro-recortado.png"
W, H = 1920, 1080
REFAZ = set(filter(None, os.environ.get("REFAZ", "").split(",")))  # ex.: REFAZ=A05,C08 refaz só esses trechos

# (arquivo, início, fim, texto exato da fala). Tempos = silêncio antes da 1ª e depois da última palavra.
V = {
 "A": dict(nome="2026-em-uma-palavra", abre="Se você pudesse definir<br><i>2026</i> em uma palavra?", fecha="", clips=[
   ("3083", 3.60, 4.65, "Conquistas."), ("3086", 4.05, 5.25, "Renovação."), ("3093", 5.62, 6.70, "Gratidão."),
   ("3091", 7.35, 8.60, "Aprendizado."), ("3088", 11.74, 12.75, "Gratidão."), ("3097", 8.25, 10.55, "Um ano de metamorfose."), ("3089", 10.38, 11.50, "Gratidão."), ("3084", 21.75, 22.65, "Gratidão."),
   ("3105", 61.15, 62.50, "Abençoado.")]),
 "B": dict(nome="pelo-que-sou-grato", abre="Pelo <i>que</i> você<br>é grato este ano?", fecha="", clips=[
   ("3083", 11.95, 19.10, "Pelas oportunidades, né? Estou aqui no meu primeiro emprego, então essa oportunidade transformou o meu ano."),
   ("3087", 10.70, 17.65, "Eu acredito que em 2026 foi um ano de muito crescimento profissional, de conhecimento de novas áreas."),
   ("3093", 13.50, 20.40, "Primeiramente, grata por sentir a presença de Deus na minha vida, sempre."),
   ("3089", 20.30, 29.35, "Bom, eu sou grato por todas as oportunidades que tive aqui no escritório, poder conhecer uma nova profissão."),
   ("3091", 15.95, 24.35, "Acho que eu fui grata pelo meu crescimento pessoal, grata por momentos que eu vivi com a minha família."),
   ("3088", 33.05, 37.75, "Eu sou muito grata por todo o aprendizado que eu tive em 2026, pelas conquistas."),
   ("3097", 37.30, 49.60, "Eu sou primeiramente grato pela minha própria existência em si, grato pelas pessoas as quais eu conheci, grato pela família, grato pelo trabalho."),
   ("3084", 213.62, 219.60, "Pelas oportunidades. Inclusive hoje eu completei um ano no escritório, e é algo muito marcante para mim."),
   ("3105", 109.25, 120.75, "Grato primeiramente a Deus e pelas pessoas que estiveram do meu lado nos momentos bons e ruins, e pela minha evolução profissional, como pessoa.")]),
 "C": dict(nome="para-2027-eu-desejo", abre="Para <i>2027</i>,<br>eu desejo...", fecha="Feliz <i>2027</i>.", clips=[
   ("3083", 23.85, 28.20, "Acredito que conhecimento, né? É sempre bom e faz a gente se desenvolver."),
   ("3088", 59.60, 67.30, "Eu espero muito a realização de sonhos, saúde, alegria, felicidade."),
   ("3091", 145.65, 155.10, "Olha, para o ano de 2027 eu espero alcançar novos objetivos. Espero também dar continuidade a projetos que eu já iniciei em 2026."),
   ("3093", 40.40, 49.45, "Eu espero continuar fortalecida na minha fé, a presença de Deus em minha vida."),
   ("3089", 50.75, 57.25, "2027, eu espero poder contribuir ainda mais com a empresa."),
   ("3097", 74.40, 84.80, "Eu espero que seja um ano assim, para mim como advogado aqui do escritório, na área civilista e tributária também, vai ser um ano de desafios."),
   ("3084", 277.40, 279.00, "Avançar profissionalmente."),
   ("3087", 38.85, 45.52, "Eu acredito que 2027 será um ano de mais renovações, de alcançar novos patamares."),
   ("3105", 268.15, 275.15, "Que seja um ano ainda mais abençoado, cheio de paz, amor, saúde e prosperidade.")]),
}
FONTES = '<link href="https://fonts.googleapis.com/css2?family=Libre+Baskerville:ital,wght@0,400;0,700;1,400&family=Inter:wght@400;500&display=swap" rel="stylesheet">'
BASE = f"*{{margin:0;padding:0;box-sizing:border-box}}html,body{{width:{W}px;height:{H}px;background:transparent;overflow:hidden}}"


def audio(n, a, b):
    raw = subprocess.run([FF, "-v", "error", "-ss", str(a), "-t", str(b - a), "-i", str(D / "BRUTO/2026-12-16_Entrevistas-de-fim-de-ano_equipe" / f"IMG_{n}.MOV"), "-ac", "1", "-ar", "16000",
                          "-f", "s16le", "-"], capture_output=True).stdout
    return np.frombuffer(raw, np.int16).astype(np.float32) / 32768


def norm(s):
    return re.sub(r"[^a-z0-9]", "", unicodedata.normalize("NFKD", s.lower()).encode("ascii", "ignore").decode())


def tempos(texto, ww, dur):
    """Casa as palavras do texto aprovado com as do whisper (difflib) → (palavra, início, fim) no tempo do trecho."""
    tk = texto.split(); a = [norm(t) for t in tk]; b = [norm(w[0]) for w in ww]; T = [None] * len(tk)
    for blk in difflib.SequenceMatcher(None, a, b, autojunk=False).get_matching_blocks():
        for k in range(blk.size): T[blk.a + k] = (ww[blk.b + k][1], ww[blk.b + k][2])
    known = [i for i, t in enumerate(T) if t]
    if not known: return [(t, dur * i / len(tk), dur * (i + 1) / len(tk)) for i, t in enumerate(tk)]
    for i in range(len(tk)):  # interpola o que o whisper não casou
        if T[i]: continue
        p = max([k for k in known if k < i], default=None); n = min([k for k in known if k > i], default=None)
        s = T[p][1] if p is not None else 0.0; e = T[n][0] if n is not None else dur
        cnt = (n if n is not None else len(tk)) - (p if p is not None else -1) - 1; pos = i - (p if p is not None else -1) - 1
        T[i] = (s + (e - s) * pos / cnt, s + (e - s) * (pos + 1) / cnt)
    return [(tk[i], T[i][0], T[i][1]) for i in range(len(tk))]


def blocos(pal, maxc=42):
    """Agrupa em linhas de até ~42 caracteres, quebrando de preferência em pontuação."""
    out, cur = [], []
    for w in pal:
        cur.append(w); txt = " ".join(x[0] for x in cur)
        if len(txt) >= maxc or (w[0][-1] in ".?!" and len(txt) > 12) or (w[0][-1] == "," and len(txt) > 26):
            out.append(cur); cur = []
    if cur: out.append(cur)
    return out


def main(qual):
    from faster_whisper import WhisperModel
    wm = WhisperModel("medium", device="cpu", compute_type="int8")
    with sync_playwright() as p:
        nav = p.chromium.launch(); pg = nav.new_page(viewport={"width": W, "height": H})
        def png(html, saida):
            h = Q / f"_t{''.join(qual)}.html"; h.write_text(html, encoding="utf-8"); pg.goto(h.as_uri()); pg.wait_for_load_state("networkidle")
            pg.evaluate("document.fonts.ready"); pg.wait_for_timeout(200); pg.screenshot(path=str(saida), omit_background=True)
        for k in qual:
            cfg = V[k]; pasta = Q / k; pasta.mkdir(exist_ok=True); partes = []; conf = [f"== {k} · {cfg['nome']}"]
            # 1. cartela de abertura: 1º quadro do 1º trecho, desfocado e escurecido, com a pergunta
            n0, a0 = cfg["clips"][0][0], cfg["clips"][0][1]
            subprocess.run([FF, "-v", "error", "-y", "-ss", str(a0), "-i", str(D / "BRUTO/2026-12-16_Entrevistas-de-fim-de-ano_equipe" / f"IMG_{n0}.MOV"), "-frames:v", "1", "-vf", f"scale={W}:{H}", str(pasta / "q0.png")])
            Image.open(pasta / "q0.png").convert("RGB").filter(ImageFilter.GaussianBlur(26)).point(lambda v: int(v * .55)).save(pasta / "fundo.png")
            png(f"""<!doctype html><html><head><meta charset="utf-8">{FONTES}<style>{BASE}
              .t{{position:absolute;inset:0;display:flex;align-items:center;justify-content:center;text-align:center;color:#fff;
              font:400 92px/1.18 'Libre Baskerville',serif;letter-spacing:-.01em;text-shadow:0 4px 30px rgba(0,0,0,.35)}}
              .t i{{color:#F3E2C4}}</style></head><body><div class="t"><div>{cfg['abre']}</div></div></body></html>""", pasta / "abre.png")
            subprocess.run([FF, "-v", "error", "-y", "-loop", "1", "-i", str(pasta / "fundo.png"), "-loop", "1", "-i", str(pasta / "abre.png"),
                            "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo", "-filter_complex",
                            "[0:v][1:v]overlay=0:0,fps=30,format=yuv420p,fade=in:st=0:d=0.5,fade=out:st=2.7:d=0.4[v]",
                            "-map", "[v]", "-map", "2:a", "-t", "3.1", "-c:v", "libx264", "-crf", "18", "-preset", "medium",
                            "-c:a", "aac", "-b:a", "192k", "-ar", "48000", str(pasta / "00.mp4")], check=True)
            partes.append(pasta / "00.mp4")
            # 2. cada fala: corte, legenda sincronizada, voz normalizada
            for i, (n, a, b, texto) in enumerate(cfg["clips"], 1):
                if REFAZ and f"{k}{i:02d}" not in REFAZ and (pasta / f"{i:02d}.mp4").exists():  # reaproveita trecho pronto
                    partes.append(pasta / f"{i:02d}.mp4"); conf.append(f"{i:02d} IMG_{n} {a:.2f}-{b:.2f} (sem mudança)\n   aprovado: {texto}"); continue
                dur = b - a; segs, _ = wm.transcribe(audio(n, a, b), language="pt", word_timestamps=True,
                                                        initial_prompt="Escritório Tamara Chagas. 2026, 2027.")
                ww = [(w.word.strip(), w.start, w.end) for s in segs for w in s.words]
                conf.append(f"{i:02d} IMG_{n} {a:.2f}-{b:.2f}\n   aprovado: {texto}\n   whisper : {' '.join(w[0] for w in ww)}")
                pal = tempos(texto, ww, dur); bl = blocos(pal); ent = []; fc = [f"[0:v]scale={W}:{H}:in_range=pc:out_range=tv,fps=30,format=yuv420p[v0]"]
                for j, g in enumerate(bl):
                    t0 = max(0, g[0][1] - .08); t1 = bl[j + 1][0][1] - .08 if j + 1 < len(bl) else dur
                    txt = " ".join(x[0] for x in g)
                    png(f"""<!doctype html><html><head><meta charset="utf-8">{FONTES}<style>{BASE}
                      .l{{position:absolute;left:160px;right:160px;bottom:92px;text-align:center;color:#fff;font:400 50px/1.3 'Libre Baskerville',serif;
                      text-shadow:0 2px 18px rgba(0,0,0,.75),0 0 3px rgba(0,0,0,.8)}}
                      .g{{position:absolute;left:0;right:0;bottom:0;height:330px;background:linear-gradient(transparent,rgba(0,0,0,.42))}}</style></head>
                      <body><div class="g"></div><div class="l">{txt}</div></body></html>""",
                        pasta / f"l{i:02d}_{j}.png")
                    ent += ["-loop", "1", "-i", str(pasta / f"l{i:02d}_{j}.png")]
                    fc.append(f"[v{j}][{j + 1}:v]overlay=0:0:shortest=1:enable='between(t,{t0:.2f},{t1:.2f})'[v{j + 1}]")
                fc.append(f"[v{len(bl)}]null[v]")
                fc.append(f"[0:a]aformat=channel_layouts=stereo,loudnorm=I=-16:TP=-1.5:LRA=11,afade=in:st=0:d=0.04,afade=out:st={dur - 0.06:.2f}:d=0.06,aresample=48000[a]")
                subprocess.run([FF, "-v", "error", "-y", "-ss", f"{a:.3f}", "-t", f"{dur:.3f}", "-i", str(D / "BRUTO/2026-12-16_Entrevistas-de-fim-de-ano_equipe" / f"IMG_{n}.MOV"), *ent,
                                "-filter_complex", ";".join(fc), "-map", "[v]", "-map", "[a]", "-t", f"{dur:.3f}",
                                "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
                                str(pasta / f"{i:02d}.mp4")], check=True)
                partes.append(pasta / f"{i:02d}.mp4"); print(k, i, n, f"{dur:.1f}s", flush=True)
            # 3. fecho: (C) "Feliz 2027." e logo, fundo claro
            fecho = f'<div class="f">{cfg["fecha"]}</div>' if cfg["fecha"] else ""
            png(f"""<!doctype html><html><head><meta charset="utf-8">{FONTES}<style>{BASE}html,body{{background:#f4f1ec}}
              .w{{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:56px}}
              .f{{font:400 84px/1 'Libre Baskerville',serif;color:#2b2622}}.f i{{color:#8a6a45}}img{{height:{220 if fecho else 300}px}}</style></head>
              <body><div class="w">{fecho}<img src="{LOGO.as_uri()}"></div></body></html>""", pasta / "fecho.png")
            subprocess.run([FF, "-v", "error", "-y", "-loop", "1", "-i", str(pasta / "fecho.png"), "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo",
                            "-vf", "fps=30,format=yuv420p,fade=in:st=0:d=0.5", "-map", "0:v", "-map", "1:a", "-t", "3.2",
                            "-c:v", "libx264", "-crf", "18", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", str(pasta / "99.mp4")], check=True)
            partes.append(pasta / "99.mp4")
            # 4. junta (corte seco, como nas inspirações) + piano baixo por baixo
            lst = pasta / "lista.txt"; lst.write_text("".join(f"file '{x.as_posix()}'\n" for x in partes), encoding="utf-8")
            subprocess.run([FF, "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", str(pasta / "junto.mp4")], check=True)
            info = subprocess.run([FF, "-i", str(pasta / "junto.mp4")], capture_output=True, text=True).stderr
            m = re.search(r"Duration: (\d+):(\d+):([\d.]+)", info); total = int(m[2]) * 60 + float(m[3])
            saida = AQUI / f"{k}-{cfg['nome']}.mp4"
            subprocess.run([FF, "-v", "error", "-y", "-i", str(pasta / "junto.mp4"), "-stream_loop", "-1", "-i", str(MUSICA), "-filter_complex",
                            f"[1:a]volume=0.13,afade=in:st=0:d=1,afade=out:st={total - 2.2:.2f}:d=2.2,atrim=0:{total:.2f}[m];"
                            "[0:a][m]amix=inputs=2:duration=first:normalize=0[a]", "-map", "0:v", "-map", "[a]", "-c:v", "copy",
                            "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(saida)], check=True)
            (AQUI / f"conferencia-{k}.txt").write_text("\n".join(conf) + f"\n\nduração total: {total:.1f} s\n", encoding="utf-8")
            print("OK", saida.name, f"{total:.1f}s", flush=True)
        nav.close()


if __name__ == "__main__":
    main(sys.argv[1:] or ["A", "B", "C"])
