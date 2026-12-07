"""Mostra energia por 0,5 s e batidas de um áudio. Uso: python analisar_audio.py <arquivo.wav>"""
import sys

import librosa
import numpy as np

y, sr = librosa.load(sys.argv[1], sr=22050, mono=True)
print(f"duração {len(y)/sr:.2f}s")
passo = sr // 2
rms = [20 * np.log10(np.sqrt(np.mean(y[i:i + passo] ** 2)) + 1e-9) for i in range(0, len(y), passo)]
print("RMS dB por 0,5 s:", " ".join(f"{v:.0f}" for v in rms))
tempo, batidas = librosa.beat.beat_track(y=y, sr=sr, units="time")
print("bpm", np.round(tempo, 1))
print("batidas:", " ".join(f"{b:.2f}" for b in batidas))
on = librosa.onset.onset_detect(y=y, sr=sr, units="time", backtrack=False)
forca = librosa.onset.onset_strength(y=y, sr=sr)
tempos = librosa.times_like(forca, sr=sr)
fortes = sorted(on, key=lambda t: -forca[np.argmin(abs(tempos - t))])[:15]
print("ataques mais fortes:", " ".join(f"{t:.2f}" for t in sorted(fortes)))
