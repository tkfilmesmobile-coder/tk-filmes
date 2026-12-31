# Capas dos 7 Reels gravados em 2026-12-07 (Dra. Camilla Wanderley).
# Padrão das capas de vídeo dela (calendarios/capas-videos/): quadro do próprio vídeo, já com o color grade
# CAMILLA, e o headline do vídeo (caixa alta + serifa + selo). Aqui maior, com véu escuro só onde o texto entra.
# Texto dentro do recorte 3:4 do perfil (1080x1440 no meio da tela 1080x1920).
# Rodar: python gera.py   (precisa do Chrome e do ffmpeg do Remotion)
import os, subprocess

AQUI = os.path.dirname(os.path.abspath(__file__))
CLIENTE = os.path.abspath(os.path.join(AQUI, "..", "..", ".."))
VIDEO = os.path.join(CLIENTE, "edicao", "perfil-video")
GRADE = os.path.join(VIDEO, "public", "midia", "2026-12-07", "grade")
FFMPEG = os.path.join(VIDEO, "node_modules", "@remotion", "compositor-win32-x64-msvc", "ffmpeg.exe")
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"

VINHO = "#8E2737"
DOURADO = "#A87C24"

# id, clipe, segundo do quadro, caps, serifa, selo, cor do selo
CAPAS = [
    ("nossa-senhora-da-conceicao", "IMG_2758", 6.1, "8 de dezembro", "Nossa Senhora<br>da Conceição", "fé e família", VINHO),
    ("ceia-e-os-dentes", "IMG_2732", 7.6, "na ceia de Natal", "cuide do sorriso", "dicas da dra.", VINHO),
    ("natal-agradecimento", "IMG_2738", 4.1, "Feliz Natal", "obrigada<br>por 2026", "de coração", VINHO),
    ("doce-de-natal-e-carie", "IMG_2759", 5.1, "doce de Natal", "e a cárie", "pode comer, com cuidado", VINHO),
    ("ano-novo-agradecimento", "IMG_2739", 0.6, "Feliz 2027", "obrigada por<br>cada sorriso", "Ano-Novo", DOURADO),
    ("meta-ir-ao-dentista", "IMG_2748", 4.6, "metas de 2027", "e a sua<br>saúde bucal?", "não espere a dor", VINHO),
    ("primeira-consulta-do-ano", "IMG_2768", 3.3, "primeira consulta", "do ano", "já está marcada?", VINHO),
]

CSS = """@import url('https://fonts.googleapis.com/css2?family=Montserrat:wght@500;600;700&family=Playfair+Display:wght@500;600&display=swap');
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:1080px;height:1920px;background:#000}
.p{position:relative;width:1080px;height:1920px;overflow:hidden;color:#fff;font-family:Montserrat,sans-serif}
.foto{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}
.veu{position:absolute;inset:0;background:linear-gradient(to bottom,rgba(0,0,0,0) 0%,rgba(0,0,0,0) 44%,rgba(0,0,0,.42) 60%,rgba(0,0,0,.62) 78%,rgba(0,0,0,.7) 100%)}
.txt{position:absolute;left:50px;right:50px;bottom:370px;text-align:center;text-shadow:0 2px 18px rgba(0,0,0,.35)}
.caps{font-weight:600;font-size:46px;letter-spacing:3px;text-transform:uppercase}
.serifa{font-family:'Playfair Display';font-weight:600;line-height:1.0;letter-spacing:-3px;margin-top:14px}
.selo{display:inline-block;margin-top:30px;padding:16px 30px;font-weight:600;font-size:36px;letter-spacing:1.5px;text-transform:uppercase;text-shadow:none}
.arroba{position:absolute;left:0;right:0;top:1598px;text-align:center;font-weight:500;font-size:28px;letter-spacing:1px;opacity:.9}
"""


def quadro(clipe, seg, destino):
    f = [x for x in os.listdir(GRADE) if x.startswith(clipe + "_")][0]
    subprocess.run([FFMPEG, "-v", "error", "-y", "-ss", str(seg), "-i", os.path.join(GRADE, f),
                    "-frames:v", "1", "-q:v", "1", destino], check=True)


def capa(id_, clipe, seg, caps, serifa, selo, cor):
    foto = os.path.join(AQUI, "_quadros", f"{id_}.jpg")
    os.makedirs(os.path.dirname(foto), exist_ok=True)
    quadro(clipe, seg, foto)
    linhas = serifa.split("<br>")
    maior = max(len(l) for l in linhas)
    tam = min(150, int(1900 / max(maior, 1)))  # serifa encolhe pra caber numa linha por linha
    corpo = (f'<img class="foto" src="file:///{foto.replace(os.sep, "/")}"><div class="veu"></div>'
             f'<div class="txt"><div class="caps">{caps}</div>'
             f'<div class="serifa" style="font-size:{tam}px">{serifa}</div>'
             f'<div class="selo" style="background:{cor}">{selo}</div></div>'
             f'<div class="arroba">@dra.camillawanderley</div>')
    html = (f'<!doctype html><html><head><meta charset="utf-8"><style>{CSS}</style></head>'
            f'<body><div class="p">{corpo}</div></body></html>')
    hp = os.path.join(AQUI, f"{id_}.html")
    open(hp, "w", encoding="utf-8").write(html)
    png = os.path.join(AQUI, f"capa-{id_}.png")
    subprocess.run([CHROME, "--headless=new", f"--user-data-dir={AQUI}/.chrome-render", "--hide-scrollbars",
                    "--virtual-time-budget=6000", "--allow-file-access-from-files", "--window-size=1080,1920",
                    f"--screenshot={png}", "file:///" + hp.replace(os.sep, "/")], capture_output=True)
    os.remove(hp)
    print("ok", png)


if __name__ == "__main__":
    import shutil
    for c in CAPAS:
        capa(*c)
    shutil.rmtree(f"{AQUI}/.chrome-render", ignore_errors=True)
