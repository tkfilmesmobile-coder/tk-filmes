"""Legendas de cada vídeo da diária de 2026-11-24 (formato Caption do Remotion + enfase/apoio/fimDeFrase), como o
scripts/1105/legendas.py: o texto conferido (trechos.py) manda; o tempo de cada palavra vem de uma transcrição do
PRÓPRIO trecho cortado. Cache em analise/tempos-<vid>.json (apague pra refazer).
A montagem (sem fala) não tem legenda: tem títulos com tempo fixo (TITULOS).
Uso: python legendas.py <vid> [<vid> ...] | --todos   (depois do montar.py)
"""
import difflib
import json
import os
import re
import site
import subprocess
import sys
import wave

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
from trechos import VIDEOS  # noqa: E402

PUB = os.path.join(AQUI, "..", "..", "public", "legendas")
FF = os.path.join(os.environ["LOCALAPPDATA"], "CapCut", "Apps", "9.6.0.4097", "ffmpeg.exe")
norm = lambda s: "".join(c for c in s.lower() if c.isalnum())
MAX = 4

# (trecho, apoio, título): palavras seguidas do texto. Apoio em manuscrito, título em Anton dourado.
HEADLINES = {
    "lanche-simples": [
        ("apresenta", "parece ser", "simples,"),
        ("apresenta", "na verdade", "não é."),
        ("apresenta", "o blend de", "160"),
        ("apresenta", "um sabor que, cara, é", "incomparável,"),
        ("prova", "o sabor da", "maionese"),
        ("prova", "olha a cor", "dessa carne"),
        ("prova", "a", "crostazinha"),
        ("cenoura", "essa maionese de", "cenoura,"),
    ],
    "cliente-dificil": [
        ("resposta", "qual é mais difícil", "de atender:"),
        ("resposta", "o que", "já sabe."),
        ("resposta", "cada", "mordida"),
        ("resposta", "se o bacon", "tá crocante,"),
        ("resposta", "a gente não pode", "errar"),
        ("resposta", "o que", "não conhece,"),
        ("resposta", "a gente vai indicar o", "melhor lanche,"),
        ("resposta", "eu quero", "aquele lá"),
    ],
    "segredo": [
        ("pergunta", "qual o", "segredo"),
        ("resposta2", "pros olhos de", "muitos,"),
        ("resposta2", "é o", "The Noite,"),
        ("resposta2", "umas", "20 vezes."),
        ("resposta2", "o ponto da", "carne,"),
        ("resposta2", "na primeira", "mordida"),
        ("resposta2", "a gente treinou", "junto"),
        ("resposta2", "seja", "feliz."),
    ],
    "chapinha": [
        ("chapinha1", "uma chapinha", "pequenininha"),
        ("chapinha2", "acho que", "30 por 25."),
        ("chapinha2", "mas eu fui", "testando."),
        ("testes", "umas", "12 ou 14 vezes,"),
        ("testes", "altura de", "carne,"),
        ("testes", "cara, é", "isso aqui."),
        ("receita", "escrevi", "tudo"),
        ("receita", "todos os", "lanches"),
    ],
    "duvidas": [
        ("abre", "tirar mais", "dúvidas."),
        ("abre", "a produção", "da carne,"),
        ("abre", "o principal", "produto?"),
        ("fecha", "outras", "dúvidas"),
    ],
}
# montagem: (segundo de entrada, segundo de saída, apoio, título)
TITULOS = {
    "montagem": [(0.6, 3.2, "a mesa tá", "vazia?"), (3.8, 6.6, "conta comigo:", "1, 2, 3"),
                 (7.2, 9.3, "o pedido", "chegou!"), (15.1, 17.3, "o queijo", "derretendo"),
                 (23.5, 26.3, "e o teu,", "qual vai ser?")],
}


