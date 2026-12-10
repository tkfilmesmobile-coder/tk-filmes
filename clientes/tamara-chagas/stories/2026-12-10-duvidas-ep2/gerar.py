"""Stories sobre o episódio 2 de "Direito na Vida Real" (salário-maternidade), 10/12/2026. Pedido da Talyta: estilo caixinha de
perguntas, mas SEM a caixinha: a dúvida vira título grande e a resposta vem embaixo. Mesma estética da sequência de 01/12
(fundo escuro, mármore da recepção, Urbanist, resposta em destaque, frase em champanhe, fonte no rodapé).
Regras: só informação geral (OAB: sem promessa, sem convite pra contratar, sem caso concreto). Fontes lidas: Lei 8.213/1991
(arts. 15, 59, 71, 71-A, 71-C), Decreto 3.048/1999 (art. 97) e gov.br (serviço de salário-maternidade, 19/08/2026)."""
import pathlib
from playwright.sync_api import sync_playwright
from PIL import Image

AQUI = pathlib.Path(__file__).resolve().parent
FOTOS = (AQUI.parent.parent / "marca" / "fotos" / "b-roll").as_uri()
PRETO, MARM = ("", "0 0", "cover"), ("equipe-08-recepcao-logo.jpg", "100% 0%", "460% auto")

S = [  # (id, kicker, dúvida, resposta curta, destaque?, fundo, parágrafos, frase, fonte)
 ("01-chamada", "DIREITO NA VIDA REAL · EP. 2", "A Bárbara só soube do <b>salário-maternidade</b> porque uma amiga contou.", "", 0, MARM,
  ["Muita mãe passa pela gestação sem saber do que pode ter direito.", "Separamos as dúvidas mais comuns sobre o tema ↓"],
  "Informação também é cuidado.", "Episódio 2 de Direito na Vida Real, no feed"),
 ("02-quem", "DÚVIDA", "Quem pode receber o salário-maternidade?", "Quem é segurado do INSS.", 1, PRETO,
  ["Ele é pago a quem se afasta do trabalho por:|✓ nascimento de filho|✓ adoção ou guarda judicial para adoção",
   "⚠️ Também é preciso cumprir os demais requisitos."], "O benefício é da maternidade, não só do parto.", "Lei nº 8.213/1991, arts. 71 e 71-A"),
 ("03-antes", "DÚVIDA", "Só dá pra receber depois que o bebê nasce?", "Não!", 0, MARM,
  ["O salário-maternidade pode começar <b>até 28 dias antes do parto</b>.", "✓ Ou na data do parto"],
  "Dá pra se afastar antes do bebê chegar.", "Lei nº 8.213/1991, art. 71"),
 ("04-quanto-tempo", "DÚVIDA", "Por quanto tempo é pago?", "Em regra, 120 dias.", 1, PRETO,
  ["Se a mãe ou o bebê ficar internado por mais de 2 semanas, por complicações do parto, o benefício é devido:",
   "✓ durante a internação|✓ e por mais 120 dias depois da alta"], "A lei protege também os casos mais difíceis.", "Lei nº 8.213/1991, art. 71, § 3º"),
 ("05-desempregada", "DÚVIDA", "Estou desempregada. Ainda posso ter direito?", "Pode, sim.", 0, MARM,
  ["Quem para de contribuir mantém a proteção por um tempo: é o <b>período de graça</b>.",
   "✓ Em regra, até 12 meses depois que as contribuições param|✓ O prazo pode ser maior em alguns casos"],
  "Parar de trabalhar nem sempre encerra a proteção.", "Lei nº 8.213/1991, art. 15 · Decreto nº 3.048/1999, art. 97"),
 ("06-risco", "DÚVIDA", "E se a gravidez for de risco e eu precisar me afastar antes?", "Depende do caso.", 1, PRETO,
  ["Se houver <b>incapacidade para o trabalho</b> por mais de 15 dias, comprovada por documentos médicos, pode haver direito ao <b>auxílio por incapacidade temporária</b>.",
   "⚠️ São benefícios diferentes, com regras próprias."], "Cada fase da gestação tem a sua proteção.", "Lei nº 8.213/1991, art. 59"),
 ("07-trabalhar", "DÚVIDA", "Posso continuar trabalhando enquanto recebo?", "Não.", 0, MARM,
  ["O recebimento depende do <b>afastamento</b> do trabalho ou da atividade.", "✓ Sem o afastamento, o benefício pode ser suspenso"],
  "Esse tempo é pra cuidar.", "Lei nº 8.213/1991, art. 71-C"),
 ("08-prazo", "DÚVIDA", "O bebê já nasceu faz tempo. Ainda dá pra pedir?", "Pode dar.", 1, PRETO,
  ["Segundo o INSS, o pedido pode ser feito em <b>até 5 anos</b> depois do nascimento ou da adoção.",
   "⚠️ Estar no prazo não garante o benefício: os requisitos continuam valendo."], "Prazo e requisito são coisas diferentes.",
  "gov.br, Solicitar salário-maternidade urbano (19/08/2026)"),
 ("09-final", "DIREITO NA VIDA REAL", "Conhecer o direito é o <b>primeiro passo</b>.", "", 0, MARM,
  ["Assista ao episódio 2 completo, com a história da Bárbara, no nosso feed."], "Compartilhe com uma mãe que precisa saber disso.", "Episódio 2 de Direito na Vida Real, no feed"),
]
CSS = """*{margin:0;padding:0;box-sizing:border-box}body{width:1080px;height:1920px;overflow:hidden;background:#0b0b0b;color:#fff;font-family:Urbanist,sans-serif;font-variant-numeric:lining-nums}
.bg{position:absolute;inset:0;background-repeat:no-repeat;filter:grayscale(.5) brightness(.75)}.veu{position:absolute;inset:0;background:rgba(8,8,8,.74)}
.c{position:absolute;left:96px;right:96px;top:270px;display:flex;flex-direction:column;align-items:center;text-align:center}
.k{display:flex;align-items:center;gap:16px;font-size:24px;letter-spacing:.32em;font-weight:600;color:#E6D3B8}.k i{width:46px;height:2px;background:#E6D3B8}
.q{margin-top:34px;font-size:68px;line-height:1.12;font-weight:600;letter-spacing:-.015em;text-wrap:balance}.q b{color:#E6D3B8;font-weight:700}
h1{margin-top:44px;font-weight:300;font-size:66px;line-height:1.08}h1.fx{background:#fff;color:#0b0b0b;font-family:Anton,sans-serif;font-weight:400;font-size:64px;line-height:1.15;padding:12px 30px 16px}
.r{margin-top:40px;font-size:40px;line-height:1.33;font-weight:400}.r p+p{margin-top:30px}.r b{font-weight:700}.r p{text-wrap:balance}.o{font-family:Inter,Arial,sans-serif}
.l{position:absolute;left:84px;right:84px;top:1506px;text-align:center;font-size:37px;line-height:1.2;font-weight:600;color:#E6D3B8}
.f{position:absolute;left:84px;right:84px;bottom:250px;text-align:center;font-size:24px;line-height:1.45;color:rgba(255,255,255,.7)}"""
LINK = '<link href="https://fonts.googleapis.com/css2?family=Anton&family=Inter:wght@400;600&family=Urbanist:wght@300;400;500;600;700&display=swap" rel="stylesheet">'

