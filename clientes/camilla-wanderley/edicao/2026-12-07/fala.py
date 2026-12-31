"""Corte no início exato da fala (pedido de 2026-12-05: "o corte deve acontecer sempre no exato início da fala",
sem o "e"/"é" de hesitação antes e sem a direção do filmmaker).

Cada trecho de fala é retranscrito sozinho (janela curta = tempo de palavra preciso), sem filtro de voz e com um prompt
que faz o Whisper escrever as hesitações. O início de cada palavra é reajustado pela energia do áudio. Depois:
- tira hesitações do começo e do fim do trecho;
- corta 30 ms antes da voz começar e 100 ms depois que ela termina (sem pegar a palavra seguinte);
- respiro maior que MAX_PAUSA dentro do trecho vira corte seco (o trecho se divide);
- "pular": [[a, b], ...] tira as palavras que começam nesse intervalo (erro, repetição) e também divide o trecho.
Cache em transcricoes_trecho/.
"""
import json, os, re, site, wave
import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
WAV = os.path.normpath(os.path.join(AQUI, "..", "perfil-video", "public", "midia", "2026-12-07", "wav"))
CACHE = os.path.join(AQUI, "transcricoes_trecho")
PROMPT = "Éé... então, é... hum, tá. Isso."
HESITA = {"é", "e", "eh", "ah", "hum", "hã", "ã", "éé", "ééé", "ahn", "uh", "hmm", "ai", "ó", "aí"}
MAX_PAUSA = 0.5
SR = 16000
_modelo = None
_audio = {}

for sp in site.getsitepackages():
    for sub in ("nvidia/cublas/bin", "nvidia/cudnn/bin"):
        d = os.path.join(sp, sub)
        if os.path.isdir(d):
            os.add_dll_directory(d); os.environ["PATH"] = d + os.pathsep + os.environ["PATH"]


def limpa(p):
    return re.sub(r"[.,!?;:…\-]", "", p.lower()).strip()


def audio(arq):
    if arq not in _audio:
        with wave.open(os.path.join(WAV, arq + ".wav"), "rb") as w:
            _audio[arq] = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768.0
    return _audio[arq]


def db10(a):
    H = SR // 100
    k = len(a) // H
    return 20 * np.log10(np.sqrt((a[: k * H].reshape(k, H) ** 2).mean(axis=1)) + 1e-9)


RECORTES = {"IMG_2595T": ("IMG_2595", 130.0)}  # recorte → (arquivo original, início do recorte no original)


