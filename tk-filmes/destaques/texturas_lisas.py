"""Fundos lisos (sem veio): mogno, mogno escuro e dourado liso. Só uma luz suave, com grão mínimo contra faixas."""
from pathlib import Path
import numpy as np
from PIL import Image
OUT = Path(__file__).parent / "texturas"; W, H = 1080, 1920
y, x = np.mgrid[0:H, 0:W].astype(np.float32)
d = np.sqrt(((x - W * .42) / W) ** 2 + ((y - H * .44) / W) ** 2)      # luz vindo de cima à esquerda
grao = np.random.default_rng(3).normal(0, 1.2, (H, W, 1)).astype(np.float32)

def liso(c_luz, c_borda, nome):
    t = np.clip(d / .75, 0, 1)[..., None] ** 1.3
    img = np.array(c_luz, np.float32) + (np.array(c_borda, np.float32) - np.array(c_luz, np.float32)) * t + grao
    Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).save(OUT / nome, quality=95)

liso((140, 66, 42), (74, 30, 18), "madeira-nogueira.jpg")    # mogno avermelhado
liso((92, 40, 26), (40, 16, 10), "madeira-escura.jpg")      # mogno escuro
liso((236, 196, 124), (150, 98, 46), "dourado-escovado.jpg") # dourado liso
print("ok")
