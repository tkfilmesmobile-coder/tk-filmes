"""After movie v6 (28/12/2026). P&B só na abertura; resto em cor; sem efeito de impacto; música presente; brinde no clímax; headline em Anton (Talyta, 28/12).
Cenas em cache (_q/s6), depois uma passada só com headlines e som. uso: python montar6.py saida.mp4 [folha|som]"""
import subprocess, numpy as np, pathlib, imageio_ffmpeg, sys, hashlib, json, time, re, os
from concurrent.futures import ThreadPoolExecutor
FF = imageio_ffmpeg.get_ffmpeg_exe(); A = pathlib.Path(__file__).resolve().parent; Q = A / "_q"; S6 = Q / "s6"; F, SR = 24, 48000
B = 60 / 112; BAR = 4 * B; t_ = lambda b: b * B; FIM = t_(248)
BR = sorted((A / "bruto/brinde").glob("*.mp4")); arq = lambda n: str(BR[int(n[1])]) if isinstance(n, str) else str(A / f"bruto/IMG_{n}.MOV")
T2, T4, T7 = t_(48), t_(104), t_(208)
V = [(t_(8) + 2.72, 3706, 114.57, 120.15), (T2 + .7, 3712, 45.75, 49.45), (T2 + 5.2, 3712, 49.85, 53.2), (T2 + 9.95, 3713, 38.95, 44.72), (T4 + .8, 3706, 122.2, 128.2), (T4 + 8.5, 3706, 153.65, 157.5), (T4 + 14.7, 3712, 91.55, 96.85), (T7 + .5, 3707, 5.5, 8.05), (T7 + 3.9, 3713, 168.75, 174.8)]
# headlines: (voz, ini, fim no bruto, apoio, forte)
L = [(0, 114.6, 117.5, "O tema desse encontro hoje é", ""), (0, 117.9, 120.35, "", "Pessoas<br>e histórias"), (1, 45.8, 48.05, "A empresa", "não é minha"), (1, 48.15, 49.75, "A empresa", "é nossa"), (2, 49.95, 51.6, "É nossa porque nós fazemos", "a diferença"), (2, 51.65, 53.9, "na vida", "das pessoas"),
     (3, 39.0, 41.8, "Cada um tem seu", "trabalho<br>especial"), (3, 41.85, 43.25, "dentro desse", "escritório"), (3, 43.4, 45.6, "Ninguém é melhor", "que ninguém"), (4, 122.3, 124.75, "Essa empresa cresceu,", "se desenvolveu"), (4, 124.8, 129.0, "e tem um pedacinho de", "cada um<br>de vocês"),
     (5, 153.7, 155.6, "Você está no", "lugar certo"), (5, 155.75, 158.3, "e com as", "pessoas certas"), (6, 91.7, 94.5, "E esse momento", "não é só meu"), (6, 94.6, 95.62, "nem de Elton", ""), (6, 95.74, 98.1, "É de", "todos nós"),
     (7, 5.55, 8.7, "Eu mereço fazer parte", "dessa equipe"), (8, 168.8, 170.3, "Uma boa noite", ""), (8, 170.45, 171.9, "e vamos com", "fé em Deus"), (8, 171.95, 173.75, "que o ano de 2027", "vai vir melhor"), (8, 173.8, 176.0, "com toda", "a força")]
