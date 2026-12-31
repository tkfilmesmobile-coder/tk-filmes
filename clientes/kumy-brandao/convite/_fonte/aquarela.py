"""Gera as aquarelas florais do convite (FLUX.1 no Hugging Face, cota grátis) e tira o fundo branco.

Uso (com o Python do motion-veo, que já tem gradio_client, Pillow e numpy):
  python _fonte/aquarela.py gerar  --nome canto-a --prompt "..." [--seed 7] [--w 1024 --h 1024] [--modelo dev|schnell]
  python _fonte/aquarela.py recortar --nome canto-a [--max 900]

"gerar" salva o original em _fonte/brutos/<nome>.webp.
"recortar" separa a tinta do papel branco (alfa real, como uma aquarela escaneada),
corta as sobras e salva img/<nome>.webp com transparência, pronta pro site.
"""
import argparse
import shutil
import sys
import time
from pathlib import Path

import numpy as np
from PIL import Image

RAIZ = Path(__file__).resolve().parent.parent
BRUTOS = RAIZ / "_fonte" / "brutos"
SAIDA = RAIZ / "img"

ESTILO = (
    " Loose delicate hand-painted watercolor illustration for fine wedding stationery, soft translucent washes, "
    "visible paper-like watercolor blooms and gentle edges, muted natural palette of olive green, sage green, "
    "eucalyptus blue-green, ivory and white flowers with very subtle warm cream centers, isolated on a pure flat "
    "white background, no paper texture in the background, no frame, no border, no text, no watermark."
)


def gerar(a):
    from gradio_client import Client
    espacos = {"schnell": "black-forest-labs/FLUX.1-schnell", "dev": "black-forest-labs/FLUX.1-dev"}
    cliente = Client(espacos[a.modelo], verbose=False)
    t0 = time.time()
    kw = dict(prompt=a.prompt + ESTILO, seed=a.seed, randomize_seed=a.seed == 0, width=a.w, height=a.h, api_name="/infer")
    if a.modelo == "dev":
        kw.update(guidance_scale=3.5, num_inference_steps=28)
    else:
        kw.update(num_inference_steps=4)
    res = cliente.predict(**kw)
    img, seed = res if isinstance(res, (list, tuple)) else (res, None)
    caminho = img["path"] if isinstance(img, dict) else img
    BRUTOS.mkdir(parents=True, exist_ok=True)
    destino = BRUTOS / f"{a.nome}.webp"
    shutil.copy(caminho, destino)
    print(f"ok: {destino.name} | seed {seed} | {time.time() - t0:.0f}s")


def recortar(a):
    out = recortar_img(Image.open(BRUTOS / f"{a.nome}.webp").convert("RGB"))
    out.thumbnail((a.max, a.max), Image.LANCZOS)
    SAIDA.mkdir(parents=True, exist_ok=True)
    destino = SAIDA / f"{a.nome}.webp"
    out.save(destino, "WEBP", quality=86, method=6)
    print(f"ok: img/{destino.name} {out.size} {destino.stat().st_size // 1024} KB")


def suavizar(rgba):
    """Manual de arte: pétalas claras e miolos discretos. Tira a força do amarelo/laranja."""
    import colorsys  # noqa: F401  (só pra deixar claro o espaço de cor)
    a = np.asarray(rgba).astype(np.float32) / 255
    rgb, al = a[..., :3], a[..., 3:]
    mx, mn = rgb.max(2), rgb.min(2)
    sat = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1e-3), 0)
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    amarelo = (r >= g) & (g > b) & (sat > .12)          # matizes de laranja a amarelo
    cinza = rgb.mean(2, keepdims=True)
    novo = np.where(amarelo[..., None], cinza + (rgb - cinza) * .38, rgb)
    novo = np.where(amarelo[..., None], novo * .9 + .1 * np.array([.96, .95, .9]), novo)
    return Image.fromarray((np.dstack([novo, al[..., 0]]) * 255).clip(0, 255).astype(np.uint8), "RGBA")


def recortar_img(im):
    c = np.asarray(im).astype(np.float32) / 255.0
    # Fundo: o branco mais claro da imagem (canto), para não depender de branco perfeito
    fundo = np.percentile(c.reshape(-1, 3), 99.5, axis=0).clip(0.9, 1.0)
    tinta = np.clip(1.0 - c / fundo, 0, 1)                 # quanto cada canal "escureceu" o papel
    alfa = tinta.max(axis=2)
    alfa = np.clip((alfa - 0.035) / (1 - 0.035), 0, 1)     # some o ruído quase branco
    alfa = alfa ** 0.85                                    # devolve corpo às lavadas claras
    seguro = np.maximum(alfa, 1e-3)[..., None]
    cor = np.clip(1.0 - (1.0 - c / fundo) / seguro, 0, 1)  # cor "pura" da tinta, antes de cair no papel

    # Pétalas brancas: o que fica DENTRO do contorno do desenho é papel pintado de branco,
    # não fundo. Fecha as frestas, preenche por fora (inundação a partir da borda) e
    # devolve a cor original com alfa cheio nesses miolos.
    from PIL import ImageDraw, ImageFilter
    tracos = Image.fromarray(((alfa > 0.06) * 255).astype(np.uint8), "L").filter(ImageFilter.MaxFilter(7))
    pad = Image.new("L", (tracos.width + 2, tracos.height + 2), 0)
    pad.paste(tracos, (1, 1))
    ImageDraw.floodfill(pad, (0, 0), 128)
    dentro = np.asarray(pad)[1:-1, 1:-1] != 128               # tudo que a inundação de fora não alcançou
    dentro = np.asarray(Image.fromarray((dentro * 255).astype(np.uint8)).filter(ImageFilter.MinFilter(7))
                        .filter(ImageFilter.GaussianBlur(1.2))).astype(np.float32) / 255.0
    # Só vira pétala o miolo que tem um pingo de tinta creme; vão de papel branco puro entre folhas continua vazado
    creme = np.clip((tinta.max(axis=2) - 0.012) / 0.03, 0, 1)
    creme = np.asarray(Image.fromarray((creme * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(3))
                       .filter(ImageFilter.GaussianBlur(1.5))).astype(np.float32) / 255.0
    dentro = dentro * creme
    alfa_f = np.maximum(alfa, dentro)
    cor = cor * (alfa / np.maximum(alfa_f, 1e-3))[..., None] + c * (1 - alfa / np.maximum(alfa_f, 1e-3))[..., None]
    alfa = alfa_f
    rgba = np.dstack([np.clip(cor, 0, 1), alfa]) * 255
    out = Image.fromarray(rgba.astype(np.uint8), "RGBA")
    caixa = out.getchannel("A").point(lambda v: 255 if v > 8 else 0).getbbox()
    if caixa:
        out = out.crop(caixa)
    return suavizar(out)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("acao", choices=["gerar", "recortar"])
    ap.add_argument("--nome", required=True)
    ap.add_argument("--prompt", default="")
    ap.add_argument("--modelo", choices=["dev", "schnell"], default="dev")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--w", type=int, default=1024)
    ap.add_argument("--h", type=int, default=1024)
    ap.add_argument("--max", type=int, default=900)
    a = ap.parse_args()
    try:
        gerar(a) if a.acao == "gerar" else recortar(a)
    except Exception as erro:  # mensagem curta, sem despejar o erro inteiro
        print(f"falhou: {type(erro).__name__}: {str(erro)[:300]}")
        sys.exit(1)
