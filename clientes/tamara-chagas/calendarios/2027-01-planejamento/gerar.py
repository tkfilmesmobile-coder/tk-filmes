"""Planejamento de janeiro/2027 da Tamara pra aprovação (Talyta, 28/12/2026). PDF no timbrado, preenchível: cada conteúdo
tem Aprovado / Não aprovado (um exclui o outro) + observação. Campos: links "campo.tk/..." do HTML viram campos do PDF.
uso: python gerar.py"""
import pathlib, subprocess, sys, io, os
import fitz, pypdf
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from pypdf.generic import NameObject, BooleanObject
sys.stdout.reconfigure(encoding="utf8")
A = pathlib.Path(__file__).resolve().parent; R = A.parents[3]
OUT = A / "2027-01-planejamento-para-aprovacao-tamara-chagas.pdf"
I, X = "Interno", "Externo"; DT = "Dra. Tamara"
# id: data grande, linha pequena, título, descrição, formato, com quem, onde, (I|X), transporte, o que precisa
V = {
1: ("31/12", "quinta", "Mensagem de fim de ano", "A Dra. Tamara agradece pelo ano de 2026.", "Mensagem", DT, "Escritório (sugestão)", I, "", "Gravar junto com o vídeo 02."),
2: ("01/01", "sexta", "Mensagem de Ano-Novo", "A Dra. Tamara fala sobre o início do novo ano, com o tema recomeço e esperança.", "Mensagem", DT, "Escritório (sugestão)", I, "", "Outra roupa ou outro cenário, para não parecer o mesmo vídeo."),
10: ("29/01", "sexta", "Dia Nacional da Visibilidade Trans", "Vídeo institucional do escritório sobre a data.", "Institucional", DT, "Escritório (sugestão)", I, "", "Roteiro aprovado antes de gravar."),
3: ("04/01", "segunda", "Dia Mundial do Braille", "Vídeo informativo, com imagens aparecendo durante a fala.", "Informativo", "Talyta", "Escritório", I, "", "Roteiro, gravação e edição por conta da Talyta."),
7: ("21/01", "quinta", "Combate à Intolerância Religiosa", "Vídeo informativo sobre o dia nacional e a liberdade religiosa.", "Informativo", DT, "Escritório", I, "", "Roteiro e horário na agenda."),
11: ("31/01", "domingo", "Combate à Hanseníase", "Vídeo informativo sobre a data e o Janeiro Roxo.", "Informativo", "Alguém da equipe", "Escritório", I, "", "Definir quem da equipe vai gravar."),
16: ("12/01", "terça", "Direitos dos aposentados e dos trabalhadores temporários", "Vídeo informativo voltado para o meio jurídico.", "Informativo", DT, "Escritório", I, "", "Roteiro e horário na agenda."),
17: ("06/01", "quarta", "Calendário de pagamentos", "Vídeo informativo sobre as datas de pagamento dos benefícios.", "Informativo", DT, "Escritório", I, "", "Conferir o calendário oficial de 2027 do INSS."),
18: ("30/01", "sábado", "Prévias de Carnaval com segurança", "Conscientização sobre álcool e acidentes, para curtir com segurança.", "Informativo", "A definir", "Escritório (sugestão)", I, "", "Definir quem grava."),
15: ("26/01", "terça", "Valorização das famílias do campo", "Informação sobre direitos, com trabalhadores rurais ao fundo.", "Informativo", DT, "Ambiente rural", X, "A confirmar", "Escolher o local. Autorização de imagem dos trabalhadores."),
4: ("10/01", "domingo", "1ª Corrida de Santa Maria Madalena", "Vlog da Dra. Tamara participando da corrida. Abre a história que segue na Procissão do Mastro.", "Vlog", DT, "Paróquia Santa Maria Madalena", X, "A confirmar", "Inscrição de R$ 60, presencial, na Igreja Matriz ou na Nossa Ótica. Concentração às 5h; 2,5 km ou 5 km."),
5: ("17/01", "domingo", "Procissão do Mastro", "Vlog do dia, com a Dra. Tamara acompanhando a procissão e contando a história da data.", "Vlog", DT, "União dos Palmares", X, "A confirmar", "Confirmar data e horário com a paróquia. Pesquisa sobre a história."),
6: ("23/01", "sábado", "Festejos de Santa Maria Madalena", "A Dra. Tamara nas festividades, com o parque e a missa, falando da história e da cultura da cidade.", "Visita", DT, "União dos Palmares", X, "A confirmar", "A festa vai de 17/01 a 02/02. Conferir a programação do dia 23 e combinar com a paróquia a gravação na missa."),
9: ("28/01", "quinta", "Combate ao Trabalho Escravo", "Vídeo gravado na Serra da Barriga, sobre a data e a dignidade no trabalho.", "Conscientização", "Wellington", "Serra da Barriga", X, "Necessário", "Combinar o dia com o Wellington. Confirmar se o parque exige autorização para gravar."),
13: ("22/01", "sexta", "Safra da cana: Usina Serra Grande", "Visita para conhecer a produção da safra por dentro e a história da usina.", "Visita", DT, "São José da Laje", X, "Necessário", "Agendar a visita com a usina e pedir autorização para gravar. Conciliar com a agenda."),
14: ("14/01", "quinta", "Gastronomia alagoana: Bar do Bode", "A Dra. Tamara visita o restaurante e experimenta a comida da região.", "Visita", DT, "Bar do Bode", X, "A confirmar", "Combinar dia e horário com o restaurante."),
8: ("24/01", "domingo", "Dia do Aposentado e da Previdência Social", "Episódio de documentário com um cliente aposentado, homem ou mulher, contando a sua história. A data também é o Dia Internacional da Educação.", "Documentário", "Cliente do escritório", "Casa do cliente", X, "Necessário", "Nomes de clientes em potencial. Autorização de imagem assinada."),
12: ("19/01", "terça", "Histórias de família nordestina", "Episódio de documentário com uma família tradicional nordestina, cliente do escritório.", "Documentário", "Família cliente", "Casa da família", X, "Necessário", "Nomes de famílias em potencial. Autorização de imagem assinada."),
}
# como vai ser, para quê (linguagem simples, pedido da Talyta em 28/12)
D = {
1: ("A senhora fala para a câmera e agradece a clientes, equipe e seguidores pelo ano.", "Encerrar o ano com carinho e gratidão."),
2: ("A senhora deseja um feliz ano novo e fala de recomeço e esperança.", "Começar o ano perto do público."),
10: ("A senhora fala, em nome do escritório, sobre respeito e direitos das pessoas trans.", "Mostrar que o escritório acolhe e respeita todas as pessoas."),
3: ("A Talyta explica o que é o Braille, com imagens aparecendo na tela.", "Ensinar algo útil e falar de inclusão."),
17: ("A senhora explica quando os benefícios caem na conta em 2027.", "Tirar uma dúvida que muita gente tem no começo do ano."),
16: ("A senhora explica, sem termos difíceis, os principais direitos desses dois públicos.", "Ajudar as pessoas a conhecer os próprios direitos."),
7: ("A senhora explica por que a data existe e o que a lei diz sobre respeitar cada religião.", "Informar e defender o respeito à fé de cada um."),
15: ("A senhora fala no campo, com trabalhadores ao fundo, sobre os direitos de quem vive da roça.", "Valorizar as famílias do campo e informar sobre direitos."),
18: ("Dicas rápidas para curtir a festa: não beber e dirigir, e evitar acidentes.", "Cuidar das pessoas antes do Carnaval."),
11: ("Alguém da equipe explica o que é a hanseníase e a importância de procurar tratamento cedo.", "Informar e combater o preconceito."),
4: ("Gravamos a sua manhã: a chegada, a corrida e o fim da prova.", "Mostrar a senhora perto da comunidade e abrir a história da festa da padroeira."),
5: ("A senhora acompanha a procissão e conta a história do mastro pelo caminho.", "Valorizar a fé e a tradição da cidade."),
6: ("A senhora passeia pela festa, mostra o parque e a missa e conta um pouco da história.", "Mostrar a cultura da cidade e a ligação da senhora com ela."),
14: ("A senhora visita o restaurante, prova a comida e conversa sobre o lugar.", "Valorizar a comida e os lugares da nossa região."),
13: ("A senhora conhece a usina por dentro e mostra como a cana é produzida.", "Contar a história da usina e valorizar quem trabalha na safra."),
9: ("O Wellington fala sobre o trabalho escravo, na Serra da Barriga, lugar de luta pela liberdade.", "Conscientizar e lembrar que todo trabalhador tem direitos."),
12: ("Uma família cliente conta, em casa, a própria história, as raízes e as tradições.", "Emocionar e mostrar as pessoas por trás do escritório."),
8: ("Um cliente aposentado conta a própria história de vida e de trabalho.", "Homenagear os aposentados com uma história real."),
}
assert set(D) == set(V)
GV = {1: "30/12", 2: "30/12", 3: "30/12", 17: "05/01", 16: "08/01", 14: "12/01", 12: "14/01", 7: "18/01", 13: "19/01", 8: "19/01", 15: "21/01", 9: "25/01", 10: "26/01", 11: "27/01", 18: "27/01", 4: "No dia", 5: "No dia", 6: "No dia"}
assert set(GV) == set(V)
FT = {5: "terça", 11: "segunda", 15: "sexta", 18: "segunda"}
GR = [("Mensagens e institucional", [1, 2, 10]), ("Vídeos informativos", [3, 7, 11, 16, 17, 18, 15]), ("Vlogs, visitas e externos", [4, 5, 6, 9, 13, 14]), ("Documentários", [8, 12])]
PO = [("p07", "07/01", "quinta", "Dia da Liberdade de Culto", "Imagem com texto curto sobre o direito de cada um viver a sua fé."), ("p08", "08/01", "sexta", "Aniversário da Lei Romeo Mion", "Imagem sobre a lei que criou a carteira de identificação da pessoa autista."),
      ("p09", "09/01", "sábado", "Aniversário da Lei 10.639/2003", "Imagem sobre a lei que levou a história afro-brasileira para as escolas."), ("p20", "20/01", "quarta", "Dia Nacional da Parteira Tradicional", "Imagem em homenagem às parteiras e ao cuidado com as mães."),
      ("p25", "25/01", "segunda", "Segurança da Vida nas Áreas de Barragem", "Imagem para lembrar a importância da segurança perto de barragens."), ("p27", "27/01", "quarta", "Memória das Vítimas do Holocausto", "Imagem de respeito e memória às vítimas.")]
