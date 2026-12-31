"""Aviso de recesso de fim de ano (Talyta, 17/12/2026): Maceió fechado de 21/12 a 09/01, volta 10/01; União dos Palmares
atende normalmente; QR Code pro WhatsApp do escritório. Estética do aviso "calendario" (off-white, Inter, cartões brancos,
faixa preta) + toque natalino discreto (enfeites em traço champanhe). Gera post.jpg (1080x1350) e story.jpg (1080x1920)."""
import pathlib, io, base64, segno
from playwright.sync_api import sync_playwright
from PIL import Image

A = pathlib.Path(__file__).resolve().parent
M = (A.parent.parent / "marca").as_uri()
FONE, WA = "(82) 9 9374-7861", "https://wa.me/5582993747861"
b = io.BytesIO(); segno.make(WA, error="m").save(b, kind="png", scale=12, border=0, dark="#141414", light="#ffffff")
QR = "data:image/png;base64," + base64.b64encode(b.getvalue()).decode()
F = '<link href="https://fonts.googleapis.com/css2?family=Inter:wght@200;300;400;500;600;700;800;900&display=swap" rel="stylesheet">'

def enfeite(x, comp, r, cor):  # fio pendurado + bola em traço + brilho
    return (f'<line x1="{x}" y1="0" x2="{x}" y2="{comp}" stroke="{cor}" stroke-width="2"/>'
            f'<rect x="{x-7}" y="{comp-2}" width="14" height="10" rx="2" fill="none" stroke="{cor}" stroke-width="2"/>'
            f'<circle cx="{x}" cy="{comp+8+r}" r="{r}" fill="none" stroke="{cor}" stroke-width="2.4"/>'
            f'<path d="M{x-r*.55} {comp+8+r*.6} q{r*.55} {r*.35} {r*1.1} 0" fill="none" stroke="{cor}" stroke-width="1.6"/>')

def estrela(x, y, s, cor):
    return f'<path d="M{x} {y-s} L{x+s*.22} {y-s*.22} L{x+s} {y} L{x+s*.22} {y+s*.22} L{x} {y+s} L{x-s*.22} {y+s*.22} L{x-s} {y} L{x-s*.22} {y-s*.22}Z" fill="{cor}"/>'

