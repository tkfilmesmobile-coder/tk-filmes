"""After movie v5 (28/12/2026): falas em P&B com a música baixa; em "é de todos nós" a música estoura e vira cor. Sem título no fim (Talyta).
Cada cena vira um arquivo em _q/seg (cache): mudou uma cena, só ela renderiza de novo. uso: python montar3.py saida.mp4 [som]"""
import subprocess, numpy as np, cv2, pathlib, imageio_ffmpeg, sys, hashlib, json, os, time
from concurrent.futures import ThreadPoolExecutor
FF = imageio_ffmpeg.get_ffmpeg_exe(); A = pathlib.Path(__file__).resolve().parent; Q = A / "_q"; W, H, F, SR = 1080, 1920, 24, 48000
B = 60 / 112; BAR = 4 * B; SH = 2 * BAR; DROP = round(24 * BAR, 4); d = lambda b: round(DROP + b * B, 4); MB = 40; E = d(MB); X = round(E - 64.2857, 4); FIM = 78.4 + X
# vozes: (entra em, arquivo, ini, fim)
V = [(2.72 + SH, 3706, 114.57, 120.15), (9.6 + SH, 3712, 45.75, 49.45), (14.2 + SH, 3712, 49.85, 53.2), (19.4 + SH, 3713, 38.95, 44.72), (27.2 + SH, 3706, 122.2, 128.2), (35.0 + SH, 3706, 153.65, 157.5), (41.0 + SH, 3712, 91.55, 96.85), (64.6 + X, 3707, 5.5, 8.05), (67.8 + X, 3713, 168.75, 174.8)]
# pancada no fim de cada frase (tempo, força)
HIT = [(1.95, .7), (SH, 1)] + [(x + SH, 1) for x in (8.25, 13.2, 17.5, 25.15, 33.1, 38.7, 46.2)]
G = lambda k, s: V[k][0] + s - V[k][2]   # tempo do bruto -> tempo do vídeo
# legendas: (voz, ini, fim no bruto, texto)
L = [(0, 114.08, 117.2, "O tema desse<br>encontro hoje é"), (0, 117.9, 120.9, "<b>pessoas e histórias.</b>"), (1, 45.8, 48.05, "A empresa<br>não é minha,"), (1, 48.15, 49.6, "a empresa <b>é nossa.</b>"), (2, 49.95, 51.6, "É nossa porque nós<br><b>fazemos a diferença</b>"), (2, 51.65, 53.6, "na vida das pessoas."),
     (3, 39.0, 41.8, "Cada um tem seu<br><b>trabalho especial</b>"), (3, 41.85, 43.2, "dentro desse escritório."), (3, 43.4, 45.3, "Ninguém é melhor<br><b>que ninguém.</b>"), (4, 122.3, 124.75, "Essa empresa cresceu,<br>se desenvolveu"), (4, 124.8, 128.7, "e tem um pedacinho de<br><b>cada um de vocês.</b>"),
     (5, 153.7, 155.6, "Você está no<br><b>lugar certo</b>"), (5, 155.75, 158.0, "e com as<br><b>pessoas certas.</b>"), (6, 91.7, 94.45, "E esse momento<br>não é só meu,"), (6, 94.6, 95.6, "nem de Elton."), (6, 95.74, 97.35, "É de <b>todos nós.</b>"),
     (7, 5.55, 8.4, "Eu mereço fazer parte<br><b>dessa equipe.</b>"), (8, 168.8, 170.3, "Uma boa noite,"), (8, 170.45, 171.9, "e vamos com fé em Deus"), (8, 171.95, 173.75, "que o ano de <b>2027</b><br>vai vir melhor,"), (8, 173.8, 175.2, "com <b>toda a força.</b>")]