assert sorted(V) == list(range(1, 19)) == sorted(sum((g[1] for g in GR), []))
NT, NX = sum(v[5] == DT for v in V.values()), sum(v[7] == X for v in V.values()); print("vídeos", len(V), "Tamara", NT, "externos", NX, "transporte", [k for k in V if V[k][8] == "Necessário"])
cp = lambda n, c: f'<a class="{c}" href="https://campo.tk/{n}">&nbsp;</a>'
def ap(n, obs=True):
    return (f'<div class="ap"><div class="op">{cp(f"r_{n}_sim", "bx")}<span>Aprovado</span></div><div class="op">{cp(f"r_{n}_nao", "bx")}<span>Não aprovado</span></div>'
            + (f'<div class="ol">Observação</div>{cp(f"t_{n}", "ob")}' if obs else "") + "</div>")
def card(n):
    d, s, t, de, fo, q, on, lo, tr, pr = V[n]
    big = d if "/" in d else "Jan"
    return (f'<div class="card {"x" if lo == X else "i"}"><div class="dt"><b>{big}</b><span>{s}</span><i>{n:02d}</i></div><div class="cx"><h3>{t}</h3><p><b>Como vai ser:</b> {D[n][0]}</p><p><b>Para quê:</b> {D[n][1]}</p>'
            f'<div class="tg"><span class="{"tx" if lo == X else "ti"}">{lo}</span><span>{fo}</span><span>{q}</span></div>'
            f'<div class="pr"><b>Local:</b> {on}{f" · <b>Transporte:</b> {tr.lower()}" if tr else ""} · <b>Gravar{"" if GV[n] == "No dia" else " até"}:</b> {GV[n].lower()}{" do evento" if GV[n] == "No dia" else ""}<br><b>Precisa:</b> {pr}</div></div>{ap(f"v{n:02d}")}</div>')
