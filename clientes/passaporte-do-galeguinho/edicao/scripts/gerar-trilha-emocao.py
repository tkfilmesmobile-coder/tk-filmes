"""Trilha emocionante do Ano Novo do Galeguinho (Talyta, 2026-12-25: "uma música mais emocionante"). Composição própria, sintetizada
aqui (sem download, sem direito autoral): piano com melodia simples em Ré maior, cordas que entram aos poucos e crescem até o "Feliz
2027", tambor grave e coro na segunda metade, acorde final no cartão.
Compassos medidos no vídeo: 10 até o "Feliz 2027" (VIRADA) e 6 dali até o cartão (FECHO). Mudou o corte, mudar os dois números.
Uso (na pasta edicao): python scripts/gerar-trilha-emocao.py -> public/audio/trilha-emocao.wav (cheia) e trilha-emocao-voz.wav (sob a fala)"""
import wave
import numpy as np
from scipy.signal import butter, fftconvolve, sosfilt
SR, D, VIRADA, FECHO = 48000, 56.4, 33.4, 52.5
N = int(SR * D); rng = np.random.default_rng(2027)
NOTA = {"C": 0, "C#": 1, "D": 2, "E": 4, "F#": 6, "G": 7, "A": 9, "B": 11}
hz = lambda n: 440 * 2 ** ((NOTA[n[:-1]] + 12 * (int(n[-1]) + 1) - 69) / 12)
bar = np.concatenate([np.linspace(0, VIRADA, 11), np.linspace(VIRADA, FECHO, 7)[1:]])  # início de cada compasso
passa = lambda x, tipo, fc, o=2: sosfilt(butter(o, fc, tipo, fs=SR, output="sos"), x)
def add(b, s, t, g, pan=0.):
    i = max(0, int(t * SR)); j = min(N, i + len(s))
    if i < N: b[0, i:j] += s[:j - i] * g * np.cos((pan + 1) * np.pi / 4); b[1, i:j] += s[:j - i] * g * np.sin((pan + 1) * np.pi / 4)
def piano(f, v=.6, d=4.):
    t = np.arange(int(SR * d)) / SR; s = np.zeros(len(t))
    for k in range(1, 11):
        fk = f * k * np.sqrt(1 + .0004 * k * k)
        if fk > 9000: break
        a = k ** (-1.9 + .7 * v) * (.6 if k == 7 else 1)
        dec = (.55 + .16 * k) * (f / 262) ** .45
        for det in (-.0004, .0005): s += a * np.sin(2 * np.pi * fk * (1 + det) * t + rng.random() * 6) * (.75 * np.exp(-t * dec * 1.6) + .25 * np.exp(-t * dec * .45))
    s += passa(rng.standard_normal(len(t)), "lowpass", 900) * np.exp(-t / .012) * .25
    return s * np.minimum(1, t / .004) * np.clip((d - t) / .4, 0, 1) * .34
def cordas(f, d, ataque=.9, brilho=1500, vozes=6):
    t = np.arange(int(SR * (d + 1.4))) / SR; s = np.zeros(len(t))
    for _ in range(vozes):
        vib = 1 + .0028 * np.sin(2 * np.pi * rng.uniform(4.6, 5.8) * t + rng.random() * 6) * np.minimum(1, t / 1.2) + rng.uniform(-.0035, .0035)
        fase = np.cumsum(f * vib) / SR + rng.random(); s += 2 * (fase % 1) - 1
    s = passa(passa(s / vozes, "lowpass", brilho, 3), "highpass", f * .7)
    return s * np.sin(np.minimum(1, t / ataque) * np.pi / 2) ** 2 * np.clip((d + 1.4 - t) / 1.4, 0, 1) ** 1.5
def coro(f, d):
    x = cordas(f, d, 1.2, 4000, 7); return passa(x, "bandpass", [450, 950]) + .5 * passa(x, "bandpass", [1000, 1500])
def tambor(g=1.):
    t = np.arange(int(SR * 1.6)) / SR; f = 52 + 45 * np.exp(-t / .05)
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / .5) + passa(rng.standard_normal(len(t)), "lowpass", 260) * np.exp(-t / .09) * 1.5) * g
def subida(d):
    t = np.arange(int(SR * d)) / SR; return passa(rng.standard_normal(len(t)), "bandpass", [1500, 6000]) * (t / d) ** 3
