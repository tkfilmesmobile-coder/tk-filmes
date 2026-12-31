"""Prepara o vídeo de Ano Novo: quadros da fala, recorte da Dra. Tamara (isnet) nos trechos em camada e cenas em câmera lenta."""
import subprocess, pathlib, sys, imageio_ffmpeg, numpy as np
FF = imageio_ffmpeg.get_ffmpeg_exe(); A = pathlib.Path(__file__).resolve().parent; Q = A / "_q"
P = A.parent / "2026-12-28-confraternizacao/bruto"; BR = sorted((P / "brinde").glob("*.mp4")); D = pathlib.Path("G:/Meu Drive/Tamara Chagas")
I = lambda n: P / f"IMG_{n}.MOV"
TR = D / "CONTEÚDO/B-ROLL/02_EQUIPE-TRABALHANDO/EQUIPE_trabalhando_01.MOV"; RE = D / "CONTEÚDO/B-ROLL/02_EQUIPE-TRABALHANDO/EQUIPE_recepcao-parede-do-logo_03_usar-ate-9s.MOV"
EQ = D / "BRUTO/2026-12-14_Retratos-da-equipe-sorrindo/copy_2AB87641-BE37-4EFA-8195-AF83D374943B.mov"
MASC = [(0, 3.5), (5.5, 8.6), (25, 28.3), (28.8, 31.8), (43.2, 46.9), (70, 72), (83.8, 86.9), (89.7, 91.5)]
# (entra, sai, tipo, [(arquivo, início, velocidade)])
CENAS = [(3.35, 5.75, "cheia", [(I(3709), 47.2, .6)]), (5.75, 8.4, "atras", [(I(3719), 4.4, .6)]),
 (10.6, 11.75, "cheia", [(TR, 1, .7)]), (11.75, 12.75, "cheia", [(I(3715), 34.2, .6)]), (12.75, 13.9, "cheia", [(I(3709), 55.4, .6)]), (13.9, 15.05, "cheia", [(I(3705), 14.4, .7)]),
 (19.7, 21.35, "cheia", [(I(3718), 1.6, .6)]), (25.2, 28.15, "atras", [(I(3716), .3, .6)]), (32.1, 33.95, "cheia", [(RE, .3, .7)]), (37.2, 39.55, "cheia", [(I(3709), 64.7, .5)]),
 (43.4, 46.7, "atras", [(BR[1], 3.0, .6)]), (46.7, 48.35, "cheia", [(I(3700), .9, .6)]), (48.5, 51.45, "cards", [(I(3717), 8.3, .6), (I(3717), 1.4, .6), (I(3718), 15.2, .6)]),
 (55.85, 58.35, "cheia", [(BR[0], 3.3, .5)]), (72.1, 74.05, "cheia", [(I(3716), 4.2, .6)]), (79.4, 82.1, "cheia", [(I(3719), 28.5, .6)]),
 (84.1, 86.6, "grade", [(I(3687), 1, .6), (I(3691), .3, .6), (I(3692), .1, .6), (I(3689), .8, .6), (I(3693), .2, .5), (I(3690), .3, .6), (EQ, 1.7, .7), (EQ, 10.9, .7), (EQ, 6.4, .7), (EQ, 17.2, .7), (EQ, 22.2, .7), (EQ, 29.7, .7)]),
 (91.3, 93.7, "cheia", [(BR[4], .15, .6)]), (93.7, 96.0, "cheia", [(BR[1], 8.4, .6)]), (96.0, 98.8, "cheia", [(BR[0], 5.6, .5)])]