def pg(k, t, sub, corpo): return f'<section><div class="top"><span>{k}</span><span>JANEIRO 2027 | TAMARA CHAGAS ADVOCACIA</span></div><h1>{t}</h1><p class="sub">{sub}</p>{corpo}</section>'
def tab(cab, L, w): return "<table><colgroup>" + "".join(f'<col style="width:{x}%">' for x in w) + "</colgroup><thead><tr>" + "".join(f"<th>{c}</th>" for c in cab) + "</tr></thead><tbody>" + "".join("<tr>" + "".join(f"<td>{c}</td>" for c in l) + "</tr>" for l in L) + "</tbody></table>"
# calendário do mês
EV = {}
for n, v in V.items():
    if v[0].endswith("/01"): EV.setdefault(int(v[0][:2]), []).append((("x" if v[7] == X else "i"), {2: "Ano-Novo", 3: "Braille", 4: "Corrida", 5: "Procissão", 6: "Festejos", 12: "Doc. família", 13: "Usina Serra Grande", 14: "Bar do Bode", 15: "Famílias do campo", 16: "Aposentados e temporários", 17: "Pagamentos INSS", 18: "Prévias de Carnaval", 7: "Intolerância Religiosa", 8: "Doc. aposentado", 9: "Serra da Barriga", 10: "Visibilidade Trans", 11: "Hanseníase"}[n]))
