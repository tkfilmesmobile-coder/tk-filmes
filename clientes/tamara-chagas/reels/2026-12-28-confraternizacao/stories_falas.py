"""Sequência de stories com as falas da confraternização (28/12/2026). Sem título no fim (Talyta). Só o que fala do escritório e da equipe.
Fora: a palestrante falando do próprio trabalho, comparação com outras empresas/escritórios, neurociência. uso: python stories_falas.py [ids]"""
import subprocess, pathlib, sys, re, imageio_ffmpeg
from concurrent.futures import ThreadPoolExecutor
FF = imageio_ffmpeg.get_ffmpeg_exe(); A = pathlib.Path(__file__).resolve().parent; Q = A / "_q"; PI = A.parents[1] / "marca/audio/piano-03-motivation-leberch.mp3"
P = "3706"; R = "3707"
# segmentos (arquivo, ini, fim); legendas (ini, fim, texto) no tempo do arquivo; imagens por cima (ini, dur, arquivo, ini) no tempo do story
S = {
"01-abertura": dict(seg=[(P, 114.05, 128.3)], leg=[(P, 114.08, 116.95, "O tema desse<br>encontro hoje é"), (P, 117.9, 120.2, "<b>pessoas e histórias.</b>"), (P, 120.3, 122.1, "Vocês são<br><b>importantes.</b>"), (P, 122.3, 124.75, "Essa empresa cresceu,<br>se desenvolveu"), (P, 124.78, 128.25, "e tem um pedacinho de<br><b>cada um de vocês.</b>")],
    por=[(6.1, 2.1, R, 3.7), (11.3, 2.95, "3703", 10.9)]),
"02-lugar-certo": dict(seg=[(P, 148.25, 157.45)], leg=[(P, 148.3, 151.5, "Nós estamos sentados<br>sob olhares"), (P, 151.6, 153.6, "e dividindo<br><b>uma mesa.</b>"), (P, 153.74, 155.6, "Você está no<br><b>lugar certo</b>"), (P, 155.8, 157.4, "e com as<br><b>pessoas certas.</b>")],
    por=[(2.9, 2.3, "3703", 5.4), (7.4, 1.8, R, 8.0)]),
"03-futuro": dict(seg=[(P, 82.35, 89.1), (P, 102.0, 103.6), (P, 107.3, 113.85)], leg=[(P, 82.4, 83.95, "Quando eu sentei<br>com a <b>Tamara,</b>"), (P, 84.02, 85.8, "que eu vi o<br>plano de cultura,"), (P, 85.9, 87.7, "o desenvolvimento<br>da empresa dela,"), (P, 87.82, 89.1, "eu fiquei<br><b>admirada.</b>"), (P, 102.05, 103.55, "Parabéns,<br><b>Tamara.</b>"), (P, 107.4, 111.0, "Vocês estão conduzindo<br>uma empresa para <b>o futuro.</b>"), (P, 111.3, 113.8, "E o futuro dessa empresa<br>se faz <b>com pessoas.</b>")],
    por=[(5.4, 1.8, R, 23.2), (12.9, 2.0, R, 9.9)]),
"04-missao": dict(seg=[(P, 191.95, 206.4)], leg=[(P, 192.02, 193.78, "Sabe da missão<br>que a <b>Tamara</b> tem,"), (P, 193.82, 196.3, "porque começou<br><b>no coração dela,</b>"), (P, 196.9, 199.3, "mas continua<br><b>nas mãos</b>"), (P, 199.35, 202.4, "de <b>cada um</b><br>de vocês que fazem,"), (P, 202.6, 204.6, "de quem está<br>na <b>recepção</b>"), (P, 204.75, 206.4, "a quem está<br>no <b>financeiro.</b>")],
    por=[(6.4, 2.4, R, 0.2), (10.6, 1.9, "3703", 17.9)]),
"05-eu-mereco": dict(seg=[(P, 270.62, 276.1), (R, 0.0, 17.1)], leg=[(P, 270.7, 273.85, "Aplaude agora, porque você<br><b>merece estar aqui.</b>"), (P, 274.1, 276.05, "Esse aplauso<br>é <b>pra você.</b>"), (R, .05, 2.35, "Eu <b>mereço.</b>"), (R, 2.42, 5.45, "Eu mereço<br><b>estar aqui.</b>"), (R, 5.58, 9.45, "Eu mereço fazer parte<br><b>dessa equipe.</b>"), (R, 9.6, 12.7, "Eu sou<br><b>Tamara Chagas.</b>"), (R, 12.8, 15.95, "Eu sou<br><b>Tamara Chagas.</b>"), (R, 16.1, 17.05, "É sobre <b>isso.</b>")], por=[]),
}
CSS = "@import url('https://fonts.googleapis.com/css2?family=Playfair+Display:ital,wght@1,500&family=Inter:wght@600&display=swap');body{margin:0;width:1080px;height:1920px;color:#fff;text-align:center;position:relative}.c{position:absolute;left:80px;right:80px;bottom:430px;font:600 56px/1.2 Inter;text-shadow:0 3px 22px rgba(0,0,0,.9),0 0 5px rgba(0,0,0,.7)}.c b{font:italic 500 98px/1.1 'Playfair Display';color:#F3D699}"
def legendas(ids):
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch(); g = b.new_page(viewport={"width": 1080, "height": 1920})
        for s in ids:
            for k, l in enumerate(S[s]["leg"]): g.set_content(f"<style>{CSS}</style><div class=c>{l[3]}</div>", wait_until="networkidle"); g.evaluate("document.fonts.ready"); g.screenshot(path=str(Q / f"L{s}-{k}.png"), omit_background=True)
        b.close()
