"""Sequência de 10 stories "Faça uma pergunta" (pedido da Talyta, 01/12/2026; estética dos destaques DÚVIDAS: fundo escuro,
caixinha com cabeçalho grafite e corpo branco, resposta em letra fina centralizada). Perguntas em linguagem popular, ILUSTRATIVAS
(não são de seguidores, e o rodapé diz isso). 5 de salário-maternidade + 5 de BPC pessoa com deficiência.
OAB: cartilha "Principais dúvidas sobre publicidade na advocacia" (CFOAB), item 01: caixinha permitida pra conteúdo jurídico, vedada
consultoria gratuita, captação e estímulo ao litígio; CED art. 42, I (não responder consulta com habitualidade): respostas gerais, sem
caso concreto, sem promessa, sem oferta de serviço, sem convite pra chamar o escritório.
Fontes lidas em 01/12/2026: Leis 8.213/1991 e 8.742/1993, Decretos 3.048/1999 e 6.214/2007 (Planalto); serviços gov.br (salário-
maternidade urbano, 19/08/2026; BPC pessoa com deficiência, 12/08/2026). FICOU DE FORA a carência da autônoma, facultativa e rural:
o gov.br ainda diz 10 meses e a IN 188/2025 (ADI 2110 do STF) diz o contrário; só com a Dra. Tamara."""
import pathlib
from playwright.sync_api import sync_playwright
from PIL import Image

AQUI = pathlib.Path(__file__).resolve().parent
FOTOS = (AQUI.parent.parent / "marca" / "fotos" / "b-roll").as_uri()
# fundos do próprio escritório, sem documento, tela nem rosto (recorte)
PRETO, MARM = ("", "0 0", "cover"), ("equipe-08-recepcao-logo.jpg", "100% 0%", "460% auto")