for p in PO: EV.setdefault(int(p[1][:2]), []).append(("p", {"p07": "Liberdade de Culto", "p08": "Lei Romeo Mion", "p09": "Lei 10.639", "p20": "Parteira", "p25": "Barragens", "p27": "Holocausto"}[p[0]]))
for k in FT: assert k not in EV; EV[k] = [("p", "Foto no feed")]
EV[29].append(("a", "Roda de conversa"))
cal = '<div class="cal">' + "".join(f"<em>{d}</em>" for d in "DOM SEG TER QUA QUI SEX SÁB".split())
for d in range(-4, 32):
    if d < 1: cal += '<div class="d v">' + ('<b>31/12</b><span class="i">Fim de ano</span>' if d == 0 else "") + "</div>"; continue
    cal += f'<div class="d"><b>{d}</b>' + "".join(f'<span class="{c}">{t}</span>' for c, t in EV.get(d, [])) + "</div>"
cal += "".join('<div class="d v"></div>' for _ in range(6)) + "</div>"
num = lambda a, b: f"<div><b>{a}</b><span>{b}</span></div>"
S = [pg("RESUMO", "Planejamento de janeiro", "Tudo o que vamos produzir no mês, para a Dra. Tamara aprovar.",
  '<div class="how"><b>Como aprovar:</b> ao lado de cada conteúdo, marque <b>Aprovado</b> ou <b>Não aprovado</b>. Se quiser mudar algo, escreva em <b>Observação</b>. Dá para marcar no próprio PDF e salvar, ou imprimir e marcar à caneta.</div>'
  f'<div class="nums">{num(len(V), "vídeos no total")}{num(NT, "com a Dra. Tamara")}{num(NX, "gravações externas")}{num(len(PO), "posts de imagem")}{num(1, "ação com a equipe")}</div>' + cal +
  '<div class="leg"><span class="i">Vídeo interno</span><span class="x">Vídeo externo</span><span class="p">Post de imagem</span><span class="a">Ação com a equipe</span></div>'
  '<p class="nota">A festa de Santa Maria Madalena vai de 17/01 a 02/02. O vídeo dos festejos fica no sábado, dia 23.</p>'
  '<div class="urg"><b>Aprovar primeiro:</b> os vídeos 01, 02, 03 e 17 (31/12, 01/01, 04/01 e 06/01) e a corrida do dia 10, que depende de inscrição.</div>')]
def grupo(ns, t, sub): return pg("PARA APROVAR", t, sub, "".join(card(n) for n in ns))
S += [grupo([1, 2, 10], "Mensagens e institucional", "3 vídeos com a Dra. Tamara."), grupo([3, 17, 16, 7], "Vídeos informativos", "7 vídeos, a maior parte gravada dentro do escritório."),
      grupo([15, 18, 11], "Vídeos informativos", "Continuação."), grupo([4, 5, 6], "Vlogs e festa da padroeira", "A corrida, a procissão e os festejos contam uma história só."),
      grupo([14, 13, 9], "Visitas e externos", "3 vídeos fora do escritório."), grupo([12, 8], "Documentários", "2 episódios com clientes, na mesma linha dos que já fizemos.")]