S = "sinc"
C = [(0, t_(8), 0, 0, 1)] + [(a + t_(8), b + t_(8)) + tuple(r) for a, b, *r in ((0, 2.4, 3675, 1.0, .8), (2.4, 4.9, 3677, .2, .8), (4.9, 6.75, 3706, (S, 0), 1), (6.75, t_(16), 3705, 17.2, .8))]
C += [(t_(a), t_(b), n, s, .8) for a, b, n, s in ((24, 28, 3700, .9), (28, 30, 3691, .1), (30, 32, 3689, .8), (32, 34, 3679, .05), (34, 36, 3692, .05), (36, 38, 3693, .2), (38, 40, 3680, .3), (40, 42, 3687, 1.0), (42, 44, 3690, .3), (44, 48, 3699, .9))]
C += [(T2, 30.5, 3712, (S, 1), 1), (30.5, 31.6, 3707, 13.97, .8), (31.6, 33.2, 3712, (S, 2), 1), (33.2, 35.4, 3709, 55.3, .8), (35.4, 38.4, 3713, (S, 3), 1), (38.4, 39.9, 3705, 14.4, .8), (39.9, 41.6, 3705, 3.2, .8), (41.6, t_(80), 3705, 9.4, .8)]
C += [(t_(a), t_(b), n, s, .8) for a, b, n, s in ((80, 84, 3709, 47.3), (84, 88, 3709, 33.2), (88, 92, 3709, 29.7), (92, 96, 3703, 5.0), (96, 100, 3707, 3.5), (100, 104, 3707, 8.3))]
C += [(T4, 58.9, 3706, (S, 4), 1), (58.9, 60.6, 3705, .2, .8), (60.6, 62.9, 3716, .1, .8), (62.9, 64.1, 3708, 6.0, .8), (64.1, 66.3, 3706, (S, 5), 1), (66.3, 70.3, 3709, 49.3, .8), (70.3, 74.5, 3712, (S, 6), 1), (74.5, t_(144), 3716, 2.6, .8)]
C += [(t_(a), t_(b), n, s, v) for a, b, n, s, v in ((144, 147, 3715, 23.0, .8), (147, 149, 3715, 10.8, .8), (149, 151, 3717, 8.5, .8), (151, 153, 3718, 1.7, .8), (153, 155, 3717, 10.96, .4), (155, 157, 3717, 1.5, .8), (157, 159, 3718, 4.7, .8), (159, 161, 3719, 18.5, .8), (161, 163, 3715, 34.1, .8), (163, 165, 3718, 15.35, .8), (165, 167, 3715, 37.2, .8), (167, 169, 3715, 39.9, .8), (169, 171, 3719, 13.2, .8), (171, 173, 3718, 8.0, .8), (173, 176, 3719, 28.6, .8),
     (176, 180, "b5", 3.0, .8), (180, 183, "b5", 7.8, .8), (183, 190, "b4", .15, .8), (190, 194, "b2", .8, .8), (194, 198, "b2", 11.3, .8), (198, 201, "b5", 12.6, .8), (201, 204, "b1", 1.5, .8), (204, 208, "b0", 1.9, .8))]
C += [(T7, 114.7, "b0", 3.8, .8), (114.7, 118.2, 3713, (S, 8), 1), (118.2, 121.2, 3719, 4.9, .8), (121.2, t_(232), "b0", 6.6, .8), (t_(232), t_(236), "b1", 14.2, .8), (t_(236), t_(240), 3715, 25.0, .8), (t_(240), FIM, 3709, 64.8, .8)]
C = [(round(c[0], 4), round(c[1], 4)) + tuple(c[2:]) for c in C]
assert all(abs(a[1] - b[0]) < 1e-3 for a, b in zip(C, C[1:])) and not {3694, 3696, 3697} & {c[2] for c in C}
ini = lambda c: c[3] if not isinstance(c[3], tuple) else V[c[3][1]][2] + round(c[0] * F) / F - V[c[3][1]][0]
def repete():
    u = {}
    for c in C:
        if c[2]: u.setdefault(c[2], []).append((ini(c), ini(c) + (c[1] - c[0]) * c[4]))
    for k, v in u.items():
        v.sort()
        for a, b in zip(v, v[1:]):
            if a[1] > b[0] + .02: print("REPETE", k, a, b)
