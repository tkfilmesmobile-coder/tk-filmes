"""Lê o Kit Técnico original e devolve a estrutura (título, parágrafos, tabelas, quadros) sem mudar o texto."""
import json, sys, re
import fitz

MARROM_TAB = (0.50, 0.40, 0.26); BEGE = (0.945, 0.925, 0.89)
def perto(a, b, tol=.02): return a and all(abs(x - y) < tol for x, y in zip(a, b))

def junta(a, b):
    if not a: return b
    ult = a.split(" ")[-1]
    if (("_" in ult or "/" in ult or ("." in ult and not ult.endswith("."))) and b[:1].islower() and " " not in b.split(" ")[0][:0]) and not a.endswith((",", ";", ":")):
        return a + b
    return a + " " + b

def spans_html(spans):
    out = ""
    for s in spans:
        t = s["text"].replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
        out += f"<strong>{t}</strong>" if "Bold" in s["font"] and s["color"] != 0xffffff else t
    return out

def pagina(p):
    linhas = []
    for b in p.get_text("dict")["blocks"]:
        for l in b.get("lines", []):
            sp = [s for s in l["spans"] if s["text"].strip() or s["text"] == " "]
            if not sp: continue
            x0, y0, x1, y1 = l["bbox"]
            if y0 < 40 or y0 > 795: continue          # cabeçalho e rodapé corridos
            linhas.append(dict(x=x0, y=y0, y1=y1, sp=sp, font=sp[0]["font"], size=round(sp[0]["size"], 1), cor=sp[0]["color"],
                               txt="".join(s["text"] for s in sp)))
    rects = [(d["fill"], d["rect"]) for d in p.get_drawings() if d.get("fill") and d["rect"].height > 10 and d["rect"].y0 > 40]
    # tabelas: cabeçalho marrom + linhas logo abaixo
    tabelas = []
    for f, r in rects:
        if perto(f, MARROM_TAB):
            tabelas.append(dict(head=r, rows=[]))
    for t in tabelas:
        y = t["head"].y1
        while True:
            nxt = [r for f, r in rects if abs(r.y0 - y) < 1.5 and abs(r.x0 - t["head"].x0) < 2 and not perto(f, MARROM_TAB)]
            if not nxt: break
            t["rows"].append(nxt[0]); y = nxt[0].y1
    usados = set()
    def dentro(r): return [i for i, l in enumerate(linhas) if r.x0 - 1 <= l["x"] <= r.x1 and r.y0 - 1 <= l["y"] and l["y1"] <= r.y1 + 2]
    itens = []
    for t in tabelas:
        hi = dentro(t["head"]); cols = sorted({round(linhas[i]["x"]) for i in hi})
        def celulas(idx):
            cel = ["" for _ in cols]
            for i in sorted(idx, key=lambda i: (linhas[i]["y"], linhas[i]["x"])):
                c = max(k for k, cx in enumerate(cols) if linhas[i]["x"] >= cx - 3)
                cel[c] = junta(cel[c], spans_html(linhas[i]["sp"]).strip()) if cel[c] else spans_html(linhas[i]["sp"]).strip()
            return cel
        head = celulas(hi); usados.update(hi); corpo = []
        for r in t["rows"]:
            ri = dentro(r); usados.update(ri); corpo.append(celulas(ri))
        itens.append(dict(y=t["head"].y0, tipo="tabela", head=head, rows=corpo, larg=[round(c - cols[0]) for c in cols] + [round(t["head"].x1 - t["head"].x0)]))
    # quadros bege que não são linha de tabela
    linhas_tab = {id(r) for t in tabelas for r in t["rows"]}
    for f, r in rects:
        if perto(f, BEGE) and id(r) not in linhas_tab and not any(abs(r.y0 - rr.y0) < 1 and abs(r.x0 - rr.x0) < 1 for t in tabelas for rr in t["rows"]):
            qi = [i for i in dentro(r) if i not in usados]
            if not qi: continue
            usados.update(qi)
            itens.append(dict(y=r.y0, tipo="quadro", html=juntar_par([linhas[i] for i in qi])))
    # o resto, na ordem
    resto = [l for i, l in enumerate(linhas) if i not in usados]
    grupo = []
    def fecha():
        if not grupo: return
        l0 = grupo[0]
        if l0["size"] >= 20: tipo = "h1"
        elif "Bold" in l0["font"] and l0["size"] >= 12: tipo = "h2"
        elif "Bold" in l0["font"] and l0["cor"] == 0x806542: tipo = "kicker"
        elif l0["size"] < 9: tipo = "nota"
        else: tipo = "p"
        itens.append(dict(y=l0["y"], tipo=tipo, html=juntar_par(grupo), linhas=[g["txt"] for g in grupo]))
        grupo.clear()
    for l in resto:
        if grupo:
            g = grupo[-1]
            mesmo = (abs(l["size"] - g["size"]) < .3 and l["font"].replace("-Bold", "") == g["font"].replace("-Bold", "") and l["y"] - g["y1"] < 6
                     and not ("Bold" in l["font"] and l["size"] >= 12) and not (l["cor"] == 0x806542))
            if not mesmo or (l["size"] >= 12 and "Bold" in l["font"]): fecha()
        grupo.append(l)
        if l["size"] >= 12 and "Bold" in l["font"] and l["size"] < 20: fecha()
    fecha()
    return sorted(itens, key=lambda i: i["y"])

def juntar_par(ls):
    h = ""
    for l in sorted(ls, key=lambda l: (round(l["y"]), l["x"])):
        h = junta(h, spans_html(l["sp"]).strip()) if h else spans_html(l["sp"]).strip()
    return h.replace("</strong> <strong>", " ").replace("</strong><strong>", "")

if __name__ == "__main__":
    d = fitz.open(sys.argv[1])
    json.dump([pagina(p) for p in d], open(sys.argv[2], "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("ok", len(d))
