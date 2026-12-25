"""Tabela de cor HDR (HLG, BT.2020) do iPhone -> SDR BT.709, pros clipes IMG_27xx/28xx. Branco de referência (75% HLG) vira 72% da
tela e o que passa disso é comprimido, sem estourar. Uso: python hlg.py -> hlg709.cube"""
import os, numpy as np
n = 33; g = np.linspace(0, 1, n); B, G, R = np.meshgrid(g, g, g, indexing="ij"); x = np.stack([R, G, B], -1).reshape(-1, 3)
a, b, c = .17883277, .28466892, .55991073
E = np.where(x <= .5, x ** 2 / 3, (np.exp((x - c) / a) + b) / 12)
Y = E @ [.2627, .678, .0593]; d = E * np.maximum(Y, 1e-6)[:, None] ** .2 / .203 * .46
p = d.max(1); k = .6; q = np.where(p > k, k + (1 - k) * np.tanh((p - k) / (1 - k) * .75), p); d = d * (q / np.maximum(p, 1e-6))[:, None]
M = np.array([[1.6605, -.5876, -.0728], [-.1246, 1.1329, -.0083], [-.0182, -.1006, 1.1187]])
o = np.clip(d @ M.T, 0, 1) ** (1 / 2.4)
with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "hlg709.cube"), "w") as f: f.write(f"LUT_3D_SIZE {n}\n" + "\n".join("%.5f %.5f %.5f" % tuple(v) for v in o))