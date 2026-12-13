"""Monta os planos de edição da diária de 2026-12-03 (e 19/11) a partir de cortes.json.

Pra cada vídeo:
- encaixa cada trecho de fala nas pausas entre palavras (não corta palavra no meio);
- junta o som dos trechos (voz nivelada, som ambiente baixo, silêncio nos trechos só de música) com fade curto
  em cada corte → public/cortes/<id>/voz.wav (48 kHz) e voz16.wav (16 kHz, pro ducking da trilha);
- legenda palavra a palavra no tempo da montagem → public/cortes/<id>/legendas.json;
- segue o rosto (YuNet) nos trechos com "foco" → keyframes de enquadramento;
- gera as trilhas provisórias (scripts/trilhas_cena.py);
- grava src/cortes/planos.json pro Remotion.
Uso: python montar.py [id ...]   (sem id: todos)
"""
import json, os, subprocess, sys, glob
import numpy as np
import cv2
from fala import recorta, janela, limpa

AQUI = os.path.dirname(os.path.abspath(__file__))
PV = os.path.normpath(os.path.join(AQUI, "..", "perfil-video"))
FF = os.path.join(PV, "node_modules", "@remotion", "compositor-win32-x64-msvc", "ffmpeg.exe")
SDR = os.path.join(PV, "public", "midia", "2026-12-03", "sdr")
YUNET = os.path.join(os.environ["LOCALAPPDATA"], "Programs", "modelos", "yunet.onnx")
PY = sys.executable
FPS = 30
ALVO = (540, 620)  # onde o rosto fica na tela

CFG = json.load(open(os.path.join(AQUI, "cortes.json"), encoding="utf-8"))
_jan = os.path.join(SDR, "..", "grade", "janelas.json")
JANELAS = json.load(open(_jan, encoding="utf-8")) if os.path.exists(_jan) else {}
COR = CFG["correcoes"]


def palavras(arq):
    j = json.load(open(os.path.join(AQUI, "transcricoes", arq + ".json"), encoding="utf-8"))
    return [w for s in j["segmentos"] for w in s["palavras"]]


def encaixa(arq, de, ate):
    """Ajusta [de, ate] pras pausas: começa pouco antes da 1ª palavra e termina pouco depois da última."""
    ws = palavras(arq)
    dentro = [w for w in ws if w["ini"] >= de - 0.25 and w["ini"] < ate and w["fim"] <= ate + 0.6]
    if not dentro:
        return de, ate, []
    i0 = ws.index(dentro[0]); i1 = ws.index(dentro[-1])
    ini = dentro[0]["ini"] - 0.14
    if i0 > 0:
        ini = max(ini, ws[i0 - 1]["fim"] + 0.03)
    fim = dentro[-1]["fim"] + 0.24
    if i1 + 1 < len(ws):
        fim = min(fim, ws[i1 + 1]["ini"] - 0.04)
    return max(0.0, ini), fim, dentro


