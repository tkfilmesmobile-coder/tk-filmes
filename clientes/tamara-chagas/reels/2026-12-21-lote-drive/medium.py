"""Curadoria: whisper medium com tempo por palavra nas entrevistas de fim de ano (regra do AGENTS.md). Saída _q/medium.json."""
import json, subprocess, pathlib, numpy as np, imageio_ffmpeg
from faster_whisper import WhisperModel
FF = imageio_ffmpeg.get_ffmpeg_exe(); D = pathlib.Path("G:/Meu Drive/Tamara Chagas"); Q = pathlib.Path(__file__).parent / "_q"
OUT = Q / "medium.json"; R = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {}
m = WhisperModel("medium", device="cpu", compute_type="int8")
for n in ["3086", "3087", "3088", "3089", "3083", "3093", "3097", "3091", "3105", "3084"]:
    f = next(D.glob(f"BRUTO/*/IMG_{n}.MOV"))
    if f.name in R: continue
    raw = subprocess.run([FF, "-v", "error", "-i", str(f), "-ac", "1", "-ar", "16000", "-f", "s16le", "-"], capture_output=True).stdout
    a = np.frombuffer(raw, np.int16).astype(np.float32) / 32768
    segs, _ = m.transcribe(a, language="pt", word_timestamps=True, initial_prompt="Escritório Tamara Chagas Advocacia. 2026, 2027. Gratidão.")
    R[f.name] = [[s.start, s.end, s.text.strip(), [[w.word.strip(), round(w.start, 2), round(w.end, 2)] for w in s.words]] for s in segs]
    OUT.write_text(json.dumps(R, ensure_ascii=False), encoding="utf-8"); print(f.name, len(R[f.name]), flush=True)
print("FIM")
