"""Vídeo da confraternização (28/12/2026): frase no preto, preparação, explosão com a equipe, título. Música: 1ª faixa do arquivo da Talyta (referencia/ref3.mp4),
112 bpm, estoura em 21,40 s; entra em 4,26 s. Cenas a 0,8x (30 -> 24 qps). uso: python montar.py [som]"""
import subprocess, numpy as np, cv2, pathlib, imageio_ffmpeg, sys
from concurrent.futures import ThreadPoolExecutor
from playwright.sync_api import sync_playwright
FF = imageio_ffmpeg.get_ffmpeg_exe(); A = pathlib.Path(__file__).resolve().parent; Q = A / "_q"; M = A.parents[1] / "marca"; W, H, F, SR = 1080, 1920, 24, 48000
B = 60 / 112; DROP = 32 * B; OFF = 21.40 - DROP; bt = lambda b: b * B; FIM = bt(66)
CHICOTE = ()
OUTRO_VIDEO = {3694, 3696, 3697}  # gesto da mão: é pra outro vídeo (Talyta, 28/12)
# batida inicial, final, cena, início (s) no bruto
C = [(8, 12, 3675, 1.0), (12, 15, 3677, .2), (15, 18, 3672, 1.9), (18, 20, 3671, 3.5), (20, 22, 3670, .1), (22, 24, 3680, .3), (24, 26, 3679, .05), (26, 27, 3678, .5), (27, 28, 3682, 4.3),
     (28, 28.5, 3676, .1), (28.5, 29, 3673, .2), (29, 29.5, 3674, .3), (29.5, 30, 3675, 1.6),
     (32, 36, 3700, .9), (36, 38, 3691, .1), (38, 40, 3689, .8), (40, 42, 3692, .05), (42, 44, 3693, .2), (44, 46, 3687, 1.0), (46, 48, 3690, .2), (48, 52, 3699, .9),
     (52, 53, 3682, 4.3), (53, 54, 3691, 1.0), (54, 55, 3689, 1.75), (55, 56, 3693, 1.2), (56, 57, 3687, .3), (57, 58, 3690, 1.3), (58, 60, 3671, 4.2), (60, 66, 3678, .3)]
assert not OUTRO_VIDEO & {c[2] for c in C}
def leve(n):
    d = Q / f"leve_{n}.mp4"
    if not d.exists():
        x = d.with_suffix(".tmp.mp4"); subprocess.run([FF, "-v", "error", "-y", "-threads", "3", "-i", str(A / f"bruto/IMG_{n}.MOV"), "-an", "-vf", "scale=1080:1920:flags=bicubic,unsharp=5:5:.4,eq=contrast=1.1:saturation=1.08:brightness=-.03,colorbalance=rs=-.02:bs=.03:rh=.04:bh=-.04", "-c:v", "libx264", "-preset", "veryfast", "-crf", "12", "-g", "15", "-pix_fmt", "yuv420p", str(x)], check=True); x.replace(d)
    return d
def ler(c):
    n = round(bt(c[1]) * F) - round(bt(c[0]) * F)
    r = subprocess.run([FF, "-v", "error", "-threads", "2", "-ss", str(c[3]), "-i", str(leve(c[2])), "-frames:v", str(n), "-an", "-fps_mode", "passthrough", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], capture_output=True)
    v = np.frombuffer(r.stdout, "u1").reshape(-1, H, W, 3); 
    if len(v) < n: print("curto", c, len(v), n)
    return v
def textos():
    css = "@import url('https://fonts.googleapis.com/css2?family=Playfair+Display:ital,wght@0,400;1,500&family=Inter:wght@300;600&display=swap');body{margin:0;width:1080px;height:1920px;display:flex;flex-direction:column;align-items:center;justify-content:center;color:#fff;text-align:center}"
    P = {"t1": "<div style=\"font:400 74px 'Playfair Display';margin-bottom:210px\">Mais do que</div>", "t2": "<div style=\"font:italic 500 142px 'Playfair Display';color:#EBCB8B;margin-top:60px;line-height:1\">uma equipe…</div>",
         "t3": f"<div style=\"font:600 28px Inter;letter-spacing:.34em;margin:0 0 26px .34em\">TAMARA CHAGAS ADVOCACIA</div><div style=\"font:italic 500 112px 'Playfair Display';color:#F3D699;line-height:1.05;text-shadow:0 6px 40px #000\">Confraternização</div><div style=\"font:300 64px Inter;letter-spacing:.5em;margin:26px 0 0 .5em\">2026</div>"}
    with sync_playwright() as p:
        b = p.chromium.launch(); g = b.new_page(viewport={"width": W, "height": H})
        for k, h in P.items(): g.set_content(f"<style>{css}</style>{h}", wait_until="networkidle"); g.evaluate("document.fonts.ready"); g.screenshot(path=str(Q / f"{k}.png"), omit_background=True)
        b.close()
    return {k: cv2.imread(str(Q / f"{k}.png"), -1).astype("f4") / 255 for k in P}
