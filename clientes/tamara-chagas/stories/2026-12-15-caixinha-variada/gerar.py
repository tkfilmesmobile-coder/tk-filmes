"""Sequência de 15 stories "Faça uma pergunta" com assuntos variados e elogios (pedido da Talyta, 15/12/2026: "assuntos variados e
elogios sem interferir nas normas do jurídico de marketing"). Mesmo visual de 01/12 e 07/12, sem repetir os temas de lá.
OAB (Provimento 205/2021, CED arts. 39 a 47, cartilha do CFOAB): respostas gerais, sem caso concreto, sem promessa nem resultado,
sem oferta de serviço nem convite pra contratar. Elogios só ao conteúdo e à equipe (nada de "melhor escritório", vitória, causa
ganha ou depoimento de cliente), e marcados como mensagem ilustrativa, como as perguntas.
Fontes: Lei 8.213/1991, Lei 8.212/1991, EC 103/2019."""
import pathlib
from playwright.sync_api import sync_playwright
from PIL import Image

AQUI = pathlib.Path(__file__).resolve().parent
FOTOS = (AQUI.parent.parent / "marca" / "fotos" / "b-roll").as_uri()
# fundos do próprio escritório, sem documento, tela nem rosto (recorte)
PRETO, MARM = ("", "0 0", "cover"), ("equipe-08-recepcao-logo.jpg", "100% 0%", "460% auto")