S = [
 ("01-desempregada", "tô desempregada, inda posso recebê o salário maternidade?", "Depende da situação.", 1, MARM,
  ["Quem para de contribuir não perde a proteção na mesma hora. Existe o chamado <b>período de graça</b>, e nele a segurada desempregada pode ter direito.",
   "Em regra, esse prazo é:|✓ até 12 meses depois que as contribuições param|✓ até 24 meses, com mais de 120 contribuições sem perder a qualidade de segurada|✓ mais 12 meses, se o desemprego for comprovado|✓ até 6 meses, para quem contribui como facultativa",
   "⚠️ Também é preciso cumprir os demais requisitos."], "Lei nº 8.213/1991, art. 15 · Decreto nº 3.048/1999, art. 97"),
 ("02-adocao", "quem adota tbm recebe ou é só quem pariu mermo?", "Quem adota também<br>pode receber.", 0, PRETO,
  ["O salário-maternidade vale para o <b>segurado ou a segurada</b> do INSS que adotar ou obtiver guarda judicial para fins de adoção de criança.",
   "✓ O período é de 120 dias|✓ O pagamento é feito direto pela Previdência Social",
   "⚠️ Em regra, só uma pessoa recebe pelo mesmo processo de adoção ou guarda, ainda que seja um casal."], "Lei nº 8.213/1991, art. 71-A"),
 ("03-internado", "o neném ficou internado um tempão, esses dia conta?", "Em alguns casos,<br>o prazo aumenta.", 0, MARM,
  ["Desde 2025, a lei trata da <b>internação da mãe ou do recém-nascido</b>, por complicações do parto, que passe de 2 semanas.",
   "Nessa situação, o benefício é devido:|✓ durante a internação|✓ e por mais 120 dias depois da alta",
   "⚠️ Desconta-se o tempo que já foi recebido antes do parto."], "Lei nº 8.213/1991, art. 71, § 3º (Lei nº 15.222/2025)"),
 ("04-prazo", "meu fi já vai fazê 2 ano, perdi o prazo de pedi?", "Nem sempre.", 1, PRETO,
  ["Segundo o INSS, o pedido do salário-maternidade pode ser feito em <b>até 5 anos</b> depois do nascimento, da adoção ou do aborto não criminoso.",
   "⚠️ Estar no prazo não garante o benefício: também é preciso cumprir os requisitos."], "gov.br, Solicitar salário-maternidade urbano (19/08/2026)"),
 ("05-trabalhar", "posso recebê o salário maternidade e continuá trabalhano?", "Não!", 0, MARM,
  ["Para receber, a pessoa precisa se <b>afastar do trabalho</b> ou da atividade que exerce.",
   "✓ É uma condição da lei|✓ Sem o afastamento, o benefício pode ser suspenso",
   "Em regra, a duração é de 120 dias."], "Lei nº 8.213/1991, arts. 71 e 71-C"),
 ("06-nunca-contribuiu", "nunca contribuí com o INSS, meu fi que tem deficiência pode recebê o LOAS?", "Não precisa ter<br>contribuído.", 0, PRETO,
  ["O BPC/LOAS é um benefício <b>assistencial</b>, de um salário mínimo por mês. Crianças e adolescentes com deficiência também podem ter direito.",
   "Entre os requisitos:|✓ deficiência com impedimento de longo prazo|✓ em regra, renda por pessoa da família de até ¼ do salário mínimo|✓ CPF e CadÚnico",
   "⚠️ O direito depende da análise de cada caso."], "Lei nº 8.742/1993, art. 20 · Decreto nº 6.214/2007, art. 4º"),
 ("07-laudo", "tenho o laudo do médico, já é certeza que sai o BPC?", "Só o laudo não garante.", 1, MARM,
  ["Além dos documentos, existe uma avaliação em <b>duas partes</b>:",
   "✓ avaliação médica|✓ avaliação social",
   "O que se verifica é o impedimento de longo prazo (pelo menos 2 anos) e as barreiras que a pessoa enfrenta no dia a dia.",
   "⚠️ Também contam a renda da família, o CadÚnico e o registro biométrico."], "Lei nº 8.742/1993, art. 20, §§ 2º, 3º, 6º, 10, 12 e 12-A"),
 ("08-dois-na-casa", "na merma casa pode tê duas pessoa recebeno BPC?", "É possível.", 0, PRETO,
  ["A lei permite o BPC a <b>mais de uma pessoa da mesma família</b>, enquanto os requisitos forem cumpridos.",
   "✓ O BPC, ou o benefício previdenciário de até um salário mínimo, pago a pessoa com deficiência ou a idoso acima de 65 anos, não entra na conta da renda quando outra pessoa idosa ou com deficiência da família pede o BPC",
   "⚠️ As demais rendas da casa continuam sendo analisadas."], "Lei nº 8.742/1993, art. 20, §§ 14 e 15"),
 ("09-emprego", "se a pessoa arrumá um emprego perde o BPC pra sempre?", "Não é bem assim.", 1, MARM,
  ["Em regra, quando a pessoa com deficiência começa a exercer atividade remunerada, inclusive como MEI, o BPC é <b>suspenso</b>.",
   "✓ Se o trabalho acabar, pode ser pedida a continuidade do benefício, conforme as regras da lei|✓ Quem tem deficiência moderada ou grave e ganha até 2 salários mínimos pode ter direito ao <b>auxílio-inclusão</b>, se cumprir os demais requisitos"], "Lei nº 8.742/1993, arts. 21-A e 26-A"),
 ("10-decimo-terceiro", "quem recebe LOAS tem dereito ao 13º?", "Não!", 0, PRETO,
  ["O BPC/LOAS é um benefício assistencial. Ele <b>não dá direito ao 13º salário</b> e não deixa pensão por morte.",
   "✓ Por outro lado, não é preciso ter contribuído com o INSS para receber",
   "⚠️ Desconfie de quem cobra para “liberar o 13º do BPC”."], "Decreto nº 6.214/2007, arts. 22 e 23 · gov.br (12/08/2026)"),
]
LEG = {  # frase de cada story, na arte (Talyta, 01/12/2026: "adicione uma legenda que faça sentido em cada um")
 "01": "Parar de contribuir nem sempre encerra a proteção.",
 "02": "Quem chega por adoção também precisa de cuidado.",
 "03": "Mãe ou bebê internado: existe regra própria.",
 "04": "Prazo e requisito são coisas diferentes.",
 "05": "Esse tempo é pra cuidar da criança.",
 "06": "Assistência social não é aposentadoria.",
 "07": "A deficiência é avaliada além do papel.",
 "08": "Cada pedido é analisado com a renda da casa.",
 "09": "Suspender não é o mesmo que perder pra sempre.",
 "10": "Informação também protege de golpe.",
}
CSS = """*{margin:0;padding:0;box-sizing:border-box}body{width:1080px;height:1920px;overflow:hidden;background:#0b0b0b;color:#fff;font-family:Urbanist,sans-serif;font-variant-numeric:lining-nums}
.bg{position:absolute;inset:0;background-repeat:no-repeat;filter:grayscale(.5) brightness(.75)}.veu{position:absolute;inset:0;background:rgba(8,8,8,.74)}
.c{position:absolute;left:84px;right:84px;top:250px;display:flex;flex-direction:column;align-items:center;text-align:center}
.box{width:100%;border-radius:34px;overflow:hidden}.h{background:#262a30;font-size:31px;font-weight:600;letter-spacing:.05em;padding:32px 20px;text-transform:uppercase}
.q{background:#fff;color:#15181c;font-size:49px;line-height:1.2;font-weight:500;padding:46px 46px 50px}
h1{margin-top:60px;font-weight:300;font-size:82px;line-height:1.08}h1.fx{background:#fff;color:#0b0b0b;font-family:Anton,sans-serif;font-weight:400;font-size:74px;line-height:1.15;padding:14px 34px 18px}
.o{font-family:Inter,Arial,sans-serif}.q,h1,.r p{text-wrap:balance}.r{margin-top:44px;font-size:40px;line-height:1.33;font-weight:400}.r p+p{margin-top:32px}.r b{font-weight:700}
.l{position:absolute;left:84px;right:84px;top:1506px;text-align:center;font-size:37px;line-height:1.2;font-weight:600;color:#E6D3B8}
.f{position:absolute;left:84px;right:84px;bottom:250px;text-align:center;font-size:24px;line-height:1.45;color:rgba(255,255,255,.7)}"""
LINK = '<link href="https://fonts.googleapis.com/css2?family=Anton&family=Inter:wght@400;600&family=Urbanist:wght@300;400;500;600;700&display=swap" rel="stylesheet">'

