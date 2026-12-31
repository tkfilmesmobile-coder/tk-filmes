# Vídeo da equipe para TV (1920x1080, 30 qps), sem o som dos vídeos, só piano. uso: python montar.py clipes [i j...] | quadros | video | som
import sys, os, subprocess, pathlib, concurrent.futures as F, imageio_ffmpeg, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
sys.stdout.reconfigure(encoding="utf8")
FF = imageio_ffmpeg.get_ffmpeg_exe(); P = pathlib.Path(__file__).resolve().parent; Q = P / "_q"; S = Q / "sg"; S.mkdir(exist_ok=True)
CL = P.parent.parent; T = pathlib.Path("G:/Meu Drive/Tamara Chagas"); W, H, FPS, XF = 1920, 1080, 30, .7
ig = lambda k: next((Q / "ig").glob(f"*{k}*.mp4")); im = lambda n: next(T.glob(f"BRUTO/*/IMG_{n}.MOV"))
D24, D31, N05, O20, H30, S15, A19 = map(ig, ("1447549", "1545861", "5235288", "4906677", "0430115", "1565364", "6264656"))
EQ = T / "BRUTO/2026-12-14_Retratos-da-equipe-sorrindo/copy_2AB87641-BE37-4EFA-8195-AF83D374943B.mov"; REC = T / "CONTEÚDO/B-ROLL/02_EQUIPE-TRABALHANDO/EQUIPE_recepcao-parede-do-logo_03_usar-ate-9s.MOV"
HUM = T / "CONTEÚDO/2026-06 JUNHO/HUMOR - REALMENTE TRABALHANDO.mp4"; EP2 = CL / "reels/2026-10-21-vlog-natal-ep2/vlog-natal-ep02.mp4"
FT = Q / "ft"; GRUPO = FT / "2026-12-16_E_8786581_0.jpg"; AM = lambda j: FT / f"2026-09-25_E_4469190_{j}.jpg"
# (duração, formato, [(arquivo, início, velocidade, y do corte 0-1)]) · cheio = 16:9 · trio = 3 verticais inteiros · duo = 2 verticais cortados acima da legenda queimada
SEG = [(4.6, "titulo", []), (4.8, "cheio", [(REC, .1, .7, .24)]), (3.6, "cheio", [(EQ, 1.7, 1, 0)]), (3.6, "cheio", [(EQ, 6.4, .9, 0)]),
 (4.2, "trio", [(im(2876), 2.6, .75, 0), (im(3095), 0, .68, 0), (im(3028), 0, .4, 0)]),
 (4.2, "trio", [(N05, 40.35, .42, 0), (N05, 20.7, .33, 0), (N05, 42.65, .43, 0)]), (4.2, "trio", [(N05, 45.25, .42, 0), (N05, 50.1, .32, 0), (N05, 54.1, .45, 0)]),
 (4.4, "cheio", [(im(3101), 22.6, 1, 0)]),
 (4.0, "trio", [(O20, 62.55, .5, 0), (O20, 67.75, .43, 0), (O20, 72.2, .5, 0)]), (4.0, "trio", [(O20, 76.95, .48, 0), (O20, 79.55, .38, 0), (O20, 81.75, .55, 0)]),
 (4.6, "duo", [(O20, 101.65, .44, .06), (O20, 110.6, .55, .12)]),
 (3.4, "cheio", [(EQ, 17.1, .95, 0)]), (3.4, "cheio", [(EQ, 29.8, .95, 0)]),
 (2.4, "duo", [(S15, 1.40, .25, .04), (S15, 4.86, .37, .04)]), (4.0, "duo", [(HUM, 11.1, .9, .04), (HUM, 17.2, .95, .04)]),
 (4.2, "trio", [(EP2, 12.1, .75, 0), (EP2, 102.8, .7, 0), (EP2, 117.3, .95, 0)]),
 (3.0, "cheio", [(im(3094), 107.2, 1, 0)]), (3.6, "cheio", [(im(3105), 151.0, 1, 0)]),
 (4.2, "trio", [(im(2872), .3, 1, 0), (im(2877), 1.4, .75, 0), (im(3103), 4.0, .5, 0)]),
 (4.2, "trio", [(A19, 25.6, .34, 0), (A19, 76.65, .95, 0), (A19, 84.13, .48, 0)]), (4.0, "duo", [(A19, 81.02, .74, .1), (A19, 23.95, .38, .1)]),
 (3.8, "cheio", [(im(3101), 64.8, 1, 0)]),
 (3.6, "cheio", [(im(3091), 33.2, 1, 0)]),
 (5.2, "duo", [(D24, .3, .7, .06), (D24, 17.5, .85, 0, (554, 630, 0, 310))]), (4.2, "duo", [(D31, 66.0, .5, .1), (D31, 72.55, .9, .1)]),
 (4.8, "duo", [(H30, 5.0, .95, .04), (H30, 13.6, .7, .06)]), (4.2, "duo", [(D31, 69.9, .42, .1), (D31, 95.4, .67, .1)]),
 (4.0, "cheio", [(im(3101), 33.6, 1, 0)]), (3.6, "cheio", [(im(3094), 34.2, 1, 0)]),
 (4.0, "trio", [(im(3090), 0, .6, 0), (im(3092), 0, .3, 0), (im(2873), 4.6, .6, 0)]),
 (3.4, "cheio", [(im(3105), 147.9, .6, 0)]),
 (4.8, "duo", [(D31, 98.5, .58, .1), (D24, 4.0, .4, .06)]),
 (3.4, "cheio", [(EQ, 11.1, 1, 0)]), (3.4, "cheio", [(EQ, 22.1, 1, 0)]), (3.4, "cheio", [(EQ, 36.1, .95, 0)]), (3.4, "cheio", [(EQ, 45.2, 1, 0)]),
 (3.2, "cheio", [(EQ, 50.7, .5, 0)]),
 (4.2, "duo", [(AM(1), 0, 0, 0), (AM(5), 0, 0, 0)]), (3.6, "cheio", [(im(3084), 7.9, 1, 0)]),
 (8.6, "foto", []), (5.4, "logo", [])]
