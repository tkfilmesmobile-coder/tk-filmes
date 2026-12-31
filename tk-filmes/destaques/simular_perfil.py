"""Põe as capas de cada opção no print do perfil, sem mexer no resto. Troca também os nomes."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
AQUI = Path(__file__).parent; OP = AQUI / "opcoes-2026-12-17"
BASE = Image.open(AQUI / "perfil-atual-2026-12-17.png").convert("RGB")
NOMES = ["Feedbacks", "Estudos", "Processo", "Clientes", "Indicações", "Renova", "Mitos"]
CX0, PASSO, CY, R = 173.75, 121.2, 486, 45          # centros e raio da foto no print
FUNDO, TEXTO = (12, 16, 20), (245, 245, 245)
FONTE = ImageFont.truetype("C:/Windows/Fonts/seguisb.ttf", 15)
SETA = (925, 498, 16)                                # botão ">" que fica por cima do 7º

def circulo(png, d):
    im = Image.open(png).convert("RGB").crop((0, 420, 1080, 1500))  # o Instagram usa o centro
    s = d * 4; im = im.resize((s, s), Image.LANCZOS)
    m = Image.new("L", (s, s), 0); ImageDraw.Draw(m).ellipse((0, 0, s - 1, s - 1), fill=255)
    return im.resize((d, d), Image.LANCZOS), m.resize((d, d), Image.LANCZOS)

import sys
for op in (sys.argv[1] if len(sys.argv) > 1 else "abcd"):
    out = BASE.copy(); dr = ImageDraw.Draw(out)
    for i, nome in enumerate(NOMES):
        cx = CX0 + i * PASSO; d = 2 * R + 2
        capa, mask = circulo(OP / f"{op}-{i+1:02d}.png", d)
        out.paste(capa, (round(cx - d / 2), round(CY - d / 2)), mask)
        dr.rectangle((cx - 60, 546, cx + 60, 574), fill=FUNDO)
        dr.text((cx, 560), nome, font=FONTE, fill=TEXTO, anchor="mm")
    x, y, r = SETA                                   # devolve a seta original
    m = Image.new("L", BASE.size, 0); ImageDraw.Draw(m).ellipse((x - r, y - r, x + r, y + r), fill=255)
    out.paste(BASE, (0, 0), m)
    out.save(OP / f"perfil-{op}.png")
print("ok")