S[1] = S[1].replace("</section>", '<div class="how" style="margin-top:5mm"><b>Palavras-chave de janeiro,</b> presentes em todos os conteúdos: fé, tradição, família, recomeço, esperança, raízes, trabalho e conquistas.</div></section>')
S[6] = S[6].replace("</section>", '<h2>Clientes em potencial</h2><p>Precisamos de alguns nomes, indicados pelo escritório, para a Talyta entrar em contato e ver quem topa gravar.</p><div style="height:2.5mm"></div>' +
   tab(["Para qual episódio", "Nome", "Telefone", "Cidade ou bairro"], [[("Aposentado(a)" if i < 3 else "Família nordestina")] + [cp(f"t_cli{i}{c}", "cel") for c in "nfc"] for i in range(6)], (24, 32, 20, 24)) + "</section>")
S.append(pg("PARA APROVAR", "Posts de imagem", "Datas do calendário jurídico que não têm vídeo no mesmo dia.",
  "".join(f'<div class="card p mini"><div class="dt"><b>{d}</b><span>{s}</span></div><div class="cx"><h3>{t}</h3><p>{a}</p></div>{ap(n, False)}</div>' for n, d, s, t, a in PO) +
  f'<div class="card p mini"><div class="dt"><b>4 fotos</b><span>no mês</span></div><div class="cx"><h3>Fotos para o feed</h3><p>Fotos da senhora, da equipe e do escritório, para aproximar o público. Dias 05/01 (terça), 11/01 (segunda), 15/01 (sexta) e 18/01 (segunda).</p></div>{ap("fotos", False)}</div>'
  f'<div class="ol" style="margin-top:3mm">Observações sobre os posts</div>{cp("t_posts", "ob g")}'))
S.append(pg("PARA APROVAR", "Janeiro Branco com a equipe", "Ação interna sobre saúde mental.",
  f'<div class="card a"><div class="dt"><b>29/01</b><span>sexta</span></div><div class="cx"><h3>Roda de conversa</h3><p><b>Como vai ser:</b> a Talyta conduz uma pequena palestra, a equipe conversa e cada um recebe uma lembrancinha.</p><p><b>Para quê:</b> cuidar da saúde mental de quem trabalha no escritório.</p><div class="tg"><span class="ta">Ação com a equipe</span><span>Interno</span><span>Talyta</span></div></div>{ap("acao")}</div>'
  '<h2>O que vamos precisar</h2>' + tab(["Item", "O que definir"], [["Horário e espaço", "Um horário em que a equipe toda possa parar, e a sala"], ["Palestra", "Tema e roteiro, por conta da Talyta"], ["Lembrancinhas", "Modelo, quantidade (número de pessoas da equipe) e valor"], ["Registro", "Fotos e vídeos do momento, com a autorização da equipe"]], (28, 72)) +
  '<p class="nota">No mesmo dia sai o vídeo da Visibilidade Trans. Ele precisa estar pronto antes, para o dia 29 ficar livre para a ação.</p>'))
L = lambda n: f"{n:02d}"
ex = [n for n in V if V[n][7] == X]; ex.sort(key=lambda n: V[n][0])
qd = lambda n: V[n][0]; dn = lambda n: (int(V[n][0][3:]) % 12, V[n][0])
S.append(pg("ORGANIZAÇÃO", "Transporte e gravações externas", "As 9 gravações fora do escritório e o que cada uma pede.",
  tab(["Nº", "Gravação", "Publicar", "Gravar", "Local", "Transporte"], [[L(n), V[n][2], qd(n), GV[n] if GV[n] == "No dia" else "até " + GV[n], V[n][6], f'<span class="tag {"a" if V[n][8] == "Necessário" else "m"}">{V[n][8]}</span>'] for n in ex], (6, 32, 12, 13, 20, 17)) +
  '<h2>Lista do que providenciar</h2>' + tab(["O quê", "Para qual vídeo"], [["Carro e motorista", "08, 09, 12 e 13. A confirmar: 04, 05, 06, 14 e 15"], ["Inscrição na corrida (R$ 60)", "04"], ["Autorização do local para gravar", "06, 09, 13 e 14"], ["Autorização de imagem assinada", "08, 12 e 15"], ["Nomes de clientes em potencial", "08 e 12"], ["Data na agenda da Dra. Tamara", "Todos os vídeos com ela (próxima página)"]], (38, 62))))
