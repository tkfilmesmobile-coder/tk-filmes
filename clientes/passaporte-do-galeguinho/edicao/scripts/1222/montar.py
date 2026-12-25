"""Gravação de 2026-12-22: monta o vídeo-base cortado de cada vídeo (trechos.py, VIDEOS).
Igual ao scripts/1105/montar.py, com três diferenças: um vídeo por chamada, imagem que toca ao contrário ("r") e clipe
buscado também no bruto da visita ao Açougue Diniz.
Saída: ../../public/midia/1130-<vid>.mp4 (1080x1920, 30 fps) + ../../public/legendas/1130-<vid>-edl.json
Uso: python montar.py <vid> [<vid> ...]   |   python montar.py --conferir <vid> ...   |   python montar.py --todos
"""
import json
import os
import site
import subprocess
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
from trechos import VIDEOS  # noqa: E402
BRUTOS = [os.path.join(AQUI, "bruto"), os.path.join(AQUI, "bruto", "banco"), os.path.join(AQUI, "..", "1130", "bruto"), os.path.join(AQUI, "..", "1105", "bruto")]
TMP = os.path.join(AQUI, "analise", "trechos")
FF = os.path.join(os.environ["LOCALAPPDATA"], "CapCut", "Apps", "9.6.0.4097", "ffmpeg.exe")
PUB = os.path.join(AQUI, "..", "..", "public")
FPS = 30
FADE = 0.02


def dur_de(t):
    return t["som"][2] - t["som"][1] if "som" in t else t["dur"]


def clipe(nome):
    for b in BRUTOS:
        for ext in (".MOV", ".mp4"):
            p = os.path.join(b, nome + ext)
            if os.path.exists(p):
                return p
    raise SystemExit(f"clipe não achado: {nome}")


def cor(nome):
    """Clipe HDR (HLG) do iPhone passa pela tabela hlg709.cube (hlg.py); o resto já é BT.709."""
    if nome.startswith(("IMG_27", "IMG_28")):
        return "scale=in_color_matrix=bt2020:in_range=tv,format=gbrp10le,lut3d=hlg709.cube,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,"
    return ""


def monta_trecho(t, saida):
    D = dur_de(t)
    entradas, filtros, rotulos = [], [], []
    usado = 0.0
    for k, p in enumerate(t["img"]):
        d = D - usado if p[3] is None else p[3]
        usado += d
        entradas += ["-ss", f"{p[2]:.3f}", "-t", f"{d + 0.3:.3f}", "-i", clipe(p[1])]
        volta = ",reverse" if p[0] == "r" else ""
        # o bruto já é vertical 9:16: só reduz, sem cortar nem reenquadrar
        filtros.append(f"[{k}:v]trim=0:{d:.4f},setpts=PTS-STARTPTS{volta},fps={FPS},{cor(p[1])}scale=1080:1920:flags=lanczos:out_range=tv,"
                       f"setsar=1,format=yuv420p[p{k}]")
        rotulos.append(f"[p{k}]")
    nv = len(t["img"])
    filtros.append("".join(rotulos) + f"concat=n={nv}:v=1:a=0,trim=end_frame={round(D * FPS)}[v]")
    if "som" in t:
        nome, a, b = t["som"]
        entradas += ["-ss", f"{a:.3f}", "-t", f"{b - a:.3f}", "-i", clipe(nome)]
        filtros.append(f"[{nv}:a]aresample=48000,aformat=channel_layouts=stereo,atrim=0:{D:.4f},asetpts=PTS-STARTPTS,"
                       f"afade=t=in:d={FADE},afade=t=out:st={D - FADE:.4f}:d={FADE}[a]")
    else:
        entradas += ["-f", "lavfi", "-t", f"{D:.4f}", "-i", "anullsrc=r=48000:cl=stereo"]
        filtros.append(f"[{nv}:a]anull[a]")
    subprocess.run([FF, "-v", "error", "-y", *entradas, "-filter_complex", ";".join(filtros), "-map", "[v]", "-map", "[a]",
                    "-c:v", "h264_nvenc", "-preset", "p7", "-rc", "vbr", "-cq", "16", "-b:v", "20M", "-r", str(FPS),
                    "-color_range", "tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
                    "-c:a", "pcm_s16le", "-t", f"{D:.4f}", saida], check=True, cwd=AQUI)