INIT = [0.0]
for d, *_ in SEG: INIT.append(round(INIT[-1] + d - XF, 3))
TOT = INIT[-1] + XF
def titulo():
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch(); g = b.new_page(viewport={"width": W, "height": H})
        for n, tx, css in (("t0", "Tamara Chagas Advocacia", "top:395px;font:400 40px/1 Jost;letter-spacing:.3em;text-transform:uppercase"), ("t1", "Nossa equipe", "top:465px;font:italic 400 210px/1 'Instrument Serif';letter-spacing:-.02em")):
            g.set_content(f"""<!doctype html><meta charset=utf8><link href="https://fonts.googleapis.com/css2?family=Jost:wght@400&family=Instrument+Serif:ital@1&display=block" rel=stylesheet><style>body{{margin:0;background:transparent}}div{{position:absolute;left:0;right:0;text-align:center;color:#fffaf2;{css}}}</style><div>{tx}</div>""", wait_until="networkidle")
            assert g.evaluate("document.fonts.ready.then(()=>[...document.fonts].some(f=>f.status=='loaded'))"); g.screenshot(path=str(Q / f"{n}.png"), omit_background=True)
        b.close()
def fundo():
    g = Image.open(GRUPO).convert("RGB").crop((0, 300, 1600, 1200)).resize((W, H)).filter(ImageFilter.GaussianBlur(46))
    return Image.blend(g, Image.new("RGB", (W, H), (38, 20, 16)), .62)
