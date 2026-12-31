"""Trilha própria (melodia de Jingle Bells, 1857, domínio público) sintetizada. 120 bpm.
Os cortes caem no tempo: a trilha começa 0,5 s 'adiantada'. Uso: python trilha.py <saida.wav> <duracao>"""
import sys, wave
import numpy as np
SR = 48000; saida, dur = sys.argv[1], float(sys.argv[2]); B = 0.5
n = int((dur + 1.5) * SR); mix = np.zeros(n); rng = np.random.default_rng(7)
def hz(m): return 440 * 2 ** ((m - 69) / 12)
def por(t, s, g=1.0):
    i = int(t * SR)
    if i < 0: s = s[-i:]; i = 0
    s = s[: max(0, n - i)]; mix[i : i + len(s)] += s * g
def sino(m, d=1.1):
    t = np.arange(int(d * SR)) / SR; f = hz(m)
    return (np.sin(2*np.pi*f*t)*np.exp(-t/.35) + .45*np.sin(2*np.pi*f*2*t)*np.exp(-t/.2) + .22*np.sin(2*np.pi*f*4.07*t)*np.exp(-t/.07)) * np.minimum(1, t/.003)
def baixo(m, d=.42):
    t = np.arange(int(d * SR)) / SR; f = hz(m)
    return (np.sin(2*np.pi*f*t) + .35*np.sin(4*np.pi*f*t)) * np.exp(-t/.22) * np.minimum(1, t/.006)
def bumbo():
    t = np.arange(int(.32 * SR)) / SR; return np.sin(2*np.pi*(48*t + 9*(1-np.exp(-t/.03)))) * np.exp(-t/.11)
def ruido(d, tau, corte):
    k = int(d * SR); X = np.fft.rfft(rng.standard_normal(k)); fr = np.fft.rfftfreq(k, 1/SR)
    s = np.fft.irfft(X * (fr > corte), k); return s * np.exp(-np.arange(k)/SR/tau)
def palma(): return ruido(.18, .05, 1200)
def guizo(): return ruido(.12, .035, 5500)
# refrão em dó maior: (nota, tempos)
M = [(76,1),(76,1),(76,2),(76,1),(76,1),(76,2),(76,1),(79,1),(72,1.5),(74,.5),(76,4),
     (77,1),(77,1),(77,1.5),(77,.5),(77,1),(76,1),(76,1),(76,.5),(76,.5),(79,1),(79,1),(77,1),(74,1),(72,4)]
AC = [48,48,48,48,48,48,48,48,53,53,48,48,43,43,48,48]  # um baixo a cada 2 tempos
t0 = -0.5; t = t0
for m, d in M:
    por(t, sino(m), .30); por(t, sino(m-12), .12); t += d * B
fim = int(round(dur / B)) + 1
for k in range(fim):
    tt = t0 + k * B; a = AC[(k // 2) % len(AC)]
    por(tt, baixo(a - 12 if k % 2 == 0 else a - 5), .42)
    if k % 2 == 0: por(tt, bumbo(), .75)
    else:
        por(tt, palma(), .20)
        for q in (12, 16, 19): por(tt, sino(a + q, .4), .06)
    por(tt, guizo(), .16); por(tt + B/2, guizo(), .10)
i = int(dur * SR); mix = mix[:i]; r = int(.7 * SR); mix[-r:] *= np.linspace(1, 0, r) ** 1.5
mix = np.tanh(mix * 1.1); mix *= .8 / np.abs(mix).max()
with wave.open(saida, "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype("<i2").tobytes())
print("ok", len(mix) / SR)