S = "sinc"
# cenas: (ini, fim, arquivo, ini no bruto ou (S, voz), velocidade)
o = lambda *c: (round(c[0] + SH, 4), round(c[1] + SH, 4)) + c[2:]
C = [(0, round(SH, 4), 0, 0, 1), o(0, 2.4, 3675, 1.0, .8), o(2.4, 4.9, 3677, .2, .8), o(4.9, 6.75, 3706, (S, 0), 1), o(6.75, 8.25, 3705, 17.2, .8), o(8.25, 9.5, 3703, 11.25, .8), o(9.5, 13.2, 3712, (S, 1), 1), o(13.2, 14.4, 3707, 13.97, .8), o(14.4, 17.5, 3712, (S, 2), 1), o(17.5, 19.2, 3709, 55.3, .8),
     o(19.2, 22.0, 3713, (S, 3), 1), o(22.0, 23.6, 3705, 14.4, .8), o(23.6, 25.15, 3713, (S, 3), 1), o(25.15, 27.1, 3709, 33.2, .8), o(27.1, 29.4, 3706, (S, 4), 1), o(29.4, 31.2, 3709, 29.7, .8), o(31.2, 33.1, 3705, .2, .8), o(33.1, 34.9, 3703, 5.0, .8),
     o(34.9, 37.0, 3706, (S, 5), 1), o(37.0, 40.8, 3709, 49.3, .8), o(40.8, 45.05, 3712, (S, 6), 1), o(45.05, 46.2, 3716, 2.6, .8), (round(46.2 + SH, 4), DROP, 0, 0, 1),
     (d(0), d(3), 3715, 23.0, .8), (d(3), d(4), 3715, 10.8, .8), (d(4), d(6), 3717, 8.5, .8), (d(6), d(8), 3718, 1.7, .8), (d(8), d(10), 3717, 10.96, .4), (d(10), d(12), 3717, 1.5, .8), (d(12), d(14), 3718, 4.7, .8), (d(14), d(16), 3719, 18.5, .8), (d(16), d(18), 3715, 34.1, .8), (d(18), d(20), 3718, 15.35, .8),
     (d(20), d(21), 3691, .3, .8), (d(21), d(22), 3689, .9, .8), (d(22), d(23), 3693, .3, .8), (d(23), d(24), 3692, .1, .8), (d(24), d(25), 3687, 1.0, .8), (d(25), d(26), 3690, .3, .8), (d(26), d(28), 3715, 37.2, .8), (d(28), d(30), 3715, 39.9, .8), (d(30), d(32), 3719, 13.2, .8), (d(32), d(34), 3699, 1.4, .8), (d(34), d(36), 3700, 1.2, .8), (d(36), E, 3719, 28.6, .8),
     (E, 66.0 + X, 3707, 3.5, .8), (66.0 + X, 67.6 + X, 3707, 16.3, .8), (67.6 + X, 70.6 + X, 3713, (S, 8), 1), (70.6 + X, 72.6 + X, 3719, 4.9, .8), (72.6 + X, 74.0 + X, 3715, 25.0, .8), (74.0 + X, FIM, 3709, 64.8, .8)]
C = [(round(c[0], 4), round(c[1], 4)) + c[2:] for c in C]
assert all(abs(a[1] - b[0]) < 1e-6 for a, b in zip(C, C[1:])) and not {3694, 3696, 3697} & {c[2] for c in C}
fr = lambda t: round(t * F)
IN = "<style>.c{bottom:auto;top:%dpx}</style><div class=c>%s</div>"
TX = [(.45, 4.05, IN % (760, "<span style=\"font:400 76px 'Playfair Display'\">Mais do que</span>")), (1.95, 4.05, IN % (880, "<b style=\"font-size:150px\">uma equipe…</b>")), (.9, 4.05, IN % (1640, "<span style=\"font:400 25px Inter;letter-spacing:.16em;opacity:.62\">produzido por TK Filmes</span>"))]
CSS = "@import url('https://fonts.googleapis.com/css2?family=Playfair+Display:ital,wght@0,400;1,500&family=Inter:wght@400;600&display=swap');body{margin:0;width:1080px;height:1920px;color:#fff;text-align:center;position:relative}.c{position:absolute;left:80px;right:80px;bottom:430px;font:600 54px/1.2 Inter;text-shadow:0 3px 22px rgba(0,0,0,.9),0 0 5px rgba(0,0,0,.7)}.c b{font:italic 500 98px/1.1 'Playfair Display';color:#F3D699}"
nome = lambda x: hashlib.md5((CSS + x).encode()).hexdigest()[:10]
def legendas():
    f = [x for x in [l[3] for l in L] + [x[2] for x in TX] if not (Q / f"seg/L{nome(x)}.png").exists()]
    if not f: return
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch(); g = b.new_page(viewport={"width": W, "height": H})
        for k, x in enumerate(f): g.set_content(f"<style>{CSS}</style>{x if x[0] == chr(60) and "class=c" in x else f'<div class=c>{x}</div>'}", wait_until="networkidle" if k == 0 else "load"); g.evaluate("document.fonts.ready.then(()=>1)"); g.screenshot(path=str(Q / f"seg/L{nome(x)}.png"), omit_background=True)
        b.close()
