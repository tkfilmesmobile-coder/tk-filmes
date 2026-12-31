"""Polaroids dos convidados (Talyta, 17/12/2026): 30 convidados, uma foto de cada com o nome e uma frase embaixo.
Tamanho Polaroid clássico 88 x 107 mm (foto quadrada 79 x 79 mm), 300 dpi. Recorte quadrado automático centrado nos rostos.
uso: python polaroid.py --todos  (refaz todos a partir de convidados.txt)
     python polaroid.py fotos/jasmim.webp "Jasmim" [ajuste vertical, ex. -0.05 sobe / 0.05 desce | ou recorte manual "x,y,lado" em pixels]
gera prontos/<nome>.png (pra imprimir) ; python polaroid.py --pdf junta todos em prontos/polaroids.pdf (A4, 4 por folha)."""
import sys, pathlib, unicodedata, base64, io, cv2, numpy as np
from PIL import Image
from playwright.sync_api import sync_playwright

A = pathlib.Path(__file__).resolve().parent
import os
FRASE = "Celebrar é escolher quem fica perto do coração.<br>Se você está aqui, é porque eu escolhi você."  # Talyta, 17/12: a frase escolhida, em 2 linhas
F = '<link href="https://fonts.googleapis.com/css2?family=Bodoni+Moda:ital,opsz,wght@0,6..96,500;1,6..96,400&family=Cormorant+Garamond:ital,wght@0,500;1,400;1,500&family=Homemade+Apple&family=Lora:ital@1&family=Playfair+Display:ital,wght@1,600&family=Montserrat:wght@300;400&display=swap" rel="stylesheet">'
ESTILOS = {  # nome / frase (Talyta, 17/12: Pinyon + frase miúda reprovados)
 "editorial": (".n{top:85.6mm;font:500 5.6mm/1 'Bodoni Moda';letter-spacing:.2em;text-transform:uppercase;color:#2a2421}"
               ".n:after{content:'';display:block;width:9mm;height:.25mm;background:#9a8467;margin:2.3mm auto 0}"
               ".t{top:93.6mm;font:italic 400 3.05mm/1.32 'Cormorant Garamond';color:#4a423b}"),
 "manuscrito": (".n{top:84.4mm;font:400 6.4mm/1.25 'Homemade Apple';color:#26211e;transform:rotate(-2deg)}"
                ".t{top:94mm;font:italic 400 2.85mm/1.36 'Lora';color:#4a423b}"),
 "classico": (".n{top:84.8mm;font:italic 600 7.4mm/1 'Playfair Display';color:#5e2330;letter-spacing:-.01em}"
              ".t{top:95.6mm;font:300 2.55mm/1.5 'Montserrat';letter-spacing:.01em;color:#4a423b}"),
}
ESTILO = os.environ.get("ESTILO", "classico")  # escolhido pela Talyta, 17/12

