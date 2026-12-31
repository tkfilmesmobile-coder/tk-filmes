"""15 stories "directs sobre fim de ano e Justiça" (Talyta, 28/12/2026): mesmo visual de 21/12; textos em _dados.py; rostos fictícios (IA).
REGRA: nunca orientar pedido pelo Meu INSS ou 135; sem promessa nem convite."""
import pathlib, base64, io
from playwright.sync_api import sync_playwright
from PIL import Image, ImageFilter

AQUI = pathlib.Path(__file__).resolve().parent
FOTOS = AQUI.parent.parent / "marca" / "fotos" / "b-roll"
PRETO, MARM = 0, 1  # (legado) agora cada story usa uma foto do b-roll de fundo, escurecida (Talyta, 17/12)
def avatar(arq):  # rosto fictício (IA), nítido
    im = Image.open(AQUI / "rostos" / arq).convert("RGB").resize((160, 160), Image.LANCZOS)
    b = io.BytesIO(); im.save(b, "JPEG", quality=90); return "data:image/jpeg;base64," + base64.b64encode(b.getvalue()).decode()

from _dados import AV, BG, S
ICO = ('<svg width="46" height="46" viewBox="0 0 24 24" fill="none" stroke="#111" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">'
       '<path d="M22 16.9v3a2 2 0 0 1-2.2 2 19.8 19.8 0 0 1-8.6-3.1 19.5 19.5 0 0 1-6-6A19.8 19.8 0 0 1 2.1 4.2 2 2 0 0 1 4.1 2h3a2 2 0 0 1 2 1.7c.1.9.4 1.8.7 2.7a2 2 0 0 1-.5 2.1L8 9.8a16 16 0 0 0 6 6l1.3-1.3a2 2 0 0 1 2.1-.4c.9.3 1.8.6 2.7.7a2 2 0 0 1 1.7 2z"/></svg>'
       '<svg width="52" height="52" viewBox="0 0 24 24" fill="none" stroke="#111" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="m22 8-6 4 6 4V8z"/><rect x="2" y="6" width="14" height="12" rx="2"/></svg>')
CSS = """*{margin:0;padding:0;box-sizing:border-box}body{width:1080px;height:1920px;overflow:hidden;background:#0b0b0b;color:#fff;font-family:Urbanist,sans-serif;font-variant-numeric:lining-nums}
.bg{position:absolute;inset:0;background-repeat:no-repeat;background-size:cover;filter:saturate(.75) brightness(.55)}.veu{position:absolute;inset:0;background:rgba(8,8,8,.58)}.r,h1:not(.fx),.l,.f{text-shadow:0 2px 14px rgba(0,0,0,.55)}
.c{position:absolute;left:84px;right:84px;top:230px;display:flex;flex-direction:column;align-items:center;text-align:center}
.dm{width:100%;background:#fff;border-radius:34px;overflow:hidden;color:#111;text-align:left;font-family:-apple-system,'Segoe UI',Roboto,Arial,sans-serif;box-shadow:0 30px 60px rgba(0,0,0,.45)}
.hd{display:flex;align-items:center;gap:22px;padding:26px 30px;border-bottom:1px solid #ececec}
.hd .vt{font-size:54px;line-height:1;font-weight:300;margin-right:4px}.av{border-radius:50%;background-size:cover;flex:none}
.nm{flex:1}.nm i{display:block;height:24px;width:230px;border-radius:12px;background:#d9d9d9}.nm i+i{margin-top:12px;height:18px;width:150px;background:#ececec}
.ic{display:flex;gap:30px}
.bd{padding:30px 30px 32px}.hr{text-align:center;font-size:23px;color:#8e8e8e;font-weight:600;margin-bottom:22px}
.row{display:flex;align-items:flex-end;gap:16px}.msgs{display:flex;flex-direction:column;gap:8px;align-items:flex-start}
.b{background:#efefef;border-radius:40px;padding:22px 30px;font-size:38px;line-height:1.28;max-width:780px}
h1{margin-top:52px;font-weight:300;font-size:80px;line-height:1.08}h1.fx{background:#fff;color:#0b0b0b;font-family:Anton,sans-serif;font-weight:400;font-size:72px;line-height:1.15;padding:14px 34px 18px}
.o{font-family:Inter,Arial,sans-serif}h1,.r p{text-wrap:balance}.r{margin-top:40px;font-size:39px;line-height:1.33;font-weight:400}.r p+p{margin-top:30px}.r b{font-weight:700}
.l{position:absolute;left:84px;right:84px;top:1506px;text-align:center;font-size:37px;line-height:1.2;font-weight:600;color:#E6D3B8}
.f{position:absolute;left:84px;right:84px;bottom:250px;text-align:center;font-size:24px;line-height:1.45;color:rgba(255,255,255,.7)}"""
LINK = '<link href="https://fonts.googleapis.com/css2?family=Anton&family=Inter:wght@400;600&family=Urbanist:wght@300;400;500;600;700&display=swap" rel="stylesheet">'
FUNDO = (FOTOS).as_uri()