AC = {"D": ["D2", "A2", "D3", "F#3", "A3"], "A": ["C#2", "A2", "C#3", "E3", "A3"], "Bm": ["B1", "F#2", "D3", "F#3", "B3"], "G": ["G1", "D2", "B2", "D3", "G3"], "Em": ["E2", "B2", "E3", "G3", "B3"], "Asus": ["A1", "E2", "D3", "E3", "A3"]}
H = ["D", "A", "Bm", "G", "D", "A", "Bm", "G", "Em", "Asus", "D", "A", "Bm", "G", "D", "Asus"]
# melodia: (nota, tempo em semínimas, duração)
M1 = [[("F#4", 0), ("A4", 2)], [("E4", 0), ("A4", 3)], [("D4", 0), ("F#4", 2), ("B4", 3)], [("A4", 0), ("G4", 2)], [("F#4", 0), ("A4", 1), ("D5", 2)], [("C#5", 0), ("A4", 3)], [("B4", 0), ("D5", 2)], [("B4", 0), ("A4", 2), ("G4", 3)], [("G4", 0), ("B4", 2)], [("A4", 0), ("D5", 2), ("E5", 3)],
      [("F#5", 0), ("E5", 2), ("D5", 3)], [("E5", 0), ("C#5", 2), ("A4", 3)], [("D5", 0), ("C#5", 2), ("B4", 3)], [("B4", 0), ("D5", 1), ("G5", 2)], [("F#5", 0), ("D5", 2), ("A5", 3)], [("G5", 0), ("E5", 2)]]
P, C, T, CO, SB = (np.zeros((2, N)) for _ in range(5))
for b in range(16):
    t0, L = bar[b], bar[b + 1] - bar[b]; q = L / 4; a = AC[H[b]]; alto = b >= 10; forca = .45 + .04 * min(b, 9) + (.12 if alto else 0)
    for k, i in enumerate((0, 1, 2, 3, 4, 3, 2, 3)): add(P, piano(hz(a[i]), forca * .8), t0 + k * q / 2 + rng.normal(0, .007), .36 if k else .55, -.25 + i * .07)
    for n, x in M1[b]:
        add(P, piano(hz(n), forca, 5), t0 + x * q + rng.normal(0, .006), .75, .15)
        if alto: add(P, piano(hz(n[:-1] + str(int(n[-1]) + 1)), .4, 4), t0 + x * q + .008, .28, .3)
    if b >= 2:
        g = np.interp(b, [2, 9, 10, 15], [.10, .30, .42, .46])
        for i, n in enumerate(a): add(C, cordas(hz(n), L, .9 if b < 8 else .5, 900 + 130 * b), t0, g * (.8 if i else 1.), (-.5, -.2, .1, .35, .55)[i])
    if b >= 6:  # violinos cantam a melodia
        for (n, x), fim in zip(M1[b], [m[1] for m in M1[b][1:]] + [4]): add(C, cordas(hz(n), (fim - x) * q - .15, .22, 2600, 5), t0 + x * q, .20 if not alto else .40, -.35)
    if alto:
        for n in a[2:]: add(CO, coro(hz(n) * 2, L), t0, .5, 0)
        add(T, tambor(), t0, .55); add(T, tambor(.5), t0 + 2.5 * q, .5); add(T, tambor(.4), t0 + 3 * q, .5)
add(SB, subida(2.6), VIRADA - 2.6, .10)
for i, n in enumerate(["D1", "D2", "A2", "D3", "F#3", "A3", "D4"]): add(C, cordas(hz(n), 2.2, .3, 2300), FECHO, .40, -.5 + i * .16); add(P, piano(hz(n), .7, 4), FECHO + i * .03, .5, -.3 + i * .1)
for i, n in enumerate(["F#5", "A5", "D6"]): add(P, piano(hz(n), .5, 4), FECHO + .5 + i * .42, .5, .2)
for n in ("D4", "F#4", "A4"): add(CO, coro(hz(n), 2.2), FECHO, .55)
add(T, tambor(), FECHO, .6)
t = np.arange(int(SR * 2.8)) / SR; IR = np.stack([passa(rng.standard_normal(len(t)), "lowpass", 5200) * np.exp(-t / .62) * np.minimum(1, t / .018) for _ in range(2)]); IR /= np.sqrt((IR ** 2).sum(1, keepdims=True))
def sala(x, mol): return x + mol * np.stack([fftconvolve(x[c], IR[c])[:N] for c in range(2)])
tt = np.arange(N) / SR; borda = np.minimum(1, tt / .15) * np.clip((D - tt) / 1.0, 0, 1); esc = None
for nome, m in (("trilha-emocao", sala(P, .30) + sala(C + CO, .45) + sala(T, .25) + SB), ("trilha-emocao-voz", sala(P * .85, .30) + sala(C + CO * .7, .45) + sala(T, .2) * .6)):
    m = m * borda; m = np.stack([passa(c, "highpass", 32) for c in m]); esc = esc or 1.15 / np.abs(m).max(); m = np.tanh(m * esc) * .92
    with wave.open(f"public/audio/{nome}.wav", "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((m.T * 32767).astype("<i2").tobytes())
    r = [20 * np.log10(np.sqrt((m[:, int(a * SR):int(b * SR)] ** 2).mean()) + 1e-9) for a, b in ((0, 6.7), (6.7, 20), (20, 33.4), (33.4, 52.5), (52.5, 56))]; print(nome, "volume por parte (dB):", " ".join("%.1f" % v for v in r), "pico %.2f" % np.abs(m).max())