def whisper():
    for sp in site.getsitepackages():
        for sub in ("nvidia/cublas/bin", "nvidia/cudnn/bin"):
            d = os.path.join(sp, sub)
            if os.path.isdir(d):
                os.add_dll_directory(d); os.environ["PATH"] = d + os.pathsep + os.environ["PATH"]
    from faster_whisper import WhisperModel
    return WhisperModel("large-v3", device="cuda", compute_type="int8_float16")


def conferir(vids):
    import wave

    import numpy as np
    m = whisper()
    norm = lambda s: " ".join("".join(c for c in w.lower() if c.isalnum()) for w in s.split())
    for vid in vids:
        for i, t in enumerate(VIDEOS[vid]):
            if "som" not in t:
                continue
            nome, a, b = t["som"]
            w16 = os.path.join(TMP, f"{vid}-{i:02d}-{t['id']}.wav")
            subprocess.run([FF, "-v", "error", "-y", "-ss", f"{a:.3f}", "-t", f"{b - a:.3f}", "-i", clipe(nome), "-vn", "-ac", "1",
                            "-ar", "16000", "-af", f"afade=t=in:d={FADE},afade=t=out:st={b - a - FADE:.3f}:d={FADE}", w16], check=True)
            with wave.open(w16) as w:
                x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
            segs, _ = m.transcribe(x, language="pt", word_timestamps=True, beam_size=5, condition_on_previous_text=False)
            ouvido = " ".join(p.word.strip() for s in segs for p in s.words)
            ok = norm(ouvido) == norm(t["txt"])
            print(f"[{vid}:{t['id']}] {'OK ' if ok else '?? '}{ouvido}")
            if not ok:
                print(f"{'':>6}esperado: {t['txt']}")


def montar(vid):
    lista, edl, t0 = [], [], 0.0
    for i, t in enumerate(VIDEOS[vid]):
        arq = os.path.join(TMP, f"{vid}-{i:02d}-{t['id']}.mov")
        monta_trecho(t, arq)
        D = dur_de(t)
        lista.append(f"file '{arq}'")
        u, imgs = 0.0, []
        for p in t["img"]:
            d = D - u if p[3] is None else p[3]
            imgs.append({"de": round(t0 + u, 3), "ate": round(t0 + u + d, 3), "fonte": p[1], "ini": p[2]})
            u += d
        edl.append({"id": t["id"], "de": round(t0, 3), "ate": round(t0 + D, 3), "txt": t.get("txt", ""), "imagens": imgs,
                    "som": list(t["som"]) if "som" in t else None})
        t0 += D
    lst = os.path.join(TMP, f"{vid}-lista.txt")
    open(lst, "w", encoding="utf-8").write("\n".join(lista))
    saida = os.path.join(PUB, "midia", f"1222-{vid}.mp4")
    subprocess.run([FF, "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c:v", "copy", "-c:a", "aac", "-b:a", "320k",
                    "-movflags", "+faststart", saida], check=True)
    json.dump({"total": round(t0, 3), "fps": FPS, "trechos": edl}, open(os.path.join(PUB, "legendas", f"1222-{vid}-edl.json"), "w",
              encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"{vid}: {len(edl)} trechos, {t0:.2f} s")


if __name__ == "__main__":
    os.makedirs(TMP, exist_ok=True)
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    vids = list(VIDEOS) if "--todos" in sys.argv else args
    if "--conferir" in sys.argv:
        conferir(vids)
    else:
        for v in vids:
            montar(v)