with sync_playwright() as p:
    br = p.chromium.launch(); pg = br.new_page(viewport={"width": 1080, "height": 1920})
    for k, item in enumerate(S):
        foto, pos = BG[k % len(BG)]
        if len(item) == 1:  # aniversário: prints dos clientes + agradecimento
            id_, cards, t, fx, ps, frase = item[0]; h = AQUI / f"_{id_}.html"; dm = ""
            for j, msg in enumerate(cards):
                a = avatar(*AV[(k + j * 3) % len(AV)]); bal = "".join(f'<div class="b">{m}</div>' for m in msg.split("|"))
                dm += f'<div class="dm" style="margin-top:{0 if j == 0 else 44}px"><div class="bd"><div class="row"><div class="av" style="width:58px;height:58px;background-image:url({a})"></div><div class="msgs">{bal}</div></div></div></div>'
            h.write_text(f"""<!doctype html><html><head><meta charset="utf-8">{LINK}<style>{CSS}</style></head><body>
<div class="bg" style="background-image:url('{FUNDO}/{foto}');background-position:{pos}"></div><div class="veu"></div>
<div class="c">{dm}<h1 class="{'fx' if fx else ''}">{t}</h1><div class="r">{"".join("<p>" + x + "</p>" for x in ps)}</div></div>
<div class="l">{frase}</div></body></html>""", encoding="utf-8")
            pg.goto(h.as_uri()); pg.wait_for_load_state("networkidle"); pg.evaluate("document.fonts.ready"); pg.wait_for_timeout(250)
            pg.screenshot(path=str(AQUI / "_t.png")); Image.open(AQUI / "_t.png").convert("RGB").save(AQUI / f"{id_}.jpg", quality=94); h.unlink()
            print(id_, "ok"); continue
        id_, msg, hora, t, fx, _f, ps, fonte, frase = item
        a = avatar(AV[k % len(AV)]); corpo = "".join("<p>" + x.replace("|", "<br>") + "</p>" for x in ps)
        bal = "".join(f'<div class="b">{m}</div>' for m in msg.split("|"))
        h = AQUI / f"_{id_}.html"
        h.write_text(f"""<!doctype html><html><head><meta charset="utf-8">{LINK}<style>{CSS}</style></head><body>
<div class="bg" style="background-image:url('{FUNDO}/{foto}');background-position:{pos}"></div><div class="veu"></div>
<div class="c"><div class="dm"><div class="bd"><div class="row"><div class="av" style="width:58px;height:58px;background-image:url({a})"></div><div class="msgs">{bal}</div></div></div></div>
<h1 class="{'fx' if fx else ''}">{t}</h1><div class="r">{corpo}</div></div>
<div class="l">{frase}</div><div class="f">{(fonte + "<br>Conteúdo informativo · cada caso é único") if fonte else ""}</div></body></html>""".replace("º", "<span class=o>º</span>").replace("§", "<span class=o>§</span>"), encoding="utf-8")
        pg.goto(h.as_uri()); pg.wait_for_load_state("networkidle"); pg.evaluate("document.fonts.ready"); pg.wait_for_timeout(250)
        fim = pg.evaluate("document.querySelector('.r').getBoundingClientRect().bottom")
        print(id_, round(fim), "ESTOUROU" if fim > 1486 else "ok")
        pg.screenshot(path=str(AQUI / "_t.png")); Image.open(AQUI / "_t.png").convert("RGB").save(AQUI / f"{id_}.jpg", quality=94)
        h.unlink()
    (AQUI / "_t.png").unlink(); br.close()
fs = sorted(AQUI.glob("[0-9][0-9]*.jpg")); m = Image.new("RGB", (5 * 400, -(-len(fs) // 5) * 711))
for i, f in enumerate(fs): m.paste(Image.open(f).resize((400, 711)), (i % 5 * 400, i // 5 * 711))
m.save(AQUI / "_previa.jpg", quality=88)