def som():
    n = int(FIM * SR); t = np.arange(n) / SR
    m = np.frombuffer(subprocess.run([FF, "-v", "error", "-i", str(Q / "faixa1.wav"), "-ss", str(OFF), "-t", str(FIM), "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout, "f4").reshape(-1, 2)[:n].astype(float)
    m = np.vstack([m, np.zeros((n - len(m), 2))]) * np.interp(t, [0, .3, bt(30), bt(30) + .05, DROP - .03, DROP, FIM - 2.2, FIM], [0, 1.25, 1.6, .3, .3, 1.35, 1.35, 0])[:, None]
    e = np.zeros(n); rng = np.random.default_rng(3)
    def boom(q, g, f0=95, f1=36, d=1.5):  # grave, sem agudo
        x = np.arange(int(d * SR)) / SR; f = f1 + (f0 - f1) * np.exp(-x * 9); s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-x * 2.6); s = np.tanh(2.2 * s); i = int(q * SR); k = min(len(s), n - i); e[i:i + k] += g * s[:k]
    boom(bt(1), .28); boom(bt(4), .36); boom(bt(8), .4); [boom(bt(b), .2, d=.8) for b in (12, 15, 18, 22, 26)]; boom(bt(30), .5); boom(DROP, .7, 120, 34, 1.6); boom(bt(58), .5)
    r = rng.standard_normal(n); r = np.convolve(r, np.ones(60) / 60, "same"); r /= r.std(); e += r * np.interp(t, [bt(26), bt(30), bt(30) + .03], [0, .16, 0]) # subida abafada
    x = m * .8 + e[:, None] * .62; x = np.tanh(x * 1.1) * .76; (Q / "som.f32").write_bytes(x.astype("f4").tobytes())
def parte(k, N):
    T = {x: cv2.imread(str(Q / f"{x}.png"), -1).astype("f4") / 255 for x in ("t1", "t2", "t3")}; tot = int(FIM * F); i0, i1 = tot * k // N, tot * (k + 1) // N
    V = [ler(c) if round(bt(c[0]) * F) < i1 and round(bt(c[1]) * F) > i0 else None for c in C]
    y, x = np.mgrid[-1:1:H * 1j, -1:1:W * 1j]; vg = (1 - .42 * np.clip((x ** 2 * .7 + y ** 2 * .8) - .25, 0, 1)).astype("f4")[..., None]
    out = subprocess.Popen([FF, "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(F), "-i", "-", "-c:v", "libx264", "-crf", "17", "-preset", "fast", "-pix_fmt", "yuv420p", str(Q / f"p{k}.mp4")], stdin=subprocess.PIPE)
    def tx(im, a, al, z):
        if al <= 0: return im
        a = cv2.warpAffine(a, cv2.getRotationMatrix2D((W / 2, H / 2), 0, z), (W, H)); k = a[..., 3:] * al; return im * (1 - k) + a[..., :3] * k * 255
    for i in range(i0, i1):
        t = i / F; im = np.zeros((H, W, 3), "f4")
        for c, v in zip(C, V):
            a, b = round(bt(c[0]) * F), round(bt(c[1]) * F)
            if a <= i < b:
                p = (i - a) / (b - a); z = 1.02 + .05 * p + (.07 * np.exp(-(i - a) / 2.5) if c[0] >= 28 else 0)
                im = cv2.warpAffine(v[min(i - a, len(v) - 1)], cv2.getRotationMatrix2D((W / 2, H / 2), 0, z), (W, H)).astype("f4") * vg
                g = {8: .8, 32: 1.0, 58: .8}.get(c[0], 0 if c[0] in CHICOTE else .22 if c[0] >= 28 else 0) * np.exp(-(i - a) / 3.2)
                if c[0] >= 58: im *= .55
                im = im * (1 - g) + np.array([205, 235, 255], "f4") * g
        for w in CHICOTE:
            d = i - round(bt(w) * F)
            if -3 <= d < 3:
                k = (3 - abs(d + .5)) / 2.5; im = cv2.warpAffine(im, np.float32([[1, 0, (1 if d < 0 else -1) * 330 * k], [0, 1, 0]]), (W, H), borderMode=cv2.BORDER_REFLECT); im = cv2.blur(im, (int(40 + 260 * k), 1))
        im = tx(im, T["t1"], np.interp(t, [bt(1), bt(1) + .5, bt(7), bt(7.8)], [0, 1, 1, 0]), 1 + .012 * t)
        im = tx(im, T["t2"], np.interp(t, [bt(4), bt(4) + .35, bt(7), bt(7.8)], [0, 1, 1, 0]), 1 + .012 * t)
        im = tx(im, T["t3"], np.interp(t, [bt(58), bt(58) + .12], [0, 1]), 1 + .14 * np.exp(-max(t - bt(58), 0) * 7) + .008 * max(t - bt(58), 0))
        im *= np.interp(t, [FIM - 1, FIM - .1], [1, 0]); out.stdin.write(np.clip(im, 0, 255).astype("u1").tobytes())
    out.stdin.close(); out.wait()
def main():
    N = 4; textos(); som()
    with ThreadPoolExecutor(3) as ex: list(ex.map(leve, sorted({c[2] for c in C})))
    P = [subprocess.Popen([sys.executable, __file__, "parte", str(k), str(N)]) for k in range(N)]; assert not any(p.wait() for p in P)
    (Q / "l.txt").write_text("".join(f"file 'p{k}.mp4'\n" for k in range(N)))
    subprocess.run([FF, "-v", "error", "-y", "-f", "concat", "-i", str(Q / "l.txt"), "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", str(Q / "som.f32"), "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", "-shortest", str(A / "confraternizacao-v2.mp4")], check=True)
parte(int(sys.argv[2]), int(sys.argv[3])) if len(sys.argv) > 2 else (main() if len(sys.argv) < 2 else som())