def chave(c):
    i = [(l[3], round(G(l[0], l[1]), 3), round(G(l[0], l[2]), 3)) for l in L if G(l[0], l[1]) < c[1] and G(l[0], l[2]) > c[0]]
    return hashlib.md5(json.dumps([c, i, V[c[3][1]] if isinstance(c[3], tuple) else 0, CSS, "g5"] + [h for h in HIT if c[0] - 1 < h[0] < c[1]] + ([TX] if not c[0] else [])).encode()).hexdigest()[:12], i
def cena(k):
    c = C[k]; h, leg = chave(c); sai = Q / f"seg/{h}.mp4"
    if sai.exists(): return
    t0, t1, n, s, v = c; i0, i1 = fr(t0), fr(t1); N = i1 - i0; pb = t0 < DROP - .01
    if isinstance(s, tuple): s = V[s[1]][2] + i0 / F - V[s[1]][0]
    P = None if not n else subprocess.Popen([FF, "-v", "error", "-threads", "2", "-ss", f"{s:.3f}", "-i", str(A / f"bruto/IMG_{n}.MOV"), "-an", "-vf", f"setpts=(PTS-STARTPTS)/{v},fps={F},scale={W}:{H}:flags=bicubic,unsharp=5:5:.35", "-frames:v", str(N), "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE)
    tmp = sai.with_suffix(".tmp.mp4"); O = subprocess.Popen([FF, "-v", "error", "-y", "-threads", "2", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(F), "-i", "-", "-c:v", "libx264", "-crf", "18", "-preset", "veryfast", "-pix_fmt", "yuv420p", str(tmp)], stdin=subprocess.PIPE)
    T = []
    for x, a, b in leg + ([(x, a, b) for a, b, x in TX] if not t0 else []):
        g = cv2.imread(str(Q / f"seg/L{nome(x)}.png"), -1).astype("f4"); y = np.where(g[..., 3].any(1))[0]; y0, y1 = max(y[0] - 2, 0), y[-1] + 3; T.append((a, b, y0, y1, g[y0:y1, :, :3], g[y0:y1, :, 3:] / 255))
    y, x = np.mgrid[-1:1:H * 1j, -1:1:W * 1j]; vg = (1 - .4 * np.clip((x ** 2 * .7 + y ** 2 * .8) - .25, 0, 1)).astype("f4")[..., None]
    fx = np.arange(H, dtype="f4"); fx = np.exp(-((fx - 1400) / 210) ** 2)[:, None, None] * .5  # escurece atrás da legenda
    rng = np.random.default_rng(k); ruido = rng.normal(0, 2.4, (H + 64, W + 64, 1)).astype("f4"); ganho = None; im0 = None; faltou = 0
    for i in range(i0, i1):
        b = P.stdout.read(W * H * 3) if P else bytes(W * H * 3)
        if len(b) == W * H * 3: im0 = np.frombuffer(b, "u1").reshape(H, W, 3)
        else: faltou += 1
        t = i / F; j = i - i0; p = j / N; solta = n and d(0) - .01 <= t0 < E - .01
        z = 1.02 + .045 * p + (.07 * np.exp(-j / 2.5) if solta else 0); im = cv2.warpAffine(im0, cv2.getRotationMatrix2D((W / 2, H / 2), 0, z), (W, H)).astype("f4")
        if not n: im[:] = 0
        elif pb:
            g = .5 * im.max(2) + .5 * im @ np.array([.114, .587, .299], "f4"); q = np.percentile(g[300:1300:8, 200:880:8], 93); alvo = np.clip(205 / max(q, 1), .75, 1.7); ganho = alvo if ganho is None else ganho * .9 + alvo * .1
            g = np.clip(g * ganho / 255, 0, 1.15); g = np.clip(g, 0, 1) ** 1.12; im = (g[..., None] * np.array([240, 249, 255], "f4"))
            a, e = rng.integers(0, 64, 2); im = im + ruido[a:a + H, e:e + W]
        else: im = (im - 128) * 1.08 + 126; m = im.mean(2, keepdims=True); im = m + (im - m) * 1.06
        im *= vg
        if solta: g = (1.0 if abs(t0 - DROP) < .01 else .2) * np.exp(-j / 3.2); im = im * (1 - g) + np.array([205, 235, 255], "f4") * g
        if T and n: im *= 1 - fx * max(np.interp(t, [a - .1, a + .15, b, b + .15], [0, 1, 1, 0], 0, 0) for a, b, *_ in T)
        for a, b, y0, y1, r, al in T:
            o = np.interp(t, [a, a + .16, b - .14, b], [0, 1, 1, 0], 0, 0)
            if o > 0: im[y0:y1] = im[y0:y1] * (1 - al * o) + r * al * o
        for q, f in HIT:  # pancada: clarão, zoom e tremor que somem em meio segundo
            u = t - q + .5 / F
            if 0 <= u < .8:
                z = 1 + .17 * f * np.exp(-u / .13); s = 26 * f * np.exp(-u / .14); m = cv2.getRotationMatrix2D((W / 2, H / 2), 1.1 * f * np.exp(-u / .12) * np.cos(u * 60), z); m[:, 2] += s * np.sin(u * 71), s * np.cos(u * 83)
                im = cv2.warpAffine(im, m, (W, H), borderMode=cv2.BORDER_REFLECT); g = (.62 if n else .12) * f * np.exp(-u / .065); im = im * (1 - g) + 250 * g
        im *= np.interp(t, [FIM - 1.6, FIM - .1], [1, 0]); O.stdin.write(np.clip(im, 0, 255).astype("u1").tobytes())
    O.stdin.close(); O.wait(); P and (P.stdout.close(), P.wait()); tmp.replace(sai)
    if faltou: print("cena", k, c, "faltaram", faltou, "quadros", flush=True)
def ler(cmd): return np.frombuffer(subprocess.run([FF, "-v", "error"] + cmd + ["-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, "f4").reshape(-1, 2).astype(float)
def som():
    n = int(FIM * SR); t = np.arange(n) / SR; raw = ler(["-i", str(Q / "faixa1.wav")]); mu = np.zeros((n, 2)); D0 = 21.40
    # antes do estouro: 8 + 6 + 6 + 2 + 2 compassos, com emendas de 60 ms sempre no compasso
    XF = .06; pos = 0
    for a, comp in ((D0 - 10 * BAR, 8), (D0 - 8 * BAR, 6), (D0 - 8 * BAR, 6), (D0 - 4 * BAR, 2), (D0 - 2 * BAR, 2), (D0, 99)):
        du = min(comp * BAR, FIM - pos); i0 = int(pos * SR); k = min(int((du + XF) * SR), n - i0); idx = int(a * SR) + np.arange(k); seg = np.where((idx >= 0) & (idx < len(raw)), 1, 0)[:, None] * raw[np.clip(idx, 0, len(raw) - 1)]
        e = np.ones(k); q = int(XF * SR)
        if pos > 0: e[:q] *= np.sin(np.linspace(0, np.pi / 2, q))
        if i0 + k < n: e[-q:] *= np.cos(np.linspace(0, np.pi / 2, q))
        mu[i0:i0 + k] += seg * e[:, None]; pos += du
        if pos >= FIM - .01: break
    voz = np.zeros((n, 2)); fala = np.zeros(n)
    for a, f, s, e in V:
        x = ler(["-ss", str(s), "-t", str(e - s), "-i", str(A / f"bruto/IMG_{f}.MOV"), "-vn", "-af", "highpass=f=95,afftdn=nr=10:nf=-38,equalizer=f=3000:t=q:w=1:g=2.5,acompressor=threshold=-22dB:ratio=2.5:attack=8:release=160"]); r = np.sqrt((x ** 2).mean(1)); at = r > np.percentile(r, 45); x *= 10 ** (-17.5 / 20) / np.sqrt((x[at] ** 2).mean())
        k = len(x); en = np.minimum(1, np.minimum(np.arange(k) / (.05 * SR), (k - np.arange(k)) / (.12 * SR))); i = int(a * SR); k = min(k, n - i); voz[i:i + k] += (x * en[:, None])[:k]; fala[i:i + k] = 1
    # a música desce antes da fala e respira nas pausas
    ab = np.convolve(np.pad(fala, SR // 2)[::48], np.ones(400) / 400, "same"); ab = np.interp(np.arange(n), np.arange(len(ab)) * 48 - SR // 2, ab); ab = np.clip(ab * 1.6, 0, 1)
    livre = np.interp(t, [0, 1.2, SH + 46.15, SH + 46.25, DROP - .02, DROP, d(MB - 1), E, 73.6 + X, 74.6 + X, FIM - 2.4, FIM], [0, .6, .6, .03, .03, 1.2, 1.2, .5, .5, 1, 1, 0]); mu *= np.minimum(livre, livre * (1 - ab) + .17 * ab)[:, None]
    e = np.zeros(n)
    def boom(q, g, f0=95, f1=36, dd=1.5):
        x = np.arange(int(dd * SR)) / SR; f = f1 + (f0 - f1) * np.exp(-x * 9); s = np.tanh(2.2 * np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-x * 2.6)); i = int(q * SR); k = min(len(s), n - i); e[i:i + k] += g * s[:k]
    rng = np.random.default_rng(5)
    for q, f in HIT:  # batida grave + baque abafado com cauda
        boom(q, .62 * f, 125, 33, 1.5); k = int(1.1 * SR); r = np.convolve(rng.standard_normal(k), np.ones(90) / 90, "same"); r /= r.std(); y = np.arange(k) / SR; i = int(q * SR); e[i:i + k] += .17 * f * r * (np.exp(-y / .05) + .28 * np.exp(-y / .32))
    boom(DROP, .75, 125, 33, 1.7); boom(74.0 + X, .45)
    x = mu * .8 + voz * 1.25 + e[:, None] * .6; x = np.tanh(x * 1.15) * .8; (Q / "som3.f32").write_bytes(x.astype("f4").tobytes())
    dB = lambda s: round(20 * np.log10(np.sqrt((s ** 2).mean()) + 1e-6), 1)
    print("voz x música em cada fala:", [(dB(voz[int(a * SR):int((a + e_ - s) * SR)] * 1.25), dB(mu[int(a * SR):int((a + e_ - s) * SR)] * .8)) for a, _, s, e_ in V], "| estouro", dB(x[int(DROP * SR):int(E * SR)]), "| pancadas", [dB(x[int(q * SR):int((q + .25) * SR)]) for q, _ in HIT], "| pico", round(abs(x).max(), 2), flush=True)
if __name__ == "__main__":
    if sys.argv[1] == "cenas":
        for k in map(int, sys.argv[2:]): cena(k)
    else:
        z = time.time(); som()
        if len(sys.argv) < 3:
            legendas(); falta = [k for k in range(len(C)) if not (Q / f"seg/{chave(C[k])[0]}.mp4").exists()]; falta.sort(key=lambda k: -(C[k][1] - C[k][0])); N = 5
            assert not any([p.wait() for p in [subprocess.Popen([sys.executable, __file__, "cenas"] + [str(k) for k in falta[j::N]]) for j in range(N) if falta[j::N]]]); print("cenas", len(falta), round(time.time() - z), "s", flush=True)
        (Q / "l3.txt").write_text("".join(f"file 'seg/{chave(c)[0]}.mp4'\n" for c in C))
        subprocess.run([FF, "-v", "error", "-y", "-f", "concat", "-i", str(Q / "l3.txt"), "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", str(Q / "som3.f32"), "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", "-shortest", str(A / sys.argv[1])], check=True); print("pronto", round(time.time() - z), "s")
