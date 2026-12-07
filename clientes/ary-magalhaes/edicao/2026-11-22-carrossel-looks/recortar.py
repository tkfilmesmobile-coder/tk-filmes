"""Recorta a Ary do fundo nas fotos e quadros 4K dos looks da Legbox (RobustVideoMatting, ONNX na CPU, roda no PC).
Foto parada: o mesmo quadro passa várias vezes pelo modelo pra memória dele assentar.
Saída: ../video/public/carrossel-looks/<nome>.png (RGBA, cortado na caixa da pessoa) + caixas.json
Modelo: %LOCALAPPDATA%/Programs/modelos/rvm_mobilenetv3_fp32.onnx (github.com/PeterL1n/RobustVideoMatting, v1.0.0)
Uso: python recortar.py [nome ...]
"""
import json, os, sys
import cv2
import numpy as np
import onnxruntime as ort
from PIL import Image, ImageOps

AQUI = os.path.dirname(os.path.abspath(__file__))
FOTOS = os.path.join(AQUI, "fotos")
SAIDA = os.path.join(AQUI, "..", "video", "public", "carrossel-looks")
MODELO = os.path.join(os.environ["LOCALAPPDATA"], "Programs", "modelos", "rvm_mobilenetv3_fp32.onnx")
LISTA = {
    # look 1 · verde de banana (quadros 4K do IMG_6707/6708)
    "verde-frente": "verde-frente.jpg", "verde-costas": "verde-costas.jpg",
    "verde-frente2": "verde-frente2.jpg", "verde-costas2": "verde-costas2.jpg",
    "verde-close": "verde-close.jpg", "verde-close2": "verde-close2.jpg",
    # look 2 · vermelho e preto (fotos da diária)
    "verm-frente": "IMG_1027.JPG", "verm-frente2": "IMG_1032.JPG", "verm-costas": "IMG_1035.JPG",
    "verm-costas2": "IMG_1034.JPG", "verm-close": "IMG_1030.JPG", "verm-close2": "verm-close2.jpg",
    # look 3 · oncinha (quadros 4K do IMG_1038/1039)
    "onca-frente": "onca-frente.jpg", "onca-frente2": "onca-frente2.jpg",
    "onca-costas": "onca-costas.jpg", "onca-costas2": "onca-costas2.jpg",
    # v2 (2026-11-22, a Talyta não gostou das poses): poses novas; as "main" ficam com o fundo original da foto
    "onca-main1": "onca-main1.jpg", "onca-main2": "onca-main2.jpg", "onca-back1": "onca-back1.jpg",
    "verde-main1": "verde-main1.jpg", "verde-main2": "IMG_6712.HEIC", "verde-back2": "IMG_6711.HEIC",
    "verm-main1": "IMG_1028.JPG", "verm-main2": "IMG_1033.JPG",
    # só fotos tiradas (Talyta, 2026-11-22: nada de quadro de vídeo no carrossel)
    "verm-main3": "IMG_1029.JPG", "verm-back3": "IMG_1036.JPG", "verde-lado": "IMG_6710.HEIC",
}
# fotos principais: além do recorte, sai a foto inteira (fundo original) pra ficar atrás de tudo
PRINCIPAIS = {"onca-main1", "onca-main2", "verde-main1", "verde-main2", "verm-main1", "verm-main2", "verm-main3", "verde-back2"}
try:
    import pillow_heif; pillow_heif.register_heif_opener()
except ImportError:
    pass

opc = ort.SessionOptions(); opc.intra_op_num_threads = max(2, (os.cpu_count() or 4) - 2)
sess = ort.InferenceSession(MODELO, opc, providers=["CPUExecutionProvider"])
os.makedirs(SAIDA, exist_ok=True)
cx = os.path.join(SAIDA, "caixas.json")
caixas = json.load(open(cx)) if os.path.exists(cx) else {}

for nome, arq in LISTA.items():
    if sys.argv[1:] and nome not in sys.argv[1:]:
        continue
    im = ImageOps.exif_transpose(Image.open(os.path.join(FOTOS, arq))).convert("RGB")
    rgb = np.array(im)
    H, W = rgb.shape[:2]
    src = (rgb.astype(np.float32) / 255).transpose(2, 0, 1)[None]
    rec = [np.zeros((1, 1, 1, 1), np.float32)] * 4
    dr = np.array([min(0.4, 1024 / max(H, W))], np.float32)
    for _ in range(8):
        _, pha, *rec = sess.run(None, {"src": src, "r1i": rec[0], "r2i": rec[1], "r3i": rec[2], "r4i": rec[3], "downsample_ratio": dr})
    a = np.clip((pha[0, 0] - 0.06) / 0.88, 0, 1)
    # só a maior mancha (a Ary); tira sobra de vaso/planta
    duro = (a > 0.5).astype(np.uint8)
    n, rot, st, _ = cv2.connectedComponentsWithStats(duro)
    if n > 1:
        maior = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))
        a = a * cv2.dilate((rot == maior).astype(np.uint8), np.ones((15, 15), np.uint8))
    ys, xs = np.where(a > 0.5)
    x0, x1, y0, y1 = int(xs.min()), int(xs.max()) + 1, int(ys.min()), int(ys.max()) + 1
    rgba = np.dstack([rgb, (a * 255).astype(np.uint8)])[y0:y1, x0:x1]
    Image.fromarray(rgba, "RGBA").save(os.path.join(SAIDA, nome + ".png"), optimize=True)
    caixas[nome] = {"w": x1 - x0, "h": y1 - y0, "fonteW": W, "fonteH": H, "x0": x0, "y0": y0}
    if nome in PRINCIPAIS:
        im.save(os.path.join(SAIDA, f"fundo-{nome}.jpg"), quality=92)
    print(nome, caixas[nome], flush=True)
json.dump(caixas, open(cx, "w"), indent=1)
