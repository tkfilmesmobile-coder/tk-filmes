"""Versão impressa do aviso de recesso (Talyta, 17/12/2026): A4 horizontal (297x210 mm). Mesmo texto, cores e enfeites de arte.py.
Gera aviso-a4.pdf (vetorial, pra imprimir) e aviso-a4.png (300 dpi, 3508x2480)."""
import pathlib, io, base64, segno
from playwright.sync_api import sync_playwright
from arte import M, FONE, WA, F, enfeite, estrela

A = pathlib.Path(__file__).resolve().parent
b = io.BytesIO(); segno.make(WA, error="m").save(b, kind="svg", scale=10, border=0, dark="#141414", light="#ffffff")
QR = "data:image/svg+xml;base64," + base64.b64encode(b.getvalue()).decode()
W, H = 1123, 794  # A4 a 96 dpi
svg = ('<svg width="430" height="230" viewBox="0 0 560 300" style="position:absolute;right:0;top:0">'
       + enfeite(160, 90, 30, "#b49b7c") + enfeite(300, 150, 40, "#8c7b6b") + enfeite(430, 60, 24, "#c8b08f")
       + estrela(225, 80, 12, "#c8b08f") + estrela(365, 125, 8, "#b49b7c") + estrela(500, 170, 10, "#c8b08f") + estrela(90, 50, 7, "#b49b7c") + '</svg>')
css = f"""@page{{size:A4 landscape;margin:0}}*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{width:{W}px;height:{H}px;overflow:hidden;font-family:Inter,sans-serif;background:#ecebe9;color:#141414;position:relative;-webkit-print-color-adjust:exact;print-color-adjust:exact}}
.fil{{position:absolute;height:1px;background:rgba(20,20,20,.2)}}
.k{{font-size:13px;letter-spacing:.32em;font-weight:700;color:#8c7b6b}}
h1{{font-size:58px;line-height:1.0;letter-spacing:-.05em;font-weight:200}}h1 b{{font-weight:800}}
.dt{{display:flex;align-items:flex-end;gap:22px;margin-top:30px;padding-top:22px;border-top:1px solid rgba(20,20,20,.2)}}
.dk{{font-size:12px;letter-spacing:.3em;font-weight:700;color:#8c7b6b}}.dn{{font-size:112px;font-weight:900;letter-spacing:-.07em;line-height:.85;margin-top:8px}}.dn span{{font-weight:200;color:#8c7b6b}}
.ar{{font-size:64px;font-weight:200;color:#b49b7c;line-height:1;padding-bottom:16px}}
.tx{{margin-top:26px;font-size:21px;line-height:1.5;font-weight:300;color:#3a3734}}.tx b{{font-weight:700;color:#141414;white-space:nowrap}}
.qr{{position:absolute;right:56px;top:250px;width:300px;background:#fff;border-radius:22px;padding:30px;box-shadow:0 20px 44px rgba(0,0,0,.08);text-align:center}}
.qr img{{width:240px;height:240px}}
.rod{{position:absolute;left:56px;right:56px;bottom:34px;display:flex;justify-content:space-between;font-size:11px;letter-spacing:.24em;font-weight:600;color:#8c7b6b}}"""
corpo = f"""{svg}<img src="{M}/logo-escuro-recortado.png" style="position:absolute;left:56px;top:44px;width:84px">
<div class="fil" style="left:56px;width:300px;top:134px"></div>
<div style="position:absolute;left:56px;width:640px;top:180px">
<div class="k">AVISO DE FUNCIONAMENTO · FIM DE ANO</div>
<h1 style="margin-top:14px">Boas festas!<br><b>Recesso em Maceió.</b></h1>
<div class="dt"><div><div class="dk">SAÍDA</div><div class="dn">21<span>/12</span></div></div><div class="ar">→</div><div><div class="dk">RETORNO</div><div class="dn">10<span>/01</span></div></div></div>
<p class="tx">O escritório de <b>Maceió</b> estará em recesso a partir de <b>21 de dezembro</b> e volta a funcionar em <b>10 de janeiro</b>. Em <b>União dos Palmares</b>, o atendimento segue normalmente.</p></div>
<div class="qr"><img src="{QR}"><div class="k" style="margin-top:22px;font-size:12px">FALE COM A GENTE</div>
<div style="margin-top:10px;font-size:23px;line-height:1.2;letter-spacing:-.02em;font-weight:300">Aponte a câmera e chame no <b style="font-weight:800">WhatsApp</b></div>
<div style="margin-top:12px;font-size:19px;font-weight:600;color:#8c7b6b">{FONE}</div></div>
<div class="fil" style="left:56px;right:56px;bottom:62px"></div><div class="rod"><span>BOAS FESTAS E UM FELIZ 2027</span><span>TAMARA CHAGAS ADVOCACIA · ALAGOAS</span></div>"""
h = A / "_a4.html"
h.write_text(f'<!doctype html><html><head><meta charset="utf-8">{F}<style>{css}</style></head><body>{corpo}</body></html>', encoding="utf-8")
with sync_playwright() as p:
    br = p.chromium.launch(); pg = br.new_page(viewport={"width": W, "height": H}, device_scale_factor=3508 / W)
    pg.goto(h.as_uri()); pg.wait_for_load_state("networkidle"); pg.evaluate("document.fonts.ready"); pg.wait_for_timeout(300)
    print("fim do texto", round(pg.evaluate("document.querySelector('.tx').getBoundingClientRect().bottom")), "rodapé", H - 62)
    pg.screenshot(path=str(A / "aviso-a4.png"))
    pg.pdf(path=str(A / "aviso-a4.pdf"), width="297mm", height="210mm", print_background=True, page_ranges="1")
    br.close()
h.unlink()
