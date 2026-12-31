"""Papel marfim com fibras (como o cartão do vídeo de abertura), em ladrilho sem emenda.
Saída: img/papel.webp (768 px). Uso: python _fonte/papel.py"""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
rng = np.random.default_rng(7)
N, ESC = 768, 2                                   # desenha em 2x e reduz (fibras finas, sem serrilhado)
W = N * ESC
base = np.array([245, 240, 230], np.float32)      # marfim do manual (#F5F0E6)
# grão: ruído em duas escalas, repetível nas bordas (soma de senos com fase aleatória)
y, x = np.mgrid[0:N, 0:N] / N * 2 * np.pi
nuvem = sum(np.sin(x * fx + y * fy + rng.uniform(0, 6.3)) / (fx * fx + fy * fy) ** .5
            for fx, fy in rng.integers(2, 11, (18, 2)))
nuvem = (nuvem - nuvem.mean()) / nuvem.std()
fino = rng.normal(0, 1, (N, N))
fino = np.asarray(Image.fromarray(((fino * 30) + 128).clip(0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(.6)), np.float32) - 128
img = base[None, None, :] + nuvem[..., None] * 1.1 + fino[..., None] * .09
camada = Image.new('RGBA', (W, W), (0, 0, 0, 0))
d = ImageDraw.Draw(camada)
def fibra(cor, alfa, n, comp):
    for _ in range(n):
        x0, y0 = rng.uniform(0, W, 2)
        ang = rng.uniform(0, np.pi); L = rng.uniform(*comp) * ESC; curva = rng.uniform(-.9, .9)
        pts = []
        for t in np.linspace(0, 1, 12):
            a = ang + curva * t
            pts.append((x0 + np.cos(a) * L * t, y0 + np.sin(a) * L * t))
        larg = max(1, int(rng.uniform(1, 2.2) * ESC / 1.4))
        for dx in (-W, 0, W):                     # repete nas bordas: ladrilho sem emenda
            for dy in (-W, 0, W):
                d.line([(p[0] + dx, p[1] + dy) for p in pts], fill=cor + (int(alfa * rng.uniform(.5, 1)),), width=larg)
fibra((150, 128, 96), 120, 70, (8, 22))           # fibras douradas/cor de palha
fibra((120, 112, 90), 70, 25, (5, 12))
fibra((255, 255, 250), 150, 30, (10, 26))         # fibras brancas, quase invisíveis
camada = camada.resize((N, N), Image.LANCZOS)
fundo = Image.fromarray(img.clip(0, 255).astype(np.uint8), 'RGB').convert('RGBA')
fundo.alpha_composite(camada)
fundo.convert('RGB').save('img/papel.webp', quality=82, method=6)
print('ok img/papel.webp')
