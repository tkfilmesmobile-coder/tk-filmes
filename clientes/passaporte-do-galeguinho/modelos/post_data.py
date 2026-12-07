"""Post de data comemorativa do Passaporte do Galeguinho (feed 1080x1350 ou story 1080x1920), no visual dos posts
de outubro/2026: faixa "PASSAPORTE DO GALEGUINHO", selo Nº1, chamada em versalete laranja, apoio em Great Vibes,
título em Anton dourado e uma linha de texto em Inter. O fundo é uma foto real da casa, desfocada e escurecida
(textura, sem pessoa em destaque): serve pra data que não vende lanche.
Uso: <python com playwright> post_data.py <config.json> <pasta_saida>
config: [{"arquivo","fundo","formato": "feed"|"story","chamada","apoio","titulo","texto","tamanho","desfoque"}]
"""
import base64
import json
import os
import sys

from playwright.sync_api import sync_playwright

cfg = json.load(open(sys.argv[1], encoding="utf-8"))
saida = sys.argv[2]
os.makedirs(saida, exist_ok=True)
FONTES = ("https://fonts.googleapis.com/css2?family=Anton&family=Great+Vibes&family=Inter:wght@500;600"
          "&family=Montserrat:wght@700;800&display=block")


def pagina(s, w, h):
    fundo = base64.b64encode(open(s["fundo"], "rb").read()).decode()
    story = h > 1500
    topo = 820 if story else 560  # onde o bloco de texto começa (no story, perto do meio)
    return f"""<!doctype html><html><head><meta charset="utf-8"><link href="{FONTES}" rel="stylesheet"><style>
    *{{margin:0;padding:0;box-sizing:border-box}}
    body{{width:{w}px;height:{h}px;overflow:hidden;background:#0E0A05;font-family:Inter,sans-serif}}
    .fundo{{position:absolute;inset:-60px;background:url(data:image/jpeg;base64,{fundo}) center/cover;
      filter:blur({s.get("desfoque", 16)}px) brightness(.85) saturate(1.2) sepia(.1)}}
    .sombra{{position:absolute;inset:0;background:linear-gradient(180deg,rgba(14,10,5,.78) 0%,rgba(14,10,5,.35) 30%,
      rgba(14,10,5,.55) 55%,rgba(14,10,5,.92) 100%)}}
    .borda{{position:absolute;left:0;top:0;bottom:0;width:10px;background:#F5820A}}
    .borda2{{position:absolute;left:0;right:0;bottom:0;height:6px;background:#FFB01F}}
    .marca{{position:absolute;left:72px;top:{118 if story else 66}px;font-family:Montserrat;font-weight:800;font-size:27px;
      letter-spacing:3.5px;color:#FFF6E9}} .marca b{{color:#FFB01F}}
    .selo{{position:absolute;right:68px;top:{106 if story else 56}px;width:132px;height:132px;border-radius:50%;
      border:5px solid #FFD21E;background:rgba(14,10,5,.88);display:flex;flex-direction:column;align-items:center;
      justify-content:center}}
    .selo .n{{font-family:Anton;font-size:46px;color:#FFD21E;line-height:1}} .selo .n sup{{font-size:24px}}
    .selo .t{{font-family:Montserrat;font-weight:800;font-size:11.5px;color:#FFF6E9;text-align:center;line-height:1.2;
      margin-top:5px}}
    .bloco{{position:absolute;left:72px;right:72px;top:{topo}px}}
    .chamada{{font-family:Montserrat;font-weight:700;font-size:24px;letter-spacing:6px;color:#F5820A}}
    .apoio{{font-family:'Great Vibes';font-size:{86 if story else 78}px;color:#FFF6E9;margin-top:14px;line-height:1.05;
      text-shadow:0 4px 18px rgba(0,0,0,.5)}}
    .titulo{{font-family:Anton;font-size:{s.get("tamanho", 100)}px;line-height:1.02;color:#FFB01F;margin-top:6px;
      text-transform:uppercase;text-shadow:0 6px 24px rgba(0,0,0,.45)}}
    .fio{{width:120px;height:4px;background:#F5820A;margin:34px 0 28px}}
    .texto{{font-weight:500;font-size:{36 if story else 33}px;line-height:1.38;color:#FFF6E9;max-width:880px}}
    .texto b{{font-weight:600;color:#FFB01F}}
    .local{{position:absolute;left:72px;bottom:{110 if story else 62}px;font-weight:600;font-size:25px;color:#FFF6E9;opacity:.9}}
    .local i{{color:#F5820A;font-style:normal;margin-right:10px}}
    </style></head><body>
    <div class="fundo"></div><div class="sombra"></div><div class="borda"></div><div class="borda2"></div>
    <div class="marca">PASSAPORTE DO <b>GALEGUINHO</b></div>
    <div class="selo"><div class="n">N<sup>o</sup>1</div><div class="t">O MELHOR<br>DA CIDADE</div></div>
    <div class="bloco">
      <div class="chamada">{s["chamada"]}</div>
      <div class="apoio">{s["apoio"]}</div>
      <div class="titulo">{s["titulo"]}</div>
      <div class="fio"></div>
      <div class="texto">{s["texto"]}</div>
    </div>
    <div class="local"><i>&#9679;</i>{s.get("rodape", "São José da Laje · AL")}</div>
    </body></html>"""


with sync_playwright() as p:
    nav = p.chromium.launch()
    for s in cfg:
        w, h = (1080, 1920) if s.get("formato") == "story" else (1080, 1350)
        pg = nav.new_page(viewport={"width": w, "height": h})
        pg.set_content(pagina(s, w, h), wait_until="networkidle")
        pg.evaluate("document.fonts.ready")
        pg.wait_for_timeout(300)
        pg.screenshot(path=os.path.join(saida, s["arquivo"]))
        pg.close()
        print(os.path.join(saida, s["arquivo"]))
    nav.close()