def enc(o, n): return [FF, "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-frames:v", str(n), "-c:v", "libx264", "-preset", "veryfast", "-crf", "12", "-pix_fmt", "yuv420p", str(o)]
def clipe(i):
    d, tp, its = SEG[i]; n = round(d * FPS); o = S / f"{i:02d}.mp4"
    if tp in ("titulo", "logo", "foto"):
        p = subprocess.Popen(enc(o, n), stdin=subprocess.PIPE); s = lambda x: (lambda c: c * c * (3 - 2 * c))(min(1, max(0, x)))
        bg = fundo()
        if tp == "titulo": TI = [Image.open(Q / f"t{j}.png").convert("RGBA") for j in (0, 1)]
        if tp == "foto": g = Image.open(GRUPO).convert("RGB")
        if tp == "logo":
            L = Image.open(LOGO).convert("RGBA"); L = L.crop(L.getbbox()); L = L.resize((560, round(560 * L.height / L.width)), Image.LANCZOS)
        for k in range(n):
            t = k / FPS
            if tp == "foto":
                z = 1 - .10 * s(t / d); w = 1600 * z; h = w * 9 / 16; cx = 800; cy = 1200 - h / 2 - 20 * (1 - z) ; x = cx - w / 2; f = g.transform((W, H), Image.AFFINE, (w / W, 0, x, 0, h / H, cy - h / 2), Image.BICUBIC)
            else:
                f = bg.copy(); lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
                if tp == "titulo":
                    for j, a0 in ((0, .3), (1, .8)):
                        a = s((t - a0) / 1.1); M = TI[j].copy(); M.putalpha(M.getchannel("A").point(lambda v: int(v * a))); lay.alpha_composite(M, (0, round(22 * (1 - a))))
                else:
                    a = s((t - .6) / 1.1); M = L.copy(); M.putalpha(L.getchannel("A").point(lambda v: int(v * a))); lay.paste(M, ((W - L.width) // 2, (H - L.height) // 2))
                f.paste(lay, (0, 0), lay)
            p.stdin.write(f.tobytes())
        p.stdin.close(); p.wait(); return i
    pw = {"cheio": W, "duo": 948, "trio": 624}[tp]; c = [FF, "-v", "error", "-y", "-threads", "2"]; fl = []
    for j, (a, ini, v, y, *rec) in enumerate(its):
        if v == 0:
            c += ["-loop", "1", "-r", str(FPS), "-t", str(d + .2), "-i", str(a)]; fl.append(f"[{j}:v]scale=-2:{H + 120},crop={pw}:{H}:(iw-ow)/2:'30+{(-1) ** j}*30*(t/{d}-.5)*2',setsar=1,format=yuv420p[p{j}]"); continue
        c += ["-ss", str(ini), "-t", f"{d * v + .15:.2f}", "-i", str(a)]
        esc = f"scale={pw}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={pw}:{H}:(iw-ow)/2:" + (f"min(ih*{y}\\,ih-oh)" if y else ("(ih-oh)/2"))
        if rec: esc = "crop=" + ":".join(map(str, rec[0])) + "," + esc
        mv = "" if (v == 1 and a not in (EQ, D31)) else f",minterpolate=fps={FPS}:mi_mode=mci:mc_mode=aobmc:vsbmc=1"
        fl.append(f"[{j}:v]{esc},setsar=1,setpts=(PTS-STARTPTS)/{v}{mv},fps={FPS},tpad=stop_mode=clone:stop_duration=2,format=yuv420p" + (",unsharp=5:5:.5" if tp != "cheio" else "") + f"[p{j}]")
    if len(its) > 1: fl.append("".join(f"[p{j}]" for j in range(len(its))) + f"xstack=inputs={len(its)}:fill=0xF4ECE2:layout=" + "|".join(f"{j * (pw + 24)}_0" for j in range(len(its))) + "[o]")
    else: fl.append("[p0]null[o]")
    subprocess.run(c + ["-filter_complex", ";".join(fl), "-map", "[o]", "-an", "-frames:v", str(n), "-c:v", "libx264", "-preset", "veryfast", "-crf", "13", "-pix_fmt", "yuv420p", str(o)], check=True)
    return i
LOGO = CL / "marca/logo-claro-recortado.png"
if not LOGO.exists(): LOGO = next(p for p in CL.rglob("logo-claro-recortado.png"))
def ler(i): return subprocess.Popen([FF, "-v", "error", "-i", str(S / f"{i:02d}.mp4"), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE, bufsize=W * H * 3)
def video():
    p = subprocess.Popen([FF, "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-maxrate", "18M", "-bufsize", "36M", "-profile:v", "high", "-level", "4.1", "-pix_fmt", "yuv420p", str(Q / "mudo.mp4")], stdin=subprocess.PIPE)
    ab = {}; tot = round(TOT * FPS); z = W * H * 3; ini = [round(x * FPS) for x in INIT[:-1]]; dur = [round(s[0] * FPS) for s in SEG]
    for k in range(tot):
        f = None
        for i in range(len(SEG)):
            if ini[i] <= k < ini[i] + dur[i]:
                if i not in ab: ab[i] = ler(i)
                b = ab[i].stdout.read(z)
                if len(b) < z: continue
                x = np.frombuffer(b, np.uint8)
                if f is None: f = x
                else:
                    a = (k - ini[i] + 1) / (XF * FPS + 1); a = int(256 * a * a * (3 - 2 * a)); f = ((f.astype(np.uint16) * (256 - a) + x.astype(np.uint16) * a) >> 8).astype(np.uint8)
            elif i in ab and k >= ini[i] + dur[i] and ab[i]: ab[i].stdout.close(); ab[i].wait(); ab[i] = None
        t = k / FPS; g = min(1, t / .8, (TOT - t) / 1.2)
        if f is None: f = np.zeros(z, np.uint8)
        if g < 1: f = (f * max(0, g)).astype(np.uint8)
        p.stdin.write(f.tobytes())
    p.stdin.close(); p.wait(); print("video", TOT)
def som():
    m = CL / "marca/audio/elegant-piano-leberch-pixabay.mp3"
    subprocess.run([FF, "-v", "error", "-y", "-i", str(Q / "mudo.mp4"), "-i", str(m), "-filter_complex", f"[1:a]aresample=48000,atrim=0:{TOT:.2f},loudnorm=I=-16:TP=-1.5:LRA=14,aresample=48000,afade=t=in:d=0.6,afade=t=out:st={TOT - 4:.2f}:d=4[a]", "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-movflags", "+faststart", "-shortest", str(P / "equipe-tv.mp4")], check=True); print("som ok")
def quadros():
    c = Image.new("RGB", (4 * 480, ((len(SEG) + 3) // 4) * 272))
    for i in range(len(SEG)):
        subprocess.run([FF, "-v", "error", "-y", "-ss", f"{SEG[i][0] * .55:.2f}", "-i", str(S / f"{i:02d}.mp4"), "-frames:v", "1", "-vf", "scale=478:-2", str(S / f"{i:02d}.jpg")])
        q = Image.open(S / f"{i:02d}.jpg"); ImageDraw.Draw(q).text((4, 2), f"{i} {INIT[i]:.0f}s", fill="yellow"); c.paste(q, ((i % 4) * 480, (i // 4) * 272))
    c.save(Q / "amostra.jpg", quality=88)
if __name__ == "__main__":
    a = sys.argv[1]; print(f"duracao {TOT:.1f}s, {len(SEG)} cenas")
    if a == "clipes":
        if not (Q / "t1.png").exists(): titulo()
        with F.ThreadPoolExecutor(8) as e:
            for i in e.map(clipe, [int(x) for x in sys.argv[2:]] or range(len(SEG))): print(i, end=" ", flush=True)
    else: globals()[a]()
