"""Monta o Kit Técnico no papel timbrado da TK, com o mesmo texto e a mesma paginação do original."""
import json, pathlib, subprocess, sys
AQUI = pathlib.Path(__file__).parent; CRM = AQUI.parent; RAIZ = CRM.parents[1]
E = json.load(open(AQUI / "estrutura.json", encoding="utf-8"))
K = (RAIZ / "_contexto/marca/logo-2.0/icone-k.svg").as_uri()

CSS = """
@import url('https://fonts.googleapis.com/css2?family=Open+Sans:wght@300;400;600;700&display=swap');
@page { size: A4; margin: 0; }
* { box-sizing: border-box; margin: 0; padding: 0; }
:root { --marrom:#5A3A2E; --bege:#C4AE98; --caramelo:#CD9365; --creme:#FAF6F3; --zebra:#F7F1EC; --linha:#E6DACF; --cinza:#8D7B70; }
html, body { background: transparent; font-family: 'Open Sans', sans-serif; color: var(--marrom); -webkit-print-color-adjust: exact; print-color-adjust: exact; }
.pg { width: 210mm; height: 297mm; position: relative; page-break-after: always; overflow: hidden; }
.pg:last-child { page-break-after: auto; }
.cx { position: absolute; left: 20mm; right: 20mm; top: 45mm; bottom: 28mm; }
.miolo { transform-origin: top left; }
.rodape { position: absolute; left: 20mm; right: 20mm; bottom: 22mm; display: flex; justify-content: space-between; align-items: center; font-size: 6.6pt; letter-spacing: .16em; color: var(--cinza); text-transform: uppercase; border-top: .6pt solid var(--linha); padding-top: 2mm; }
.rodape b { font-weight: 700; color: var(--marrom); }
.rodape .num { font-weight: 700; color: var(--caramelo); font-size: 8pt; letter-spacing: .05em; }
.kicker { display: flex; align-items: center; gap: 3mm; font-size: 7.4pt; font-weight: 700; letter-spacing: .2em; color: var(--caramelo); text-transform: uppercase; }

.kicker strong { font-weight: 700; }
h1 { font-weight: 400; font-size: 20pt; line-height: 1.15; letter-spacing: -.01em; margin: 2.2mm 0 3mm; color: var(--marrom); }
h2 { font-size: 10.6pt; font-weight: 700; margin: 5mm 0 1.6mm; color: var(--marrom); display: flex; align-items: center; gap: 2.2mm; }

h2 strong { font-weight: 700; }
p { font-size: 8.6pt; line-height: 1.55; margin: 0 0 2mm; }
p strong, td strong, .quadro strong { font-weight: 700; }
.nota { font-size: 6.9pt; line-height: 1.5; color: var(--cinza); margin-top: 2mm; }
table { width: 100%; border-collapse: collapse; margin: 2.5mm 0 3mm; font-size: 7.3pt; line-height: 1.38; }
th { color: var(--marrom); text-align: left; font-weight: 700; font-size: 7pt; letter-spacing: .02em; padding: 1.6mm 2.4mm 1.6mm 0; vertical-align: bottom; border-bottom: .9pt solid var(--marrom); }
td { padding: 1.6mm 2.4mm 1.6mm 0; vertical-align: top; border-bottom: .5pt solid var(--linha); }
td:first-child { font-weight: 600; }
.quadro { margin: 3mm 0; padding: 3mm 4mm; border: .6pt solid var(--linha); border-left: 1.2pt solid var(--caramelo); font-size: 8.4pt; line-height: 1.55; }
/* capa */
.capa .cx { top: 50mm; }
.capa h1 { font-weight: 300; font-size: 36pt; line-height: 1.05; margin: 6mm 0 5mm; }
.capa h1 b { font-weight: 600; color: var(--marrom); letter-spacing: .02em; }
.capa .lead { font-size: 10.5pt; color: var(--cinza); margin-bottom: 7mm; }
.capa table { border-collapse: separate; border-spacing: 2.5mm; margin: 0 -2.5mm 5mm; width: calc(100% + 5mm); }
.capa th { color: var(--cinza); font-size: 6.4pt; letter-spacing: .18em; padding: 0 0 1mm; border-bottom: .6pt solid var(--linha); }
.capa td { border: .6pt solid var(--linha); font-size: 8.8pt; font-weight: 600; padding: 3.2mm 3.4mm; }
.capa .arco { position: absolute; right: -46mm; top: 172mm; width: 120mm; height: 120mm; border-radius: 50%; border: .8pt solid var(--caramelo); opacity: .55; }
.capa .arco2 { position: absolute; right: -32mm; top: 186mm; width: 92mm; height: 92mm; border-radius: 50%; border: .5pt solid var(--bege); opacity: .7; }
.capa .k { position: absolute; right: 22mm; top: 222mm; width: 14mm; opacity: .9; }
"""