def um(s):
    d = S[s]; cmd = [FF, "-v", "error", "-y", "-threads", "3"]; f = ""; t0 = 0; off = []; n = 0; TOT = sum(b - a for _, a, b in d["seg"])
    V = "scale=1080:1920:flags=bicubic,fps=30,eq=contrast=1.05:saturation=0.92:brightness=0.02,setsar=1,sidedata=mode=delete:type=DISPLAYMATRIX"
    for q, a, b in d["seg"]:
        cmd += ["-ss", str(a), "-t", f"{b - a:.3f}", "-i", str(A / f"bruto/IMG_{q}.MOV")]
        f += f"[{n}:v]{V}[sv{n}];[{n}:a]highpass=f=90,afftdn=nr=8:nf=-40,afade=in:d=0.04,afade=out:st={b - a - .06:.3f}:d=0.06,aformat=sample_rates=48000:channel_layouts=stereo[sa{n}];"; off.append((q, a, b, t0)); t0 += b - a; n += 1
    f += "".join(f"[sv{k}][sa{k}]" for k in range(n)) + f"concat=n={n}:v=1:a=1[v0][a0];"; c = 0
    for i, dur, q, a in d["por"]:
        cmd += ["-ss", str(a), "-t", str(dur), "-i", str(A / f"bruto/IMG_{q}.MOV")]; f += f"[{n}:v]{V},setpts=PTS-STARTPTS+{i}/TB[o{n}];[v{c}][o{n}]overlay=enable='between(t,{i},{i + dur - .02:.2f})':eof_action=pass[v{c + 1}];"; n += 1; c += 1
    for k, (q, a, b, _) in enumerate(d["leg"]):
        z = next(x for x in off if x[0] == q and x[1] - .1 <= a < x[2]); i = max(0, a - z[1] + z[3]); o = min(b, z[2]) - z[1] + z[3]
        cmd += ["-loop", "1", "-t", f"{TOT:.2f}", "-i", str(Q / f"L{s}-{k}.png")]; f += f"[{n}:v]format=rgba,fade=in:st={i:.2f}:d=0.15:alpha=1,fade=out:st={o - .12:.2f}:d=0.12:alpha=1[l{k}];[v{c}][l{k}]overlay=enable='between(t,{i:.2f},{o:.2f})'[v{c + 1}];"; n += 1; c += 1
    cmd += ["-i", str(PI)]
    f += f"[v{c}]fade=out:st={TOT - .25:.2f}:d=0.25,format=yuv420p[v];[a0]loudnorm=I=-14:TP=-1.5,aformat=sample_rates=48000:channel_layouts=stereo[x];[{n}:a]atrim=0:{TOT:.2f},volume=0.12,afade=in:d=0.5,afade=out:st={TOT - .5:.2f}:d=0.5,aformat=sample_rates=48000:channel_layouts=stereo[m];[x][m]amix=inputs=2:normalize=0,alimiter=limit=0.85:level=0[s]"
    subprocess.run(cmd + ["-filter_complex", f, "-map", "[v]", "-map", "[s]", "-t", f"{TOT:.2f}", "-c:v", "libx264", "-crf", "20", "-preset", "veryfast", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(A / f"stories/{s}.mp4")], check=True); print(s, round(TOT, 1), flush=True)
if __name__ == "__main__":
    ids = [s for s in S if not sys.argv[1:] or s[:2] in sys.argv[1:]]; legendas(ids)
    with ThreadPoolExecutor(3) as e: list(e.map(um, ids))
