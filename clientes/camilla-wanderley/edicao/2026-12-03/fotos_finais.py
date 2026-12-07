"""Copia do Drive as fotos de fecho dos vlogs, endireita, reduz (lado maior 1920) e aplica o color grade CAMILLA.
Saída: perfil-video/public/midia/2026-12-03/fotos/<IMG>.jpg. Uso: python fotos_finais.py 2026-11-19:IMG_1919 2026-12-03:IMG_2603"""
import os, sys
import cv2, numpy as np
from PIL import Image, ImageOps
AQUI = os.path.dirname(os.path.abspath(__file__))
PV = os.path.normpath(os.path.join(AQUI, "..", "perfil-video"))
sys.path.insert(0, os.path.join(PV, "scripts"))
import grade  # noqa: E402
DEST = os.path.join(PV, "public", "midia", "2026-12-03", "fotos")
os.makedirs(DEST, exist_ok=True)
for item in sys.argv[1:]:
    dia, nome = item.split(":")
    src = os.path.join(r"H:\Meu Drive\Dra. Camilla Wanderlley\BRUTO\FOTOS", f"{dia} · Diária consultório", nome + ".JPG")
    im = ImageOps.exif_transpose(Image.open(src)).convert("RGB"); im.thumbnail((1920, 1920))
    img = cv2.cvtColor(np.asarray(im), cv2.COLOR_RGB2BGR)
    amostra = [cv2.resize(img, (540, int(540 * img.shape[0] / img.shape[1]))).astype("float32") / 255]
    ganho, expo = grade.correcao_clipe(amostra, grade.LOOKS["CAMILLA"]["alvo_branco"])
    cv2.imwrite(os.path.join(DEST, nome + ".jpg"), grade.grade_quadro(img, ganho, expo, grade.rostos_q(img)), [cv2.IMWRITE_JPEG_QUALITY, 92])
    print(nome, img.shape)