def recorte(caminho, ajuste=0.0, caixa=None):
    im = Image.open(caminho).convert("RGB"); a = np.array(im); h, w = a.shape[:2]; s = min(w, h)
    if caixa:  # recorte manual: x,y,lado em pixels da foto
        x0, y0, s = caixa; b = io.BytesIO(); im.crop((x0, y0, x0 + s, y0 + s)).save(b, "JPEG", quality=95)
        return "data:image/jpeg;base64," + base64.b64encode(b.getvalue()).decode(), "manual"
    cas = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
    f = cas.detectMultiScale(cv2.cvtColor(a, cv2.COLOR_RGB2GRAY), 1.1, 6, minSize=(s // 12, s // 12))
    if len(f): cx = float(np.mean([x + fw / 2 for x, y, fw, fh in f])); cy = float(np.mean([y + fh / 2 for x, y, fw, fh in f]))
    else: cx, cy = w / 2, h * .4
    x0 = int(min(max(cx - s / 2, 0), w - s)); y0 = int(min(max(cy - s * .38 + ajuste * s, 0), h - s))
    b = io.BytesIO(); im.crop((x0, y0, x0 + s, y0 + s)).save(b, "JPEG", quality=95)
    return "data:image/jpeg;base64," + base64.b64encode(b.getvalue()).decode(), len(f)

def html(foto, nome):
    return f"""<!doctype html><html><head><meta charset="utf-8">{F}<style>@page{{size:88mm 107mm;margin:0}}*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{width:88mm;height:107mm;overflow:hidden;background:#fbfaf7}}
.f{{position:absolute;left:4.5mm;top:4.5mm;width:79mm;height:79mm;background:url('{foto}') center/cover;box-shadow:inset 0 0 0 .2mm rgba(0,0,0,.08)}}
.n,.t{{position:absolute;left:4mm;right:4mm;text-align:center}}.n{{white-space:nowrap}}{ESTILOS[ESTILO]}</style></head>
<body><div class="f"></div><div class="n">{nome}</div><div class="t">{FRASE}</div><script>document.fonts.ready.then(()=>{{const n=document.querySelector(".n");let f=parseFloat(getComputedStyle(n).fontSize);while(n.scrollWidth>n.clientWidth&&f>8){{f-=.5;n.style.fontSize=f+"px"}}}})</script></body></html>"""

def main():
    with sync_playwright() as p:
        b = p.chromium.launch()
        if sys.argv[1] == "--todos":
            b.close()
            for l in (A / "convidados.txt").read_text(encoding="utf-8").splitlines():
                if l.strip() and not l.startswith("#"):
                    f, nome, rec = (l.split("|") + [""])[:3]
                    import subprocess; subprocess.run([sys.executable, __file__, f.strip(), nome.strip()] + ([rec.strip()] if rec.strip() else []), check=True)
            return
        if sys.argv[1] == "--pdf":
            fs = sorted((A / "prontos").glob("*.png"))
            pags = "".join(f'<div class=pg>' + "".join(f'<img src="{x.as_uri()}">' for x in fs[i:i + 4]) + '</div>' for i in range(0, len(fs), 4))
            h = A / "_pdf.html"; h.write_text(f'<!doctype html><style>@page{{size:A4;margin:0}}body{{margin:0}}.pg{{width:210mm;height:297mm;display:grid;grid-template-columns:88mm 88mm;gap:8mm;justify-content:center;align-content:center;page-break-after:always}}.pg img{{width:88mm;height:107mm;outline:.1mm dashed #bbb}}</style>{pags}', encoding="utf-8")
            pg = b.new_page(); pg.goto(h.as_uri()); pg.pdf(path=str(A / "prontos" / "polaroids.pdf"), format="A4", print_background=True); h.unlink(); print(len(fs), "polaroids no PDF"); return
        x = sys.argv[3] if len(sys.argv) > 3 else "0"
        foto, n = recorte(A / sys.argv[1], 0, tuple(map(int, x.split(",")))) if "," in x else recorte(A / sys.argv[1], float(x))
        nome = sys.argv[2]; h = A / "_p.html"; h.write_text(html(foto, nome), encoding="utf-8")
        pg = b.new_page(viewport={"width": 333, "height": 405}, device_scale_factor=1039 / 332.6)
        pg.goto(h.as_uri()); pg.wait_for_load_state("networkidle"); pg.evaluate("document.fonts.ready"); pg.wait_for_timeout(200)
        slug = unicodedata.normalize("NFKD", nome.lower()).encode("ascii", "ignore").decode().replace(" ", "-")
        out = A / os.environ.get("SAIDA", "prontos") / f"{slug}.png"; out.parent.mkdir(parents=True, exist_ok=True); pg.screenshot(path=str(out), clip={"x": 0, "y": 0, "width": 332.6, "height": 404.4}); h.unlink()
        print(out.name, Image.open(out).size, "rostos:", n)

main()
