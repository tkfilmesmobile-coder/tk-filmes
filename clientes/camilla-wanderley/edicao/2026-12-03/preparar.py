"""Diária de 2026-12-03 (vídeos) e 2026-11-19 (fotos). Converte os .MOV 4K (SDR, iPhone) em MP4 1080x1920 pra edição,
extrai o áudio e transcreve palavra a palavra (faster-whisper large-v3-turbo na GPU). Mesmo processo da diária de 22/10.

Uso: python preparar.py
Entrada: Drive BRUTO/VÍDEOS/2026-12-03 · Diária consultório
Saídas: perfil-video/public/midia/2026-12-03/sdr/<nome>.mp4 e wav/<nome>.wav, transcricoes/<nome>.json ao lado deste script.
"""
import glob, json, os, site, subprocess, wave
import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
ENTRADA = r"H:\Meu Drive\Dra. Camilla Wanderlley\BRUTO\VÍDEOS\2026-12-03 · Diária consultório"
MIDIA = os.path.normpath(os.path.join(AQUI, "..", "perfil-video", "public", "midia", "2026-12-03"))
FF = os.path.join(AQUI, "..", "perfil-video", "node_modules", "@remotion", "compositor-win32-x64-msvc", "ffmpeg.exe")
for sp in site.getsitepackages():
    for sub in ("nvidia/cublas/bin", "nvidia/cudnn/bin"):
        d = os.path.join(sp, sub)
        if os.path.isdir(d):
            os.add_dll_directory(d); os.environ["PATH"] = d + os.pathsep + os.environ["PATH"]


def converter(src):
    nome = os.path.splitext(os.path.basename(src))[0]
    mp4 = os.path.join(MIDIA, "sdr", nome + ".mp4")
    wav = os.path.join(MIDIA, "wav", nome + ".wav")
    if not os.path.exists(mp4):
        # o ffmpeg aplica a rotação do iPhone sozinho; vertical vira 1080x1920
        subprocess.run([FF, "-v", "error", "-y", "-i", src, "-vf", "scale=1080:-2,format=yuv420p", "-c:v", "h264_nvenc",
                        "-preset", "p5", "-cq", "19", "-b:v", "0", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", mp4], check=True)
    if not os.path.exists(wav):
        subprocess.run([FF, "-v", "error", "-y", "-i", src, "-vn", "-ac", "1", "-ar", "16000", wav], check=True)
    return nome, wav


def main():
    for p in ("sdr", "wav"):
        os.makedirs(os.path.join(MIDIA, p), exist_ok=True)
    saida = os.path.join(AQUI, "transcricoes"); os.makedirs(saida, exist_ok=True)
    feitos = [converter(c) for c in sorted(glob.glob(os.path.join(ENTRADA, "*.MOV")))]
    print(f"convertidos: {len(feitos)}", flush=True)
    from faster_whisper import WhisperModel
    model = WhisperModel("large-v3-turbo", device="cuda", compute_type="float16")
    for nome, wav in feitos:
        js = os.path.join(saida, nome + ".json")
        if os.path.exists(js):
            continue
        with wave.open(wav, "rb") as w:
            audio = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768.0
        segs, info = model.transcribe(audio, language="pt", beam_size=5, word_timestamps=True, vad_filter=True,
                                      condition_on_previous_text=False)
        out = [{"ini": round(s.start, 2), "fim": round(s.end, 2), "texto": s.text.strip(),
                "palavras": [{"p": w.word.strip(), "ini": round(w.start, 2), "fim": round(w.end, 2), "conf": round(w.probability, 2)}
                             for w in (s.words or [])]} for s in segs]
        json.dump({"arquivo": nome, "duracao": round(info.duration, 2), "segmentos": out}, open(js, "w", encoding="utf-8"),
                  ensure_ascii=False, indent=1)
        print(f"{nome}: {len(out)} trechos", flush=True)


if __name__ == "__main__":
    main()
