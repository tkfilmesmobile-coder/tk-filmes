"""Trend "Eu podia ser a doutora de jaleco, mas eu sempre fui faladeira e briguenta" (pedido da Talyta, 09/12/2026).
Mesmos cortes da referência (no ritmo da música), só com vídeos da Tamara sem nada escrito (vlog de Natal e o vídeo de 25/11).
Gera trend-com-audio-ref.mp4 (prévia, com o áudio da referência) e trend-sem-audio.mp4 (pra pôr o áudio da trend no app)."""
import subprocess, pathlib, imageio_ffmpeg
from playwright.sync_api import sync_playwright
f = imageio_ffmpeg.get_ffmpeg_exe(); A = pathlib.Path(__file__).parent; Q = A / "_q"
R = ".."
CORTES = [0, 1.94, 3.44, 3.77, 6.87, 8.41, 9.34, 9.68, 10.51, 12.51, 13.71, 14.44]
# (arquivo, início em s, zoom extra opcional)
P = [(f"{R}/2026-10-21-vlog-natal-ep2/edicao/public/v6635.mp4", 0.3),
     (f"{R}/2026-10-21-vlog-natal-ep2/edicao/public/v6635.mp4", 5.9),
     (f"{R}/2026-10-21-vlog-natal-ep2/edicao/public/v6640.mp4", 31.8),
     (f"{R}/2026-10-21-vlog-natal-ep2/edicao/public/v6640.mp4", 0.8),
     (f"{R}/2026-10-16-vlog-natal-ep1/edicao/public/v6084.mp4", 174.0),
     (f"{R}/2026-10-16-vlog-natal-ep1/edicao/public/v6083.mp4", 6.4),
     (f"{R}/2026-10-21-vlog-natal-ep2/edicao/public/v6641.mp4", 6.3),
     (f"{R}/2026-10-21-vlog-natal-ep2/edicao/public/v6640.mp4", 18.2),  # no lugar do Papai Noel (Talyta, 09/12: sem Papai Noel)
     (f"{R}/2026-10-21-vlog-natal-ep2/edicao/public/v6643.mp4", 112.6),
     (f"{R}/2026-11-25-institucional-tamara/edicao/public/c/s10.mp4", 1.5),
     (f"{R}/2026-10-21-vlog-natal-ep2/edicao/public/v6640.mp4", 38.2)]
# texto da trend, como na referência: branco, negrito, no meio da tela
html = """<!doctype html><meta charset="utf-8"><link href="https://fonts.googleapis.com/css2?family=Inter:wght@700&display=swap" rel="stylesheet">
<style>html,body{margin:0;background:transparent}div{position:absolute;left:150px;right:150px;top:1000px;text-align:center;font:700 47px/1.25 Inter,'Segoe UI Emoji',sans-serif;color:#fff;
text-shadow:0 2px 6px rgba(0,0,0,.55),0 0 2px rgba(0,0,0,.6)}</style>
<div>Eu podia ser a doutora de jaleco, mas eu sempre fui faladeira e briguenta 💅⚖️</div>"""
(Q / "texto.html").write_text(html, encoding="utf-8")
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={"width": 1080, "height": 1920})
    pg.goto((Q / "texto.html").as_uri()); pg.wait_for_load_state("networkidle"); pg.evaluate("document.fonts.ready"); pg.wait_for_timeout(300)
    pg.screenshot(path=str(Q / "texto.png"), omit_background=True); b.close()
partes = []
for i, (v, ini) in enumerate(P):
    d = CORTES[i + 1] - CORTES[i]; o = Q / f"p{i:02d}.mp4"
    subprocess.run([f, "-y", "-loglevel", "error", "-ss", f"{ini:.2f}", "-i", v, "-t", f"{d:.3f}", "-an",
                    "-vf", "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps=30,eq=saturation=1.03:contrast=1.03,format=yuv420p",
                    "-c:v", "libx264", "-crf", "17", "-preset", "medium", str(o)], check=True)
    partes.append(o)
(Q / "lista.txt").write_text("".join(f"file '{p.as_posix()}'\n" for p in partes), encoding="utf-8")
subprocess.run([f, "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(Q / "lista.txt"), "-i", str(Q / "texto.png"),
                "-filter_complex", "[0:v][1:v]overlay=0:0,format=yuv420p[v]", "-map", "[v]", "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-r", "30",
                "-movflags", "+faststart", str(A / "trend-sem-audio.mp4")], check=True)
subprocess.run([f, "-y", "-loglevel", "error", "-i", str(A / "trend-sem-audio.mp4"), "-i", str(Q / "referencia.mp4"), "-map", "0:v", "-map", "1:a",
                "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", str(A / "trend-com-audio-ref.mp4")], check=True)
subprocess.run([f, "-y", "-loglevel", "error", "-i", str(A / "trend-sem-audio.mp4"), "-vf", "fps=1.5,scale=180:-1,tile=11x2", "-frames:v", "1", str(Q / "folha.jpg")])
print("ok")
