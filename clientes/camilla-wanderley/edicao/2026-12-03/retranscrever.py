"""Segunda transcrição, fina, pros cortes no início exato da fala (pedido de 2026-12-05).

A primeira (preparar.py) usou filtro de voz (VAD) e o Whisper engole hesitação: o "é", o "e", a fala baixa do
filmmaker somem e o tempo deles gruda na palavra seguinte. Aqui: sem VAD, com um prompt cheio de hesitações (o Whisper
passa a escrevê-las) e o início de cada palavra reajustado pela energia do áudio (onde a voz começa de fato).

Uso: python retranscrever.py IMG_2625 IMG_2627 ...   →  transcricoes_fina/<nome>.json (mesmo formato)
"""
import json, os, site, sys, wave
import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
WAV = os.path.normpath(os.path.join(AQUI, "..", "perfil-video", "public", "midia", "2026-12-03", "wav"))
for sp in site.getsitepackages():
    for sub in ("nvidia/cublas/bin", "nvidia/cudnn/bin"):
        d = os.path.join(sp, sub)
        if os.path.isdir(d):
            os.add_dll_directory(d); os.environ["PATH"] = d + os.pathsep + os.environ["PATH"]

PROMPT = "Éé... então, é, hum, tipo assim... é... Ah, tá. Hã? Vamos lá, um, dois, três, gravando. Isso. De novo."
SR = 16000


def energia(a):
    """dB a cada 10 ms"""
    H = SR // 100
    k = len(a) // H
    return 20 * np.log10(np.sqrt((a[: k * H].reshape(k, H) ** 2).mean(axis=1)) + 1e-9)


def ajusta_inicio(db, ini, fim_ant):
    """Primeiro centésimo, a partir do fim da palavra anterior, em que a voz sobe acima do chão de ruído + 12 dB."""
    a = max(int(fim_ant * 100), int((ini - 0.3) * 100), 0)
    b = min(int((ini + 0.35) * 100), len(db) - 1)
    if b <= a:
        return ini
    chao = np.percentile(db[max(0, a - 50):b], 10)
    for i in range(a, b):
        if db[i] > chao + 12 and db[min(i + 2, len(db) - 1)] > chao + 12:
            return round(max(i / 100, fim_ant), 2)
    return ini


def main():
    from faster_whisper import WhisperModel
    model = WhisperModel("large-v3", device="cuda", compute_type="float16")
    saida = os.path.join(AQUI, "transcricoes_fina"); os.makedirs(saida, exist_ok=True)
    for nome in sys.argv[1:]:
        with wave.open(os.path.join(WAV, nome + ".wav"), "rb") as w:
            audio = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768.0
        db = energia(audio)
        segs, info = model.transcribe(audio, language="pt", beam_size=5, word_timestamps=True, vad_filter=False,
                                      condition_on_previous_text=False, initial_prompt=PROMPT,
                                      suppress_tokens=[], no_speech_threshold=0.9)
        out, fim_ant = [], 0.0
        for s in segs:
            ps = []
            for w in (s.words or []):
                ini = ajusta_inicio(db, w.start, fim_ant)
                ps.append({"p": w.word.strip(), "ini": ini, "fim": round(w.end, 2), "conf": round(w.probability, 2), "ini_w": round(w.start, 2)})
                fim_ant = w.end
            out.append({"ini": round(s.start, 2), "fim": round(s.end, 2), "texto": s.text.strip(), "palavras": ps})
        json.dump({"arquivo": nome, "duracao": round(info.duration, 2), "segmentos": out},
                  open(os.path.join(saida, nome + ".json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print(f"{nome}: {sum(len(s['palavras']) for s in out)} palavras", flush=True)


if __name__ == "__main__":
    main()
