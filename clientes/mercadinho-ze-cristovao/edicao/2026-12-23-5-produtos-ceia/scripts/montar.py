"""Montagem leve (OpenCV + PIL + ffmpeg) do "5 produtos". Mesmo desenho do src/index.tsx, sem navegador.
Uso: python scripts/montar.py out/v1.mp4 [--so-quadros]  (--so-quadros: só a folha de conferência)"""
import subprocess, sys, math, random
import cv2, numpy as np, imageio_ffmpeg
from PIL import Image, ImageDraw, ImageFont, ImageFilter
FF = imageio_ffmpeg.get_ffmpeg_exe(); W, H, FPS, SR = 1080, 1920, 30, 48000
cv2.setNumThreads(6)
CREME = (255, 246, 194)
CENAS = [  # arquivo, início, duração, texto, corpo, tem giro na entrada
 ("6453", .45, 3.5, "5 produtos\nque vão salvar a\nsua ceia de Natal", 104, False),
 ("6454", .05, 2.0, "1 - Frango", 128, True), ("6455", .5, 2.0, "2 - Frutas", 128, True),
 ("6456", .6, 2.0, "3 - Lasanha", 128, True), ("6458", .7, 2.0, "4 - Batata palha", 118, True),
 ("6463", .2, 2.0, "5 - Leite condensado", 90, True),
 ("6463", 2.2, 3.0, "Tudo pra sua ceia no\nMercadinho\nJosé Cristóvão", 92, False)]
CY = 1385  # centro do bloco de texto; área útil x 60-920, até y 1560
q = lambda t: int(round(t * FPS))
ini = [sum(q(c[2]) for c in CENAS[:i]) for i in range(len(CENAS) + 1)]; TOTAL = ini[-1]

def mola(fr, amort=.55, w=.42):  # 0 -> 1 com leve passada
    if fr <= 0: return 0.0
    wd = w * math.sqrt(1 - amort**2); return 1 - math.exp(-amort*w*fr) * (math.cos(wd*fr) + amort*w/wd*math.sin(wd*fr))
def sombra(im, raio, forca, dy=4):
    a = im.split()[3].filter(ImageFilter.GaussianBlur(raio)).point(lambda v: min(255, int(v * forca)))
    s = Image.new("RGBA", im.size, (0, 0, 0, 0)); s.putalpha(a)
    b = Image.new("RGBA", im.size, (0, 0, 0, 0)); b.alpha_composite(s, (0, dy)); b.alpha_composite(im); return b
