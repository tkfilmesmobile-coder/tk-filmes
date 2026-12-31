"""Reels IMG_3444 (21/12/2026, "o INSS não para no fim de ano"): Dra. Tamara pra câmera, vertical. Fala inteira aprovada
(0,0 a 20,3 s, tempos do whisper medium). Legenda acompanhando a fala no padrão do IMG_1689, sem texto no topo (rosto).
Gera reels.mp4."""
import pathlib, subprocess, imageio_ffmpeg
from playwright.sync_api import sync_playwright

AQUI = pathlib.Path(__file__).parent; FF = imageio_ffmpeg.get_ffmpeg_exe(); SRC = "G:/Meu Drive/IMG_3444.MOV"; FIM = 20.35
FONTE = '<link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;500;700;800&display=swap" rel="stylesheet">'
LEG = [(0.00, 2.06, "Que o <b>recesso do Judiciário</b>"), (2.06, 4.50, "já está acontecendo, <b>todo mundo sabe.</b>"),
       (4.80, 6.50, "Mas, deixa eu dar <b>uma informação:</b>"), (6.65, 8.10, "aqui no escritório <b>Tamara Chagas</b>,"),
       (8.10, 10.80, "nós <b>não paramos</b> com o recesso."), (10.90, 12.80, "Estamos <b>funcionando normalmente.</b>"),
       (12.95, 15.10, "Até porque quem trabalha <b>com o INSS</b>"), (15.10, 17.75, "sabe que o <b>INSS não para</b>"),
       (17.75, 19.05, "no final de ano."), (19.05, FIM, "<b>E nós também não.</b>")]
BASE = "*{margin:0;padding:0;box-sizing:border-box}html,body{width:1080px;height:1920px;background:transparent;font-family:Inter,sans-serif}"
RODAPE = f"""<!doctype html><html><head><meta charset="utf-8">{FONTE}<style>{BASE}
.f{{position:absolute;left:0;right:0;bottom:120px;text-align:center;font-size:22px;letter-spacing:.3em;font-weight:500;color:rgba(255,255,255,.85);text-shadow:0 1px 8px rgba(0,0,0,.7)}}
</style></head><body><div class="f">TAMARA CHAGAS ADVOCACIA</div></body></html>"""
def leg_html(t):
    return (f'<!doctype html><html><head><meta charset="utf-8">{FONTE}<style>{BASE}'
            '.l{position:absolute;left:80px;right:80px;top:1440px;text-align:center;font-size:62px;line-height:1.2;font-weight:500;color:#fff;'
            'text-shadow:0 3px 16px rgba(0,0,0,.8),0 0 3px rgba(0,0,0,.9)}.l b{font-weight:800;color:#F3E2C4}</style></head>'
            f'<body><div class="l">{t}</div></body></html>')
tmp = AQUI / "_q"; tmp.mkdir(exist_ok=True)
with sync_playwright() as p:
    nav = p.chromium.launch()
    def foto(html, nome):
        f = tmp / f"{nome}.html"; f.write_text(html, encoding="utf-8")
        pg = nav.new_page(viewport={"width": 1080, "height": 1920}); pg.goto(f.as_uri()); pg.wait_for_load_state("networkidle")
        pg.evaluate("document.fonts.ready"); pg.wait_for_timeout(300); pg.screenshot(path=str(tmp / f"{nome}.png"), omit_background=True); pg.close(); f.unlink()
    foto(RODAPE, "rodape")
    for i, (_, _, t) in enumerate(LEG): foto(leg_html(t), f"leg{i}")
    nav.close()
ent = ["-i", SRC, "-loop", "1", "-i", str(tmp / "rodape.png")]
for i in range(len(LEG)): ent += ["-loop", "1", "-i", str(tmp / f"leg{i}.png")]
fc = ["[0:v]scale=1080:1920:flags=lanczos,fps=30,format=yuv420p[b]", "[b][1:v]overlay=0:0:shortest=1[w0]"]
ant = "w0"
for i, (a, z, _) in enumerate(LEG):
    fc.append(f"[{ant}][{2 + i}:v]overlay=0:0:shortest=1:enable='between(t,{a},{z})'[w{i + 1}]"); ant = f"w{i + 1}"
fc.append(f"[{ant}]fade=in:st=0:d=0.2,fade=out:st={FIM - 0.3}:d=0.3,format=yuv420p[v]")
subprocess.run([FF, "-y", "-loglevel", "error", *ent, "-filter_complex", ";".join(fc), "-map", "[v]", "-map", "0:a",
                "-af", f"afade=out:st={FIM - 0.3}:d=0.3", "-t", str(FIM), "-pix_fmt", "yuv420p", "-c:v", "libx264", "-preset", "medium", "-crf", "18",
                "-c:a", "aac", "-b:a", "160k", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
                "-movflags", "+faststart", str(AQUI / "_q" / "bruto.mp4")], check=True)
# o MOV do iPhone tem marcação de rotação (-90°) que o ffmpeg copia pro arquivo final: zera, senão o celular gira de novo
subprocess.run([FF, "-y", "-loglevel", "error", "-display_rotation", "0", "-i", str(AQUI / "_q" / "bruto.mp4"), "-c", "copy",
                "-movflags", "+faststart", str(AQUI / "reels.mp4")], check=True)
for t in (0.5, 5.5, 9, 14, 19.5):
    subprocess.run([FF, "-v", "error", "-y", "-ss", str(t), "-i", str(AQUI / "reels.mp4"), "-frames:v", "1", "-vf", "scale=270:-2", str(tmp / f"q{t}.jpg")])
print("ok")
