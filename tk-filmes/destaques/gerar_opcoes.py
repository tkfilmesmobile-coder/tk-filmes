"""Capas de destaque da TK: 4 direções x 7 destaques + simulação no perfil (dark)."""
from pathlib import Path
from playwright.sync_api import sync_playwright
AQUI = Path(__file__).parent; OUT = AQUI / "opcoes-2026-12-17"; RAIZ = AQUI.parent.parent
FOTOS = RAIZ / "tk-filmes/fotos"; K = (RAIZ / "_contexto/marca/logo-2.0/icone-k.svg").as_uri()
FONTES = "https://fonts.googleapis.com/css2?family=Instrument+Serif&family=Montserrat:wght@300;400;500&display=swap"
CREME, CARAMELO, MARROM, ESCURO = "#FAF6F3", "#CD9365", "#5A3A2E", "#241915"
D = [  # (rótulo, palavra na capa, ícone, foto)
 ("Feedbacks", "Feedbacks", "aspas", "sofa-sorriso-leve.jpg"),
 ("Estudos", "Estudos", "livro", "detalhe-mao-notebook.jpg"),
 ("Processo", "Processo", "etapas", "acao-notebook-blazer.jpg"),
 ("Clientes", "Clientes", "pessoas", "acao-gravando-celular.jpg"),
 ("Indicações", "Indicações", "brilho", "escritorio-olhar-lado.jpg"),
 ("Renova", "Renova", "ciclo", "acao-dirigindo-mesa.jpg"),
 ("Mitos", "Mitos", "lupa", "escritorio-cabeca-inclinada.jpg"),
]
S = f'fill="none" stroke="{CARAMELO}" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"'
ICONES = {
 "aspas": f'<text x="150" y="440" text-anchor="middle" font-family="Instrument Serif" font-size="420" fill="{CARAMELO}">&#8220;</text>',
 "livro": f'<g {S}><path d="M150 95 C120 75 75 70 40 78 V215 C75 207 120 212 150 232 C180 212 225 207 260 215 V78 C225 70 180 75 150 95Z"/><path d="M150 95 V232"/></g>',
 "balao": f'<g {S}><path d="M60 80 H240 Q255 80 255 95 V185 Q255 200 240 200 H130 L85 238 V200 H60 Q45 200 45 185 V95 Q45 80 60 80Z"/><path d="M95 128 H205 M95 158 H175"/></g>',
 "pessoas": f'<g {S}><circle cx="118" cy="108" r="34"/><path d="M50 232 Q50 160 118 160 Q186 160 186 232"/><circle cx="196" cy="98" r="27"/><path d="M206 145 Q255 152 255 210"/></g>',
 "brilho": f'<g {S}><path d="M150 50 Q160 140 250 150 Q160 160 150 250 Q140 160 50 150 Q140 140 150 50Z"/><path d="M235 60 V100 M215 80 H255"/></g>',
 "ciclo": f'<g {S}><path d="M235 120 A90 90 0 0 0 70 105"/><path d="M70 60 V108 H118"/><path d="M65 180 A90 90 0 0 0 230 195"/><path d="M230 240 V192 H182"/></g>',
 "etapas": f'<g {S}><circle cx="58" cy="150" r="24"/><circle cx="150" cy="150" r="24"/><circle cx="242" cy="150" r="24"/><path d="M82 150 H126 M174 150 H218"/><circle cx="242" cy="150" r="9" fill="{CARAMELO}"/></g>',
 "lupa": f'<g {S}><circle cx="132" cy="132" r="72"/><path d="M184 184 L250 250"/><path d="M98 112 Q108 92 132 88"/></g>',
 "balanca": f'<g {S}><path d="M150 55 V240 M100 240 H200 M60 90 H240"/><path d="M60 90 L28 170 H92 Z"/><path d="M240 90 L208 170 H272 Z"/><circle cx="150" cy="55" r="9"/></g>',
}
BASE = ("<!doctype html><html><head><meta charset='utf-8'><link href='" + FONTES + "' rel='stylesheet'><style>"
 "*{margin:0;box-sizing:border-box}body{width:1080px;height:1920px;overflow:hidden;font-family:Montserrat}"
 ".c{position:absolute;left:0;top:0;width:1080px;height:1920px;display:flex;align-items:center;justify-content:center}"
 ".sf{font-family:'Instrument Serif';font-weight:400;font-style:normal;letter-spacing:-.01em}"
 ".ring{position:absolute;left:50px;top:470px;width:980px;height:980px;border-radius:50%}"
 "</style></head><body>")

