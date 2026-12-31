"""Gravação de 2026-12-07 (62 clipes curtos, falas dos feriados). Mesmo processo da diária de 03/12, adaptado pro
PC do escritório (sem placa de vídeo: tudo no processador).

Uso:
  python preparar.py                  extrai o áudio e transcreve todos os clipes (pra decupar)
  python preparar.py --mp4 IMG_x ...   converte só os clipes usados pra 1080x1920 (edição)
Entrada: raiz do Drive dela (onde a Talyta subiu os .MOV em 2026-12-07)
Saídas: perfil-video/public/midia/2026-12-07/sdr|wav e transcricoes/<nome>.json ao lado deste script.
"""
import glob, json, os, subprocess, sys, wave
import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
ENTRADA = r"G:\Meu Drive\Dra. Camilla Wanderlley"
MIDIA = os.path.normpath(os.path.join(AQUI, "..", "perfil-video", "public", "midia", "2026-12-07"))
FF = os.path.join(AQUI, "..", "perfil-video", "node_modules", "@remotion", "compositor-win32-x64-msvc", "ffmpeg.exe")


def mp4(nome):
    src = os.path.join(ENTRADA, nome + ".MOV")
    out = os.path.join(MIDIA, "sdr", nome + ".mp4")
    if not os.path.exists(out):
        # o ffmpeg aplica a rotação do iPhone sozinho; vertical vira 1080x1920
        subprocess.run([FF, "-v", "error", "-y", "-i", src, "-vf", "scale=1080:-2,format=yuv420p", "-c:v", "libx264",
                        "-preset", "veryfast", "-crf", "17", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", out],
                       check=True)
    print("mp4", nome, flush=True)


def wav(src):
    nome = os.path.splitext(os.path.basename(src))[0]
    out = os.path.join(MIDIA, "wav", nome + ".wav")
    if not os.path.exists(out):
        subprocess.run([FF, "-v", "error", "-y", "-i", src, "-vn", "-ac", "1", "-ar", "16000", out], check=True)
    return nome, out


def main():
    for p in ("sdr", "wav"):
        os.makedirs(os.path.join(MIDIA, p), exist_ok=True)
    if sys.argv[1:2] == ["--mp4"]:
        for n in sys.argv[2:]:
            mp4(n)
        return
    saida = os.path.join(AQUI, "transcricoes"); os.makedirs(saida, exist_ok=True)
    feitos = [wav(c) for c in sorted(glob.glob(os.path.join(ENTRADA, "*.MOV")))]
    print(f"audios: {len(feitos)}", flush=True)
    from faster_whisper import WhisperModel
    model = WhisperModel("large-v3-turbo", device="cpu", compute_type="int8", cpu_threads=8)
    for nome, w in feitos:
        js = os.path.join(saida, nome + ".json")
        if os.path.exists(js):
            continue
        with wave.open(w, "rb") as f:
            audio = np.frombuffer(f.readframes(f.getnframes()), np.int16).astype(np.float32) / 32768.0
        segs, info = model.transcribe(audio, language="pt", beam_size=5, word_timestamps=True, vad_filter=True,
                                      condition_on_previous_text=False,
                                      initial_prompt="Dra. Camilla Wanderley, dentista. Escova de dente, família, Natal, ceia, cárie.")
        out = [{"ini": round(s.start, 2), "fim": round(s.end, 2), "texto": s.text.strip(),
                "palavras": [{"p": x.word.strip(), "ini": round(x.start, 2), "fim": round(x.end, 2), "conf": round(x.probability, 2)}
                             for x in (s.words or [])]} for s in segs]
        json.dump({"arquivo": nome, "duracao": round(info.duration, 2), "segmentos": out}, open(js, "w", encoding="utf-8"),
                  ensure_ascii=False, indent=1)
        print(f"{nome}: {' | '.join(s['texto'] for s in out)}", flush=True)


if __name__ == "__main__":
    main()