def tempos_do(vid, edl):
    arq = os.path.join(AQUI, "analise", f"tempos-{vid}.json")
    if os.path.exists(arq):
        return json.load(open(arq, encoding="utf-8"))
    for sp in site.getsitepackages():
        for sub in ("nvidia/cublas/bin", "nvidia/cudnn/bin"):
            d = os.path.join(sp, sub)
            if os.path.isdir(d):
                os.add_dll_directory(d); os.environ["PATH"] = d + os.pathsep + os.environ["PATH"]
    import numpy as np
    from faster_whisper import WhisperModel
    wav = os.path.join(AQUI, "analise", f"base16k-{vid}.wav")
    subprocess.run([FF, "-v", "error", "-y", "-i", os.path.join(AQUI, "..", "..", "public", "midia", f"1130-{vid}.mp4"), "-vn", "-ac", "1",
                    "-ar", "16000", wav], check=True)
    with wave.open(wav) as w:
        x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    global MODELO
    if MODELO is None:
        MODELO = WhisperModel("large-v3", device="cuda", compute_type="float16")
    out = {}
    for t in edl["trechos"]:
        if not t["som"]:
            continue
        segs, _ = MODELO.transcribe(x[int(t["de"] * 16000): int(t["ate"] * 16000)], language="pt", beam_size=5, word_timestamps=True,
                                    condition_on_previous_text=False)
        out[t["id"]] = [{"p": p.word.strip(), "ini": round(t["de"] + p.start, 3), "fim": round(t["de"] + p.end, 3)}
                        for s in segs for p in s.words]
    json.dump(out, open(arq, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    return out


MODELO = None


def blocos_corridos(pal):
    frases, atual = [], []
    for k in pal:
        atual.append(k)
        if re.search(r"[.?!:]$", k[1]) or (re.search(r",$", k[1]) and not re.fullmatch(r"\d+,", k[1])):
            frases.append(atual); atual = []
    if atual:
        frases.append(atual)
    pedacos = []
    for f in frases:
        n = -(-len(f) // MAX)
        tamanhos = [len(f) // n + (1 if i < len(f) % n else 0) for i in range(n)]
        ini = 0
        for tam in tamanhos:
            pedacos.append(f[ini:ini + tam]); ini += tam
    juntos = []
    for p in pedacos:
        fim_de_frase = juntos and re.search(r"[.?!]$", juntos[-1][-1][1])
        if juntos and not fim_de_frase and (len(p) <= 2 or len(juntos[-1]) <= 2) and len(juntos[-1]) + len(p) <= MAX:
            juntos[-1] = juntos[-1] + p
        else:
            juntos.append(p)
    return juntos


def legendar(vid):
    edl = json.load(open(os.path.join(PUB, f"1130-{vid}-edl.json"), encoding="utf-8"))
    caps, saida = [], []
    if vid in TITULOS:
        for de, ate, apoio, titulo in TITULOS[vid]:
            palavras = [(p, "apoio") for p in apoio.split()] + [(p, "titulo") for p in titulo.split()]
            passo = min(0.35, (ate - de) / max(1, len(palavras)) / 2)
            for n, (p, tipo) in enumerate(palavras):
                ini = de + n * passo
                fim = ate if n == len(palavras) - 1 else ini + passo
                c = {"text": " " + p.lower(), "startMs": round(ini * 1000), "endMs": round(fim * 1000),
                     "timestampMs": round((ini + fim) * 500), "confidence": None, "enfase": True}
                if tipo == "apoio":
                    c["apoio"] = True
                if n == len(palavras) - 1:
                    c["pageBreakAfter"] = True
                caps.append(c)
            saida.append(f"{de:6.2f}  [T] {apoio} | {titulo}")
    else:
        tempos_trecho = tempos_do(vid, edl)
        for t in edl["trechos"]:
            if not t["som"]:
                continue
            texto = t["txt"].split()
            fala = tempos_trecho[t["id"]]
            A, B = [norm(w) for w in texto], [norm(w["p"]) for w in fala]
            tempos = [None] * len(texto)
            for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, A, B, autojunk=False).get_opcodes():
                if op == "equal" or (op == "replace" and i2 - i1 == j2 - j1):
                    for k in range(i2 - i1):
                        w = fala[j1 + k]
                        tempos[i1 + k] = [max(w["ini"], t["de"]), min(w["fim"], t["ate"])]
            conhecidos = [(i, x) for i, x in enumerate(tempos) if x]
            for i in range(len(tempos)):
                if tempos[i]:
                    continue
                ant = max(((j, x) for j, x in conhecidos if j < i), default=(-1, [t["de"], t["de"]]))
                pro = min(((j, x) for j, x in conhecidos if j > i), default=(len(tempos), [t["ate"], t["ate"]]))
                passo = (pro[1][0] - ant[1][1]) / (pro[0] - ant[0])
                ini = ant[1][1] + passo * (i - ant[0] - 1)
                tempos[i] = [ini, ini + passo]
            marca = [None] * len(texto)
            for tid, apoio, titulo in HEADLINES.get(vid, []):
                if tid != t["id"]:
                    continue
                alvo = [norm(w) for w in (apoio + " " + titulo).split()]
                for i in range(len(A) - len(alvo) + 1):
                    if A[i:i + len(alvo)] == alvo and not any(marca[i:i + len(alvo)]):
                        na = len(apoio.split())
                        for k in range(len(alvo)):
                            marca[i + k] = "apoio" if k < na else "titulo"
                        break
                else:
                    raise SystemExit(f"headline não achada em {vid}:{tid}: {apoio} | {titulo}")
            grupos, corrido, i = [], [], 0
            while i < len(texto):
                if marca[i]:
                    if corrido:
                        grupos += blocos_corridos(corrido); corrido = []
                    j = i
                    while j + 1 < len(texto) and marca[j + 1] == "titulo" or (j + 1 < len(texto) and marca[j] == "apoio" and marca[j + 1]):
                        j += 1
                    grupos.append([(k, texto[k]) for k in range(i, j + 1)])
                    i = j + 1
                else:
                    corrido.append((i, texto[i])); i += 1
            if corrido:
                grupos += blocos_corridos(corrido)
            k = 0
            while k < len(grupos):
                g = grupos[k]
                dur = tempos[g[-1][0]][1] - tempos[g[0][0]][0]
                livre = lambda x: not any(marca[i] for i, _ in x)
                fecha = lambda x: re.search(r"[.?!]$", x[-1][1])
                if livre(g) and dur < 0.55:
                    if k > 0 and livre(grupos[k - 1]) and not fecha(grupos[k - 1]) and len(g) + len(grupos[k - 1]) <= 6:
                        grupos[k - 1:k + 1] = [grupos[k - 1] + g]; k -= 1; continue
                    if k + 1 < len(grupos) and livre(grupos[k + 1]) and not fecha(g) and len(g) + len(grupos[k + 1]) <= 6:
                        grupos[k:k + 2] = [g + grupos[k + 1]]; continue
                k += 1
            for g in grupos:
                for n, (k, palavra) in enumerate(g):
                    ultimo = n == len(g) - 1
                    txt = re.sub(r"[.,:]+$", "", palavra) if ultimo else palavra
                    ini, fim = tempos[k]
                    c = {"text": " " + txt.lower(), "startMs": round(ini * 1000), "endMs": round(fim * 1000),
                         "timestampMs": round((ini + fim) * 500), "confidence": None}
                    if marca[k]:
                        c["enfase"] = True
                        if marca[k] == "apoio":
                            c["apoio"] = True
                    if re.search(r"[.?!]$", palavra):
                        c["fimDeFrase"] = True
                    if ultimo:
                        c["pageBreakAfter"] = True
                    caps.append(c)
                k0 = g[0][0]
                saida.append(f"{tempos[k0][0]:6.2f}  {'[H] ' if marca[k0] else '    '}{' '.join(p for _, p in g)}")
    json.dump(caps, open(os.path.join(PUB, f"1130-{vid}.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    open(os.path.join(AQUI, "analise", f"legendas-{vid}.txt"), "w", encoding="utf-8").write("\n".join(saida))
    print(f"{vid}: {len(caps)} palavras, {len(saida)} blocos")


if __name__ == "__main__":
    vids = list(VIDEOS) if "--todos" in sys.argv else [a for a in sys.argv[1:] if not a.startswith("--")]
    for v in vids:
        legendar(v)
