"""Folha de quadros de muitos vídeos, pra escolher imagem de apoio. Uma linha por vídeo, 8 quadros com o tempo escrito.
Uso: python banco.py <saida_prefixo> <linhas_por_folha> <pasta ou arquivo> ..."""
import glob, os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
import cv2, numpy as np
FF = os.path.join(os.environ["LOCALAPPDATA"], "CapCut", "Apps", "9.6.0.4097", "ffmpeg.exe")
NQ = int(os.environ.get("QUADROS", 8)); pre, por = sys.argv[1], int(sys.argv[2]); arqs = []
for a in sys.argv[3:]:
    arqs += sorted(p for p in glob.glob(os.path.join(glob.escape(a), "*")) if p.lower().endswith((".mov", ".mp4"))) if os.path.isdir(a) else [a]
def linha(p):
    i = subprocess.run([FF, "-hide_banner", "-i", p], capture_output=True, text=True, encoding="utf-8", errors="replace").stderr
    m = re.search(r"Duration: (\d+):(\d+):([\d.]+)", i)
    if not m: return None
    d = int(m[1]) * 3600 + int(m[2]) * 60 + float(m[3]); q = []
    for k in range(NQ):
        t = d * (k + .5) / NQ
        r = subprocess.run([FF, "-v", "error", "-ss", f"{t:.2f}", "-i", p, "-frames:v", "1", "-vf", "scale=190:338:force_original_aspect_ratio=decrease,pad=190:338:-1:-1", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], capture_output=True).stdout
        im = np.frombuffer(r, np.uint8).reshape(338, 190, 3).copy() if len(r) == 190 * 338 * 3 else np.zeros((338, 190, 3), np.uint8)
        cv2.putText(im, f"{t:.1f}", (4, 332), 0, .6, (0, 255, 255), 2); q.append(im)
    f = np.hstack(q); cv2.putText(f, os.path.basename(p)[:60], (4, 18), 0, .55, (0, 255, 0), 2); return f
with ThreadPoolExecutor(6) as ex: L = [x for x in ex.map(linha, arqs) if x is not None]
if NQ > 8: L = [np.vstack([x[:, :x.shape[1] // 2], x[:, x.shape[1] // 2:]]) for x in L]
for n in range(0, len(L), por * 2):
    b = L[n:n + por * 2]; b += [np.zeros_like(L[0])] * (len(b) % 2)
    cv2.imwrite(f"{pre}-{n // (por * 2) + 1}.jpg", np.vstack([np.hstack(b[i:i + 2]) for i in range(0, len(b), 2)]), [1, 82]); print(f"{pre}-{n // (por * 2) + 1}.jpg", len(b))