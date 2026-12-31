"""Ouve um trecho do arquivo original de 3 jeitos (Whisper large-v3: sem prompt; com prompt de hesitação; feixe 10)
e mostra as palavras com tempo e as ilhas de voz, pra decidir corte e legenda quando as transcrições discordam.
Uso: python ouvir.py IMG_2627:44-47 IMG_2630:39.5-44  → ouvir.txt"""
import os, sys
import numpy as np
from fala import audio, ilhas, SR

AQUI = os.path.dirname(os.path.abspath(__file__))


def main():
    from faster_whisper import WhisperModel
    import site
    for sp in site.getsitepackages():
        for sub in ("nvidia/cublas/bin", "nvidia/cudnn/bin"):
            d = os.path.join(sp, sub)
            if os.path.isdir(d):
                os.add_dll_directory(d)
    m = WhisperModel("large-v3", device="cpu", compute_type="int8", cpu_threads=8)
    out = []
    for arg in sys.argv[1:]:
        arq, rng = arg.split(":")
        a, b = map(float, rng.split("-"))
        s = audio(arq)[int(a * SR):int(b * SR)]
        out.append(f"===== {arq} {a}-{b}")
        out.append("ilhas: " + "  ".join(f"{x:.2f}-{y:.2f}" for x, y in ilhas(arq) if y > a and x < b))
        for nome, kw in [("sem prompt", dict(beam_size=5)),
                         ("hesitação", dict(beam_size=5, initial_prompt="Éé... então, é, hum... tá.")),
                         ("feixe 10", dict(beam_size=10, best_of=5, temperature=[0.0, 0.2]))]:
            segs, _ = m.transcribe(s, language="pt", word_timestamps=True, vad_filter=False, condition_on_previous_text=False, **kw)
            ws = [f"{w.word.strip()}[{a + w.start:.2f}-{a + w.end:.2f}]" for sg in segs for w in (sg.words or [])]
            out.append(f"  {nome}: " + " ".join(ws))
    open(os.path.join(AQUI, "ouvir.txt"), "w", encoding="utf-8").write("\n".join(out))


if __name__ == "__main__":
    main()