def html(story):
    H = 1920 if story else 1350; t = 230 if story else 64; rb = 250 if story else 56
    y0 = 470 if story else 262
    svg = (f'<svg width="560" height="{t+330}" viewBox="0 0 560 {t+330}" style="position:absolute;right:0;top:0">'
           + enfeite(160, t + 70, 30, "#b49b7c") + enfeite(300, t + (150 if story else 100), 40, "#8c7b6b") + enfeite(430, t + 40, 24, "#c8b08f")
           + estrela(225, t + 60, 12, "#c8b08f") + estrela(365, t + 105, 8, "#b49b7c") + estrela(500, t + 150, 10, "#c8b08f")
           + estrela(90, t + 30, 7, "#b49b7c") + '</svg>')
    css = f"""*{{margin:0;padding:0;box-sizing:border-box}}body{{width:1080px;height:{H}px;overflow:hidden;font-family:Inter,sans-serif;background:#ecebe9;color:#141414;position:relative}}
.fil{{position:absolute;left:72px;right:72px;height:1px;background:rgba(20,20,20,.2)}}
.k{{font-size:22px;letter-spacing:.32em;font-weight:700;color:#8c7b6b}}h1{{font-size:{92 if story else 84}px;line-height:1.0;letter-spacing:-.05em;font-weight:200}}h1 b{{font-weight:800}}
.cards{{display:flex;gap:24px;margin-top:{48 if story else 30}px}}
.card{{flex:1;border-radius:28px;padding:32px 32px 30px;position:relative;overflow:hidden;box-shadow:0 24px 50px rgba(0,0,0,.08)}}
.w{{background:#fff}}.w .x{{position:absolute;inset:0;background:repeating-linear-gradient(135deg,transparent 0 22px,rgba(20,20,20,.035) 22px 24px)}}
.p{{background:#141414;color:#fff}}
.cid{{position:relative;font-size:18px;letter-spacing:.26em;font-weight:700;color:#8c7b6b}}.p .cid{{color:#e6d3b8}}
.tag{{position:relative;display:inline-block;margin-bottom:16px;font-size:17px;letter-spacing:.18em;font-weight:700;padding:8px 14px;border-radius:999px}}
.w .tag{{background:#141414;color:#fff}}.p .tag{{background:#e6d3b8;color:#141414}}
.big{{position:relative;margin-top:{34 if story else 26}px;font-size:{64 if story else 58}px;line-height:1.02;letter-spacing:-.045em;font-weight:800}}
.big span{{font-weight:200}}
.txt{{position:relative;margin-top:{22 if story else 18}px;font-size:{26 if story else 24}px;line-height:1.45;font-weight:300;color:#3a3734}}.p .txt{{color:rgba(255,255,255,.82)}}.txt b{{font-weight:600}}
.ret{{display:flex;align-items:center;gap:34px;background:#fff;border-radius:28px;padding:26px 30px;margin-top:{48 if story else 36}px;box-shadow:0 24px 50px rgba(0,0,0,.08)}}
.ret img{{width:{230 if story else 190}px;height:{230 if story else 190}px;image-rendering:pixelated}}
.dt{{display:flex;align-items:flex-end;gap:{30 if story else 34}px;margin-top:{56 if story else 40}px;padding-top:{40 if story else 30}px;border-top:1px solid rgba(20,20,20,.2)}}
.dk{{font-size:19px;letter-spacing:.3em;font-weight:700;color:#8c7b6b}}.dn{{font-size:{166 if story else 160}px;font-weight:900;letter-spacing:-.07em;line-height:.85;margin-top:10px}}.dn span{{font-weight:200;color:#8c7b6b}}
.ar{{font-size:{110 if story else 92}px;font-weight:200;color:#b49b7c;line-height:1;padding-bottom:{30 if story else 24}px}}
.tx{{margin-top:{44 if story else 32}px;font-size:{36 if story else 32}px;line-height:1.45;font-weight:300;color:#3a3734}}.tx b{{font-weight:700;color:#141414}}
.rod{{position:absolute;left:72px;right:72px;bottom:{rb}px;display:flex;justify-content:space-between;font-size:18px;letter-spacing:.24em;font-weight:600;color:#8c7b6b}}"""
    corpo = f"""{svg}<img src="{M}/logo-escuro-recortado.png" style="position:absolute;left:72px;top:{t}px;width:116px">
<div class="fil" style="top:{t+120}px;right:620px"></div>
<div style="position:absolute;left:72px;right:72px;top:{y0}px">
<div class="k">AVISO DE FUNCIONAMENTO · FIM DE ANO</div>
<h1 style="margin-top:20px">Boas festas!<br><b>Recesso em Maceió.</b></h1>
<div class="dt"><div><div class="dk">SAÍDA</div><div class="dn">21<span>/12</span></div></div><div class="ar">→</div><div><div class="dk">RETORNO</div><div class="dn">10<span>/01</span></div></div></div>
<p class="tx">O escritório de <b>Maceió</b> estará em recesso a partir de <b style="white-space:nowrap">21 de dezembro</b> e volta a funcionar em <b style="white-space:nowrap">10 de janeiro</b>. Em <b style="white-space:nowrap">União dos Palmares</b>, o atendimento segue normalmente.</p>
<div class="ret"><img src="{QR}"><div>
 <div class="k" style="font-size:19px">FALE COM A GENTE</div>
 <div style="margin-top:12px;font-size:{40 if story else 36}px;line-height:1.15;letter-spacing:-.03em;font-weight:300">Aponte a câmera e chame<br>no <b style="font-weight:800">WhatsApp</b></div>
 <div style="margin-top:14px;font-size:26px;font-weight:600;color:#8c7b6b;letter-spacing:.02em">{FONE}</div></div></div>
</div>
<div class="fil" style="bottom:{rb+40}px"></div><div class="rod"><span>BOAS FESTAS E UM FELIZ 2027</span><span>ALAGOAS</span></div>"""
    return css, corpo

with sync_playwright() as p:
    br = p.chromium.launch()
    for nome, story in (("post", False), ("story", True)):
        css, corpo = html(story); h = A / f"_{nome}.html"
        h.write_text(f'<!doctype html><html><head><meta charset="utf-8">{F}<style>{css}</style></head><body>{corpo}</body></html>', encoding="utf-8")
        pg = br.new_page(viewport={"width": 1080, "height": 1920 if story else 1350}); pg.goto(h.as_uri())
        pg.wait_for_load_state("networkidle"); pg.evaluate("document.fonts.ready"); pg.wait_for_timeout(200)
        fim = pg.evaluate("Math.max(...[...document.querySelectorAll('.ret')].map(e=>e.getBoundingClientRect().bottom))")
        print(nome, "fim do conteúdo", round(fim), "rodapé", (1920 if story else 1350) - (250 if story else 56) - 40)
        pg.screenshot(path=str(A / f"{nome}.png")); pg.close(); h.unlink()
        Image.open(A / f"{nome}.png").convert("RGB").save(A / f"{nome}.jpg", quality=94); (A / f"{nome}.png").unlink()
    br.close()