with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={"width": 1080, "height": 1920})
    for id_, kick, q, resp, fx, (foto, pos, tam), ps, frase, fonte in S:
        corpo = "".join("<p>" + x.replace("|", "<br>") + "</p>" for x in ps)
        bg = f'<div class="bg" style="background-image:url(\'{FOTOS}/{foto}\');background-position:{pos};background-size:{tam}"></div>' if foto else ""
        h1 = f'<h1 class="{"fx" if fx else ""}">{resp}</h1>' if resp else ""
        html = (f'<!doctype html><html><head><meta charset="utf-8">{LINK}<style>{CSS}</style></head><body>{bg}<div class="veu"></div>'
                f'<div class="c"><div class="k"><i></i>{kick}<i></i></div><div class="q">{q}</div>{h1}<div class="r">{corpo}</div></div>'
                f'<div class="l">{frase}</div><div class="f">{fonte}<br>Conteúdo informativo, cada caso é único</div></body></html>').replace("º", "<span class=o>º</span>")
        h = AQUI / f"{id_}.html"; h.write_text(html, encoding="utf-8")
        pg.goto(h.as_uri()); pg.wait_for_load_state("networkidle"); pg.evaluate("document.fonts.ready"); pg.wait_for_timeout(250)
        fim = pg.evaluate("document.querySelector('.r').getBoundingClientRect().bottom"); lim = pg.evaluate("document.querySelector('.l').getBoundingClientRect().top")
        print(id_, round(fim), round(lim), "ESTOUROU" if fim > lim - 20 else "ok")
        png = AQUI / f"{id_}.png"; pg.screenshot(path=str(png)); Image.open(png).convert("RGB").save(AQUI / f"{id_}.jpg", quality=94); png.unlink(); h.unlink()
    b.close()
m = Image.new("RGB", (2250, 1600))
for i, s in enumerate(S):
    m.paste(Image.open(AQUI / f"{s[0]}.jpg").resize((450, 800)), (i % 5 * 450, i // 5 * 800))
m.save(AQUI / "_previa.jpg", quality=88)
