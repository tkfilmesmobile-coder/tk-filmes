"""Copia o que houver de novo na pasta Confraternização do Drive (só leitura lá) e faz a folha de quadros de cada vídeo. uso: python levantar.py"""
import re, imageio_ffmpeg, pathlib, subprocess, shutil, json, sys
from concurrent.futures import ThreadPoolExecutor
sys.stdout.reconfigure(encoding="utf8")
A = pathlib.Path(__file__).resolve().parent; G = pathlib.Path("G:/Meu Drive/Tamara Chagas/Confraternização")
FF = imageio_ffmpeg.get_ffmpeg_exe(); VID = {".mov", ".mp4", ".m4v"}; J = A / "levantamento.json"; L = json.loads(J.read_text("utf8")) if J.exists() else {}
def um(f):
    d = A / "bruto" / f.name
    if not d.exists() or d.stat().st_size != f.stat().st_size: shutil.copy2(f, d)
    if f.suffix.lower() not in VID: return f.name, {"foto": True}
    s = subprocess.run([FF, "-hide_banner", "-i", str(d)], capture_output=True, text=True, encoding="utf8", errors="replace").stderr
    h, m, x = re.search(r"Duration: (\d+):(\d+):([\d.]+)", s).groups(); dur = int(h) * 3600 + int(m) * 60 + float(x)
    v = next(l for l in s.splitlines() if "Video:" in l); w, k = map(int, re.search(r"(\d{3,5})x(\d{3,5})", v).groups())
    r = re.search(r"rotation of (-?[\d.]+)", s)
    if r and round(abs(float(r[1]))) % 180 == 90: w, k = k, w
    fps = re.search(r"([\d.]+) fps", v); c = re.search(r"creation_time\s*: (\S{19})", s)
    subprocess.run([FF, "-v", "error", "-y", "-threads", "2", "-i", str(d), "-an", "-vf", f"fps={6/dur:.5f},scale=-2:300,tile=6x1", "-frames:v", "1", str(A / "_q" / (d.stem + ".jpg"))])
    return f.name, {"dur": round(dur, 1), "tam": f"{w}x{k}", "fps": fps and fps[1], "hdr": "arib-std-b67" in v or "smpte2084" in v, "audio": "Audio:" in s, "criado": c and c[1]}
novos = [f for f in sorted(G.iterdir()) if f.name != "desktop.ini" and f.name not in L]
with ThreadPoolExecutor(4) as e:
    for n, i in e.map(um, novos): L[n] = i; print(n, i)
J.write_text(json.dumps(L, ensure_ascii=False, indent=1), "utf8"); print(len(novos), "novos, total", len(L))
