"""Gera os efeitos sonoros do convite (volume médio pra baixo, pedido de 2026-12-10).
- audio/laco.mp3: farfalhar do cetim + abertura grave das abas, tirados do som do vídeo do Gemini
  (_fonte/brutos/abertura-gemini.mp4) e alinhados ao video/abertura.mp4 (que é o mesmo vídeo cortado e acelerado).
- audio/toque.mp3: toque grave e curto dos botões (sintetizado).
Uso: python _fonte/sons.py <laco48.wav extraído do vídeo> <ffmpeg>"""
import sys, wave, subprocess, os, numpy as np
SR = 48000
src, ff = sys.argv[1], sys.argv[2]
w = wave.open(src); x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(float).reshape(-1, 2) / 32768

def trecho(a, b): return x[int(a * SR):int(b * SR)].copy()
def rampa(s, ent, sai):
    n = len(s); e = int(ent * SR); d = int(sai * SR)
    if e: s[:e] *= np.linspace(0, 1, e)[:, None]
    if d: s[-d:] *= np.linspace(1, 0, d)[:, None]
    return s
def grave(s, corte=260, ganho=1.0):           # engrossa: soma um passa-baixas de 1 polo
    a = np.exp(-2 * np.pi * corte / SR); y = np.zeros_like(s); acc = np.zeros(2)
    for i in range(len(s)): acc = (1 - a) * s[i] + a * acc; y[i] = acc
    return s + ganho * y
def rms_db(s): return 20 * np.log10(np.sqrt((s ** 2).mean()) + 1e-12)

# farfalhar: vídeo 0–2,2 s = fonte 1,7–3,9 s (mesma velocidade, sem mudar o tom)
farf = rampa(trecho(1.7, 3.95), 0.03, 0.55); farf *= 10 ** ((-27 - rms_db(farf)) / 20)
# abas: ondulação grave da fonte 6,3–8,6 s; o pico (7,45 s) cai no fim do vídeo (3,83 s)
abas = rampa(grave(trecho(6.3, 8.6), 220, 1.6), 0.05, 0.6); abas *= 10 ** ((-19 - rms_db(abas[int(.9*SR):int(1.4*SR)])) / 20)
ini_abas = 3.83 - (7.45 - 6.3)
out = np.zeros((int((ini_abas + 2.3) * SR) + 10, 2))
out[:len(farf)] += farf
i = int(ini_abas * SR); out[i:i + len(abas)] += abas
out /= max(1.0, np.abs(out).max() / 0.89)

def salvar(sinal, nome):
    tmp = nome + '.wav'
    with wave.open(tmp, 'wb') as o:
        o.setnchannels(2); o.setsampwidth(2); o.setframerate(SR)
        o.writeframes((np.clip(sinal, -1, 1) * 32767).astype(np.int16).tobytes())
    subprocess.run([ff, '-v', 'error', '-y', '-i', tmp, '-c:a', 'libmp3lame', '-b:a', '128k', nome], check=True)
    os.remove(tmp)
salvar(out, 'audio/laco.mp3')

# toque: "toc" grave de madeira/papel, 0,22 s
t = np.arange(int(0.22 * SR)) / SR
corpo = (np.sin(2 * np.pi * 150 * t) + .45 * np.sin(2 * np.pi * 300 * t + 1) + .2 * np.sin(2 * np.pi * 470 * t)) * np.exp(-t / 0.045)
rng = np.random.default_rng(3); ruido = rng.normal(0, 1, len(t)) * np.exp(-t / 0.006)
a = np.exp(-2 * np.pi * 1800 / SR); r2 = np.zeros_like(ruido); acc = 0.0
for k in range(len(ruido)): acc = (1 - a) * ruido[k] + a * acc; r2[k] = acc
toc = corpo + 0.6 * r2 / (np.abs(r2).max() + 1e-9)
toc[:48] *= np.linspace(0, 1, 48)
toc = toc / np.abs(toc).max() * 0.45
salvar(np.stack([toc, toc], 1), 'audio/toque.mp3')
print('ok', len(out) / SR, 's')
