"""Sequência "dúvidas do direct" (Talyta, 17/12/2026): no topo, um print de direct do Instagram (modo claro) sem o nome da
pessoa (barras cinza no lugar) e com uma foto desfocada no círculo; embaixo, a resposta por escrito. Sem resposta simulada no
chat. Abertura: 3 stories de b-roll (abertura.json, modelos/stories_elegante.py). Mesmo fundo e tipografia da caixinha de 07/12.
As mensagens são ilustrativas; a Talyta pediu pra tirar "Mensagem ilustrativa" do rodapé em 17/12 (avisada). Temas novos, sem repetir 01/12, 07/12, 10/12 e 15/12.
OAB: respostas gerais, sem caso concreto, sem promessa, sem oferta de serviço nem convite pra chamar o escritório."""
import pathlib, base64, io
from playwright.sync_api import sync_playwright
from PIL import Image, ImageFilter

AQUI = pathlib.Path(__file__).resolve().parent
FOTOS = AQUI.parent.parent / "marca" / "fotos" / "b-roll"
PRETO, MARM = 0, 1  # (legado) agora cada story usa uma foto do b-roll de fundo, escurecida (Talyta, 17/12)
BG = [("equipe-03-dupla.jpg", "50% 40%"), ("estrutura-01-vaso.jpg", "60% 50%"), ("equipe-08-recepcao-logo.jpg", "50% 30%"),
      ("equipe-02-maos.jpg", "40% 50%"), ("natal-2026-papai-noel.jpg", "50% 50%"), ("equipe-06-recepcao-rapaz-a.jpg", "40% 30%"),
      ("estrutura-01-vaso.jpg", "20% 50%"), ("equipe-07-recepcao-rapaz-b.jpg", "50% 30%"), ("equipe-03-dupla.jpg", "30% 60%"),
      ("equipe-08-recepcao-logo.jpg", "60% 60%")]

def avatar(arq, cx, cy):  # recorte pequeno e bem desfocado: só cor, ninguém identificável
    im = Image.open(FOTOS / arq).convert("RGB"); w, h = im.size; s = int(min(w, h) * .35)
    x, y = int(w * cx - s / 2), int(h * cy - s / 2)
    im = im.crop((x, y, x + s, y + s)).resize((160, 160)).filter(ImageFilter.GaussianBlur(9))
    b = io.BytesIO(); im.save(b, "JPEG", quality=90); return "data:image/jpeg;base64," + base64.b64encode(b.getvalue()).decode()

AV = [("estrutura-01-vaso.jpg", .6, .55), ("equipe-08-recepcao-logo.jpg", .5, .3), ("natal-2026-papai-noel.jpg", .5, .55),
      ("estrutura-02-prateleira.jpg", .55, .5), ("equipe-01-mesas.jpg", .3, .3), ("equipe-03-dupla.jpg", .5, .6),
      ("estrutura-03-teclado.jpg", .5, .75), ("equipe-08-recepcao-logo.jpg", .3, .8), ("estrutura-01-vaso.jpg", .2, .3),
      ("equipe-06-recepcao-rapaz-a.jpg", .3, .75)]