S = [
 ("01-elogio-equipe", "amei o vídeo da equipe, que time lindo!", "Obrigada! 🤎", 1, MARM,
  ["Por trás de cada atendimento existem <b>pessoas</b> que se dedicam todos os dias.",
   "Ficamos felizes que você sentiu isso também."], ""),
 ("02-idade-mulher", "com quantos ano a muié se aposenta?", "Em regra, 62 anos.", 0, PRETO,
  ["Na regra geral da <b>aposentadoria por idade</b>, a mulher precisa de:",
   "✓ 62 anos de idade|✓ 15 anos de contribuição",
   "⚠️ Existem regras de transição e aposentadorias com requisitos próprios, como a rural e a da pessoa com deficiência."],
  "Emenda Constitucional nº 103/2019, arts. 18 e 19"),
 ("03-dona-de-casa", "sô dona de casa e não trabalho fora, posso contribuí com o INSS?", "Pode!", 1, MARM,
  ["Quem não exerce atividade remunerada pode contribuir como <b>segurada facultativa</b>, a partir dos 16 anos.",
   "✓ Na família de baixa renda inscrita no CadÚnico, com renda de até 2 salários mínimos, a alíquota pode ser de 5% do salário mínimo|✓ Para isso, é preciso não ter renda própria e se dedicar só ao trabalho da própria casa",
   "⚠️ Cada plano de contribuição dá direito a benefícios diferentes."],
  "Lei nº 8.213/1991, art. 13 · Lei nº 8.212/1991, art. 21, §§ 2º e 4º"),
 ("04-elogio-explica", "vcs explica de um jeito que até minha mãe entende", "Essa é a ideia!", 0, PRETO,
  ["O direito previdenciário tem muita palavra difícil. Aqui, a missão é <b>traduzir</b> para o dia a dia de quem precisa.",
   "✓ Sempre com a fonte oficial no rodapé"], ""),
 ("05-mei", "sou MEI, isso conta pra aposentadoria?", "Conta.", 1, MARM,
  ["A contribuição do MEI, que vem dentro do DAS, garante a <b>aposentadoria por idade</b> e outros benefícios do INSS.",
   "✓ A alíquota é de 5% do salário mínimo",
   "⚠️ Para alguns usos, como levar o tempo para outro regime, é preciso complementar a contribuição."],
  "Lei nº 8.212/1991, art. 21, §§ 2º, II, a, e 3º"),
 ("06-rural", "trabalho na roça a vida toda, consigo me aposentá?", "Pode conseguir.", 0, PRETO,
  ["O trabalhador rural que é <b>segurado especial</b> tem regra própria de aposentadoria por idade:",
   "✓ 60 anos para o homem e 55 para a mulher|✓ 15 anos de trabalho no campo, comprovados",
   "⚠️ A comprovação da atividade rural é o ponto central do pedido."],
  "Lei nº 8.213/1991, arts. 25, II, 39, I, e 48, §§ 1º e 2º"),
 ("07-incapacidade", "fiquei doente e não posso trabaiá, quanto tempo preciso tê contribuído?", "Em regra, 12 meses.", 1, MARM,
  ["Para o <b>benefício por incapacidade temporária</b> (o antigo auxílio-doença), a carência é, em regra, de 12 contribuições mensais.",
   "Não há carência nos casos de:|✓ acidente de qualquer natureza|✓ doença profissional ou do trabalho|✓ doenças graves previstas em lista oficial",
   "⚠️ Também é preciso ter qualidade de segurado e passar pela perícia."],
  "Lei nº 8.213/1991, arts. 25, I, 26, II, e 59"),
 ("08-elogio-compartilhar", "aprendi muito com os stories, mandei tudo pra minha vó", "Compartilhar<br>também é cuidar.", 0, PRETO,
  ["Informação certa protege de <b>golpes</b> e de decisões no escuro.",
   "⚠️ Desconfie de quem pede senha, código ou dinheiro em nome do INSS. Os canais oficiais são o Meu INSS e o telefone 135."], ""),
 ("09-acidente", "me machuquei e fiquei com sequela, mas voltei a trabaiá. tem algum benefício?", "Pode ter.", 1, MARM,
  ["O <b>auxílio-acidente</b> é uma indenização para quem fica com sequela que reduz a capacidade para o trabalho que fazia.",
   "✓ Pode ser recebido junto com o salário|✓ O valor é de 50% do salário de benefício",
   "⚠️ Não vale para todos os segurados: contribuinte individual e facultativo, por exemplo, ficam de fora."],
  "Lei nº 8.213/1991, arts. 18, § 1º, e 86"),
 ("10-companheira", "num era casada no papel, tenho direito à pensão dele?", "Pode ter.", 0, PRETO,
  ["A <b>companheira</b> em união estável é dependente, assim como a esposa.",
   "✓ É preciso provar a união estável|✓ A lei exige início de prova em documento, produzido nos 24 meses antes do falecimento",
   "⚠️ Só testemunha, em regra, não basta."],
  "Lei nº 8.213/1991, art. 16, I, e §§ 3º e 5º"),
 ("11-decimo", "aposentado recebe 13º?", "Recebe.", 1, MARM,
  ["É o <b>abono anual</b>, pago a quem recebeu no ano:",
   "✓ aposentadoria|✓ pensão por morte|✓ auxílio-acidente|✓ benefício por incapacidade|✓ salário-maternidade e auxílio-reclusão"],
  "Lei nº 8.213/1991, art. 40"),
 ("12-elogio-continua", "o conteúdo de vcs é muito bom, continua assim", "Vamos continuar!", 0, PRETO,
  ["Em 2027 tem mais dúvidas respondidas, sempre com <b>fonte oficial</b> e linguagem simples.",
   "Obrigada por acompanhar."], ""),
 ("13-aposentado-trabalha", "sou aposentado e voltei a trabaiá, tenho que contribuí?", "Tem.", 1, MARM,
  ["O aposentado que volta a trabalhar com carteira ou por conta própria é <b>segurado obrigatório</b> e contribui normalmente.",
   "✓ Se for empregado, tem direito a salário-família e reabilitação profissional",
   "⚠️ Essa contribuição não gera uma nova aposentadoria."],
  "Lei nº 8.212/1991, art. 12, § 4º · Lei nº 8.213/1991, art. 18, § 2º"),
 ("14-revisao", "me aposentei faz muito tempo, ainda dá pra pedi revisão?", "Em regra, o prazo<br>é de 10 anos.", 0, PRETO,
  ["O prazo para pedir a <b>revisão</b> do ato de concessão é de 10 anos.",
   "✓ Ele começa no mês seguinte ao do primeiro pagamento",
   "⚠️ Algumas situações seguem regras próprias."],
  "Lei nº 8.213/1991, art. 103"),
 ("15-elogio-natal", "feliz natal pra toda equipe!", "Feliz Natal<br>pra você também!", 1, MARM,
  ["Que o fim de ano seja de <b>descanso, saúde e união</b> com quem você ama."], ""),
]
LEG = {
 "01": "Escritório é feito de gente.",
 "02": "Idade e contribuição andam juntas.",
 "03": "Cuidar da casa também é trabalho.",
 "04": "Informação clara é um direito de todos.",
 "05": "Pequeno negócio também tem proteção.",
 "06": "O trabalho no campo tem regra própria.",
 "07": "Algumas situações dispensam a carência.",
 "08": "Quem informa, protege.",
 "09": "A sequela pode ser indenizada.",
 "10": "União estável também é família.",
 "11": "O 13º também chega pra quem é aposentado.",
 "12": "Seguimos juntos em 2027.",
 "13": "Trabalhou, contribuiu.",
 "14": "Revisão tem prazo.",
 "15": "Obrigada por estar com a gente em 2026.",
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
<div class="f">{(fonte + "<br>Pergunta ilustrativa · conteúdo informativo, cada caso é único") if fonte else ""}</div></body></html>""", encoding="utf-8")
        h.write_text(h.read_text(encoding="utf-8").replace("º", "<span class=o>º</span>"), encoding="utf-8")
        pg.goto(h.as_uri()); pg.wait_for_load_state("networkidle"); pg.evaluate("document.fonts.ready"); pg.wait_for_timeout(250)
        fim = pg.evaluate("document.querySelector('.r').getBoundingClientRect().bottom")
        rod = pg.evaluate("document.querySelector('.l').getBoundingClientRect().top")
        print(id_, round(fim), round(rod), "ESTOUROU" if fim > rod - 20 or pg.evaluate("document.querySelector('.l').getBoundingClientRect().height") > 60 else "ok")
        png = AQUI / f"{id_}.png"
        pg.screenshot(path=str(png)); Image.open(png).convert("RGB").save(AQUI / f"{id_}.jpg", quality=94)
        png.unlink(); h.unlink()
    b.close()
m = Image.new("RGB", (2000, 2133))
for i, s in enumerate(S):
    m.paste(Image.open(AQUI / f"{s[0]}.jpg").resize((400, 711)), (i % 5 * 400, i // 5 * 711))
m.save(AQUI / "_previa.jpg", quality=90)
