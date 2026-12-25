"""Quadros de um trecho escolhido (clipe:início:duração), 8 por linha, já com a cor convertida. Uso: python janela.py <saida.jpg> clipe:ini:dur ..."""
import os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
import cv2, numpy as np
from montar import AQUI, FF, clipe, cor
def linha(a):
    n, i, d = a.split(":"); i, d = float(i), float(d); q = []
    for k in range(8):
        t = i + d * k / 7.3
        r = subprocess.run([FF, "-v", "error", "-ss", f"{t:.2f}", "-i", clipe(n), "-frames:v", "1", "-vf", cor(n) + "scale=225:400", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], capture_output=True, cwd=AQUI).stdout
        im = np.frombuffer(r, np.uint8).reshape(400, 225, 3).copy() if len(r) == 270000 else np.zeros((400, 225, 3), np.uint8)
        cv2.putText(im, f"{t:.1f}", (4, 394), 0, .6, (0, 255, 255), 2); q.append(im)
    f = np.hstack(q); cv2.putText(f, a, (4, 18), 0, .55, (0, 255, 0), 2); return f
with ThreadPoolExecutor(6) as ex: L = list(ex.map(linha, sys.argv[2:]))
L += [np.zeros_like(L[0])] * (len(L) % 2); cv2.imwrite(sys.argv[1], np.vstack([np.hstack(L[i:i + 2]) for i in range(0, len(L), 2)]), [1, 85])