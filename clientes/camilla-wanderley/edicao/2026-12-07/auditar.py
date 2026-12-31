"""Auditoria do que foi montado (pedido de 2026-12-05: "curadoria mais minuciosa, ainda tem muitos erros").

Pra cada vídeo, ouve de novo o áudio montado (public/cortes/<id>/voz.wav) com o Whisper sem filtro de voz e com prompt
de hesitação, e aponta:
- hesitação que sobrou ("é...", "hum", "ã") e palavra repetida ("a gente a gente", "não, não");
- cada emenda (corte entre trechos): as palavras logo antes e logo depois, e se o corte caiu com voz tocando
  (energia alta nos 20 ms da borda = risco de palavra cortada);
- diferença entre o que se ouve e a legenda.
Uso: python auditar.py [id ...]  → auditoria.txt
"""
import json, os, re, sys, wave, difflib
import numpy as np
from fala import limpa

AQUI = os.path.dirname(os.path.abspath(__file__))
PV = os.path.normpath(os.path.join(AQUI, "..", "perfil-video"))
PLANOS = json.load(open(os.path.join(PV, "src", "cortes", "planos.json"), encoding="utf-8"))
HES = {"é", "e", "eh", "ah", "hum", "hã", "ã", "éé", "ahn", "uh", "hmm"}


def carrega(id_):
    with wave.open(os.path.join(PV, "public", "cortes", id_, "voz16.wav")) as f:
        return np.frombuffer(f.readframes(f.getnframes()), np.int16).astype(np.float32) / 32768


def main():
    from faster_whisper import WhisperModel
    import site
    for sp in site.getsitepackages():
        for sub in ("nvidia/cublas/bin", "nvidia/cudnn/bin"):
            d = os.path.join(sp, sub)
            if os.path.isdir(d):
                os.add_dll_directory(d)
    m = WhisperModel("large-v3", device="cpu", compute_type="int8", cpu_threads=8)
    out = []
    for id_ in (sys.argv[1:] or list(PLANOS)):
        if id_ not in PLANOS or not os.path.exists(os.path.join(PV, "public", "cortes", id_, "voz16.wav")):
            continue
        pl = PLANOS[id_]
        a = carrega(id_)
        segs, _ = m.transcribe(a, language="pt", beam_size=5, word_timestamps=True, vad_filter=False,
                               condition_on_previous_text=False, initial_prompt="Éé... então, é, hum... tá.")
        ws = [{"p": w.word.strip(), "ini": w.start, "fim": w.end} for s in segs for w in (s.words or [])]
        leg = json.load(open(os.path.join(PV, "public", "cortes", id_, "legendas.json"), encoding="utf-8"))
        out.append(f"\n===== {id_} ({pl['total']:.1f}s)")
        ouvido = " ".join(w["p"] for w in ws)
        out.append("OUVIDO:  " + ouvido)
        out.append("LEGENDA: " + "".join(x["text"] for x in leg).strip())
        # hesitações e repetições
        for i, w in enumerate(ws):
            p = limpa(w["p"])
            if p in HES and ("..." in w["p"] or w["fim"] - w["ini"] > 0.4 or (i + 1 < len(ws) and ws[i + 1]["ini"] - w["fim"] > 0.25)):
                out.append(f"  HESITAÇÃO {w['ini']:.2f}s '{w['p']}'  ...{' '.join(x['p'] for x in ws[max(0, i - 3):i + 4])}")
            if i > 0 and p and p == limpa(ws[i - 1]["p"]) and len(p) > 1:
                out.append(f"  REPETIÇÃO {w['ini']:.2f}s '{ws[i - 1]['p']} {w['p']}'")
            if i > 1 and len(p) > 1 and f"{limpa(ws[i-2]['p'])} {limpa(ws[i-1]['p'])}" == f"{limpa(ws[i-1]['p'])} {p}":
                pass
        # emendas
        db = 20 * np.log10(np.sqrt(np.convolve(a ** 2, np.ones(160) / 160, mode="same")) + 1e-9)
        piso = np.percentile(db, 20)
        for tr in pl["trechos"][1:]:
            t = tr["inicio"]
            if tr["tipo"] != "voz":
                continue
            antes = [w["p"] for w in ws if t - 1.2 <= w["fim"] <= t + 0.05][-3:]
            depois = [w["p"] for w in ws if t - 0.05 <= w["ini"] <= t + 1.2][:3]
            i = int(t * 16000)
            borda = max(db[max(0, i - 320):i + 320]) - piso if i < len(db) else 0
            cortada = [w["p"] for w in ws if w["ini"] < t - 0.03 and w["fim"] > t + 0.03]
            marca = " !! PALAVRA ATRAVESSA O CORTE" if cortada else ""
            out.append(f"  emenda {t:6.2f}s  ...{' '.join(antes)} | {' '.join(depois)}...  (voz na borda +{borda:.0f} dB){marca} {cortada if cortada else ''}")
        # diferenças ouvido × legenda
        A = [limpa(w["p"]) for w in ws]
        B = [limpa(x["text"]) for x in leg]
        sm = difflib.SequenceMatcher(None, A, B, autojunk=False)
        for op, i1, i2, j1, j2 in sm.get_opcodes():
            if op != "equal":
                t = ws[i1]["ini"] if i1 < len(ws) else 0
                out.append(f"  DIFERENÇA {t:6.2f}s ouvido='{' '.join(A[i1:i2])}'  legenda='{' '.join(B[j1:j2])}'")
        print(id_, "ok", flush=True)
    open(os.path.join(AQUI, "auditoria.txt"), "w", encoding="utf-8").write("\n".join(out))


if __name__ == "__main__":
    main()
