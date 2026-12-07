"""Sequência de 15 stories "Faça uma pergunta" só de BPC/LOAS da pessoa com deficiência (pedido da Talyta, 07/12/2026: "igual a
última"). Mesmo visual da sequência de 01/12 (`../2026-12-01-faca-uma-pergunta/gerar.py`): fundo escuro, caixinha com cabeçalho
grafite e corpo branco, resposta em letra fina centralizada, frase champanhe e fonte no rodapé. Perguntas em linguagem popular,
ILUSTRATIVAS (não são de seguidores, e o rodapé diz isso). Não repete os 5 temas de BPC de 01/12 (nunca contribuiu, laudo, dois na
casa, emprego, 13º).
OAB: cartilha do CFOAB (caixinha permitida pra conteúdo jurídico; vedada consultoria gratuita, captação e estímulo ao litígio) e
CED art. 42, I: respostas gerais, sem caso concreto, sem promessa, sem oferta de serviço, sem convite pra chamar o escritório.
Fontes lidas em 07/12/2026 (Planalto): Lei 8.742/1993 (com Leis 14.973/2024, 15.077/2024 e 15.157/2025), Decreto 6.214/2007 (com
Decreto 12.534/2025), Lei 12.764/2012, Lei 14.126/2021; gov.br, BPC à pessoa com deficiência (última modificação 12/08/2026).
FICOU DE FORA: Bolsa Família e pensão alimentícia na conta da renda (o Decreto 12.534/2025 mudou a lista do que não entra; só
com a Dra. Tamara) e o valor do salário mínimo de 2027 (ainda sem decreto)."""
import pathlib
from playwright.sync_api import sync_playwright
from PIL import Image

AQUI = pathlib.Path(__file__).resolve().parent
FOTOS = (AQUI.parent.parent / "marca" / "fotos" / "b-roll").as_uri()
# fundos do próprio escritório, sem documento, tela nem rosto (recorte)
PRETO, MARM = ("", "0 0", "cover"), ("equipe-08-recepcao-logo.jpg", "100% 0%", "460% auto")

