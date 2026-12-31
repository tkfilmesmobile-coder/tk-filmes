"""Story: "Eu mereço fazer parte dessa equipe" (IMG_3707, 0 a 17,2 s). Fora: boa noite, crença e neurociência (pedido da Talyta: só o escritório)."""
import subprocess, pathlib, imageio_ffmpeg
from playwright.sync_api import sync_playwright
FF = imageio_ffmpeg.get_ffmpeg_exe(); A = pathlib.Path(__file__).resolve().parent; Q = A / "_q"; M = A.parents[1] / "marca"; FIMV, TOT = 17.2, 20.2
L = [(0.05, 2.35, "Eu <b>mereço.</b>"), (2.42, 5.45, "Eu mereço<br><b>estar aqui.</b>"), (5.58, 9.45, "Eu mereço fazer parte<br><b>dessa equipe.</b>"), (9.6, 12.7, "Eu sou<br><b>Tamara Chagas.</b>"), (12.8, 15.95, "Eu sou<br><b>Tamara Chagas.</b>"), (16.1, FIMV, "É sobre <b>isso.</b>")]
css = "@import url('https://fonts.googleapis.com/css2?family=Playfair+Display:ital,wght@1,500&family=Inter:wght@300;600&display=swap');body{margin:0;width:1080px;height:1920px;color:#fff;text-align:center;position:relative}.c{position:absolute;left:80px;right:80px;bottom:430px;font:600 58px/1.18 Inter;text-shadow:0 3px 22px rgba(0,0,0,.85),0 0 4px rgba(0,0,0,.6)}.c b{font:italic 500 104px/1.1 'Playfair Display';color:#F3D699}.f{position:absolute;left:0;right:0;top:820px}"
fim = "<div class=f><div style=\"font:600 28px Inter;letter-spacing:.34em;margin-left:.34em\">TAMARA CHAGAS ADVOCACIA</div><div style=\"font:italic 500 112px/1.2 'Playfair Display';color:#F3D699\">Confraternização</div><div style=\"font:300 64px Inter;letter-spacing:.5em;margin-left:.5em\">2026</div></div>"
with sync_playwright() as p:
    b = p.chromium.launch(); g = b.new_page(viewport={"width": 1080, "height": 1920})
    for k, h in enumerate([f"<div class=c>{x[2]}</div>" for x in L] + [fim]): g.set_content(f"<style>{css}</style>{h}", wait_until="networkidle"); g.evaluate("document.fonts.ready"); g.screenshot(path=str(Q / f"s{k}.png"), omit_background=True)
    b.close()
T = L + [(FIMV + .15, TOT, "")]; D = TOT - FIMV
f = (f"[0:v]trim=0:{FIMV},setpts=PTS-STARTPTS,scale=1080:1920:flags=bicubic,fps=30,eq=contrast=1.06:saturation=1.04:brightness=.015,setsar=1[a];"
     f"[1:v]trim=.5:{.5 + D * .75},setpts=(PTS-STARTPTS)/.75,scale=1080:1920,fps=30,eq=brightness=-.16:contrast=1.05,gblur=6,setsar=1[b];[a][b]concat=n=2:v=1:a=0[v0];")
for k, (i, o, _) in enumerate(T): f += f"[{k + 3}:v]format=rgba,fade=in:st={i}:d=.18:alpha=1,fade=out:st={o - .15:.2f}:d=.15:alpha=1[t{k}];[v{k}][t{k}]overlay=enable='between(t,{i},{o})'[v{k + 1}];"
n = len(T); f += f"[v{n}]fade=out:st={TOT - .6}:d=.6,sidedata=mode=delete:type=DISPLAYMATRIX,format=yuv420p[v];"
f += (f"[0:a]atrim=0:{FIMV},highpass=f=90,afftdn=nr=8:nf=-40,loudnorm=I=-15:TP=-2,afade=in:d=.05,afade=out:st={FIMV - .12}:d=.12,apad,atrim=0:{TOT},aformat=sample_rates=48000:channel_layouts=stereo[x];"
      f"[2:a]atrim=0:{TOT},volume='if(lt(t,{FIMV}),0.13,0.13+min(1,(t-{FIMV})/0.5)*0.5)':eval=frame,afade=in:d=.6,afade=out:st={TOT - 1}:d=1,aformat=sample_rates=48000:channel_layouts=stereo[m];[x][m]amix=inputs=2:normalize=0,volume=1.45,alimiter=limit=.85:level=0[s]")
cmd = [FF, "-v", "error", "-y", "-i", str(A / "bruto/IMG_3707.MOV"), "-i", str(A / "bruto/IMG_3700.MOV"), "-i", str(M / "audio/piano-03-motivation-leberch.mp3")]
for k in range(n): cmd += ["-loop", "1", "-t", str(TOT), "-i", str(Q / f"s{k}.png")]
import re; f = re.sub(r"(?<=[=:(,])(-?)\.(\d)", r"\g<1>0.\2", f)
subprocess.run(cmd + ["-filter_complex", f, "-map", "[v]", "-map", "[s]", "-t", str(TOT), "-c:v", "libx264", "-crf", "19", "-preset", "veryfast", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(A / "story-eu-mereco-v1.mp4")], check=True)