def rosto(arq, de, ate, foco):
    """Centro do rosto mais perto do foco, a cada 5 quadros, suavizado. Devolve [[t_local, cx, cy], ...]."""
    cap = cv2.VideoCapture(os.path.join(SDR, arq + ".mp4"))
    det = cv2.FaceDetectorYN.create(YUNET, "", (540, 960), 0.6, 0.3, 5000)
    pts, ult = [], np.array(foco, float)
    f0, f1 = int(de * FPS), int(ate * FPS)
    cap.set(cv2.CAP_PROP_POS_FRAMES, f0)
    f = f0
    while f <= f1:
        ok, img = cap.read()
        if not ok:
            break
        if (f - f0) % 5 == 0:
            p = cv2.resize(img, (540, 960))
            _, faces = det.detect(p)
            c = None
            if faces is not None and len(faces):
                cs = [np.array([(x + w / 2) * 2, (y + h * 0.45) * 2]) for x, y, w, h in faces[:, :4]]
                d = [np.linalg.norm(cc - ult) for cc in cs]
                k = int(np.argmin(d))
                if d[k] < 260 or not pts:
                    c = cs[k]
            if c is None:
                c = ult
            ult = c
            pts.append([(f - f0) / FPS, float(c[0]), float(c[1])])
        f += 1
    cap.release()
    if not pts:
        return [[0, foco[0], foco[1]]]
    a = np.array(pts)
    for col in (1, 2):  # média móvel de 9 amostras (~1,5 s): câmera calma
        k = 9
        pad = np.pad(a[:, col], (k // 2, k // 2), mode="edge")
        a[:, col] = np.convolve(pad, np.ones(k) / k, mode="valid")
    return [[round(t, 3), round(x, 1), round(y, 1)] for t, x, y in a]


SR = 48000
_cache = {}


def audio48(arq):
    """Som do vídeo em 48 kHz estéreo float (extraído uma vez pra cache em public/midia/.../wav48)."""
    if arq not in _cache:
        pasta = os.path.join(os.path.dirname(SDR), "wav48")
        os.makedirs(pasta, exist_ok=True)
        w = os.path.join(pasta, arq + ".wav")
        if not os.path.exists(w):
            subprocess.run([FF, "-v", "error", "-y", "-i", os.path.join(SDR, arq + ".mp4"), "-vn", "-ac", "2", "-ar", str(SR),
                            "-c:a", "pcm_s16le", w], check=True)
        import wave
        with wave.open(w) as f:
            _cache[arq] = np.frombuffer(f.readframes(f.getnframes()), np.int16).astype(np.float32).reshape(-1, 2) / 32768
    return _cache[arq]


def ganho_voz(som, alvo_db=-20.0):
    m = np.abs(som).mean(axis=1)
    H = SR // 50
    k = len(m) // H
    if k == 0:
        return 1.0
    rms = np.sqrt((m[: k * H].reshape(k, H) ** 2).mean(axis=1))
    db = 20 * np.log10(rms + 1e-9)
    fala = rms[db > db.max() - 22]  # janelas com voz (até 22 dB abaixo do pico)
    atual = 20 * np.log10(np.sqrt((fala ** 2).mean()) + 1e-9)
    return float(np.clip(10 ** ((alvo_db - atual) / 20), 0.2, 8.0))


MUSICAS = {"vlog": "vlog-stylish-funk-miromaxmusic.mp3", "feedback": "feedback-chill-rnb-danyvin.mp3",
           "explicativo": "explicativo-fresh-bransboynd.mp3"}
# RMS da música nos trechos SEM fala (dBFS). A voz fica em -20; sob a fala a música desce mais 16 dB.
ALVO_MUSICA = {"vlog": -24.0, "feedback": -29.0, "explicativo": -30.0}


def ganho_musica(arq, alvo_db):
    import wave, tempfile
    w = os.path.join(tempfile.gettempdir(), arq + ".16k.wav")
    if not os.path.exists(w):
        subprocess.run([FF, "-v", "error", "-y", "-i", os.path.join(PV, "public", "midia", "musica", arq), "-ac", "1",
                        "-ar", "16000", w], check=True)
    with wave.open(w) as f:
        a = np.frombuffer(f.readframes(f.getnframes()), np.int16).astype(np.float32) / 32768
    rms = 20 * np.log10(np.sqrt(np.mean(a[: 16000 * 60] ** 2)) + 1e-9)  # primeiro minuto
    return float(10 ** ((alvo_db - rms) / 20))


def envelope_fala(s):
    """1 onde há fala (ou som ambiente), 0 no silêncio, a cada 0,1 s, com ataque rápido e soltura lenta."""
    m = np.abs(s).mean(axis=1)
    H = SR // 10
    k = len(m) // H
    db = 20 * np.log10(np.sqrt((m[: k * H].reshape(k, H) ** 2).mean(axis=1)) + 1e-9)
    on = (db > -42).astype(float)
    out, g = [], 0.0
    for x in on:
        g = g + (0.7 if x > g else 0.12) * (x - g)
        out.append(round(g, 2))
    return out


def grava(caminho, s, sr):
    import wave
    with wave.open(caminho, "w") as f:
        f.setnchannels(s.shape[1]); f.setsampwidth(2); f.setframerate(sr)
        f.writeframes((np.clip(s, -1, 1) * 32767).astype(np.int16).tobytes())


def corrige(txt, cor=None):
    t = txt.strip()
    return (cor or COR).get(t, t)


def corrige_frases(leg, frases=None):
    """Corrige expressões de várias palavras que a transcrição errou (cortes.json "frases": {"por par": "pulpar"}).
    A primeira palavra recebe o texto novo (com a pontuação da última) e as outras saem; o tempo vai até a última."""
    import re
    for errado, certo in (frases or CFG.get("frases", {})).items():
        alvo = errado.lower().split()
        i = 0
        while i + len(alvo) <= len(leg):
            trecho = [re.sub(r"[.,!?;:]", "", leg[i + k]["text"].strip().lower()) for k in range(len(alvo))]
            if trecho == alvo:
                pont = re.findall(r"[.,!?;:]+$", leg[i + len(alvo) - 1]["text"].strip())
                maius = leg[i]["text"].strip()[:1].isupper()
                novo = certo[:1].upper() + certo[1:] if maius else certo
                leg[i]["text"] = " " + novo + (pont[0] if pont else "")
                leg[i]["endMs"] = leg[i + len(alvo) - 1]["endMs"]
                if any(leg[i + k].get("fimTrecho") for k in range(len(alvo))):
                    leg[i]["fimTrecho"] = True
                del leg[i + 1:i + len(alvo)]
            i += 1
    return leg


def pedacos_do_trecho(tr):
    """v2 (2026-12-05): fala cortada no início exato (fala.recorta: ilhas de voz, sem hesitação nem direção, respiro
    longo vira corte seco). 'exato': usa de/ate como estão (trechos colados do mesmo plano). Devolve [(de, ate, palavras)]."""
    if tr["tipo"] == "voz" and not tr.get("exato"):
        ps, _ = recorta(tr["arq"], tr["de"], tr["ate"], tr.get("pular", []), tr.get("pausa", 0.5),
                        tr.get("manterHesitacao", False), tr.get("fonte", "local"))
        for ini, fim, g, av in ps:
            if av:
                print(f"   aviso {tr['arq']} {ini:.2f}: {'; '.join(av)}", flush=True)
        ps = [[ini, fim, g] for ini, fim, g, _ in ps]
        # corte decidido no ouvido (onde a energia não separa: contagem do filmmaker colada na fala)
        if tr.get("partes"):
            # pedaços decididos no ouvido/na energia (ex.: tirar "não é," colado entre "dente" e "hoje")
            ws_ = janela(tr["arq"], tr["de"], tr["ate"], tr.get("fonte", "local"))
            ps = [[a_, b_, [w for w in ws_ if w["fim"] > a_ + 0.05 and w["ini"] < b_ - 0.05]] for a_, b_ in tr["partes"]]
        if ps and "corteIni" in tr:
            ps[0][0] = tr["corteIni"]
            ps[0][2] = [w for w in ps[0][2] if (w["ini"] + w["fim"]) / 2 > tr["corteIni"]]
        if ps and "corteFim" in tr:
            ps[-1][1] = tr["corteFim"]
            ps[-1][2] = [w for w in ps[-1][2] if w["ini"] < tr["corteFim"] - 0.05]
        if ps and tr.get("legendaManual"):
            # texto decidido no ouvido (as transcrições discordavam): as palavras se espalham no tempo das palavras
            # transcritas, na proporção das letras
            W = [w for p in ps for w in p[2]]
            toks = tr["legendaManual"].split()
            tot_w = sum(len(w["p"]) + 1 for w in W)
            tot_t = sum(len(t) + 1 for t in toks)
            novos, acc = [], 0
            for t in toks:
                f = acc / tot_t * tot_w
                c = 0
                for w in W:
                    if c + len(w["p"]) + 1 >= f:
                        frac = (f - c) / (len(w["p"]) + 1)
                        ini = w["ini"] + frac * (w["fim"] - w["ini"])
                        break
                    c += len(w["p"]) + 1
                novos.append({"p": t, "ini": round(ini, 3), "fim": round(ini + 0.2, 3), "conf": 1.0})
                acc += len(t) + 1
            for a_, b_ in zip(novos, novos[1:]):
                a_["fim"] = max(a_["ini"] + 0.05, b_["ini"])
            novos[-1]["fim"] = W[-1]["fim"]
            # palavra que caiu no vão entre dois pedaços vai pro começo do seguinte (senão some da legenda)
            for p, q in zip(ps, ps[1:]):
                for w in novos:
                    if p[1] <= w["ini"] < q[0] - 0.05:
                        w["ini"] = q[0]; w["fim"] = max(w["fim"], q[0] + 0.1)
            for p in ps:
                p[2] = [w for w in novos if p[0] - 0.05 <= w["ini"] < p[1]]
        return [tuple(p) for p in ps]
    ws = []
    if tr["tipo"] == "voz" and not tr.get("semLegenda"):
        ws = [w for w in janela(tr["arq"], tr["de"], tr["ate"], tr.get("fonte", "local"))
              if w["ini"] >= tr["de"] - 0.05 and w["fim"] <= tr["ate"] + 0.25]
    return [(tr["de"], tr["ate"], ws)]


def resolve(val, legenda, inicios, fins):
    """Tempo na montagem: número, 'palavra#n' (início da n-ésima ocorrência na legenda), '^palavra#n' (fim dela),
    '@k' (início do trecho k de cortes.json), '@k^' (fim dele); todos aceitam '+0.3'/'-0.3' no final."""
    import re
    if isinstance(val, (int, float)):
        return float(val)
    m = re.match(r"^(\^?)([^#@+\-]+?)#(\d+)([+\-][\d.]+)?$", val) or None
    if m:
        fim, pal, n, desl = m.group(1) == "^", limpa(m.group(2)), int(m.group(3)), float(m.group(4) or 0)
        achadas = [x for x in legenda if limpa(x["text"]) == pal or limpa(x["text"]).split(" ")[0] == pal]
        if len(achadas) < n:
            raise ValueError(f"palavra não achada: {val} (tem {len(achadas)})")
        x = achadas[n - 1]
        return (x["endMs"] if fim else x["startMs"]) / 1000 + desl
    m = re.match(r"^@(\d+)(\^?)([+\-][\d.]+)?$", val)
    if m:
        k, fim, desl = int(m.group(1)), m.group(2) == "^", float(m.group(3) or 0)
        return (fins[k] if fim else inicios[k]) + desl
    raise ValueError(f"tempo inválido: {val}")


def monta(v):
    out = os.path.join(PV, "public", "cortes", v["id"])
    os.makedirs(out, exist_ok=True)
    trechos, legenda, t = [], [], 0.0
    partes = []
    inicios, fins = {}, {}
    pedacos = []
    cor_v = {**COR, **v.get("correcoes", {})}  # correções do vídeo valem só nele
    frases_v = {**CFG.get("frases", {}), **v.get("frases", {})}
    ultimo_flag = None
    for n, tr in enumerate(v["trechos"]):
        ps = pedacos_do_trecho(tr)
        base = tr.get("zoom", 1.0)
        for k, (de, ate, ws) in enumerate(ps):
            # trechos cortados em vários pedaços alternam o zoom (corte seco vira "câmera 2")
            z = base if k % 2 == 0 else (base * 1.08 if base < 1.1 else base / 1.08)
            pedacos.append((n, k, dict(tr, zoom=round(z, 3)), de, ate, ws))
    for n, k, tr, de, ate, ws in pedacos:
        if n not in inicios:
            inicios[n] = round(t, 3)
        dur = round(ate - de, 3)
        destaques = [d.lower() for d in v.get("destaques", [])]
        for k, w in enumerate(ws):
            texto = corrige(w["p"], cor_v)
            if not texto:  # correção vazia: a palavra sai da legenda (ex.: "Não." que não se ouve)
                continue
            if texto.startswith("-") and k > 0 and legenda:  # "pós" + "-operatório": uma palavra só
                legenda[-1]["text"] += texto
                legenda[-1]["endMs"] = int((t + w["fim"] - de) * 1000)
                continue
            # pedaço novo: a legenda quebra aqui; maiúscula só se a frase anterior terminou
            if k == 0 and (not legenda or legenda[-1]["text"].rstrip()[-1:] in ".?!"):
                texto = texto[:1].upper() + texto[1:]
            limpo = texto.lower().strip(".,!?;:")
            wi, wf = max(w["ini"], de), min(max(w["fim"], w["ini"] + 0.08), ate)
            legenda.append({"text": " " + texto, "startMs": int((t + wi - de) * 1000),
                            "endMs": int((t + wf - de) * 1000), "timestampMs": int((t + (wi + wf) / 2 - de) * 1000),
                            "confidence": w["conf"], **({"destaque": True} if limpo in destaques else {}),
                            **({"quebra": True} if k == 0 else {})})
        track = rosto(tr["arq"], de, ate, tr["foco"]) if tr.get("foco") else None
        # vídeo com o color grade da cliente (janela do gradear.py que contém o trecho); sem ela, o SDR
        src, src_de = f"midia/2026-12-03/sdr/{tr['arq']}.mp4", de
        for ja, jb, nome in JANELAS.get(tr["arq"], []):
            if ja <= de and ate <= jb and os.path.exists(os.path.join(os.path.dirname(SDR), "grade", nome)):
                src, src_de = f"midia/2026-12-03/grade/{nome}", de - ja
                break
        trechos.append({"src": src, "arq": tr["arq"], "inicio": round(t, 3), "dur": dur,
                        "srcDe": round(src_de, 3), "tipo": tr["tipo"], "zoom": tr.get("zoom", 1.0), "track": track})
        som = audio48(tr["arq"])[int(round(de * SR)):int(round(de * SR)) + int(round(dur * SR))].copy()
        som = som * {"voz": 1.0, "natural": 1.0, "musica": 0.0, "ambiente": 1.0}[tr["tipo"]]
        if tr["tipo"] == "voz":  # nivela cada trecho de fala no mesmo RMS (-20 dBFS) medido só onde há voz
            som *= ganho_voz(som)
        elif tr["tipo"] == "natural":  # som ambiente bem abaixo da voz
            som *= ganho_voz(som) * 10 ** (-10 / 20)
        elif tr["tipo"] == "ambiente":  # só o clima da sala, sem dar pra entender fala de fundo (vídeos sem música)
            som *= ganho_voz(som) * 10 ** (-24 / 20)
        # o corte já cai no silêncio antes da voz: fade curto, só pra não estalar
        fi, fo = int(0.015 * SR), int(0.04 * SR)
        som[:fi] *= np.linspace(0, 1, fi)[:, None]
        som[-fo:] *= np.linspace(1, 0, fo)[:, None]
        partes.append(som)
        t += dur
        fins[n] = round(t, 3)
        if legenda and tr["tipo"] == "voz":
            # ponto final só no fim do trecho inteiro (não em cada pedaço dele)
            if ultimo_flag is not None and ultimo_flag[0] == n:
                legenda[ultimo_flag[1]].pop("fimTrecho", None)
            legenda[-1]["fimTrecho"] = True
            ultimo_flag = (n, len(legenda) - 1)
    total = t + (v["fotoFinal"]["dur"] if v.get("fotoFinal") else 0.0)
    s = np.concatenate(partes)
    s = np.concatenate([s, np.zeros((int(total * SR) - len(s) + SR // 2, 2), np.float32)])
    s = np.tanh(s * 1.15) / np.tanh(1.15) * 0.89  # limitador suave: pico abaixo de -1 dBFS
    voz = os.path.join(out, "voz.wav")
    grava(voz, s, SR)
    voz16 = os.path.join(out, "voz16.wav")
    m = s.mean(axis=1)
    grava(voz16, np.interp(np.arange(0, len(m), SR / 16000), np.arange(len(m)), m)[:, None], 16000)
    legenda = corrige_frases(legenda, frases_v)
    # fim de trecho de fala sem pontuação ganha ponto final
    for x in legenda:
        if x.pop("fimTrecho", False) and x["text"].rstrip()[-1:] not in ".?!,":
            x["text"] = x["text"].rstrip() + "."
    # maiúscula só em começo de frase e nome próprio (a transcrição por trecho às vezes capitaliza cada linha)
    PROPRIOS = {"camilla", "natal", "deus", "joana", "cip", "réveillon", "dra", "jadson"}
    for i, x in enumerate(legenda):
        t = x["text"].strip()
        if not t:
            continue
        inicio = i == 0 or legenda[i - 1]["text"].rstrip()[-1:] in ".?!"
        if inicio:
            t = t[:1].upper() + t[1:]
        elif t[:1].isupper() and limpa(t).split(" ")[0] not in PROPRIOS and not (len(t.strip(".,!?")) > 1 and t.isupper()):
            t = t[:1].lower() + t[1:]
        x["text"] = " " + t
    json.dump(legenda, open(os.path.join(out, "legendas.json"), "w", encoding="utf-8"), ensure_ascii=False)
    # música licenciada do kit da cliente (marca/audio/_origem.md) + envelope de fala pro ducking no Remotion
    arq_mus = MUSICAS[v["musica"]]
    # sem música (pedido de 2026-12-05 pros vídeos da menina de azul): ganho zero, fica só a voz e o som da sala
    ganho_mus = 0.0 if v.get("semMusica") else ganho_musica(arq_mus, ALVO_MUSICA[v["musica"]])
    # chamadas, zooms e animações com tempo por palavra/trecho → segundos da montagem
    def tempos(item):
        novo = dict(item)
        for chave, val in item.items():
            if chave in ("de", "ate", "em") or chave in ("sensibilidade", "necrose", "recesso", "marque"):
                novo[chave] = round(resolve(val, legenda, inicios, fins), 3)
            elif chave == "itens":
                novo[chave] = [tempos(x) for x in val]
            elif chave in ("esq", "dir"):
                novo[chave] = tempos(val)
        return novo
    chamadas = [tempos(c) for c in v.get("chamadas", [])]
    zooms = [tempos(z) for z in v.get("zooms", [])]
    motions = [tempos(m) for m in v.get("motions", [])]
    # avisa sobreposição entre chamadas e animações (as duas usam a mesma faixa)
    blocos = sorted([(c["de"], c["ate"], "chamada " + c["caps"], c.get("pos", "baixo")) for c in chamadas] +
                    [(m["de"], m["ate"], m["tipo"], m.get("pos", "baixo")) for m in motions])
    for a, b in zip(blocos, blocos[1:]):
        if b[0] < a[1] and a[3] == b[3]:
            print(f"   aviso: '{a[2]}' ({a[0]:.1f}-{a[1]:.1f}) cruza '{b[2]}' ({b[0]:.1f}-{b[1]:.1f})", flush=True)
    for c in blocos:
        if c[0] < v["headline"]["ate"] or c[1] > total - v.get("assinatura", 3.0):
            print(f"   aviso: '{c[2]}' ({c[0]:.1f}-{c[1]:.1f}) cruza a headline ou a assinatura", flush=True)
    plano = {"id": v["id"], "nome": v["nome"], "total": round(total, 3), "musica": f"midia/musica/{arq_mus}",
             "ganhoMusica": round(ganho_mus, 4), "fala": envelope_fala(s), "headline": v["headline"],
             "trechos": trechos, "fotoFinal": v.get("fotoFinal"), "assinatura": v.get("assinatura", 3.0), "alvo": ALVO,
             "motions": motions, "chamadas": chamadas, "zooms": zooms,
             "legendaY": [tempos(x) for x in v.get("legendaY", [])]}
    with open(os.path.join(out, "texto.txt"), "w", encoding="utf-8") as ftxt:  # pra conferir o que ficou
        ftxt.write("".join(x["text"] for x in legenda).strip())
    print(f"{v['id']}: {total:.1f}s, {len(trechos)} trechos, {len(legenda)} palavras", flush=True)
    return plano


def main():
    alvo = sys.argv[1:]
    caminho = os.path.join(PV, "src", "cortes", "planos.json")
    os.makedirs(os.path.dirname(caminho), exist_ok=True)
    planos = json.load(open(caminho, encoding="utf-8")) if os.path.exists(caminho) else {}
    for v in CFG["videos"]:
        if not alvo or v["id"] in alvo:
            planos[v["id"]] = monta(v)
    json.dump(planos, open(caminho, "w", encoding="utf-8"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