def bloco(txt, tam):
    fo = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", tam * 2); lin = txt.split("\n"); lh = int(tam * 1.06)
    im = Image.new("RGBA", (W * 2, (lh * len(lin) + 120) * 2), (0, 0, 0, 0)); d = ImageDraw.Draw(im); larg = 0
    for i, l in enumerate(lin):
        tr = -tam * .055 * 2; ws = [fo.getlength(ch) + (tr if ch != " " else tr * .4) for ch in l]; t = sum(ws) - tr
        larg = max(larg, t / 2); x = W - 2 * 50 - t / 2  # centro da área útil: x 490
        for ch, wch in zip(l, ws): d.text((x, (60 + i * lh) * 2), ch, font=fo, fill=CREME + (255,)); x += wch
    im = im.resize((W, im.height // 2), Image.LANCZOS)
    assert larg <= 862, (txt, larg); return sombra(im, 12, .95), larg, lh * len(lin)
def estrela(t):
    k = 4; im = Image.new("RGBA", (int(t*1.6)*k,)*2, (0, 0, 0, 0)); c = im.width / 2; p = []
    for i in range(10):
        r = (t/2 if i % 2 == 0 else t*.21) * k; a = math.pi*i/5 - math.pi/2; p.append((c + r*math.cos(a), c + r*math.sin(a)))
    ImageDraw.Draw(im).polygon(p, fill=CREME + (255,)); return sombra(im.resize((im.width//k,)*2, Image.LANCZOS), 4, .7, 2)
def por(fr, spr, cx, cy, esc=1., ang=0., op=1.):
    if esc < .02 or op <= 0: return
    s = spr
    if ang: s = s.rotate(ang, Image.BICUBIC)
    if abs(esc - 1) > .002: s = s.resize((max(1, int(s.width*esc)), max(1, int(s.height*esc))), Image.BILINEAR)
    a = np.asarray(s); x, y = int(cx - s.width/2), int(cy - s.height/2)
    x0, y0, x1, y1 = max(0, x), max(0, y), min(W, x + s.width), min(H, y + s.height)
    if x0 >= x1 or y0 >= y1: return
    a = a[y0-y:y1-y, x0-x:x1-x]; al = a[..., 3:4].astype(np.float32) / 255 * op
    fr[y0:y1, x0:x1] = (fr[y0:y1, x0:x1] * (1 - al) + a[..., 2::-1] * al).astype(np.uint8)

TX = [bloco(c[3], c[4]) for c in CENAS]
random.seed(5); BK = []
for i in range(20):
    t = 12 + random.random()*26; r = int(t); g = np.zeros((r*2+8,)*2, np.float32); cv2.circle(g, (r+4, r+4), int(t/2), 1., -1, cv2.LINE_AA)
    BK.append((cv2.GaussianBlur(g, (0, 0), 2), random.random()*1080, random.random()*2000, 1.2 + random.random()*2.2))
def plano(img, k, i):
    c = CENAS[i]; d = q(c[2]); ent = max(0, 1 - k/6)**3 if c[5] else 0; sai = 0
    if i + 1 < len(CENAS) and CENAS[i+1][5]: sai = max(0, (k - (d - 5)) / 5)**2
    g = max(ent, sai); z = 1.02 + k/d*.05 + g*.4 + ((1 - max(0, 1 - k/7)**3)*.10 if i == 6 else 0)
    dx = ent*240 - sai*240
    if g > .02:  # borra em meia resolução: rápido e invisível no borrão
        img = cv2.resize(img, (W//2, H//2), interpolation=cv2.INTER_AREA); n = max(3, int(g*150)) | 1; img = cv2.blur(cv2.blur(img, (n, 1)), (n//2 | 1, 1 + 2*int(g*4)))
        b, gg, r = cv2.split(img); s = int(g*9); img = cv2.resize(cv2.merge([np.roll(b, -s, 1), gg, np.roll(r, s, 1)]), (W, H))
    M = np.float32([[z, 0, W*.5*(1-z) + dx], [0, z, H*.35*(1-z)]])
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)  # sem grade: cor e luz da gravação
def quadro(img, k, i, n):
    fr = plano(img, k, i)
    for j, (s, x, y, v) in enumerate(BK):
        X, Y = int(x + math.sin(n/24 + j)*26), int(1960 - (y + n*v) % 2000); h = s.shape[0]
        if X < 0 or Y < 0 or X + h > W or Y + h > H: continue
        a = (s * (.15 + .3*abs(math.sin(n/13 + j*2))))[..., None]; fr[Y:Y+h, X:X+h] = (fr[Y:Y+h, X:X+h]*(1-a) + np.array([170, 226, 255])*a).astype(np.uint8)
    t, larg, alt = TX[i]; e = mola(k + 1); por(fr, t, W/2, CY + (1-e)*60, .8 + .2*e, 0, min(1, e*1.4))
    L, R, T, B = 490 - larg/2, 490 + larg/2, CY - alt/2, CY + alt/2
    for j, (sx, sy, st) in enumerate([(L+50, T-38, 64), (R-110, T-34, 42), (max(70, L-30), T+4, 34), (L+170, B+44, 58), (R-50, B+36, 48)]):
        por(fr, ESTR[st], sx, sy, mola(k - 2 - j*2, .4, .45)*(1 + .12*math.sin(n/5 + j*1.9)), 10*math.sin(n/14 + j))
    return fr
ESTR = {t: estrela(t) for t in (64, 42, 34, 58, 48)}

def som(p, *f):
    r = subprocess.run([FF, "-v", "error", *f, "-i", p, "-vn", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(r, np.float32).copy()
def audio(dst):
    n = TOTAL * SR // FPS; mix = np.zeros(n, np.float32)
    def soma(s, qd, g):
        a = max(0, int(qd * SR / FPS)); s = s[:n-a]; mix[a:a+len(s)] += s * g
    v = som("public/midia/6453.mp4", "-ss", str(CENAS[0][1]), "-t", str(CENAS[0][2])); r = SR//20; v[:r] *= np.linspace(0, 1, r); v[-r:] *= np.linspace(1, 0, r)
    soma(v / np.abs(v).max(), 0, .8)
    m = som("public/trilha.wav")[:n]; t = np.arange(len(m)) / SR; mix[:len(m)] += m * np.interp(t, [3.3, 3.55], [.10, .55])
    sf = {k: (lambda s: s / np.abs(s).max())(som(f"public/sfx/{k}.wav")) for k in ("sopro", "impacto", "brilho")}
    for i in range(1, 6): soma(sf["sopro"], ini[i] - 5, .55); soma(sf["impacto"], ini[i], .35)
    soma(sf["impacto"], ini[6], .45); soma(sf["brilho"], ini[6], .3)
    mix.tofile(dst)
def quadros(i):
    c = CENAS[i]; cap = cv2.VideoCapture(f"public/midia/{c[0]}.mp4")
    for _ in range(q(c[1])): cap.grab()
    img = None
    for k in range(q(c[2])):
        ok, x = cap.read(); img = x if ok else img; assert ok, (c, k); yield k, img
saida = sys.argv[1]; folha = []
marca = {ini[i] + d for i in range(7) for d in (1, q(CENAS[i][2])//2, q(CENAS[i][2]) - 2)}
so = "--so-quadros" in sys.argv; p = None
if not so:
    audio("out/mix.f32")
    p = subprocess.Popen([FF, "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", "30", "-i", "-", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "out/mix.f32",
      "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000", "-c:v", "libx264", "-preset", "veryfast", "-crf", "17", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-c:a", "aac", "-b:a", "192k", "-ac", "2", "-movflags", "+faststart", "-shortest", saida], stdin=subprocess.PIPE)
for i in range(7):
    for k, img in quadros(i):
        n = ini[i] + k
        if so and n not in marca: continue
        fr = quadro(img, k, i, n)
        if n in marca: folha.append(cv2.resize(fr, (270, 480), interpolation=cv2.INTER_AREA))
        if p: p.stdin.write(fr.tobytes())
    print(CENAS[i][3].replace("\n", " "), "ok", flush=True)
if p: p.stdin.close(); print("ffmpeg", p.wait())
cv2.imwrite("out/folha.jpg", np.vstack([np.hstack([folha[a*3+b] for a in range(7)]) for b in range(3)]))
print("quadros", TOTAL, TOTAL / FPS)
