"""Cortes só em silêncio entre frases e texto da legenda. Golpe: termina em "orientações" (fora: "o banco pode sim ser responsabilizado",
que soa como estímulo a litígio; OAB). Palavras deduzidas do áudio: identificaram, falam, Pix pra conta segura, alguma; certidão,
natimorto; de segurada; Trabalho, exerço, Tenho, garantir esse."""
import json
Q = "../2026-12-01-miniserie-ep1/_q/"
V = {"golpe": ("copy_74C1E6F", [(0.80, 23.45), (23.85, 49.75)]),
     "nasce": ("3A5B1796-879", [(0.85, 17.45)]),
     "braco": ("9F1C5BED-A13", [(0.70, 16.25)]),
     "manicure": ("F44B5C1C-F02", [(0.55, 15.70)])}
out = {}
for k, (n, cl) in V.items():
    W = [list(w) for w in json.load(open(Q + n + "-palavras.json", encoding="utf-8"))]
    for w in W:
        w[2] = w[2].strip()
    ant = [""] + [w[2] for w in W]
    for i, w in enumerate(W):
        t, a = w[2], ant[i]
        if k == "golpe":
            if i == 0: w[0], w[1] = .88, 1.02
            if t == "algum": w[2] = "alguma"
            if t == "nitificaram": w[2] = "identificaram"
            if t == "falar" and a == "E": w[2] = "falam"
            if t in ("PIX", "fix"): w[2] = "Pix"
            if t == "por" and a == "fix": w[2] = "pra"
        if k == "nasce":
            if t == "dar": w[2] = "da"
            if t == "o" and a == "dar": w[2] = "@"
            if t == "certinamento": w[2] = "certidão"
            if t == "nato": w[2] = "natimorto"
            if t == "morto": w[2] = "@"
        if k == "braco":
            if t.startswith("desfigurada"): w[2] = "de segurada"
            if t == "bem,": w[1] = min(w[1], 6.0)
        if k == "manicure":
            w[2] = {"trabalha": "Trabalho", "exerce": "exerço", "garanticiar": "garantir esse"}.get(t, t)
            if t == "Tem" and w[0] < 7: w[2] = "Tenho"
            if t == "o" and a == "Tem": w[2] = "@"
    W = [w for w in W if w[2] != "@"]
    if k == "braco":
        W += [[6.10, 6.25, "tá", 1], [6.25, 6.50, "bom?", 1]]
        W.sort(key=lambda w: w[0])
    C, T0 = [], 0
    for a, b in cl:
        C.append({"de": a, "ate": b, "ini": round(T0, 3),
                  "palavras": [[round(max(w[0], a) - a + T0, 3), round(w[1] - a + T0, 3), w[2]] for w in W if a - .12 <= w[0] < b]})
        T0 += b - a
    out[k] = {"clips": C, "dur": round(T0, 3)}
    print(k, round(T0, 2), " ".join(p[2] for c in C for p in c["palavras"]))
json.dump(out, open("edicao/src/dados.json", "w", encoding="utf-8"), ensure_ascii=False)