def capa(direcao, i, rotulo, palavra, icone, foto):
    n = f"{i+1:02d}"
    if direcao == "a":   # editorial creme: K pequeno + palavra em serifa
        tam = 240 if len(palavra) <= 9 else (178 if len(palavra) <= 11 else 150)
        corpo = (f"<div class='c' style='background:{CREME}'><div class='ring' style='border:3px solid {CARAMELO};inset:auto'></div>"
          f"<div style='text-align:center;color:{MARROM}'><img src='{K}' style='width:120px;margin-bottom:30px'>"
          f"<div class='sf' style='font-size:{tam}px;line-height:1'>{palavra}</div>"
          f"<div style='width:110px;height:3px;background:{CARAMELO};margin:44px auto 0'></div></div></div>")
    elif direcao == "b": # numerado: marrom, numeral caramelo grande
        corpo = (f"<div class='c' style='background:{MARROM}'><div class='ring' style='border:2px solid {CARAMELO}99'></div>"
          f"<div class='ring' style='left:110px;top:530px;width:860px;height:860px;border:1px solid {CARAMELO}55'></div>"
          f"<div style='text-align:center'><div class='sf' style='font-size:600px;line-height:.85;padding-top:40px;color:{CARAMELO}'>{n}</div>"
          f"</div></div>")
    elif direcao == "c": # ícone de linha caramelo sobre quase preto
        corpo = (f"<div class='c' style='background:radial-gradient(circle at 50% 46%,#3a2820 0,{ESCURO} 55%)'>"
          f"<div class='ring' style='border:2px solid {CARAMELO}aa'></div>"
          f"<svg viewBox='0 0 300 300' width='620' height='620'>{ICONES[icone]}</svg></div>")
    else:                # foto em tom de marrom + palavra em serifa creme
        f = (FOTOS / foto).as_uri()
        tam = 230 if len(palavra) <= 9 else (172 if len(palavra) <= 11 else 146)
        corpo = (f"<div class='c' style='background:url({f}) center/cover;filter:grayscale(1) contrast(1.05) brightness(.9)'></div>"
          f"<div class='c' style='background:{MARROM};mix-blend-mode:multiply;opacity:.88'></div>"
          f"<div class='c' style='background:radial-gradient(circle,#00000040 0,#00000088 70%)'></div>"
          f"<div class='c'><div class='ring' style='border:2px solid {CREME}88'></div>"
          f"<div class='sf' style='font-size:{tam}px;color:{CREME};text-align:center;line-height:1'>{palavra}</div></div>")
    return BASE + corpo + "</body></html>"


def icone(nome, cor, larg):
    return ICONES[nome].replace(CARAMELO, cor).replace('stroke-width="7"', f'stroke-width="{larg}"')

def foto_fundo(foto, filtro, cor, opac, modo="multiply"):
    f = (FOTOS / foto).as_uri()
    return (f"<div class='c' style='background:url({f}) center/cover;filter:{filtro}'></div>"
            f"<div class='c' style='background:{cor};mix-blend-mode:{modo};opacity:{opac}'></div>")

