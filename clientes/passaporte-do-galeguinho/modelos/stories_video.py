"""Stories (1080x1920) de um vídeo do Passaporte do Galeguinho, no visual dos stories de outubro/2026
(faixa "PASSAPORTE DO GALEGUINHO", selo Nº1, chamada em versalete laranja, apoio em Great Vibes, título em Anton
dourado, rodapé "CORRE LÁ NO FEED" ou botão "LINK NA BIO" com contatos). O fundo é um quadro do próprio vídeo, com o
mesmo color grade da edição. O gerador original (_gerador/stories.py) ficou na pasta de produção do outro computador;
este refaz o visual a partir dos PNGs de outubro.
Uso: <python com playwright> stories_video.py <config.json> <pasta_saida>
config: [{"arquivo": "...-story-01.png", "fundo": "quadro.jpg", "chamada": "POST NOVO NO FEED", "apoio": "...",
          "titulo": "...", "rodape": "feed" | "horario", "foco": "50% 40%"}]
"""
import base64
import json
import os
import sys

from playwright.sync_api import sync_playwright

cfg = json.load(open(sys.argv[1], encoding="utf-8"))
saida = sys.argv[2]
os.makedirs(saida, exist_ok=True)

FONTES = ("https://fonts.googleapis.com/css2?family=Anton&family=Great+Vibes"
          "&family=Montserrat:wght@600;700;800&display=block")


def pagina(s):
    fundo = base64.b64encode(open(s["fundo"], "rb").read()).decode()
    if s.get("rodape") == "horario":
        rodape = """
        <a class="botao">LINK NA BIO <span class="seta">&rarr;</span></a>
        <div class="contatos">(82) 99197-9141 <i>&bull;</i> passap10.menudino.com <i>&bull;</i> ter a dom &middot; 18h às 23h</div>"""
    else:
        rodape = """<div class="feed"><span class="fio"></span>CORRE LÁ NO FEED</div>"""
    return f"""<!doctype html><html><head><meta charset="utf-8"><link href="{FONTES}" rel="stylesheet"><style>
    *{{margin:0;padding:0;box-sizing:border-box}}
    body{{width:1080px;height:1920px;overflow:hidden;background:#0E0A05;font-family:Montserrat,sans-serif}}
    .fundo{{position:absolute;inset:0;background:url(data:image/jpeg;base64,{fundo}) center/cover;
      background-position:{s.get("foco", "50% 50%")};filter:contrast(1.09) saturate(1.16) brightness(1.03) sepia(.06)}}
    .sombra{{position:absolute;inset:0;background:linear-gradient(180deg,rgba(14,10,5,.92) 0%,rgba(14,10,5,.78) 22%,
      rgba(14,10,5,.25) 42%,rgba(14,10,5,0) 58%,rgba(14,10,5,0) 78%,rgba(14,10,5,.75) 100%)}}
    .borda{{position:absolute;left:0;top:0;bottom:0;width:10px;background:#F5820A}}
    .borda2{{position:absolute;left:0;right:0;bottom:0;height:6px;background:#FFB01F}}
    .marca{{position:absolute;left:80px;top:118px;font-weight:800;font-size:27px;letter-spacing:3.5px;color:#FFF6E9}}
    .marca b{{color:#FFB01F}}
    .selo{{position:absolute;right:76px;top:106px;width:126px;height:126px;border-radius:50%;border:5px solid #FFB01F;
      background:rgba(14,10,5,.85);display:flex;flex-direction:column;align-items:center;justify-content:center}}
    .selo .n{{font-family:Anton;font-size:44px;color:#FFB01F;line-height:1}} .selo .n sup{{font-size:24px}}
    .selo .t{{font-weight:800;font-size:11px;color:#FFF6E9;text-align:center;line-height:1.2;margin-top:4px}}
    .chamada{{position:absolute;left:80px;top:300px;font-weight:700;font-size:25px;letter-spacing:7px;color:#F5820A}}
    .apoio{{position:absolute;left:80px;top:328px;font-family:'Great Vibes';font-size:80px;color:#FFF6E9;
      text-shadow:0 4px 18px rgba(0,0,0,.5)}}
    .titulo{{position:absolute;left:78px;right:70px;top:420px;font-family:Anton;font-size:{s.get("tamanho", 92)}px;
      line-height:1.02;color:#FFB01F;text-transform:uppercase;text-shadow:0 6px 24px rgba(0,0,0,.45)}}
    .feed{{position:absolute;left:0;right:0;bottom:118px;text-align:center;font-weight:700;font-size:24px;
      letter-spacing:5px;color:#FFB01F}}
    .fio{{display:block;width:2px;height:62px;background:#F5820A;margin:0 auto 22px}}
    .botao{{position:absolute;left:80px;top:{s.get("topo_botao", 640)}px;background:#F5820A;color:#0E0A05;font-weight:800;
      font-size:26px;padding:20px 30px;border-radius:12px;display:flex;align-items:center;gap:16px}}
    .seta{{width:32px;height:32px;border-radius:50%;background:#0E0A05;color:#F5820A;display:inline-flex;
      align-items:center;justify-content:center;font-size:20px}}
    .contatos{{position:absolute;left:80px;right:40px;bottom:118px;font-weight:600;font-size:23px;color:#FFF6E9;
      opacity:.92;white-space:nowrap}} .contatos i{{color:#F5820A;font-style:normal;margin:0 12px}}
    </style></head><body>
    <div class="fundo"></div><div class="sombra"></div><div class="borda"></div><div class="borda2"></div>
    <div class="marca">PASSAPORTE DO <b>GALEGUINHO</b></div>
    <div class="selo"><div class="n">N<sup>o</sup>1</div><div class="t">O MELHOR<br>DA CIDADE</div></div>
    <div class="chamada">{s["chamada"]}</div>
    <div class="apoio">{s["apoio"]}</div>
    <div class="titulo">{s["titulo"]}</div>
    {rodape}
    </body></html>"""


with sync_playwright() as p:
    nav = p.chromium.launch()
    pg = nav.new_page(viewport={"width": 1080, "height": 1920})
    for s in cfg:
        pg.set_content(pagina(s), wait_until="networkidle")
        pg.evaluate("document.fonts.ready")
        pg.wait_for_timeout(300)
        pg.screenshot(path=os.path.join(saida, s["arquivo"]))
        print(os.path.join(saida, s["arquivo"]))
    nav.close()