def cena(k):
    c = C[k]; N = round(c[1] * F) - round(c[0] * F); fala = isinstance(c[3], tuple); pb = c[0] < t_(24) - .01; br = isinstance(c[2], str)
    cor = ("hue=s=0,eq=contrast=1.16:brightness=0.015:gamma=1.12,colorbalance=rm=.02:bm=-.03" if pb else "eq=contrast=1.05:saturation=0.6:gamma=1.1" if fala else "eq=contrast=1.05:saturation=1.05:gamma=1.12" if c[2] in ("b4", "b5") else "eq=contrast=1.07:saturation=1.04:brightness=-0.008")
    vf = f"setpts=(PTS-STARTPTS)/{c[4]},fps={F},scale=1080:1920:flags=lanczos:force_original_aspect_ratio=increase,crop=1080:1920,{'hqdn3d=2:2:4:4,unsharp=7:7:.9' if br else 'unsharp=5:5:.35'},{cor},vignette=PI/6,setsar=1,sidedata=mode=delete:type=DISPLAYMATRIX,format=yuv420p"
    h = hashlib.md5(json.dumps([c, N, round(ini(c), 3), vf]).encode()).hexdigest()[:12]; o = S6 / f"{h}.mp4"
    if not o.exists():
        ent = ["-ss", f"{ini(c):.3f}", "-t", f"{(c[1] - c[0]) * c[4] + .4:.3f}", "-i", arq(c[2]), "-vf", vf] if c[2] else ["-f", "lavfi", "-i", f"color=black:s=1080x1920:r={F}", "-vf", "format=yuv420p"]
        x = o.with_suffix(".tmp.mp4"); r = subprocess.run([FF, "-v", "error", "-y", "-threads", "3"] + ent + ["-an", "-frames:v", str(N), "-c:v", "libx264", "-preset", "veryfast", "-crf", "15", "-g", "24", "-color_range", "tv", "-threads", "3", str(x)], capture_output=True, text=True)
        assert not r.returncode, r.stderr[-400:]
        n = int(re.findall(r"frame=\s*(\d+)", subprocess.run([FF, "-i", str(x), "-map", "0:v", "-c", "copy", "-f", "null", "-"], capture_output=True, text=True).stderr)[-1])
        if n != N: print("cena", k, c, "tem", n, "de", N, "quadros", flush=True)
        x.replace(o)
    u = o.with_name(o.stem + "_u.mp4")  # mesma marcação de cor em todas: sem isso a emenda trava
    if not u.exists(): subprocess.run([FF, "-v", "error", "-y", "-i", str(o), "-c", "copy", "-bsf:v", "h264_metadata=video_full_range_flag=0:colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1", str(u)], check=True)
    return u
CSS = """@import url('https://fonts.googleapis.com/css2?family=Anton&family=Inter:wght@400;700&display=swap');body{margin:0;width:1080px;height:1920px;position:relative;text-align:center;color:#fff}
.c{position:absolute;left:0;right:0;bottom:400px}.a{font:700 40px/1.2 Inter;letter-spacing:.1em;text-transform:uppercase;color:#fff;text-shadow:0 2px 14px rgba(0,0,0,.75);margin-bottom:14px}.f{display:inline-block;white-space:nowrap;font:400 150px/1.1 Anton;letter-spacing:.005em;text-transform:uppercase;color:#F6D48F;text-shadow:0 6px 34px rgba(0,0,0,.6)}"""
AB = [(.45, 4.1, "Mais do que", "uma equipe", 1.2), ]
def textos():
    from playwright.sync_api import sync_playwright; import cv2
    J = [(V[v][0] + a - V[v][2], V[v][0] + b - V[v][2], x, y, .1) for v, a, b, x, y in L] + AB; out = []; h = lambda x: hashlib.md5((CSS + x).encode()).hexdigest()[:10]; P = []
    for a, b, x, y, at in J:
        extra = "<style>.c{bottom:auto;top:720px}.a{font-size:46px}</style>" if (a, b, x, y, at) in AB else ""
        for q, (txt, dl) in enumerate(((x, 0), (y, at))):
            if txt: P.append((f"{extra}<style>.{'fa'[q]}{{visibility:hidden}}</style><div class=c><div class=a>{x}</div><div class=f>{y}</div></div>", a + dl, b))
    P.append(("<div style=\"position:absolute;left:0;right:0;top:1660px;font:400 25px Inter;letter-spacing:.16em;color:rgba(255,255,255,.6)\">produzido por TK Filmes</div>", 1.2, 4.1))
    if any(not (S6 / f"T{h(x)}.png").exists() for x, *_ in P):
        with sync_playwright() as p:
            b = p.chromium.launch(); g = b.new_page(viewport={"width": 1080, "height": 1920})
            for k, (x, *_) in enumerate(P):
                g.set_content(f"<style>{CSS}</style>{x}", wait_until="networkidle" if k < 2 else "load"); g.evaluate("document.fonts.ready.then(()=>{document.querySelectorAll('.f').forEach(e=>{let s=190;do{e.style.fontSize=s+'px';s-=4}while(e.offsetWidth>900)})})"); g.screenshot(path=str(S6 / "x.png"), omit_background=True)
                m = cv2.imread(str(S6 / "x.png"), -1); y = np.where(m[..., 3].any(1))[0]; y0 = y[0] // 2 * 2; cv2.imwrite(str(S6 / f"T{h(x)}.png"), m[y0:y[-1] + 1]); (S6 / f"T{h(x)}.txt").write_text(str(y0))
            b.close()
    g = np.zeros((1920, 1080, 4), "u1"); yy = np.arange(1920); g[..., 3] = (np.exp(-((yy - 1400) / 250.) ** 2) * 135)[:, None]; cv2.imwrite(str(S6 / "grad.png"), g[850:])
    return [(S6 / f"T{h(x)}.png", int((S6 / f"T{h(x)}.txt").read_text()), a, b) for x, a, b in P]
