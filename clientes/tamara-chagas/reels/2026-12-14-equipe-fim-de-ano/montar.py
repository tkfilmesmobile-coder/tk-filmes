"""Vídeo emocional da equipe, fim de ano (Talyta, 14/12/2026): o vídeo dela já veio editado (Drive, copy_2AB87641….mov), então nenhum corte:
só entram narração, trilha de violino, legenda e logo no fim. Gera equipe-fim-de-ano.mp4 (1920x1080, horizontal: Talyta, 14/12)."""
import subprocess, pathlib, imageio_ffmpeg
from playwright.sync_api import sync_playwright
f = imageio_ffmpeg.get_ffmpeg_exe(); A = pathlib.Path(__file__).parent; Q = A / "_q"; SRC = str(Q / "final.mov")
def ff(*a): subprocess.run([f, "-y", "-loglevel", "error", *map(str, a)], check=True)
VOZ, XF, TOT, FIM = 0.5, 0.5, 59.0, 56.1
LEG = [  # (início, fim no tempo da narração, linha de apoio, headline) — headlines fortes junto com a fala (Talyta, 14/12)
    (0.0, 2.0, "", "Dezembro chegou"), (2.04, 5.3, "e faltam poucos dias para encerrarmos", "mais um ano"), (5.42, 8.6, "Ao olhar para", "tudo o que vivemos até aqui"),
    (8.82, 11.95, "percebemos que, por trás", "de cada tarefa"), (12.0, 13.25, "", "de cada detalhe"), (13.3, 15.12, "", "e de cada dia trabalhado"), (15.18, 16.5, "existem", "pessoas."),
    (16.62, 18.9, "Pessoas com", "histórias diferentes"), (19.06, 20.2, "", "desafios próprios"), (20.25, 22.0, "", "e responsabilidades"), (22.02, 24.5, "que se encontram em um", "mesmo propósito."),
    (24.54, 27.25, "Porque um escritório", "não é feito apenas"), (27.3, 30.35, "", "de processos, documentos e prazos"), (30.46, 32.45, "", "*É feito de gente."),
    (32.56, 35.0, "Gente que", "aprende, ensina,"), (35.2, 36.9, "", "enfrenta desafios"), (36.92, 38.1, "", "e cresce junto."), (38.24, 39.8, "E nesse", "fim de ano"),
    (39.95, 42.6, "mais do que olhar para", "o caminho percorrido"), (42.75, 45.7, "queremos valorizar", "quem fez parte dele."),
    (45.94, 47.98, "Antes de sermos", "escritório"), (48.0, 49.15, "somos", "*pessoas."), (49.25, 52.2, "E são essas pessoas que", "dão sentido à história"), (52.24, 55.7, "que construímos", "todos os dias.")]
LINK = '<link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;700;800&display=swap" rel="stylesheet">'
BASE = "html,body{margin:0;width:1920px;height:1080px;font-family:Inter,sans-serif;color:#fff}"
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={"width": 1920, "height": 1080})
    def foto(nome, css, corpo, transp=True):
        h = Q / "t.html"; h.write_text(f'<!doctype html><meta charset="utf-8">{LINK}<style>{BASE}{css}</style>{corpo}', encoding="utf-8")
        pg.goto(h.as_uri()); pg.wait_for_load_state("networkidle"); pg.evaluate("document.fonts.ready"); pg.wait_for_timeout(120)
        pg.screenshot(path=str(Q / nome), omit_background=transp)
    for i, (_, _, ap, hl) in enumerate(LEG):
        forte = hl.startswith("*"); hl = hl.lstrip("*")
        tam = 176 if forte else 132 if len(hl) <= 22 else 104
        foto(f"l{i:02d}.png", ".t{position:absolute;left:90px;right:90px;bottom:62px;text-align:center;text-shadow:0 3px 22px rgba(0,0,0,.6),0 1px 4px rgba(0,0,0,.5)}"
             ".s{font:500 46px/1.2 Inter;letter-spacing:-.01em;margin-bottom:6px}"
             f".h{{font:800 {tam}px/1.02 Inter;letter-spacing:-.045em;white-space:nowrap;color:{'#E6D3B8' if forte else '#fff'}}}",
             f'<div class="t">{f"<div class=s>{ap}</div>" if ap else ""}<div class="h">{hl}</div></div>')
    # sombra suave embaixo, pra legenda ler bem
    foto("veu.png", ".a{position:absolute;inset:0;background:linear-gradient(rgba(13,13,13,0) 52%,rgba(13,13,13,.55) 78%,rgba(13,13,13,.88) 100%)}", '<div class="a"></div>')
    logo = (A.parent.parent / "marca" / "logo-claro-recortado.png").as_uri()
    foto("fim.png", "body{background:#0d0d0d}.c{position:absolute;inset:0;display:flex;align-items:center;justify-content:center}img{width:400px}", f'<div class="c"><img src="{logo}"></div>', False)
    b.close()

# vídeo da Talyta inteiro, sem corte: só desacelera de leve (52,4 -> 56,6 s) pra caber a narração; quadro inteiro, legenda e logo no fim
inp = ["-i", SRC, "-loop", 1, "-framerate", 30, "-t", TOT, "-i", Q / "veu.png", "-loop", 1, "-framerate", 30, "-t", TOT - FIM, "-i", Q / "fim.png"]
for i in range(len(LEG)): inp += ["-loop", 1, "-framerate", 30, "-t", TOT, "-i", Q / f"l{i:02d}.png"]
N = "setsar=1,format=yuv420p,fps=30"
fc = [f"[0:v]setpts=(PTS-STARTPTS)*{(FIM + XF) / 52.40:.5f}[b0]", f"[b0][1:v]overlay=0:0,{N}[b1]",
      f"[2:v]setpts=PTS-STARTPTS,{N}[b2]", f"[b1][b2]xfade=transition=fade:duration={XF}:offset={FIM}[k0]"]
for i, (a, z, _, _) in enumerate(LEG):
    a += VOZ; z += VOZ + 0.1
    if i + 1 < len(LEG): z = min(z, LEG[i + 1][0] + VOZ)
    fc.append(f"[{3 + i}:v]format=rgba,fade=t=in:st={a:.2f}:d=0.2:alpha=1,fade=t=out:st={z - 0.15:.2f}:d=0.15:alpha=1[l{i}];[k{i}][l{i}]overlay=0:0:enable='between(t,{a:.2f},{z:.2f})'[k{i+1}]")
fc.append(f"[k{len(LEG)}]fade=t=in:st=0:d=0.5,fade=t=out:st={TOT - 0.5}:d=0.5,format=yuv420p[v]")
ff(*inp, "-filter_complex", ";".join(fc), "-map", "[v]", "-t", TOT, "-c:v", "libx264", "-crf", "17", "-preset", "medium", Q / "video.mp4")
import sys; subprocess.run([sys.executable, str(A / "som.py")], check=True)  # narração + violino e junção final
ff("-i", A / "equipe-fim-de-ano.mp4", "-vf", f"fps={30 / TOT:.4f},scale=400:-1,tile=5x6", "-frames:v", 1, Q / "folha.jpg")
print("ok")
