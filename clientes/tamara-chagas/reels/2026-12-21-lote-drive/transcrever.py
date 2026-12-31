"""Lote de vídeos que a Talyta subiu na raiz do Drive da Tamara em 21/12/2026: transcreve (faster-whisper small, CPU),
tira duração/resolução e uma folha com 6 quadros de cada vídeo (_q/<nome>.jpg). Saída: transcricoes.md e _q/palavras.json."""
import json, subprocess, pathlib, re, numpy as np, imageio_ffmpeg
from faster_whisper import WhisperModel
from PIL import Image
FF = imageio_ffmpeg.get_ffmpeg_exe(); D = pathlib.Path("G:/Meu Drive/Tamara Chagas"); A = pathlib.Path(__file__).parent; Q = A / "_q"
vs = sorted(D.glob("BRUTO/*/IMG_*.MOV")); m = WhisperModel("small", device="cpu", compute_type="int8")
PJ = Q / "palavras.json"; W = json.loads(PJ.read_text(encoding="utf-8")) if PJ.exists() else {}
md = A / "transcricoes.md"
if not md.exists(): md.write_text("# Transcrições · lote do Drive (21/12/2026)\n\nVídeos em `G:\\Meu Drive\\Tamara Chagas\\` (raiz). Transcrição automática, conferir nomes e termos.\n", encoding="utf-8")
for f in vs:
    if f.name in W: continue
    info = subprocess.run([FF, "-i", str(f)], capture_output=True, text=True, errors="ignore").stderr
    dur = re.search(r"Duration: (\d+):(\d+):([\d.]+)", info); dur = int(dur[1]) * 3600 + int(dur[2]) * 60 + float(dur[3]) if dur else 0
    res = re.search(r"Video:.*?(\d{3,4})x(\d{3,4})", info); rot = "rotate" in info or "displaymatrix" in info
    fr = []
    for i in range(6):
        t = dur * (i + .5) / 6; o = Q / f"_f{i}.jpg"
        subprocess.run([FF, "-v", "error", "-y", "-ss", f"{t:.2f}", "-i", str(f), "-frames:v", "1", "-vf", "scale=-2:360", str(o)])
        if o.exists(): fr.append(Image.open(o).convert("RGB")); o.unlink()
    if fr:
        sh = Image.new("RGB", (sum(x.width for x in fr), 360)); x = 0
        for im in fr: sh.paste(im, (x, 0)); x += im.width
        sh.save(Q / f"{f.stem}.jpg", quality=80)
    raw = subprocess.run([FF, "-v", "error", "-i", str(f), "-ac", "1", "-ar", "16000", "-f", "s16le", "-"], capture_output=True).stdout
    a = np.frombuffer(raw, np.int16).astype(np.float32) / 32768
    segs, _ = m.transcribe(a, language="pt", word_timestamps=True, vad_filter=True)
    L = []; pw = []
    for s in segs:
        L.append(f"- `{int(s.start//60)}:{s.start%60:04.1f}` {s.text.strip()}"); pw += [[w.word.strip(), round(w.start, 2), round(w.end, 2)] for w in s.words]
    W[f.name] = pw; PJ.write_text(json.dumps(W, ensure_ascii=False), encoding="utf-8")
    with md.open("a", encoding="utf-8") as h:
        h.write(f"\n## {f.name} · {int(dur//60)}:{dur%60:04.1f} · {res[1]+'x'+res[2] if res else '?'}\n\n" + ("\n".join(L) if L else "_(sem fala)_") + "\n")
    print(f.name, round(dur), "s,", len(L), "trechos", flush=True)
print("FIM", flush=True)