S = [
 ("01-autismo", "meu fi é autista, ele tem direito ao BPC?", "Pode ter.", 1, MARM,
  ["A lei considera a pessoa com <b>transtorno do espectro autista</b> como pessoa com deficiência, para todos os efeitos legais.",
   "Mesmo assim, o BPC exige:|✓ avaliação médica e avaliação social|✓ renda da família dentro do limite da lei|✓ CPF e CadÚnico atualizado",
   "⚠️ O diagnóstico, sozinho, não garante o benefício."], "Lei nº 12.764/2012, art. 1º, § 2º · Lei nº 8.742/1993, art. 20"),
 ("02-monocular", "eu só enxergo de um olho, isso conta como deficiência?", "Conta, pela lei.", 0, PRETO,
  ["Desde 2021, a <b>visão monocular</b> é classificada como deficiência sensorial, do tipo visual, para todos os efeitos legais.",
   "Para o BPC, continuam valendo:|✓ a avaliação médica e social|✓ o limite de renda da família|✓ CPF e CadÚnico",
   "⚠️ Ser considerada deficiência não dá direito automático ao benefício."], "Lei nº 14.126/2021, art. 1º · Lei nº 8.742/1993, art. 20"),
 ("03-longo-prazo", "quebrei a perna e vô ficá uns mês parado, dá pra pedi o BPC?", "Em regra, não.", 1, MARM,
  ["Para o BPC, a deficiência precisa causar um <b>impedimento de longo prazo</b>: aquele que produz efeitos por, no mínimo, 2 anos.",
   "Um problema de saúde passageiro, de alguns meses, em regra não se enquadra.",
   "⚠️ Quem contribui com o INSS pode ter direito a outros benefícios, conforme o caso."], "Lei nº 8.742/1993, art. 20, §§ 2º e 10"),
 ("04-renda", "como é que eles calcula a renda da família pro BPC?", "Divide pelo número<br>de pessoas da casa.", 0, PRETO,
  ["Soma-se o que <b>cada pessoa da família ganha por mês</b> e divide-se o total pelo número de pessoas da família que moram na casa.",
   "✓ Em regra, o resultado precisa ser de até ¼ do salário mínimo por pessoa|✓ O cálculo usa os dados do CadÚnico e dos sistemas do INSS",
   "⚠️ A lei prevê que outros elementos que mostrem a vulnerabilidade da família também podem ser considerados, conforme regulamento."],
  "Lei nº 8.742/1993, art. 20, §§ 3º, 3º-A e 11 · gov.br (12/08/2026)"),
 ("05-avo", "minha vó mora com nós, a aposentadoria dela entra na conta?", "Em regra, não entra.", 0, MARM,
  ["Para o BPC, a família é formada por quem <b>mora na mesma casa</b> e está nesta lista:",
   "✓ quem pede, e o marido, a esposa ou o companheiro|✓ os pais<br>(ou padrasto e madrasta, na falta de um deles)|✓ irmãos, filhos e enteados solteiros|✓ menores tutelados",
   "⚠️ Avós, tios e primos não estão na lista, mesmo morando junto."], "Lei nº 8.742/1993, art. 20, § 1º · Decreto nº 6.214/2007, art. 4º, V"),
 ("06-acumular", "recebo pensão do meu marido, posso recebê o BPC junto?", "Não!", 1, PRETO,
  ["O BPC <b>não pode ser acumulado</b> com outro benefício da Seguridade Social, como aposentadoria, pensão por morte ou seguro-desemprego.",
   "As exceções previstas em lei são:|✓ assistência médica|✓ pensão especial de natureza indenizatória"],
  "Lei nº 8.742/1993, art. 20, § 4º · Decreto nº 6.214/2007, art. 5º"),
 ("07-pedir", "pra pedi o BPC tem que ir lá no INSS?", "Pode ser pela internet.", 0, MARM,
  ["O pedido pode ser feito <b>pelo Meu INSS</b>, no site ou no aplicativo, sem ir à agência. Se o sistema estiver fora do ar, pelo telefone 135.",
   "✓ O serviço é gratuito|✓ Documentos de quem pede e de todos da casa: identidade e CPF|✓ A resposta sai, em média, em 45 dias",
   "⚠️ Documento incompleto, sozinho, não é motivo para recusar o pedido logo de cara."],
  "gov.br, BPC à pessoa com deficiência (12/08/2026) · Decreto nº 6.214/2007, art. 15, § 4º"),
 ("08-biometria", "que história é essa de biometria pro BPC?", "Virou exigência.", 1, PRETO,
  ["Desde 2024, a lei exige o <b>registro biométrico</b> de quem pede ou recebe o BPC, em uma das bases de dados autorizadas pelo governo.",
   "✓ Se a pessoa não puder fazer o registro, ele passa a ser obrigatório para o responsável legal|✓ Quem já recebe tem 90 dias depois do aviso",
   "⚠️ Sem o registro, o benefício pode ser suspenso."],
  "Lei nº 8.742/1993, art. 20, §§ 12-A e 12-B · Decreto nº 6.214/2007, arts. 15, 47-D e 47-E"),
 ("09-cadunico", "faz tempo que num atualizo o CadÚnico, pode cortá o BPC?", "Pode ser suspenso.", 0, MARM,
  ["Para receber e para <b>continuar recebendo</b> o BPC, o CadÚnico precisa estar atualizado há, no máximo, 24 meses.",
   "Quem está desatualizado é avisado e tem prazo para atualizar:|✓ 45 dias, em municípios pequenos|✓ 90 dias, em municípios médios e grandes",
   "⚠️ Sem a atualização no prazo, o benefício pode ser suspenso."],
  "Lei nº 8.742/1993, arts. 20, § 12, e 21-B · Decreto nº 6.214/2007, arts. 12 e 47-D"),
 ("10-negado", "o INSS negô o BPC, acabô ali?", "Não necessariamente.", 1, PRETO,
  ["O INSS precisa informar o <b>motivo</b> do indeferimento.",
   "✓ Da decisão cabe recurso à Junta de Recursos do Conselho de Recursos da Previdência Social|✓ O prazo é de 30 dias, contados do recebimento da comunicação",
   "⚠️ Vale ler com atenção o motivo antes de decidir o próximo passo."], "Decreto nº 6.214/2007, arts. 21 e 36"),
 ("11-revisao", "o BPC é pra sempre ou eles revisa?", "Ele é revisto.", 0, MARM,
  ["A lei prevê que o BPC seja <b>revisto a cada 2 anos</b>, para avaliar se as condições que deram origem a ele continuam.",
   "✓ Desde 2025, quem tem impedimento permanente, irreversível ou irrecuperável fica dispensado da perícia médica periódica, salvo suspeita fundamentada de fraude ou erro",
   "⚠️ A renda da família e o CadÚnico continuam sendo acompanhados."], "Lei nº 8.742/1993, art. 21, caput e § 5º (Lei nº 15.157/2025)"),
 ("12-terapia", "meu fi melhorô muito com a terapia, vai perdê o BPC?", "Não por isso.", 1, PRETO,
  ["A lei diz que o <b>desenvolvimento</b> cognitivo, motor ou educacional da pessoa com deficiência não é motivo para suspender ou encerrar o BPC.",
   "✓ O mesmo vale para a participação em habilitação ou reabilitação não remuneradas",
   "⚠️ O benefício continua sujeito à revisão dos requisitos."], "Lei nº 8.742/1993, art. 21, § 3º"),
 ("13-aprendiz", "meu fi tem BPC e foi chamado pra sê jovem aprendiz, perde?", "Pode ser aprendiz<br>e manter o BPC.", 0, MARM,
  ["A contratação da pessoa com deficiência como <b>aprendiz</b> não suspende o BPC.",
   "✓ O salário de aprendiz e a bolsa de estágio não entram na conta da renda da família|✓ O limite é de 2 anos recebendo o salário de aprendiz junto com o BPC",
   "⚠️ Outros tipos de trabalho remunerado seguem outra regra."], "Lei nº 8.742/1993, arts. 20, § 9º, e 21-A, § 2º"),
 ("14-abrigo", "meu irmão mora num abrigo, ele perde o direito ao BPC?", "Não perde por isso.", 1, PRETO,
  ["A lei diz que o <b>acolhimento em instituição de longa permanência</b> não prejudica o direito ao BPC.",
   "✓ Os demais requisitos continuam valendo: deficiência, renda, CPF e CadÚnico"], "Lei nº 8.742/1993, art. 20, § 5º"),
 ("15-falecimento", "quem recebia o BPC faleceu, a família fica com o benefício?", "Não fica.", 0, MARM,
  ["O BPC é <b>intransferível</b>: não passa para outra pessoa e não deixa pensão por morte.",
   "✓ Mas o valor que ficou sem receber em vida, o chamado resíduo, é pago aos herdeiros, conforme a lei civil",
   "⚠️ O benefício é encerrado a partir da data do falecimento."], "Decreto nº 6.214/2007, arts. 23 e 48, I"),
]
LEG = {  # frase de cada story, na arte (como na sequência de 01/12)
 "01": "O diagnóstico abre a porta; a avaliação decide.",
 "02": "Enxergar de um olho só também é deficiência na lei.",
 "03": "O BPC é pra impedimento duradouro.",
 "04": "A conta é por pessoa, não pela casa inteira.",
 "05": "Na lei, a família tem uma lista própria.",
 "06": "Em regra, é um benefício de cada vez.",
 "07": "O primeiro passo pode ser dado de casa.",
 "08": "A sua identidade protege o seu benefício.",
 "09": "Cadastro em dia, benefício em dia.",
 "10": "Toda negativa precisa ter um motivo.",
 "11": "Condição permanente tem regra própria.",
 "12": "Evoluir é o objetivo, não um risco.",
 "13": "Aprender um ofício não tira o benefício.",
 "14": "Morar em instituição não tira o direito.",
 "15": "O benefício é pessoal; o resíduo, da família.",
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
m = Image.new("RGB", (2000, 2133))
for i, s in enumerate(S):
    m.paste(Image.open(AQUI / f"{s[0]}.jpg").resize((400, 711)), (i % 5 * 400, i // 5 * 711))
m.save(AQUI / "_previa.jpg", quality=90)