def capa_mista(direcao, icone_nome, foto):
    svg = lambda cor, larg, t=600: f"<svg viewBox='0 0 300 300' width='{t}' height='{t}' style='filter:drop-shadow(0 0 30px #0009)'>{icone(icone_nome, cor, larg)}</svg>"
    if direcao == "e":   # foto escura em marrom + ícone caramelo + aro caramelo
        corpo = (foto_fundo(foto, "grayscale(1) contrast(1.15) brightness(.75)", ESCURO, .7)
          + "<div class='c' style='background:radial-gradient(circle,#241915cc 0,#24191566 45%,#24191599 70%)'></div>"
          + f"<div class='c'><div class='ring' style='border:5px solid {CARAMELO}'></div>{svg(CARAMELO, 9)}</div>")
    elif direcao == "f": # foto P&B com contraste + ícone creme
        corpo = (foto_fundo(foto, "grayscale(1) contrast(1.3) brightness(.62)", "#000", .0)
          + "<div class='c' style='background:radial-gradient(circle,#000a 0,#0005 50%,#000a 75%)'></div>"
          + f"<div class='c'><div class='ring' style='border:3px solid {CREME}cc'></div>{svg(CREME, 8)}</div>")
    elif direcao == "g": # foto desfocada em caramelo quente + ícone creme
        corpo = (foto_fundo(foto, "grayscale(1) blur(18px) brightness(.95)", CARAMELO, .9)
          + f"<div class='c' style='background:{MARROM};mix-blend-mode:multiply;opacity:.55'></div>"
          + f"<div class='c'><div class='ring' style='border:3px solid {CREME}aa'></div>{svg(CREME, 9)}</div>")
    else:                # h: foto embaixo dissolvendo no escuro + ícone caramelo no alto
        corpo = (foto_fundo(foto, "grayscale(1) contrast(1.1) brightness(.85)", MARROM, .75)
          + f"<div class='c' style='background:linear-gradient(180deg,{ESCURO} 0,{ESCURO} 42%,#24191500 72%)'></div>"
          + f"<div class='c' style='align-items:flex-start;padding-top:560px'><div class='ring' style='border:3px solid {CARAMELO}aa'></div>{svg(CARAMELO, 9, 440)}</div>")
    return BASE + corpo + "</body></html>"

TEX = AQUI / "texturas"
OURO = ("<linearGradient id='ouro' x1='0' y1='0' x2='1' y2='1'>"
        "<stop offset='0' stop-color='#8A5A26'/><stop offset='.28' stop-color='#E9C27C'/>"
        "<stop offset='.5' stop-color='#A8722F'/><stop offset='.72' stop-color='#F4D898'/>"
        "<stop offset='1' stop-color='#8C5A28'/></linearGradient>"
        "<linearGradient id='ouroIc' gradientUnits='userSpaceOnUse' x1='30' y1='40' x2='270' y2='260' href='#ouro'/>")

