"""Bordas de papel rasgado com fibras (Manual de Direção de Arte, seção 08):
irregularidade natural (ruído fractal, sem onda repetida), franja de fibras claras onde o papel
rasgou e sombra discreta sobre o papel de baixo. Saída com transparência, uma por tom de seção.

Uso: python _fonte/rasgado.py   →  img/rasgo-claro.webp, img/rasgo-oliva.webp, img/rasgo-areia.webp
                                    img/canto-papel.webp (pedaço de papel champanhe para o convite)
"""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ESC = 2                     # desenha em 2x e reduz
W, H = 1600, 96             # tamanho final de cada borda
TONS = {                    # cor do papel · cor da franja de fibra (o miolo do papel que aparece no rasgo)
    "claro": ((250, 248, 242), (255, 255, 252)),
    "oliva": ((112, 116, 70), (226, 214, 190)),     # #707446: oliva das seções (contraste AA)
    "areia": ((237, 229, 216), (250, 246, 238)),
}


def fractal(n, rng, oitavas=7, base=3, queda=.55):
    """Ruído 1D por interpolação de pontos aleatórios em várias escalas (nada periódico)."""
    out = np.zeros(n)
    amp, freq = 1.0, base
    for _ in range(oitavas):
        pts = rng.normal(0, 1, freq + 2)
        out += np.interp(np.linspace(0, freq, n), np.arange(freq + 2), pts) * amp
        amp *= queda
        freq *= 2
    return out / np.abs(out).max()


def grao(w, h, rng, forca):
    g = rng.normal(0, 1, (h, w)).astype(np.float32)
    g = np.asarray(Image.fromarray(((g * 40) + 128).clip(0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(.7)), np.float32) - 128
    return g / 40 * forca


def borda(tom, semente):
    cor, fibra = TONS[tom]
    rng = np.random.default_rng(semente)
    w, h = W * ESC, H * ESC
    x = np.arange(w)
    linha = h * .46 + fractal(w, rng, base=4, queda=.5) * h * .27 + fractal(w, rng, oitavas=3, base=60, queda=.5) * h * .025
    franja = linha + (7 + fractal(w, rng, base=10) * 5 + rng.uniform(0, 1.2, w)) * ESC   # largura da fibra exposta
    yy = np.arange(h)[:, None]
    papel = (yy >= franja[None, :]).astype(np.float32)
    fib = ((yy >= linha[None, :]) & (yy < franja[None, :])).astype(np.float32)

    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    # sombra discreta sobre o papel de baixo
    sombra = Image.fromarray(((yy >= linha[None, :] - 1 * ESC) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(4 * ESC))
    som = np.asarray(sombra, np.float32) / 255 * .22
    img = Image.fromarray(np.dstack([np.full((h, w, 3), (40, 36, 24), np.uint8), (som * 255).astype(np.uint8)]), "RGBA")
    # franja de fibras (a parte "felpuda" do rasgo)
    cf = np.array(fibra, np.float32)
    tex = grao(w, h, rng, 10)
    franja_rgba = np.dstack([(cf[None, None, :] + tex[..., None]).clip(0, 255), fib * 255]).astype(np.uint8)
    img.alpha_composite(Image.fromarray(franja_rgba, "RGBA"))
    # pelinhos soltos saindo da borda
    d = ImageDraw.Draw(img)
    for _ in range(int(w * .55)):
        x0 = rng.uniform(0, w)
        y0 = np.interp(x0, x, linha) + rng.uniform(-.5, 2.5) * ESC
        ang = rng.uniform(-np.pi * .95, -np.pi * .05)
        L = rng.uniform(2, 8) * ESC
        a = int(rng.uniform(90, 220))
        d.line([(x0, y0), (x0 + np.cos(ang) * L, y0 + np.sin(ang) * L)], fill=tuple(int(v) for v in fibra) + (a,), width=1)
    # o papel em si, com grão leve
    cp = np.array(cor, np.float32)
    papel_rgba = np.dstack([(cp[None, None, :] + grao(w, h, rng, 3)[..., None]).clip(0, 255), papel * 255]).astype(np.uint8)
    pp = Image.fromarray(papel_rgba, "RGBA").filter(ImageFilter.GaussianBlur(.35))
    img.alpha_composite(pp)
    img = img.resize((W, H), Image.LANCZOS)
    img.save(f"img/rasgo-{tom}.webp", quality=84, method=6)
    print(f"ok img/rasgo-{tom}.webp")


def canto_papel():
    """Pedaço de papel champanhe com duas bordas rasgadas, para o canto inferior esquerdo do convite."""
    rng = np.random.default_rng(41)
    w, h = 460 * ESC, 300 * ESC
    cor, fibra = np.array((225, 213, 195), np.float32), (246, 240, 228)
    yy, xx = np.mgrid[0:h, 0:w]
    topo = h * .3 + fractal(w, rng, oitavas=5) * h * .08            # borda de cima, rasgada
    dir_ = w * .78 + fractal(h, rng, oitavas=5) * w * .045          # borda da direita, rasgada
    dentro_f = (yy >= topo[None, :]) & (xx <= dir_[:, None])
    dentro_p = (yy >= topo[None, :] + 5 * ESC) & (xx <= dir_[:, None] - 5 * ESC)
    som = np.asarray(Image.fromarray((dentro_f * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(6 * ESC)), np.float32) / 255
    img = Image.fromarray(np.dstack([np.full((h, w, 3), (50, 42, 28), np.uint8), (som * .28 * 255).astype(np.uint8)]), "RGBA")
    img = img.transform(img.size, Image.AFFINE, (1, 0, -2 * ESC, 0, 1, -4 * ESC))
    tex = grao(w, h, rng, 9)
    fr = np.dstack([(np.array(fibra, np.float32) + tex[..., None]).clip(0, 255), dentro_f * 255]).astype(np.uint8)
    img.alpha_composite(Image.fromarray(fr, "RGBA"))
    pa = np.dstack([(cor + grao(w, h, rng, 4)[..., None]).clip(0, 255), dentro_p * 255]).astype(np.uint8)
    img.alpha_composite(Image.fromarray(pa, "RGBA").filter(ImageFilter.GaussianBlur(.4)))
    img = img.resize((w // ESC, h // ESC), Image.LANCZOS)
    img.save("img/canto-papel.webp", quality=84, method=6)
    print("ok img/canto-papel.webp")


if __name__ == "__main__":
    for i, tom in enumerate(TONS):
        borda(tom, 100 + i * 17)
    canto_papel()
