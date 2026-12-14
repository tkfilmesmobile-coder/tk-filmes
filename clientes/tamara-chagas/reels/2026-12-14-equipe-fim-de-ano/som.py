"""Áudio do vídeo: violino emendado (21,6 s volta pra 6,6 s, onde o trecho se repete), narração limpa, música abaixa sob a voz e sobe no fim."""
import imageio_ffmpeg, subprocess, numpy as np, pathlib
f = imageio_ffmpeg.get_ffmpeg_exe(); A = pathlib.Path(__file__).parent; Q = A / "_q"; SR = 48000; TOT = 59.0; VOZ = 0.5; FIMVOZ = VOZ + 55.6
def ler(arq, filtro="anull"):
    r = subprocess.run([f, "-loglevel", "error", "-i", str(arq), "-vn", "-af", filtro, "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True)
    return np.frombuffer(r.stdout, np.float32).reshape(-1, 2).astype(float)
m = ler(Q / "trilha.mp4"); s = lambda t: int(t * SR); X = s(0.3)
def junta(a, b):
    r = np.linspace(0, 1, X)[:, None]; return np.vstack([a[:-X], a[-X:] * (1 - r) + b[:X] * r, b[X:]])
mus = junta(junta(m[:s(21.9)], m[s(6.6):s(21.9)]), m[s(6.6):])
subprocess.run([f, "-y", "-loglevel", "error", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-af", "atempo=0.975", str(Q / "mus.wav")], input=mus.astype(np.float32).tobytes(), check=True)
mus = ler(Q / "mus.wav")
v = ler(Q / "narracao.ogg", "highpass=f=80,afftdn=nr=8:nf=-45,equalizer=f=250:t=q:w=1:g=-2,equalizer=f=3200:t=q:w=1:g=2,acompressor=threshold=-20dB:ratio=2.5:attack=10:release=150,loudnorm=I=-15:TP=-2")
n = s(TOT); M = np.zeros((n, 2)); V = np.zeros((n, 2)); k = min(n, len(mus)); M[:k] = mus[:k]; k = min(len(v), n - s(VOZ)); V[s(VOZ):s(VOZ) + k] = v[:k]
t = np.arange(n) / SR
gdb = np.interp(t, [0, 0.35, 0.9, 49.0, FIMVOZ - 0.1, FIMVOZ + 0.6, TOT], [-2, -2, -8.5, -8.5, -6, 1, 1])  # volume da música no tempo
mix = V + M * (10 ** (gdb / 20))[:, None]; mix *= np.interp(t, [0, 0.2, TOT - 1.2, TOT], [0, 1, 1, 0])[:, None]
subprocess.run([f, "-y", "-loglevel", "error", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-af", "alimiter=limit=0.85,volume=0.6dB", "-ar", str(SR), str(Q / "audio.wav")], input=mix.astype(np.float32).tobytes(), check=True)
subprocess.run([f, "-y", "-loglevel", "error", "-i", str(Q / "video.mp4"), "-i", str(Q / "audio.wav"), "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(A / "equipe-fim-de-ano.mp4")], check=True)
d = lambda a: [round(20 * np.log10(np.sqrt((a[i:i + SR] ** 2).mean()) + 1e-6)) for i in range(0, len(a), SR)]
print("musica", d(M * (10 ** (gdb / 20))[:, None])); print("voz", d(V)); print("mix", d(mix))
