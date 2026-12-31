"""Músicas do convite ("Chegaste", Roberto Carlos e Jennifer Lopez, arquivos enviados pela Talyta em 2026-12-10).
- audio/refrao.mp3: refrão cantado (_fonte/brutos/musica-refrao-original.mp4, entra aos 27,1 s), 26 s,
  cobre introdução + laço + revelação.
- audio/instrumental.mp3: parte mais romântica do karaokê (_fonte/brutos/chegaste-karaoke.mp4), ver OPCOES
  abaixo; bordas suaves para repetir em loop durante a rolagem. (O refrão do karaokê foi recusado em 2026-12-10.)
Volume "médio pra baixo" (pedido da Talyta) fixado no arquivo, porque o iPhone ignora volume pelo site:
RMS ~ -26 dBFS.
Uso: python _fonte/musica.py <wav da música 44,1k> <wav do karaokê 44,1k> <ffmpeg>"""
import sys, wave, subprocess, os, numpy as np
voz, kar, ff = sys.argv[1], sys.argv[2], sys.argv[3]
ALVO = -26

def ler(p):
    w = wave.open(p); sr = w.getframerate()
    return np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(float).reshape(-1, 2) / 32768, sr
def bordas(s, sr, sobe, desce, curva=1.6):
    a = int(sobe * sr); d = int(desce * sr)
    if a: s[:a] *= np.linspace(0, 1, a)[:, None]
    if d: s[-d:] *= (np.linspace(1, 0, d) ** curva)[:, None]
    return s
def nivel(s, sr, ate=None):
    ref = s[:int(ate * sr)] if ate else s
    s = s * 10 ** (ALVO / 20) / np.sqrt((ref ** 2).mean())
    return s / max(1.0, np.abs(s).max() / 0.95)
def salvar(s, sr, nome):
    tmp = nome + '.wav'
    with wave.open(tmp, 'wb') as o:
        o.setnchannels(2); o.setsampwidth(2); o.setframerate(sr)
        o.writeframes((np.clip(s, -1, 1) * 32767).astype(np.int16).tobytes())
    subprocess.run([ff, '-v', 'error', '-y', '-i', tmp, '-c:a', 'libmp3lame', '-b:a', '128k', nome], check=True)
    os.remove(tmp)

x, sr = ler(voz)
r = x[int(27.05 * sr):int(53.05 * sr)].copy()
salvar(nivel(bordas(r, sr, 0.04, 3.5), sr, 18), sr, 'audio/refrao.mp3')

k, sr = ler(kar)
# Rolagem: a parte mais romântica (pedido de 2026-12-10, "não o refrão, a parte mais romântica").
# Opções medidas como as mais calmas (menos batida, timbre mais escuro); a escolhida vira audio/instrumental.mp3.
OPCOES = {'a': (8.0, 44.0), 'b': (87.0, 136.0), 'c': (172.0, 198.5)}
ESCOLHIDA = 'b'
os.makedirs('_fonte/audio', exist_ok=True)
for nome, (i, f) in OPCOES.items():
    trecho = nivel(bordas(k[int(i * sr):int(f * sr)].copy(), sr, 1.5, 2.5, 1.0), sr)
    salvar(trecho, sr, f'_fonte/audio/instrumental-opcao-{nome}.mp3')
    if nome == ESCOLHIDA:
        salvar(trecho, sr, 'audio/instrumental.mp3')
print('ok refrão 26 s; instrumental = opção', ESCOLHIDA)