def bloco(it):
    t = it["tipo"]
    if t == "kicker": return f"<div class='kicker'>{it['html']}</div>"
    if t == "h1": return f"<h1>{it['html']}</h1>"
    if t == "h2": return f"<h2>{it['html']}</h2>"
    if t == "nota": return f"<p class='nota'>{it['html']}</p>"
    if t == "quadro": return f"<div class='quadro'>{it['html']}</div>"
    if t == "p": return f"<p>{it['html']}</p>"
    larg = it["larg"]; tot = larg[-1]
    cols = "".join(f"<col style='width:{(larg[i+1]-larg[i])/tot*100:.1f}%'>" for i in range(len(larg) - 1))
    th = "".join(f"<th>{h}</th>" for h in it["head"])
    trs = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in it["rows"])
    return f"<table><colgroup>{cols}</colgroup><tr>{th}</tr>{trs}</table>"

def capa(itens):
    h1 = [i for i in itens if i["tipo"] == "h1"]
    outros = [i for i in itens if i["tipo"] != "h1"]
    kick = bloco(outros[0]); lead = f"<p class='lead'>{outros[1]['html']}</p>"
    titulo = f"<h1><b>{h1[0]['html']}</b><br>{h1[1]['html']}<br>{h1[2]['html']}</h1>"
    resto = "".join(bloco(i) for i in outros[2:])
    return (f"<div class='cx'><div class='miolo'>{kick}{titulo}{lead}{resto}</div></div>")

paginas = []
for n, itens in enumerate(E):
    corrido = ""
    rod = f"<div class='rodape'><span><b>TK FILMES MOBILE</b> &nbsp;·&nbsp; KIT TÉCNICO &nbsp;/&nbsp; V4.1</span><span>REFINAMENTO E HOMOLOGAÇÃO &nbsp;•&nbsp; 31/12/2026</span><span class='num'>{n+1:02d}</span></div>"
    if n == 0: corpo = capa(itens); cls = "pg capa"
    else: corpo = "<div class='cx'><div class='miolo'>" + "".join(bloco(i) for i in itens) + "</div></div>"; cls = "pg"
    paginas.append(f"<section class='{cls}'>{corrido}{corpo}{rod}</section>")

AJUSTE = """<script>
document.fonts.ready.then(() => {
  document.querySelectorAll('.cx').forEach(cx => {
    const m = cx.querySelector('.miolo'); let z = 1;
    while (m.scrollHeight * z > cx.clientHeight && z > .6) { z -= .01; m.style.transform = `scale(${z})`; m.style.width = (100 / z) + '%'; }
    cx.dataset.z = z.toFixed(2);
  });
  document.body.dataset.pronto = 1;
});
</script>"""
html = f"<!doctype html><html lang='pt-BR'><head><meta charset='utf-8'><title>TK Filmes · CRM · Kit Técnico V4.1</title><style>{CSS}</style></head><body>{''.join(paginas)}{AJUSTE}</body></html>"
saida = CRM / "kit-tecnico-v4-1.html"; saida.write_text(html, encoding="utf-8")
print("html ok")
