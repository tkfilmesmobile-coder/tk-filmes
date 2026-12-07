"""Mostra como cada trecho de fala de cortes.json vai ser cortado (fala.recorta): o texto de cada pedaço, onde começa
e termina, e as palavras da janela que ficaram de fora (o que vem antes e depois: direção, hesitação, outra tomada).
Uso: python revisar.py [id ...]  → revisao.txt"""
import json, os, sys
from fala import recorta, limpa

AQUI = os.path.dirname(os.path.abspath(__file__))
cfg = json.load(open(os.path.join(AQUI, "cortes.json"), encoding="utf-8"))
alvo = sys.argv[1:]
out = []
for v in cfg["videos"]:
    if alvo and v["id"] not in alvo:
        continue
    out.append(f"===== {v['id']}")
    for n, tr in enumerate(v["trechos"]):
        if tr["tipo"] != "voz" or tr.get("exato"):
            continue
        pedacos, ws = recorta(tr["arq"], tr["de"], tr["ate"], tr.get("pular", []), tr.get("pausa", 0.5),
                              tr.get("manterHesitacao", False), tr.get("fonte", "local"))
        usadas = {id(w) for _, _, g, _ in pedacos for w in g}
        out.append(f"-- {n} {tr['arq']} {tr['de']}-{tr['ate']}")
        antes = [w for w in ws if w["ini"] < (pedacos[0][0] if pedacos else tr["de"])]
        depois = [w for w in ws if w["ini"] > (pedacos[-1][1] if pedacos else tr["ate"])]
        out.append("   antes: " + " ".join(f"{w['p']}[{w['ini']:.2f}]" for w in antes[-6:]))
        for ini, fim, g, av in pedacos:
            out.append(f"   [{ini:.2f}-{fim:.2f}] " + " ".join(f"{w['p']}" + (f"[{w['ini']:.2f}]" if k == 0 or w['ini'] - g[k-1]['fim'] > 0.3 else "") for k, w in enumerate(g))
                       + (f"   !! {'; '.join(av)}" if av else ""))
        fora = [w for w in ws if id(w) not in usadas and (pedacos and pedacos[0][0] < w["ini"] < pedacos[-1][1])]
        if fora:
            out.append("   cortadas no meio: " + " ".join(f"{w['p']}[{w['ini']:.2f}]" for w in fora))
        out.append("   depois: " + " ".join(f"{w['p']}[{w['ini']:.2f}]" for w in depois[:6]))
open(os.path.join(AQUI, "revisao.txt"), "w", encoding="utf-8").write("\n".join(out))
print("ok")
