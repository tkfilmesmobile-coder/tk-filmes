"""Carrossel de feed (1080x1350) do Passaporte do Galeguinho a partir de um vídeo: foto real (quadro do bruto, com o
mesmo color grade da edição) e a identidade travada (escuro quente, laranja, dourado, creme; Anton, Great Vibes,
Montserrat e Inter; selo Nº1). Três tipos de página:
  capa  · foto inteira, chamada + apoio manuscrito + título em Anton, "arrasta" no canto
  texto · foto em cima, painel escuro embaixo com título e texto (ou lista)
  fim   · foto escurecida com horário, delivery e contatos
Uso: <python com playwright> carrossel.py <config.json> <pasta_saida>
config: {"id": "...", "paginas": [{"tipo", "foto", "foco", "chamada", "apoio", "titulo", "tamanho", "texto", "lista"}]}
Saída: <id>-slide-01.png, -02... (o publicar-agendado.ps1 publica os slides em ordem)
"""
import base64
import json
import os
import sys

from playwright.sync_api import sync_playwright

cfg = json.load(open(sys.argv[1], encoding="utf-8"))
saida = sys.argv[2]
os.makedirs(saida, exist_ok=True)
FONTES = ("https://fonts.googleapis.com/css2?family=Anton&family=Great+Vibes&family=Inter:wght@500;600;700"
          "&family=Montserrat:wght@700;800&display=block")
GRADE = "contrast(1.09) saturate(1.16) brightness(1.03) sepia(.06)"


def foto(p):
    return "data:image/jpeg;base64," + base64.b64encode(open(p, "rb").read()).decode()


