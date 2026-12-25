"""Confere cada troca de imagem no vídeo pronto: 3 quadros antes e 3 depois, com a legenda por cima (pega legenda que sobra no rosto).
Uso: python trocas.py <vid> <mp4> <saida.jpg>"""
import sys, os, cv2, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from trechos import VIDEOS
vid, mp4, saida = sys.argv[1:4]
t, cortes = 0., []
for tr in VIDEOS[vid]:
    ini = t; d = tr["dur"] if "dur" in tr else tr["som"][2] - tr["som"][1]
    for im in tr["img"]:
        if t > 0: cortes.append(t)
        t = t + im[3] if im[3] else ini + d
    t = ini + d
c = cv2.VideoCapture(mp4); fps = c.get(5); quadros = {}
quer = {max(0, round(x * fps) + k) for x in cortes for k in range(-3, 3)}
i = 0
while True:
    ok, q = c.read()
    if not ok: break
    if i in quer: quadros[i] = cv2.resize(q, (200, 356))
    i += 1
linhas = []
for x in cortes:
    l = np.hstack([quadros.get(round(x * fps) + k, np.zeros((356, 200, 3), np.uint8)) for k in range(-3, 3)])
    cv2.putText(l, "%.2f" % x, (6, 345), 0, .8, (0, 255, 255), 2); linhas.append(np.hstack([l, np.zeros((356, 12, 3), np.uint8)]))
while len(linhas) % 2: linhas.append(np.zeros_like(linhas[0]))
cv2.imwrite(saida, np.vstack([np.hstack(linhas[k:k + 2]) for k in range(0, len(linhas), 2)])); print(vid, len(cortes), "trocas")