tl = lambda c: [[L(n), V[n][2], qd(n), GV[n], cp(f"t_ag{n:02d}", "cel")] for n in sorted(V, key=dn) if V[n][5] == DT and V[n][7] == c]
S.append(pg("ORGANIZAÇÃO", "Agenda da Dra. Tamara", f"Os {NT} vídeos que dependem dela. A última coluna é para marcar o dia da gravação.",
  "<h2>Dentro do escritório</h2>" + tab(["Nº", "Vídeo", "Publicar", "Gravar até", "Dia marcado"], tl(I), (7, 43, 16, 16, 18)) +
  "<h2>Fora do escritório</h2>" + tab(["Nº", "Vídeo", "Publicar", "Gravar até", "Dia marcado"], tl(X), (7, 43, 16, 16, 18)) +
  '<p class="nota">Os 6 vídeos internos podem ser gravados em poucas diárias, trocando de roupa e de cenário. Os vídeos 04, 05 e 06 são gravados no próprio dia: dois domingos e um sábado.</p>'
  "<h2>Vídeos sem a Dra. Tamara</h2><p>03 (Talyta), 08 e 12 (clientes), 09 (Wellington), 11 (alguém da equipe) e 18 (a definir).</p>"))
CSS = """@page{size:A4;margin:48mm 18mm 25mm 18mm}*{box-sizing:border-box;margin:0;padding:0}
body{font-family:'Open Sans',sans-serif;color:#5A3A2E;font-size:9.2pt;line-height:1.45;-webkit-print-color-adjust:exact;print-color-adjust:exact}
section{break-after:page}section:last-child{break-after:auto}a{color:transparent;text-decoration:none}
.top{display:flex;justify-content:space-between;font-size:7.4pt;letter-spacing:.14em;color:#8D6545;font-weight:600;border-bottom:.3mm solid #C4AE98;padding-bottom:2mm;margin-bottom:4mm}
h1{font-size:20pt;font-weight:800;line-height:1.15;text-transform:uppercase;letter-spacing:-.01em}.sub{color:#8D6545;font-size:9.6pt;margin:1mm 0 4mm}
h2{font-size:10.6pt;font-weight:700;margin:5mm 0 1.8mm;padding-left:2.6mm;border-left:.9mm solid #CD9365;line-height:1.2}
.card{display:flex;background:#fff;border:.3mm solid #E0D2C3;border-left:1.6mm solid #C4AE98;border-radius:2.5mm;margin-bottom:3.6mm;break-inside:avoid;overflow:hidden}.card.x{border-left-color:#CD9365}.card.a{border-left-color:#5A3A2E}.card.p{border-left-color:#E6D5C0}
.dt{width:24mm;padding:3.5mm 2mm;text-align:center;background:#FAF6F3;flex:none}.dt b{display:block;font-size:14pt;font-weight:800;line-height:1.1}.dt span{display:block;font-size:7.4pt;color:#8D6545;line-height:1.25;margin-top:.6mm}.dt i{display:inline-block;margin-top:2mm;font-style:normal;font-size:7.4pt;font-weight:700;color:#8D6545;border:.25mm solid #C4AE98;border-radius:3mm;padding:0 2.2mm}
.cx{flex:1;padding:3.3mm 4mm}.cx h3{font-size:11pt;font-weight:700;line-height:1.2;margin-bottom:.8mm}.cx p{font-size:9pt;line-height:1.4}
.tg{margin:1.8mm 0 1.6mm;display:flex;flex-wrap:wrap;gap:1.4mm}.tg span{font-size:7.4pt;font-weight:600;border:.25mm solid #C4AE98;border-radius:3mm;padding:.15mm 2.3mm;color:#8D6545}.tg .ti{background:#C4AE98;color:#5A3A2E}.tg .tx{background:#CD9365;border-color:#CD9365;color:#3B241B}.tg .ta{background:#5A3A2E;border-color:#5A3A2E;color:#fff}
.pr{font-size:8pt;line-height:1.45;color:#6d4c3d}
.ap{width:42mm;flex:none;border-left:.3mm solid #E0D2C3;padding:3.3mm 3.5mm;font-size:8.6pt;font-weight:600}.op{display:flex;align-items:center;gap:2mm;margin-bottom:1.6mm}.bx{display:block;width:4.4mm;height:4.4mm;font-size:4pt}
.ol{font-size:7.2pt;color:#8D6545;font-weight:600;margin:1mm 0 .6mm}.ob{display:block;width:100%;height:12mm}.ob.g{height:16mm}
.mini .dt{padding:2.2mm}.mini .cx{padding:2.4mm 4mm;align-self:center}.mini .ap{padding:2.4mm 3.5mm 1mm}.mini{margin-bottom:2.6mm}
table{width:100%;border-collapse:collapse;table-layout:fixed;font-size:8.5pt;line-height:1.35}th{background:#C4AE98;text-align:left;font-weight:700;padding:1.7mm 2.4mm}td{padding:1.6mm 2.4mm;border-bottom:.2mm solid #E6DACE;vertical-align:middle}td:first-child{font-weight:700;color:#8D6545}.cel{display:block;width:100%;height:5mm;font-size:5pt}
.tag{display:inline-block;padding:.2mm 2.4mm;border-radius:3mm;font-size:7.6pt;font-weight:600}.tag.a{background:#5A3A2E;color:#fff}.tag.m{border:.25mm solid #8D6545;color:#8D6545}
.how{background:#FAF6F3;border:.3mm solid #E0D2C3;border-radius:2.5mm;padding:2.6mm 4mm;font-size:8.8pt}.urg{background:#5A3A2E;color:#fff;border-radius:2.5mm;padding:2.6mm 4mm;font-size:8.8pt;margin-top:3mm}
.nums{display:flex;gap:2.5mm;margin:3.5mm 0}.nums div{flex:1;border:.3mm solid #C4AE98;border-radius:2.5mm;text-align:center;padding:1.8mm 1mm;background:#fff}.nums b{display:block;font-size:17pt;font-weight:800;line-height:1.1}.nums span{font-size:7.4pt;color:#8D6545;line-height:1.2;display:block}
.cal{display:grid;grid-template-columns:repeat(7,1fr);gap:1mm}.cal em{font-style:normal;text-align:center;font-size:7pt;font-weight:700;letter-spacing:.1em;color:#8D6545}.d{border:.25mm solid #E0D2C3;border-radius:1.4mm;height:16.2mm;padding:.9mm;background:#fff;overflow:hidden}.d.v{background:none;border-style:dashed}.d.v:not(:has(b)){border-color:transparent}.d b{display:block;font-size:7.4pt;line-height:1.15}
.d span,.leg span{display:block;font-size:6pt;line-height:1.15;border-radius:.8mm;padding:.35mm .8mm;margin-top:.45mm;font-weight:600}.i{background:#DCCBB8}.x{background:#CD9365;color:#3B241B}.p{background:#fff;box-shadow:inset 0 0 0 .25mm #C4AE98}.a{background:#5A3A2E;color:#fff}.card.i,.card.x,.card.p,.card.a{background:#fff;color:#5A3A2E;box-shadow:none}
.leg{display:flex;gap:2mm;margin-top:2mm}.leg span{font-size:7.2pt;padding:.5mm 2.2mm}.cx p+p{margin-top:.5mm}.gu td{padding:2.5mm 2.4mm;font-size:9pt}.nota{font-size:7.8pt;color:#8D6545;margin-top:2mm;line-height:1.45}"""
TP = [("Mensagem", "A senhora fala direto para a câmera, como numa conversa.", "Agradecer e desejar coisas boas.", "01 e 02"),
("Institucional", "A senhora fala em nome do escritório sobre um tema importante.", "Mostrar no que o escritório acredita.", "10"),
("Informativo", "Vídeo curto que explica um assunto com palavras simples.", "Ensinar e tirar dúvidas.", "03, 07, 11, 15, 16, 17 e 18"),
("Vlog", "Gravamos a senhora vivendo o dia, como um diário.", "Mostrar o lado humano e a rotina.", "04 e 05"),
("Visita", "A senhora vai a um lugar, conhece e mostra para o público.", "Valorizar a cultura e a região.", "06, 13 e 14"),
("Conscientização", "Vídeo sério, que faz pensar sobre um problema.", "Alertar e defender direitos.", "09"),
("Documentário", "Uma pessoa real conta a própria história, com calma e emoção.", "Emocionar e criar confiança.", "08 e 12"),
("Post de imagem", "Uma arte com texto curto, sem vídeo.", "Lembrar uma data importante.", "6 posts"),
("Foto no feed", "Fotos bonitas da senhora, da equipe e do escritório.", "Aproximar o público.", "4 fotos"),
("Ação com a equipe", "Um momento interno, só com quem trabalha no escritório.", "Cuidar da equipe.", "Roda de conversa")]
import re
for a, _, _, q in TP:
    if q[:2].isdigit() and "post" not in q and "foto" not in q: assert sorted(map(int, re.findall(r"\d+", q))) == sorted(n for n in V if V[n][4] == a), a