def capa_madeira(direcao, icone_nome, foto):
    traco = {"i": ("url(#ouro)", 9), "j": ("url(#ouro)", 8), "k": ("url(#ouro)", 10), "l": ("#4A2C18", 9)}[direcao]
    ic = icone(icone_nome, traco[0].replace("#ouro", "#ouroIc"), traco[1])
    aro = {"i": "<circle cx='540' cy='960' r='478' fill='none' stroke='url(#ouro)' stroke-width='22'/>",
           "j": "<circle cx='540' cy='960' r='482' fill='none' stroke='url(#ouro)' stroke-width='14'/>"
                "<circle cx='540' cy='960' r='445' fill='none' stroke='url(#ouro)' stroke-width='4'/>",
           "k": "<circle cx='540' cy='960' r='478' fill='none' stroke='url(#ouro)' stroke-width='22'/>",
           "l": "<circle cx='540' cy='960' r='470' fill='none' stroke='#4A2C18' stroke-width='6' opacity='.7'/>"}[direcao]
    sombra = "drop-shadow(0 6px 10px #0008)" if direcao != "l" else "drop-shadow(0 2px 0 #F6E0B0) drop-shadow(0 -2px 1px #5A3A1A66)"
    camada = (f"<svg class='c' viewBox='0 0 1080 1920' width='1080' height='1920' style='filter:{sombra}'><defs>{OURO}</defs>{aro}"
              f"<g transform='translate(240,660) scale(2)'>{ic}</g></svg>")
    vinheta = "<div class='c' style='background:radial-gradient(circle at 50% 50%,#0000 0,#0000 30%,#0007 62%)'></div>"
    if direcao == "i":   # nogueira + dourado
        fundo = f"<div class='c' style='background:url({(TEX/'madeira-nogueira.jpg').as_uri()})'></div>" + vinheta
    elif direcao == "j": # madeira escura + dourado em aro duplo
        fundo = f"<div class='c' style='background:url({(TEX/'madeira-escura.jpg').as_uri()})'></div>" + vinheta
    elif direcao == "k": # foto em âmbar sobre madeira + dourado
        fundo = (foto_fundo(foto, "grayscale(1) sepia(1) saturate(1.6) hue-rotate(-8deg) contrast(1.1) brightness(.8)", "#6B3F1E", .55)
                 + f"<div class='c' style='background:url({(TEX/'madeira-escura.jpg').as_uri()});mix-blend-mode:multiply;opacity:.55'></div>"
                 + "<div class='c' style='background:radial-gradient(circle,#2a160bcc 0,#2a160b55 50%,#0008 70%)'></div>")
    else:                # l: dourado escovado + ícone marrom gravado
        fundo = (f"<div class='c' style='background:url({(TEX/'dourado-escovado.jpg').as_uri()})'></div>"
                 "<div class='c' style='background:radial-gradient(circle,#0000 40%,#3a20104d 75%)'></div>")
    return BASE + fundo + camada + "</body></html>"

NOMES = {"a": "A · Editorial creme", "b": "B · Numerado em marrom", "c": "C · Ícone de linha (escuro)", "d": "D · Foto em tom de marrom", "e": "E", "f": "F", "g": "G", "h": "H", "i": "I", "j": "J", "k": "K", "l": "L"}
def painel(direcao):
    itens = "".join(f"<div class='it'><div class='ci'><img src='{(OUT/f'{direcao}-{i+1:02d}.png').as_uri()}'></div><span>{r}</span></div>" for i, (r, *_) in enumerate(D))
    return ("<!doctype html><html><head><meta charset='utf-8'><style>*{margin:0;box-sizing:border-box}"
      "body{width:1240px;height:360px;background:#0C1014;font-family:-apple-system,'Segoe UI',Roboto,sans-serif;color:#F5F5F5;padding:40px 50px}"
      "h1{font-size:20px;font-weight:600;margin-bottom:32px;color:#A8A8A8;letter-spacing:.02em}.row{display:flex;gap:34px}"
      ".it{width:132px;text-align:center}.ci{width:132px;height:132px;border-radius:50%;padding:5px;border:1px solid #363636}"
      ".ci img{width:120px;height:120px;border-radius:50%;object-fit:cover;object-position:center}"
      "span{display:block;margin-top:14px;font-size:15px;font-weight:600;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}"
      f"</style></head><body><h1>{NOMES[direcao]}</h1><div class='row'>{itens}</div></body></html>")

TMP = AQUI / "_tmp.html"
def abrir(pg, html):
    TMP.write_text(html, encoding="utf-8"); pg.goto(TMP.as_uri(), wait_until="networkidle"); pg.wait_for_timeout(300)

with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={"width": 1080, "height": 1920})
    import sys
    ops = sys.argv[1] if len(sys.argv) > 1 else "abcdefgh"
    for d in ops:
        for i, item in enumerate(D):
            abrir(pg, capa(d, i, *item) if d in "abcd" else (capa_mista(d, item[2], item[3]) if d in "efgh" else capa_madeira(d, item[2], item[3])))
            pg.screenshot(path=str(OUT / f"{d}-{i+1:02d}.png"))
    pg2 = b.new_page(viewport={"width": 1240, "height": 360})
    for d in ops:
        abrir(pg2, painel(d))
        pg2.screenshot(path=str(OUT / f"simulacao-{d}.png"))
    b.close(); TMP.unlink()
print("ok")