# id, mensagens (| separa balões), hora, resposta curta, fx (destaque branco), fundo, parágrafos, fonte, frase
S = [
 ("01-periodo-de-graca", "boa tarde|parei de contribuir com o INSS faz uns meses, ainda tenho direito a alguma coisa?", "14:32",
  "Por um tempo, sim.", 1, MARM,
  ["Depois que a pessoa para de contribuir, ela continua protegida pelo INSS por um período, o chamado <b>período de graça</b>.",
   "✓ Em regra, 12 meses para quem trabalhava|✓ +12 meses para quem tem mais de 120 contribuições|✓ +12 meses para quem comprova o desemprego|✓ 6 meses para quem contribuía como facultativo"],
  "Lei nº 8.213/1991, art. 15, II, VI e §§ 1º e 2º", "A proteção não acaba no dia seguinte."),
 ("02-pensao-duracao", "a pensão por morte do marido é pra vida toda?", "09:15",
  "Depende.", 0, PRETO,
  ["A pensão para esposa, marido ou companheiro(a) tem <b>duração definida pela lei</b>.",
   "✓ Dura 4 meses se o falecido tinha menos de 18 contribuições ou se o casamento ou a união tinha menos de 2 anos|✓ Fora disso, o tempo depende da idade de quem fica|✓ É vitalícia, em regra, para quem tinha 45 anos ou mais na data do falecimento"],
  "Lei nº 8.213/1991, art. 77, § 2º, V · Portaria ME nº 424/2020", "Cada família tem uma regra de tempo."),
 ("03-ex-esposa", "sou divorciada e recebia pensão alimentícia do meu ex. ele faleceu, tenho direito à pensão por morte?", "19:48",
  "Pode ter.", 1, MARM,
  ["Quem é divorciada e <b>recebia pensão alimentícia</b> está entre os dependentes que podem pedir a pensão por morte.",
   "✓ Divide o benefício em partes iguais com os outros dependentes, como a atual esposa e os filhos menores",
   "⚠️ Se a pensão alimentícia era por prazo determinado, a pensão por morte segue esse mesmo prazo."],
  "Lei nº 8.213/1991, art. 76, §§ 2º e 3º", "O vínculo que a lei reconhece continua."),
 ("04-isencao-ir", "minha mãe é aposentada e teve câncer, ela precisa pagar imposto de renda na aposentadoria?", "11:06",
  "Pode ser isenta.", 0, PRETO,
  ["Quem recebe <b>aposentadoria ou pensão</b> e tem uma das doenças graves listadas em lei pode ter isenção do imposto de renda sobre esse valor.",
   "✓ A lista inclui câncer (neoplasia maligna), cardiopatia grave e outras doenças|✓ É preciso laudo de serviço médico oficial",
   "⚠️ A isenção vale para a aposentadoria e a pensão, não para salário."],
  "Lei nº 7.713/1988, art. 6º, XIV · Lei nº 9.250/1995, art. 30", "Saúde frágil, imposto menor."),
 ("05-acrescimo-25", "meu pai é aposentado por invalidez e precisa de alguém o tempo todo, existe algum valor a mais?", "16:20",
  "Existe: 25%.", 1, MARM,
  ["O aposentado por <b>incapacidade permanente</b> (a antiga invalidez) que precisa da assistência permanente de outra pessoa tem direito a um acréscimo de 25%.",
   "✓ O acréscimo é pago mesmo que o valor passe do teto do INSS|✓ Depende de avaliação da perícia",
   "⚠️ O acréscimo não passa para a pensão por morte."],
  "Lei nº 8.213/1991, art. 45", "Quem cuida também precisa de apoio."),
 ("06-professor", "sou professora do ensino fundamental, me aposento com quantos anos?", "08:52",
  "Em regra, aos 57.", 0, PRETO,
  ["Na regra geral, a professora que comprova <b>25 anos de magistério</b> na educação infantil, no ensino fundamental ou no médio se aposenta aos 57 anos. O professor, aos 60.",
   "⚠️ Quem já contribuía antes de 13/11/2019 pode se encaixar em regras de transição."],
  "Emenda Constitucional nº 103/2019, art. 19, § 1º, II", "A sala de aula tem regra própria."),
 ("07-cnis", "como eu sei quanto tempo de contribuição eu já tenho?", "21:03",
  "Pelo Meu INSS.", 1, MARM,
  ["O <b>Extrato de Contribuição (CNIS)</b> mostra os vínculos e as contribuições registrados no INSS.",
   "✓ Fica no site e no aplicativo Meu INSS|✓ O serviço é gratuito",
   "⚠️ Confira se todos os seus empregos estão lá. Se faltar algum, é possível pedir a correção."],
  "gov.br, Meu INSS", "Conhecer o seu histórico é o primeiro passo."),
 ("08-dois-empregos", "trabalho em dois lugares de carteira assinada, contribuo nos dois?", "13:37",
  "Nos dois.", 0, PRETO,
  ["Quem tem mais de uma atividade remunerada contribui <b>em cada uma delas</b>.",
   "✓ A soma das contribuições respeita o teto do INSS|✓ No cálculo do benefício, os salários são somados, também até o teto"],
  "Lei nº 8.212/1991, art. 12, § 2º · Lei nº 8.213/1991, art. 32", "Cada trabalho conta."),
 ("09-salario-familia", "o que é esse salário-família? quem recebe?", "10:24",
  "É um valor por filho.", 1, MARM,
  ["O <b>salário-família</b> é pago ao empregado, inclusive o doméstico, e ao trabalhador avulso de baixa renda.",
   "✓ Por filho de até 14 anos ou filho com deficiência de qualquer idade|✓ É pago junto com o salário",
   "⚠️ É preciso apresentar documentos dos filhos, como certidão de nascimento, vacinação e frequência escolar, conforme a idade."],
  "Lei nº 8.213/1991, arts. 65, 67 e 68", "Um apoio a mais para a família."),
 ("10-aposentar-trabalhar", "se eu me aposentar posso continuar trabalhando?", "17:55",
  "Na maioria dos casos, pode.", 0, PRETO,
  ["Quem se aposenta por <b>idade ou tempo de contribuição</b> pode continuar trabalhando e recebendo.",
   "Há duas exceções:|✓ na aposentadoria especial, não pode continuar na atividade nociva|✓ na aposentadoria por incapacidade, a volta ao trabalho cancela o benefício"],
  "Lei nº 8.213/1991, arts. 46 e 57, § 8º", "Aposentar não precisa ser parar."),
]
# felicitações do aniversário da Dra. Tamara (16/12/2026), no meio das dúvidas (Talyta, 17/12). fonte vazia = sem rodapé de lei
N = [  # prints das mensagens dos clientes pra doutora + o agradecimento embaixo (Talyta, 17/12; aniversário foi 16/12)
 ("03b-parabens", ["feliz aniversário, dra. tamara! 🎉|muita saúde e muitas conquistas nesse novo ciclo", "parabéns doutora!! que Deus abençoe muito a sua vida ✨"],
  "Obrigada!", 1, ["Ontem foi dia de <b>celebrar mais um ano</b>, e cada mensagem que chegou por aqui foi lida com muito carinho."], "Gratidão por cada palavra."),
 ("06b-parabens", ["dra, passando pra desejar feliz aniversário! que seu novo ano seja lindo 🥂", "feliz aniversário!! muita paz, saúde e alegria pra senhora 🙏"],
  "Amém!", 0, ["É muito bom começar um <b>novo ciclo</b> cercada de gente que torce pela gente. Obrigada pelo carinho de ontem."], "Um novo ano começa com gratidão."),
 ("09b-parabens", ["parabéns dra. tamara! que Deus continue iluminando o seu caminho 🎂", "feliz aniversário doutora, muitas felicidades! 💐"],
  "Muito obrigada!", 1, ["Obrigada por lembrar desse dia tão especial. Seguimos juntos, com <b>o mesmo propósito</b>, em mais um ano."], "Obrigada por fazer parte."),
]
S = sorted(S + [(n,) for n in N], key=lambda x: x[0][0] if len(x) == 1 else x[0])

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
        a = avatar(*AV[k % len(AV)]); corpo = "".join("<p>" + x.replace("|", "<br>") + "</p>" for x in ps)
        bal = "".join(f'<div class="b">{m}</div>' for m in msg.split("|"))
        h = AQUI / f"_{id_}.html"
        h.write_text(f"""<!doctype html><html><head><meta charset="utf-8">{LINK}<style>{CSS}</style></head><body>
<div class="bg" style="background-image:url('{FUNDO}/{foto}');background-position:{pos}"></div><div class="veu"></div>
<div class="c"><div class="dm"><div class="bd"><div class="row"><div class="av" style="width:58px;height:58px;background-image:url({a})"></div><div class="msgs">{bal}</div></div></div></div>
<h1 class="{'fx' if fx else ''}">{t}</h1><div class="r">{corpo}</div></div>
<div class="l">{frase}</div><div class="f">{(fonte + "<br>Conteúdo informativo · cada caso é único") if fonte else ""}</div></body></html>""".replace("º", "<span class=o>º</span>"), encoding="utf-8")
        pg.goto(h.as_uri()); pg.wait_for_load_state("networkidle"); pg.evaluate("document.fonts.ready"); pg.wait_for_timeout(250)
        fim = pg.evaluate("document.querySelector('.r').getBoundingClientRect().bottom")
        print(id_, round(fim), "ESTOUROU" if fim > 1486 else "ok")
        pg.screenshot(path=str(AQUI / "_t.png")); Image.open(AQUI / "_t.png").convert("RGB").save(AQUI / f"{id_}.jpg", quality=94)
        h.unlink()
    (AQUI / "_t.png").unlink(); br.close()
fs = sorted(AQUI.glob("[0-9][0-9]*.jpg")); m = Image.new("RGB", (5 * 400, -(-len(fs) // 5) * 711))
for i, f in enumerate(fs): m.paste(Image.open(f).resize((400, 711)), (i % 5 * 400, i // 5 * 711))
m.save(AQUI / "_previa.jpg", quality=88)