def cena(i, j):
    """câmera lenta por fluxo óptico: cria os quadros do meio entre dois quadros reais"""
    import cv2; cv2.setNumThreads(2)
    a, b, tp, ms = CENAS[i]; f, s, v = ms[j]; o = Q / f"cx{i}_{j}"; n = int((b - a + .5) * 24)
    if len(list(o.glob("*.jpg"))) >= n: return
    o.mkdir(exist_ok=True); w, h = {"cards": (540, 720), "grade": (360, 480)}.get(tp, (1080, 1920)); fp = 24 if f == EQ else 30
    cor = "eq=contrast=1.05:gamma=1.1" + (",hqdn3d=2:2:4:4,unsharp=7:7:.8" if "WhatsApp" in f.name else ",unsharp=5:5:.4")
    r = subprocess.run([FF, "-v", "error", "-ss", str(s), "-t", f"{n / 24 * v + .3:.2f}", "-i", str(f), "-vf", f"fps={fp},scale={w}:{h}:force_original_aspect_ratio=increase:flags=lanczos,crop={w}:{h},{cor}", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], capture_output=True, check=True).stdout
    V = np.frombuffer(r, "u1").reshape(-1, h, w, 3); D_ = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); k = max(1, w // 360); C = {}
    gy, gx = np.mgrid[0:h, 0:w].astype("f4"); g = lambda q: cv2.resize(cv2.cvtColor(V[q], 6), (w // k, h // k), interpolation=cv2.INTER_AREA)
    for z in range(n):
        p = min(z / 24 * v * fp, len(V) - 1.001); q = int(p); u = p - q
        if u < .04: y = V[q]
        elif u > .96: y = V[q + 1]
        else:
            if q not in C: C = {q: [cv2.resize(D_.calc(g(c), g(d), None), (w, h)) * k for c, d in ((q, q + 1), (q + 1, q))]}
            f1, f2 = C[q]; A1 = cv2.remap(V[q], gx - u * f1[..., 0], gy - u * f1[..., 1], 1, borderMode=2); A2 = cv2.remap(V[q + 1], gx - (1 - u) * f2[..., 0], gy - (1 - u) * f2[..., 1], 1, borderMode=2); y = cv2.addWeighted(A1, 1 - u, A2, u, 0)
        cv2.imwrite(str(o / f"{z + 1:03d}.jpg"), y, [1, 93])
    print("cena", i, j, n, len(V), flush=True)
def masc(k, n):
    import cv2, onnxruntime as ort; so = ort.SessionOptions(); so.intra_op_num_threads = 4
    s = ort.InferenceSession(str(pathlib.Path.home() / ".u2net/isnet-general-use.onnx"), so, providers=["CPUExecutionProvider"]); (Q / "mk").mkdir(exist_ok=True)
    F = [f for a, b in MASC for f in range(int(a * 24) + 1, int(b * 24) + 2, 2)]
    for f in F[len(F) * k // n:len(F) * (k + 1) // n]:
        o = Q / f"mk/{f:05d}.webp"
        if o.exists(): continue
        x = cv2.imread(str(Q / f"fr/{f:05d}.jpg"))
        if x is None: continue
        y = cv2.resize(x, (1024, 1024), interpolation=cv2.INTER_AREA)[:, :, ::-1].astype("f4") / 255 - .5
        m = s.run(None, {s.get_inputs()[0].name: y.transpose(2, 0, 1)[None]})[0][0, 0]; m = (m - m.min()) / (m.max() - m.min() + 1e-6)
        m = cv2.resize(m, (1080, 1920), interpolation=cv2.INTER_CUBIC); m = np.clip((m - .25) / .6, 0, 1); m[:300] = 0
        q, l, st, _ = cv2.connectedComponentsWithStats((m > .3).astype("u1")); 
        if q > 2: g = 1 + st[1:, 4].argmax(); m *= cv2.dilate((l == g).astype("u1"), np.ones((9, 9)))
        cv2.imwrite(str(o), np.dstack([x, (m * 255).astype("u1")]), [cv2.IMWRITE_WEBP_QUALITY, 92])
    print("masc", k, "ok", flush=True)
def meio():
    import cv2; D_ = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); gy, gx = np.mgrid[0:1920, 0:1080].astype("f4"); n = 0
    for p in sorted((Q / "mk").glob("*.webp")):
        f = int(p.stem); o = Q / f"mk/{f + 1:05d}.webp"; d = Q / f"mk/{f + 2:05d}.webp"
        if o.exists() or not d.exists(): continue
        x = cv2.imread(str(Q / f"fr/{f + 1:05d}.jpg")); g = lambda z: cv2.resize(cv2.cvtColor(z, 6), (360, 640), interpolation=3); S = 0
        for e in (p, d): z = cv2.imread(str(e), -1); fl = cv2.resize(D_.calc(g(x), g(z[..., :3]), None), (1080, 1920)) * 3; S = S + cv2.remap(z[..., 3], gx + fl[..., 0], gy + fl[..., 1], 1).astype("f4")
        cv2.imwrite(str(o), np.dstack([x, (S / 2).astype("u1")]), [cv2.IMWRITE_WEBP_QUALITY, 92]); n += 1
    print("meio", n)
if __name__ == "__main__":
    c = sys.argv[1]
    if c == "fr": (Q / "fr").mkdir(exist_ok=True); subprocess.run([FF, "-v", "error", "-y", "-i", str(Q / "an.mov"), "-vf", "fps=24,scale=out_range=pc", "-q:v", "2", str(Q / "fr/%05d.jpg")], check=True); print("fr", len(list((Q / "fr").glob("*.jpg"))))
    elif c == "masc": masc(int(sys.argv[2]), int(sys.argv[3]))
    elif c == "meio": meio()
    else:
        from concurrent.futures import ThreadPoolExecutor
        L = [(i, j) for i, x in enumerate(CENAS) for j in range(len(x[3]))]; list(ThreadPoolExecutor(3).map(lambda z: cena(*z), L)); print("cenas prontas")