S.insert(1, pg("GUIA RÁPIDO", "O que é cada tipo de conteúdo", "Para entender, em poucas palavras, como cada um funciona.",
  '<div class="gu">' + tab(["Tipo", "Como é", "Para que serve", "Quais são"], [list(x) for x in TP], (20, 38, 24, 18)) + "</div>"
  '<div class="how" style="margin-top:4mm"><b>Interno</b> é o que gravamos dentro do escritório. <b>Externo</b> é o que gravamos fora.</div>'))
h = f'<!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><link href="https://fonts.googleapis.com/css2?family=Open+Sans:wght@400;600;700;800&display=swap" rel="stylesheet"><style>{CSS}</style></head><body>{"".join(S)}</body></html>'
(A / "planejamento.html").write_text(h, encoding="utf8"); T = A / "_base.pdf"
subprocess.run([sys.executable, str(R / "sistema/scripts/timbrado.py"), str(A / "planejamento.html"), str(T)], check=True, capture_output=True)
d = fitz.open(T); print("sem data:", [n for n in V if "/" not in V[n][0]], "dias livres:", [x for x in range(1, 32) if x not in EV], "páginas", len(d), "esperadas", len(S)); W, Hh = d[0].rect.width, d[0].rect.height
buf = io.BytesIO(); c = canvas.Canvas(buf, pagesize=(W, Hh)); f = c.acroForm; M, B = HexColor("#5A3A2E"), HexColor("#8D6545"); nr = nt = 0
for p in d:
    vis = set()
    for l in p.get_links():
        if "campo.tk/" not in l.get("uri", ""): continue
        n, r = l["uri"].split("campo.tk/")[1].strip("/"), l["from"]; p.delete_link(l)
        if n in vis: continue
        vis.add(n); y = Hh - r.y1
        if n[0] == "r":
            _, g, val = n.split("_"); nr += 1
            f.radio(name=g, value=val, selected=False, x=r.x0, y=y, size=12.5, buttonStyle="check", shape="square", borderColor=M, fillColor=HexColor("#FFFFFF"), textColor=M, borderWidth=1, tooltip="Aprovado" if val == "sim" else "Não aprovado", fieldFlags="noToggleToOff" if 0 else "radio")
        else:
            nt += 1; f.textfield(name="texto_" + n[2:], x=r.x0, y=y, width=r.width, height=r.height, fontName="Helvetica", fontSize=8, borderColor=HexColor("#C4AE98"), fillColor=HexColor("#FFFFFF"), textColor=M, borderWidth=.5, fieldFlags="multiline" if r.height > 20 else "", tooltip="Observação" if n[2] in "vap" else "Preencher", maxlen=400)
    c.showPage()
