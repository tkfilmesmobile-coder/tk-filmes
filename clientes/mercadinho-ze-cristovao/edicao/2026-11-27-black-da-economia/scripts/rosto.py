"""Caixa do rosto (cabeça com folga) a cada 3 quadros, em pixels 1080x1920. Uso: python rosto.py <video> <saida.json>
Sai a lista {t, caixa:[x0,y0,x1,y1]} e, por janela de 0,5 s, a caixa que cobre o rosto naquele trecho."""
import json
import os
import sys

import cv2

modelo = os.path.expandvars(r"%LOCALAPPDATA%\Programs\modelos\yunet.onnx")
cap = cv2.VideoCapture(sys.argv[1])
fps = cap.get(cv2.CAP_PROP_FPS)
det = None
pontos, n = [], 0
while True:
    ok, img = cap.read()
    if not ok:
        break
    if n % 3 == 0:
        h, w = img.shape[:2]
        esc = 540 / w
        peq = cv2.resize(img, (540, int(h * esc)))
        if det is None:
            det = cv2.FaceDetectorYN.create(modelo, "", (peq.shape[1], peq.shape[0]), 0.6)
        _, faces = det.detect(peq)
        if faces is not None and len(faces):
            x, y, fw, fh = max(faces, key=lambda r: r[2] * r[3])[:4] / esc
            # cabeça inteira: folga pro cabelo em cima e pro queixo
            caixa = [x - fw * 0.25, y - fh * 0.45, x + fw * 1.25, y + fh * 1.2]
            pontos.append({"t": round(n / fps, 2), "caixa": [round(v) for v in caixa]})
        else:
            pontos.append({"t": round(n / fps, 2), "caixa": None})
    n += 1
janelas = {}
for p in pontos:
    if p["caixa"]:
        k = int(p["t"] * 2) / 2
        c = janelas.setdefault(k, list(p["caixa"]))
        janelas[k] = [min(c[0], p["caixa"][0]), min(c[1], p["caixa"][1]), max(c[2], p["caixa"][2]), max(c[3], p["caixa"][3])]
json.dump({"pontos": pontos, "janelas": janelas}, open(sys.argv[2], "w"), indent=1)
for k in sorted(janelas):
    print(f"{k:5.1f}s  x {janelas[k][0]:5d}-{janelas[k][2]:5d}   y {janelas[k][1]:5d}-{janelas[k][3]:5d}")
sem = [p["t"] for p in pontos if not p["caixa"]]
print("sem rosto detectado em:", sem[:60])