def pagina(p, n, total):
    tipo = p["tipo"]
    css_foto = f"background:url({foto(p['foto'])}) center/cover;background-position:{p.get('foco', '50% 50%')};filter:{GRADE}"
    topo = """<div class="marca">PASSAPORTE DO <b>GALEGUINHO</b></div>
      <div class="selo"><div class="n">N<sup>o</sup>1</div><div class="t">O MELHOR<br>DA CIDADE</div></div>"""
    contador = f'<div class="cont">{n}/{total}</div>'
    if tipo == "capa":
        corpo = f"""<div class="foto" style="{css_foto}"></div><div class="sombra-capa"></div>{topo}
          <div class="bloco-capa">
            <div class="chamada">{p.get("chamada", "")}</div>
            <div class="apoio">{p.get("apoio", "")}</div>
            <div class="titulo" style="font-size:{p.get('tamanho', 120)}px">{p.get("titulo", "")}</div>
          </div>
          {'<div class="arrasta">arrasta &rsaquo;</div>' if n == 1 else contador}"""
    elif tipo == "texto":
        itens = "".join(f"<li>{i}</li>" for i in p.get("lista", []))
        corpo = f"""<div class="foto" style="{css_foto};bottom:520px"></div><div class="sombra-texto"></div>{topo}
          <div class="painel">
            <div class="chamada">{p.get("chamada", "")}</div>
            <div class="titulo" style="font-size:{p.get('tamanho', 84)}px">{p.get("titulo", "")}</div>
            <div class="fio"></div>
            {f'<div class="texto">{p["texto"]}</div>' if p.get("texto") else ""}
            {f'<ul class="lista">{itens}</ul>' if itens else ""}
          </div>{contador}"""
    else:  # fim
        corpo = f"""<div class="foto" style="{css_foto}"></div><div class="sombra-fim"></div>{topo}
          <div class="bloco-fim">
            <div class="chamada">{p.get("chamada", "VEM PROVAR O TEU")}</div>
            <div class="apoio">{p.get("apoio", "de terça a domingo")}</div>
            <div class="titulo" style="font-size:{p.get('tamanho', 132)}px">{p.get("titulo", "18H ÀS 23H")}</div>
            <div class="botao">DELIVERY NO LINK DA BIO <span>&rarr;</span></div>
          </div>
          <div class="contatos">(82) 99197-9141 <i>&bull;</i> passap10.menudino.com <i>&bull;</i> São José da Laje · AL</div>"""
    return f"""<!doctype html><html><head><meta charset="utf-8"><link href="{FONTES}" rel="stylesheet"><style>
    *{{margin:0;padding:0;box-sizing:border-box}}
    body{{width:1080px;height:1350px;overflow:hidden;background:#0E0A05;font-family:Inter,sans-serif;position:relative}}
    .foto{{position:absolute;left:0;right:0;top:0;bottom:0}}
    .sombra-capa{{position:absolute;inset:0;background:linear-gradient(180deg,rgba(14,10,5,.7) 0%,rgba(14,10,5,0) 22%,
      rgba(14,10,5,0) 45%,rgba(14,10,5,.82) 72%,rgba(14,10,5,.96) 100%)}}
    .sombra-texto{{position:absolute;inset:0;background:linear-gradient(180deg,rgba(14,10,5,.7) 0%,rgba(14,10,5,0) 18%,
      rgba(14,10,5,0) 38%,rgba(14,10,5,.97) 61%,#0E0A05 100%)}}
    .sombra-fim{{position:absolute;inset:0;background:linear-gradient(180deg,rgba(14,10,5,.8) 0%,rgba(14,10,5,.55) 40%,
      rgba(14,10,5,.92) 100%)}}
    .marca{{position:absolute;left:72px;top:64px;font-family:Montserrat;font-weight:800;font-size:27px;letter-spacing:3.5px;
      color:#FFF6E9;text-shadow:0 2px 10px rgba(0,0,0,.5)}} .marca b{{color:#FFB01F}}
    .selo{{position:absolute;right:66px;top:50px;width:128px;height:128px;border-radius:50%;border:5px solid #FFD21E;
      background:rgba(14,10,5,.88);display:flex;flex-direction:column;align-items:center;justify-content:center}}
    .selo .n{{font-family:Anton;font-size:44px;color:#FFD21E;line-height:1}} .selo .n sup{{font-size:23px}}
    .selo .t{{font-family:Montserrat;font-weight:800;font-size:11px;color:#FFF6E9;text-align:center;line-height:1.2;margin-top:5px}}
    .chamada{{font-family:Montserrat;font-weight:700;font-size:24px;letter-spacing:6px;color:#F5820A}}
    .apoio{{font-family:'Great Vibes';font-size:76px;color:#FFF6E9;line-height:1.05;margin-top:10px;
      text-shadow:0 4px 18px rgba(0,0,0,.55)}}
    .titulo{{font-family:Anton;line-height:1.02;color:#FFB01F;text-transform:uppercase;margin-top:6px;
      text-shadow:0 6px 24px rgba(0,0,0,.5)}}
    .bloco-capa{{position:absolute;left:72px;right:72px;bottom:120px}}
    .painel{{position:absolute;left:72px;right:72px;bottom:110px}}
    .painel .titulo{{margin-top:12px}}
    .fio{{width:110px;height:4px;background:#F5820A;margin:26px 0 24px}}
    .texto{{font-weight:500;font-size:35px;line-height:1.38;color:#FFF6E9}}
    .texto b{{color:#FFB01F;font-weight:700}}
    .lista{{list-style:none}} .lista li{{font-weight:600;font-size:34px;line-height:1.28;color:#FFF6E9;padding-left:38px;
      position:relative;margin:8px 0}}
    .lista li:before{{content:"";position:absolute;left:0;top:15px;width:16px;height:16px;border-radius:50%;background:#F5820A}}
    .arrasta,.cont{{position:absolute;right:72px;bottom:56px;font-family:Montserrat;font-weight:700;font-size:24px;
      letter-spacing:3px;color:#FFB01F}}
    .cont{{color:rgba(255,246,233,.7)}}
    .bloco-fim{{position:absolute;left:72px;right:72px;top:420px}}
    .botao{{display:inline-flex;align-items:center;gap:16px;margin-top:40px;background:#F5820A;color:#0E0A05;
      font-family:Montserrat;font-weight:800;font-size:28px;padding:22px 32px;border-radius:12px}}
    .botao span{{width:34px;height:34px;border-radius:50%;background:#0E0A05;color:#F5820A;display:inline-flex;
      align-items:center;justify-content:center;font-size:20px}}
    .contatos{{position:absolute;left:72px;right:40px;bottom:60px;font-weight:600;font-size:24px;color:#FFF6E9;opacity:.92}}
    .contatos i{{color:#F5820A;font-style:normal;margin:0 12px}}
    .borda{{position:absolute;left:0;top:0;bottom:0;width:10px;background:#F5820A}}
    .borda2{{position:absolute;left:0;right:0;bottom:0;height:6px;background:#FFB01F}}
    </style></head><body>{corpo}<div class="borda"></div><div class="borda2"></div></body></html>"""


with sync_playwright() as pw:
    nav = pw.chromium.launch()
    pg = nav.new_page(viewport={"width": 1080, "height": 1350})
    for c in cfg:
        total = len(c["paginas"])
        for n, p in enumerate(c["paginas"], 1):
            pg.set_content(pagina(p, n, total), wait_until="networkidle")
            pg.evaluate("document.fonts.ready")
            pg.wait_for_timeout(250)
            arq = os.path.join(saida, f"{c['id']}-slide-{n:02d}.png")
            pg.screenshot(path=arq)
        print(c["id"], total, "slides")
    nav.close()
