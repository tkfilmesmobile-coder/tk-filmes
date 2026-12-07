"""Folha de conferência: quadros do vídeo editado a cada N s com o contorno do rosto (medido no bruto) em vermelho.
Uso: python conferir_rosto.py <editado.mp4> <rosto.json> <saida.jpg> [passo_s] [mapa_tempo]
mapa_tempo (opcional) é um JSON [[t_ed_ini, t_ed_fim, t_bruto_ini], ...] quando o editado reordena o bruto (vídeo 1)."""
import json
import sys

import cv2
import numpy as np

ed, rj, saida = sys.argv[1], sys.argv[2], sys.argv[3]
passo = float(sys.argv[4]) if len(sys.argv) > 4 else 0.5
mapa = json.loads(sys.argv[5]) if len(sys.argv) > 5 else None
pontos = [p for p in json.load(open(rj))["pontos"] if p["caixa"]]


def rosto(t):
    p = min(pontos, key=lambda q: abs(q["t"] - t))
    if abs(p["t"] - t) > 0.15:
        return None
    x0, y0, x1, y1 = p["caixa"]
    fw, fh = (x1 - x0) / 1.5, (y1 - y0) / 1.65
    return int(x0 + 0.25 * fw), int(y0 + 0.45 * fh), int(x1 - 0.25 * fw), int(y1 - 0.2 * fh)


cap = cv2.VideoCapture(ed)
fps = cap.get(cv2.CAP_PROP_FPS)
total = cap.get(cv2.CAP_PROP_FRAME_COUNT) / fps
quadros = []
t = 0.25
while t < total:
    cap.set(cv2.CAP_PROP_POS_FRAMES, int(t * fps))
    ok, img = cap.read()
    if not ok:
        break
    tb = t
    if mapa:
        tb = None
        for a, b, c in mapa:
            if a <= t < b:
                tb = c + (t - a)
    r = rosto(tb) if tb is not None else None
    if r:
        cv2.rectangle(img, r[:2], r[2:], (0, 0, 255), 6)
    cv2.putText(img, f"{t:.1f}s", (20, 80), cv2.FONT_HERSHEY_SIMPLEX, 2.4, (0, 255, 255), 6)
    quadros.append(cv2.resize(img, (270, 480)))
    t += passo
col = 12
while len(quadros) % col:
    quadros.append(np.zeros_like(quadros[0]))
linhas = [np.hstack(quadros[i:i + col]) for i in range(0, len(quadros), col)]
cv2.imwrite(saida, np.vstack(linhas), [cv2.IMWRITE_JPEG_QUALITY, 82])
print(saida, len(quadros))