with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={"width": 1080, "height": 1920})
    for id_, q, t, fx, (foto, pos, tam), ps, fonte in S:
        corpo = "".join("<p>" + x.replace("|", "<br>") + "</p>" for x in ps)
        h = AQUI / f"{id_}.html"
        h.write_text(f"""<!doctype html><html><head><meta charset="utf-8">{LINK}<style>{CSS}</style></head><body>
<div class="bg" style="background-image:url('{FOTOS}/{foto}');background-position:{pos};background-size:{tam}"></div><div class="veu"></div>
<div class="c"><div class="box"><div class="h">Faça uma pergunta</div><div class="q">{q}</div></div><h1 class="{'fx' if fx else ''}">{t}</h1><div class="r">{corpo}</div></div>
<div class="l">{LEG[id_[:2]]}</div>
<div class="f">{fonte}<br>Pergunta ilustrativa · conteúdo informativo, cada caso é único</div></body></html>""", encoding="utf-8")
        h.write_text(h.read_text(encoding="utf-8").replace("º", "<span class=o>º</span>"), encoding="utf-8")
        pg.goto(h.as_uri()); pg.wait_for_load_state("networkidle"); pg.evaluate("document.fonts.ready"); pg.wait_for_timeout(250)
        fim = pg.evaluate("document.querySelector('.r').getBoundingClientRect().bottom")
        rod = pg.evaluate("document.querySelector('.l').getBoundingClientRect().top")
        print(id_, round(fim), round(rod), "ESTOUROU" if fim > rod - 20 or pg.evaluate("document.querySelector('.l').getBoundingClientRect().height") > 60 else "ok")
        png = AQUI / f"{id_}.png"
        pg.screenshot(path=str(png)); Image.open(png).convert("RGB").save(AQUI / f"{id_}.jpg", quality=94)
        png.unlink(); h.unlink()
    b.close()
m = Image.new("RGB", (2000, 1422))
for i, s in enumerate(S):
    m.paste(Image.open(AQUI / f"{s[0]}.jpg").resize((400, 711)), (i % 5 * 400, i // 5 * 711))
m.save(AQUI / "_previa.jpg", quality=90)