def janela_local(arq, de, ate):
    """v3 (2026-12-05): a janela [de-1, ate+1] transcrita sozinha, sem prompt (o prompt de hesitação fazia o Whisper
    inventar). Tempo de palavra muito mais preciso que o da transcrição do arquivo inteiro, que chegava a 5 s de
    erro em fala com pausa. Cache em transcricoes_local/."""
    a = max(0.0, round(de - 1.0, 1))
    b = round(ate + 1.0, 1)
    pasta = os.path.join(AQUI, "transcricoes_local")
    os.makedirs(pasta, exist_ok=True)
    c = os.path.join(pasta, f"{arq}_{a:.1f}_{b:.1f}.json")
    if os.path.exists(c):
        return json.load(open(c, encoding="utf-8"))
    global _modelo
    if _modelo is None:
        from faster_whisper import WhisperModel
        _modelo = WhisperModel("large-v3", device="cpu", compute_type="int8", cpu_threads=8)
    s = audio(arq)[int(a * SR):int(b * SR)]
    segs, _ = _modelo.transcribe(s, language="pt", beam_size=10, best_of=5, temperature=[0.0, 0.2], word_timestamps=True,
                                 vad_filter=False, condition_on_previous_text=False)
    ws = [{"p": w.word.strip(), "ini": round(a + w.start, 3), "fim": round(a + w.end, 3), "conf": round(w.probability, 2)}
          for sg in segs for w in (sg.words or []) if w.word.strip()]
    json.dump(ws, open(c, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    return ws


def janela(arq, de, ate, fonte="velha"):
    if fonte == "local":
        ws = janela_local(arq, de, ate)
        if ws:
            return ws
        fonte = "velha"
    """Palavras (tempo absoluto) em volta de [de, ate], da transcrição completa (transcricoes/, com filtro de voz: o
    texto é o mais confiável). Retranscrever a janela sozinha com prompt de hesitação deixava o Whisper inventar ou
    pular frases, então o tempo exato do corte vem da energia do áudio (ilhas), não da transcrição.
    fonte="fina": transcricoes_fina/ (sem filtro de voz), pra fala baixa que a outra não pegou."""
    orig, desl = RECORTES.get(arq, (arq, 0.0))
    pasta = "transcricoes_fina" if fonte == "fina" else "transcricoes"
    j = json.load(open(os.path.join(AQUI, pasta, orig + ".json"), encoding="utf-8"))
    ws = [{"p": w["p"], "ini": round(w["ini"] - desl, 3), "fim": round(w["fim"] - desl, 3), "conf": w.get("conf", 1)}
          for s in j["segmentos"] for w in s["palavras"]]
    return [w for w in ws if de - 3 <= w["ini"] <= ate + 3]


def janela_whisper(arq, de, ate):
    """(não usada) Palavras da janela [de-1.5, ate+1.5] arredondada a 0,5 s, transcrita sozinha."""
    a = max(0.0, np.floor((de - 1.5) * 2) / 2)
    b = np.ceil((ate + 1.5) * 2) / 2
    os.makedirs(CACHE, exist_ok=True)
    c = os.path.join(CACHE, f"{arq}_{a:.1f}_{b:.1f}.json")
    if os.path.exists(c):
        return json.load(open(c, encoding="utf-8"))
    global _modelo
    if _modelo is None:
        from faster_whisper import WhisperModel
        _modelo = WhisperModel("large-v3", device="cpu", compute_type="int8", cpu_threads=8)
    s = audio(arq)
    trecho = s[int(a * SR):int(b * SR)]
    segs, _ = _modelo.transcribe(trecho, language="pt", beam_size=5, word_timestamps=True, vad_filter=False,
                                 condition_on_previous_text=False, initial_prompt=PROMPT, suppress_tokens=[])
    ws = [{"p": w.word.strip(), "ini": round(a + w.start, 3), "fim": round(a + w.end, 3), "conf": round(w.probability, 2)}
          for sg in segs for w in (sg.words or []) if w.word.strip()]
    # início de cada palavra pela energia: primeiro centésimo acima do chão + 10 dB, depois do fim da anterior
    db = db10(s)
    fim_ant = 0.0
    for w in ws:
        i0 = max(int(fim_ant * 100), int((w["ini"] - 0.25) * 100), 0)
        i1 = min(int((w["ini"] + 0.15) * 100), len(db) - 3)
        chao = np.percentile(db[max(0, int((w["ini"] - 1.0) * 100)):max(i0 + 1, int(w["ini"] * 100))], 10)
        for i in range(i0, max(i0, i1)):
            if db[i] > chao + 10 and db[i + 2] > chao + 10:
                w["ini"] = round(max(i / 100, fim_ant), 3)
                break
        fim_ant = w["fim"]
    json.dump(ws, open(c, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    return ws


def hesitacao(w, prox=None):
    """'é...', 'e...', 'hum', 'ah': hesitação. 'é'/'e' sem reticências só conta se vier seguido de pausa."""
    p = limpa(w["p"])
    if p in {"eh", "ah", "hum", "hã", "ã", "éé", "ééé", "ahn", "uh", "hmm"}:
        return True
    if p in {"é", "e", "ó", "aí", "ai"}:
        # com reticências, seguido de pausa, ou esticado ("eeee", mais de 0,45 s)
        return ("..." in w["p"] or "…" in w["p"] or (prox is not None and prox["ini"] - w["fim"] > 0.3)
                or w["fim"] - w["ini"] > 0.45)
    return False


_ilhas = {}


def ilhas(arq):
    """Trechos de voz contínua do arquivo (energia a cada 10 ms acima do chão local + 9 dB; silêncios menores que
    120 ms não separam). O corte só acontece na borda de uma ilha: nunca no meio de uma palavra."""
    if arq not in _ilhas:
        db = db10(audio(arq))
        n = len(db)
        chao = np.array([np.percentile(db[max(0, i - 150):min(n, i + 150)], 15) for i in range(0, n, 50)])
        chao = np.repeat(chao, 50)[:n]
        voz = db > chao + 9
        # fecha buracos curtos (< 12 quadros) e tira estalos (< 5 quadros)
        out, i = [], 0
        while i < n:
            if voz[i]:
                j = i
                while j < n and voz[j]:
                    j += 1
                out.append([i, j]); i = j
            else:
                i += 1
        juntas = []
        for a, b in out:
            if juntas and a - juntas[-1][1] < 12:
                juntas[-1][1] = b
            else:
                juntas.append([a, b])
        _ilhas[arq] = [(a / 100, b / 100) for a, b in juntas if b - a >= 5]
    return _ilhas[arq]


def borda(arq, w, lado):
    """Ilha que mais cobre a palavra w. lado='ini': devolve o início dela; 'fim': o fim."""
    melhor, sob = None, 0.0
    for a, b in ilhas(arq):
        s = min(b, w["fim"] + 0.05) - max(a, w["ini"] - 0.05)
        if s > sob:
            melhor, sob = (a, b), s
    return melhor


def recorta(arq, de, ate, pular=(), pausa=MAX_PAUSA, manter_hesitacao=False, fonte="velha"):
    """Divide [de, ate] em pedaços que começam e terminam na fala. Devolve [(ini, fim, [palavras], avisos), ...] e a
    janela. O corte cai na borda da ilha de voz (30 ms antes de a voz começar, 60 ms depois de acabar); se a ilha da
    primeira palavra começa colada numa palavra que ficou de fora (sem silêncio entre elas), vai um aviso."""
    ws = janela(arq, de, ate, fonte)
    dentro = [w for w in ws if w["ini"] >= de - 0.15 and w["ini"] < ate and w["fim"] <= ate + 0.4
              and not any(a <= w["ini"] < b for a, b in pular)]
    grupos, g = [], []
    for w in dentro:
        if g and (w["ini"] - g[-1]["fim"] > pausa or any(g[-1]["ini"] < a <= w["ini"] for a, b in pular)):
            grupos.append(g); g = []
        g.append(w)
    if g:
        grupos.append(g)
    db = db10(audio(arq))
    pedacos = []
    for g in grupos:
        if not manter_hesitacao:
            while g and hesitacao(g[0], g[1] if len(g) > 1 else None):
                g = g[1:]
            while len(g) > 1 and hesitacao(g[-1]):
                g = g[:-1]
        if not g:
            continue
        i0 = ws.index(g[0]); i1 = ws.index(g[-1])
        avisos = []
        il0 = borda(arq, g[0], "ini")
        il1 = borda(arq, g[-1], "fim")
        # início: borda da ilha se ela começa perto da palavra (silêncio logo antes); se a ilha vem de antes (voz
        # colada, ex.: "Certo? Pra"), o ponto de menor energia logo antes da palavra (a pausa da consoante)
        if il0 and il0[0] >= g[0]["ini"] - 0.35:
            ini = il0[0] - 0.04
            # sílaba fraca ("A perda"): a ilha começa depois da palavra, mas sem silêncio entre as duas → recua até a palavra
            if il0[0] > g[0]["ini"] + 0.08:
                trecho_db = db[int(g[0]["ini"] * 100):int(il0[0] * 100)]
                chao = np.percentile(db[max(0, int(g[0]["ini"] * 100) - 150):int(il0[0] * 100) + 150], 15)
                if len(trecho_db) and not any((trecho_db[k:k + 6] < chao + 4).all() for k in range(len(trecho_db) - 5)):
                    ini = g[0]["ini"] - 0.03
                    avisos.append(f"início recuado pra sílaba fraca ({ini:.2f})")
        else:
            # clipe que já começa na fala (tomada curta): não procura antes do início do arquivo
            a, b = max(0, int((g[0]["ini"] - 0.25) * 100)), int((g[0]["ini"] + 0.08) * 100)
            ini = (a + int(np.argmin(db[a:b]))) / 100 if b > a and len(db[a:b]) else max(0.0, g[0]["ini"] - 0.01)
            avisos.append(f"início na menor energia {ini:.2f} (voz colada antes de '{g[0]['p']}')")
        if il1 and il1[1] <= g[-1]["fim"] + 0.45:
            fim = il1[1] + 0.06
        else:
            a, b = int((g[-1]["fim"] - 0.05) * 100), int((g[-1]["fim"] + 0.3) * 100)
            fim = (a + int(np.argmin(db[a:b]))) / 100 if b > a else g[-1]["fim"] + 0.06
            avisos.append(f"fim na menor energia {fim:.2f} (voz colada depois de '{g[-1]['p']}')")
        # palavra que ficou de fora não entra: o corte não passa do fim da anterior nem do início da seguinte
        if i0 > 0 and ws[i0 - 1] not in g and ws[i0 - 1]["fim"] > ini + 0.02:
            a_, b_ = max(0, int((ws[i0 - 1]["fim"] - 0.06) * 100)), int((g[0]["ini"] + 0.08) * 100)
            ini = (a_ + int(np.argmin(db[a_:b_]))) / 100 if b_ > a_ else g[0]["ini"] - 0.01
            avisos.append(f"início preso depois de '{ws[i0 - 1]['p']}' ({ini:.2f})")
        if i1 + 1 < len(ws) and ws[i1 + 1] not in g and ws[i1 + 1]["ini"] < fim - 0.02:
            # a palavra seguinte (de fora) começa antes do fim: corta no ponto de menor energia entre as duas
            a_, b_ = int((g[-1]["fim"] - 0.08) * 100), int((ws[i1 + 1]["ini"] + 0.06) * 100)
            fim = (a_ + int(np.argmin(db[a_:b_]))) / 100 if b_ > a_ else g[-1]["fim"] + 0.01
            avisos.append(f"fim preso antes de '{ws[i1 + 1]['p']}' ({fim:.2f})")
        pedacos.append((round(max(0.0, ini), 3), round(fim, 3), g, avisos))
    # pedaços vizinhos que caíram na mesma ilha viram um só
    juntos = []
    for p in pedacos:
        if juntos and p[0] <= juntos[-1][1]:
            a = juntos[-1]
            juntos[-1] = (a[0], max(a[1], p[1]), a[2] + p[2], a[3] + p[3])
        else:
            juntos.append(p)
    return juntos, ws