def ler(cmd): return np.frombuffer(subprocess.run([FF, "-v", "error"] + cmd + ["-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, "f4").reshape(-1, 2).astype(float)
def som():
    n = int(FIM * SR); t = np.arange(n) / SR; raw = ler(["-i", str(Q / "faixa1.wav")]); mu = np.zeros((n, 2)); XF = .05; pos = 0
    for a, comp in ((-6, 6), (0, 6), (-8, 8), (8, 6), (-10, 10), (24, 8), (16, 8), (-6, 6), (0, 4)):  # compassos da música original, sempre emendados no tempo 1
        i0 = int(pos * BAR * SR); k = min(int((comp * BAR + XF) * SR), n - i0); idx = int((21.40 + a * BAR) * SR) + np.arange(k); seg = raw[np.clip(idx, 0, len(raw) - 1)] * ((idx >= 0) & (idx < len(raw)))[:, None]; e = np.ones(k); q = int(XF * SR)
        if pos: e[:q] = np.sin(np.linspace(0, np.pi / 2, q))
        if i0 + k < n: e[-q:] = np.cos(np.linspace(0, np.pi / 2, q))
        mu[i0:i0 + k] += seg * e[:, None]; pos += comp
    voz = np.zeros((n, 2)); fala = np.zeros(n)
    for a, f, s, e in V:
        x = ler(["-ss", str(s), "-t", str(e - s), "-i", arq(f), "-vn", "-af", "highpass=f=95,afftdn=nr=10:nf=-38,equalizer=f=3000:t=q:w=1:g=2.5,acompressor=threshold=-22dB:ratio=2.5:attack=8:release=160"]); r = np.sqrt((x ** 2).mean(1)); x *= 10 ** (-17 / 20) / np.sqrt((x[r > np.percentile(r, 45)] ** 2).mean())
        k = len(x); en = np.minimum(1, np.minimum(np.arange(k) / (.05 * SR), (k - np.arange(k)) / (.12 * SR))); i = int(a * SR); voz[i:i + k] += x * en[:, None]; fala[i:i + k] = 1
    ab = np.convolve(np.pad(fala, SR // 2)[::48], np.ones(450) / 450, "same"); ab = np.clip(np.interp(np.arange(n), np.arange(len(ab)) * 48 - SR // 2, ab) * 1.6, 0, 1)
    p = [0, 1, t_(23.6), t_(24), T2 - .5, T2 + .3, t_(79.6), t_(80), T4 - .5, T4 + .3, t_(143.6), t_(144), T7 - .5, T7 + .3, t_(231.6), t_(232), FIM - 2.8, FIM]; g = [0, .95, .95, 1.1, 1.1, .85, .85, 1.05, 1.05, .85, .85, 1.15, 1.15, .85, .85, 1.15, 1.15, 0]
    livre = np.interp(t, p, g); mu *= np.minimum(livre, livre * (1 - ab) + .36 * ab)[:, None]
    x = np.tanh((mu * .8 + voz * 1.3) * 1.15) * .82; (Q / "som6.f32").write_bytes(x.astype("f4").tobytes()); dB = lambda s: round(float(20 * np.log10(np.sqrt((s ** 2).mean()) + 1e-6)), 1)
    print("voz/musica:", [(dB(voz[int(a * SR):int((a + e_ - s) * SR)] * 1.3), dB(mu[int(a * SR):int((a + e_ - s) * SR)] * .8)) for a, _, s, e_ in V], "| festa", dB(x[int(t_(144) * SR):int(t_(176) * SR)]), "| pico", round(float(abs(x).max()), 2), flush=True)
def bloco(j, g0, g1, O, P):
    """um trecho entre dois tempos fortes, só com as headlines dele"""
    f0, f1 = round(t_(g0) * F), round(t_(g1) * F); z = f0 / F; idx = [k for k, c in enumerate(C) if f0 <= round(c[0] * F) < f1]; l = Q / f"l6_{j}.txt"; l.write_text("".join(f"file '{O[k].as_posix()}'\n" for k in idx))
    cmd = [FF, "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(l)]; f = ""; u = "0:v"; k = 1
    X = [(S6 / "grad.png", None, a, b) for a, b in ((t_(8) + 2.5, t_(24)), (T2 + .5, T2 + 16.8), (T4 + .6, t_(144)), (T7 + .3, t_(232) - 1)) if z <= a < f1 / F] + [p for p in P if z <= p[2] < f1 / F]
    for o, y, a, b in X:
        d = b - a; a -= z; s = .4 if y is None else .2; cmd += ["-loop", "1", "-framerate", str(F), "-t", f"{d:.3f}", "-i", str(o)]
        f += f"[{k}:v]format=rgba,fade=in:st=0:d={s}:alpha=1,fade=out:st={d - s:.3f}:d={s}:alpha=1,setpts=PTS+{a:.3f}/TB[t{k}];[{u}][t{k}]overlay=x=0:y=" + ("850" if y is None else f"'{y}+46*pow(1-clip((t-{a:.3f})/0.42,0,1),3)'") + f":eof_action=pass[o{k}];"; u = f"o{k}"; k += 1
    f += f"[{u}]" + (f"fade=out:st={FIM - z - 1.6:.3f}:d=1.5," if g1 == 248 else "") + "format=yuv420p[v]"; o = Q / f"b6_{j}.mp4"
    subprocess.run(cmd + ["-filter_complex", f, "-map", "[v]", "-frames:v", str(f1 - f0), "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-maxrate", "10M", "-bufsize", "20M", str(o)], check=True, timeout=400); print("bloco", j, flush=True); return o
def final(saida):
    P = textos(); O = list(ThreadPoolExecutor(3).map(cena, range(len(C)))); print("cenas prontas", flush=True); G = [0, 24, 48, 80, 104, 124, 144, 176, 208, 248]
    if any(p[2] < t_(124) < p[3] for p in P) or not any(abs(c[0] - t_(124)) < .03 for c in C): G.remove(124)
    with ThreadPoolExecutor(4) as e: R = list(e.map(lambda j: bloco(j, G[j], G[j + 1], O, P), range(len(G) - 1)))
    (Q / "l6.txt").write_text("".join(f"file '{o.as_posix()}'\n" for o in R))
    subprocess.run([FF, "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(Q / "l6.txt"), "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", str(Q / "som6.f32"), "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", "-t", f"{FIM:.3f}", str(A / saida)], check=True)
if __name__ == "__main__":
    z = time.time(); repete(); som(); final(sys.argv[1]); print("pronto", round(time.time() - z), "s", flush=True)
