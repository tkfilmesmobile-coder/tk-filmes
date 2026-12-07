"""Energia do áudio em janelas de 50 ms num trecho. Uso: python energia_trecho.py <wav> <ini_s> <fim_s>"""
import sys
import wave

import numpy as np

with wave.open(sys.argv[1]) as w:
    sr = w.getframerate()
    a = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
ini, fim = float(sys.argv[2]), float(sys.argv[3])
passo = int(sr * 0.05)
for i in range(int(ini * sr), int(fim * sr), passo):
    db = 20 * np.log10(np.sqrt(np.mean(a[i:i + passo] ** 2)) + 1e-9)
    print(f"{i / sr:7.2f}s {db:6.1f} dB " + "#" * max(0, int((db + 60) / 2)))