c.save(); base = io.BytesIO(d.tobytes()); d.close(); T.unlink()
w = pypdf.PdfWriter(clone_from=io.BytesIO(buf.getvalue())); b = pypdf.PdfReader(base)
for i, p in enumerate(w.pages): p.merge_page(b.pages[i], over=False); p.compress_content_streams()
w.add_metadata({"/Title": "Planejamento de janeiro de 2027 - para aprovação - Tamara Chagas Advocacia", "/Author": "TK Filmes"}); w.write(OUT)
F = pypdf.PdfReader(OUT).get_fields(); rd = [k for k, v in F.items() if v.get("/FT") == "/Btn"]
print("caixas", nr, "grupos", len(rd), "textos", nt, "| esperado grupos", len(V) + len(PO) + 2, OUT.stat().st_size // 1024, "KB")
from PIL import Image
d = fitz.open(OUT)
for q in range(0, len(d), 4):
    im = [Image.frombytes("RGB", (x.width, x.height), x.samples) for x in (d[i].get_pixmap(dpi=95) for i in range(q, min(q + 4, len(d))))]
    m = Image.new("RGB", (im[0].width * 2, im[0].height * 2), "#777")
    for j, x in enumerate(im): m.paste(x, (j % 2 * x.width, j // 2 * x.height))
    m.save(os.environ["TEMP"] + f"/pl{q // 4}.png")
