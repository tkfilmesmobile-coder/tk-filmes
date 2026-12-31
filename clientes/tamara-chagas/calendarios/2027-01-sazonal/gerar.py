"""Calendário sazonal de janeiro/2027 da Tamara no papel timbrado da TK (Talyta, 28/12/2026). O texto é o do PDF original
(Downloads/Calendario_Sazonal_Janeiro_2027.pdf), sem mudança; conferência palavra por palavra e link por link no fim.
uso: python gerar.py"""
import pathlib, re, subprocess, sys, collections
import fitz
sys.stdout.reconfigure(encoding="utf8")
A = pathlib.Path(__file__).resolve().parent; R = A.parents[3]
ORIG = pathlib.Path.home() / "Downloads/Calendario_Sazonal_Janeiro_2027.pdf"
o = fitz.open(ORIG)
LK = [[(p.get_textbox(l["from"]).strip(), l["uri"]) for l in p.get_links()] for p in o]
def T(cab, linhas, w):
    L = [x.split("|") for x in linhas.strip().split("\n")]
    def cel(j, c):
        if cab[0] == "Prioridade" and j == 0: return f'<td><span class="tag {"a" if c == "Alta" else "m"}">{c}</span></td>'
        return f"<td>{c}</td>"
    return ("<table><colgroup>" + "".join(f'<col style="width:{x}%">' for x in w) + "</colgroup><thead><tr>" + "".join(f"<th>{c}</th>" for c in cab) + "</tr></thead><tbody>"
            + "".join("<tr>" + "".join(cel(j, c.strip()) for j, c in enumerate(l)) + "</tr>" for l in L) + "</tbody></table>")
H = lambda t, *ps: f"<h2>{t}</h2>" + "".join(f"<p>{p}</p>" for p in ps)
N = lambda t: f'<p class="nota">{t}</p>'
S = [
("BRASIL", "Janeiro de 2027", "Calendário sazonal e editorial para planejamento de conteúdo. Datas nacionais, culturais e campanhas do mês.",
 T(["Data", "Dia", "Comemoração"], """01/01|Sex|Ano-Novo / Confraternização Universal; Dia Mundial da Paz
04/01|Seg|Dia Mundial do Braille
06/01|Qua|Dia de Reis; Dia da Gratidão
07/01|Qui|Dia do Leitor; Dia da Liberdade de Culto
08/01|Sex|Dia do Fotógrafo
12/01|Ter|Dia do Empresário Contábil
18/01|Seg|Dia Internacional do Riso
19/01|Ter|Dia Nacional dos Profissionais da Beleza
20/01|Qua|Dia do Farmacêutico
21/01|Qui|Dia Nacional de Combate à Intolerância Religiosa
24/01|Dom|Dia Nacional do Aposentado; Previdência Social; Dia Internacional da Educação
25/01|Seg|Dia do Carteiro
28/01|Qui|Dia Nacional de Combate ao Trabalho Escravo
29/01|Sex|Dia Nacional da Visibilidade Trans
30/01|Sáb|Dia da Saudade
31/01|Dom|Dia Mundial de Combate à Hanseníase""", (14, 12, 74)) +
 H("Campanhas e sazonalidades", "<b>Janeiro Branco:</b> saúde mental. <b>Janeiro Roxo:</b> conscientização sobre a hanseníase.",
   "Recomeços, metas, organização financeira, férias escolares, verão, viagens, saúde e autocuidado, volta às aulas, retorno à rotina profissional, liquidações e pré-Carnaval."), ""),
("NORDESTE", "Cultura regional", "Tradições populares, fé e oportunidades de comunicação para o público nordestino.",
 T(["Data", "Evento", "Localidade"], """01/01|Festa de Bom Jesus dos Navegantes|Salvador - BA
05 e 06/01|Festa de Reis e Reisado|Diversos estados
06 a 15/01|Festa de Santo Amaro|Sirinhaém - PE (tradicional)
07 a 17/01|Festa do Senhor do Bonfim|Salvador - BA
11 a 20/01|Tradicional Festa de Janeiro|Ouricuri - PE (tradicional)
14/01|Lavagem do Bonfim|Salvador - BA
20/01|Dia de São Sebastião|Diversos municípios
24/01|Dia do Aposentado e Previdência Social|Nacional
31/01|Festa de São Lázaro|Salvador - BA (tradicional)""", (18, 47, 35)) +
 H("Sazonalidades regionais", "Turismo de verão, férias no litoral, festas de padroeiros e emancipações municipais, reisados, manifestações culturais, prévias carnavalescas, cavalgadas, festividades rurais, retorno às aulas, agricultura familiar, gastronomia, feiras livres e comércio popular.") +
 H("Temas de conteúdo para a advocacia", "Aposentadoria rural; valorização de homens e mulheres do campo; histórias de famílias nordestinas; tradições e identidade regional; saúde mental e direitos previdenciários; valorização dos aposentados; proximidade com a comunidade.") +
 H("Palavras-chave", "Fé, tradição, família, recomeço, esperança, raízes, trabalho e conquistas."), ""),
("ALAGOAS", "Cultura alagoana", "Datas regionais e manifestações populares relevantes para o público do estado.",
 T(["Data", "Evento", "Município"], """01/01|Ano-Novo (feriado nacional)|Todo o estado
06/01|Festa de Reis|Palmeira dos Índios e São Brás
06/01|Festa do Senhor do Bonfim|Marechal Deodoro
10/01|Festa de Bom Jesus dos Navegantes (ponto alto tradicional)|Penedo
15/01|Festa de Santo Amaro|Paripueira
17/01|Procissão do Mastro (prevista)|União dos Palmares
17/01 a 02/02|Festejos de Santa Maria Madalena (período tradicional previsto)|União dos Palmares
20/01|Festa de São Sebastião|Messias e São Sebastião""", (16, 54, 30)) +
 H("Sazonalidades", "Férias de verão; alta temporada turística; reisados, pastoril e manifestações culturais; festas de padroeiros; prévias carnavalescas; safra da cana-de-açúcar na Zona da Mata; feiras livres; comércio popular; volta às aulas.") +
 H("Direcionamento para o escritório", "Janeiro Branco, acessibilidade (04/01), direitos da pessoa autista (08/01), Procissão do Mastro (17/01), aposentados e Previdência (24/01), combate ao trabalho escravo (28/01) e hanseníase (31/01).",
   "<b>Abordagem:</b> fé, identidade palmarina, valorização do trabalhador rural, saúde mental, direitos previdenciários e recomeços."),
 N("As datas tradicionais podem ter programação diferente em 2027. Em Penedo, a programação religiosa foi mantida, mas os shows populares municipais foram suspensos.")),
("MACEIÓ", "Verão e pré-Carnaval", "Agenda local divulgada até dezembro de 2026, sujeita a alterações.",
 T(["Data", "Evento"], """01/01|Ano-Novo; Bloco do Bel
03/01|Carnaval de Edécio Lopes - abertura das prévias
06/01|Dia de Reis; encerramento do Viva o Natal Maceió
09 e 10/01|Festival de Verão
16 e 17/01|Festival de Verão
23 e 24/01|Maceió Folia
29/01|Jaraguá Folia
30/01|Pinto da Madrugada
31/01|Banho de Mar à Fantasia""", (24, 76)) +
 H("Sazonalidades locais", "Alta temporada turística, férias escolares, piscinas naturais, artesanato, gastronomia alagoana, festivais de verão, ensaios e prévias carnavalescas, comércio na orla, volta às aulas e cultura popular.") +
 H("Oportunidades de conteúdo") + T(["Segmento", "Temática"], """Comércio|Liquidações e verão
Turismo|Praias e experiências locais
Gastronomia|Sabores alagoanos
Saúde|Janeiro Branco e cuidados no verão
Filmmaker|Cobertura de eventos e festividades
Jurídico|Direitos dos aposentados e trabalhadores temporários
Institucional|Cultura e identidade maceioense""", (24, 76)), ""),
("UNIÃO DOS PALMARES", "Identidade palmarina", "A cultura local como conexão institucional com a comunidade.",
 T(["Data", "Evento"], """01/01|Ano-Novo - feriado nacional
06/01|Dia de Reis
10/01|1ª Corrida de Santa Maria Madalena
17/01|Procissão do Mastro (prevista)
17/01 a 02/02|Festejos de Santa Maria Madalena (período tradicional previsto)
24/01|Dia Nacional do Aposentado e da Previdência Social
31/01|Dia Mundial de Combate à Hanseníase""", (24, 76)) +
 H("Sazonalidades locais", "Festa da Padroeira, Procissão do Mastro, novenas, reencontros familiares, movimentação do comércio, turismo histórico e cultural, férias escolares, volta às aulas, safra da cana e campanhas Janeiro Branco e Roxo.") +
 H("Oportunidades de conteúdo") + T(["Tema", "Abordagem"], """Fé e tradição|Procissão do Mastro, devoção e histórias entre gerações.
Identidade palmarina|Memórias afetivas, história da cidade e pertencimento.
História e cultura|Serra da Barriga, patrimônio, raízes e população local.
Trabalhador rural|Valorização das famílias do campo e informação sobre direitos.""", (24, 76)) +
 H("Planejamento editorial local", "<b>01 a 15/01:</b> recomeço, planejamento e Janeiro Branco. <b>17 a 23/01:</b> fé, tradição e identidade palmarina. <b>24 a 30/01:</b> aposentados, Previdência e trabalhadores. <b>31/01:</b> conscientização sobre hanseníase.",
   "<b>Conceito:</b> nossas raízes, nossa gente e nossa história."), ""),
("ADVOCACIA", "Calendário jurídico", "Datas diretamente ou indiretamente relacionadas ao Direito, com foco previdenciário e assistencial.",
 T(["Data", "Data ou campanha", "Abordagem jurídica"], """Mês inteiro|Janeiro Branco|Saúde mental e benefícios por incapacidade
Mês inteiro|Janeiro Roxo|Hanseníase e direitos previdenciários
01/01|Ano-Novo; Dia Mundial da Paz|Atualizações e planejamento; direitos humanos
04/01|Dia Mundial do Braille|Acessibilidade, deficiência e BPC
07/01|Dia da Liberdade de Culto|Direitos constitucionais
08/01|Aniversário da Lei Romeo Mion|Identificação e direitos das pessoas autistas
09/01|Aniversário da Lei 10.639/2003|Igualdade racial e educação
17/01|Procissão do Mastro|Identidade local e relacionamento institucional
20/01|Dia Nacional da Parteira Tradicional|Maternidade e valorização das mulheres
21/01|Combate à Intolerância Religiosa|Liberdade religiosa
24/01|Dia Nacional do Aposentado|Direito Previdenciário
24/01|Dia da Previdência Social (104 anos)|História e proteção previdenciária
24/01|Dia Internacional da Educação|Direitos da criança e inclusão escolar
24/01|Dia Mundial da Cultura Africana e Afrodescendente|Igualdade racial e identidade quilombola
25/01|Segurança da Vida nas Áreas de Barragem|Direito ambiental e responsabilidade civil
27/01|Memória das Vítimas do Holocausto|Direitos humanos
28/01|Combate ao Trabalho Escravo|Direitos trabalhistas e dignidade humana
28/01|Dia Internacional da Proteção de Dados|Privacidade e LGPD
29/01|Dia Nacional da Visibilidade Trans|Igualdade e direitos fundamentais
31/01|Combate à Hanseníase|Saúde, deficiência e benefícios previdenciários""", (14, 43, 43)), ""),
("ADVOCACIA", "Planejamento editorial", "Prioridades e assuntos sazonais para a Tamara Chagas Advocacia.",
 T(["Período", "Assunto"], """Início do ano|Reajuste do salário mínimo e benefícios do INSS; contribuição previdenciária; calendário de pagamentos; planejamento previdenciário
Janeiro|Cadastro Único: orientações de atualização; matrículas e inclusão escolar; férias escolares, guarda e convivência familiar
Janeiro|Contratações temporárias; direitos trabalhistas; safra da cana e valorização rural
Até 20/01|Suspensão geral dos prazos processuais, ressalvadas regras específicas de cada órgão. Na Justiça do Trabalho, também nos dias 21 e 22/01/2027.""", (18, 82)) +
 H("Prioridade editorial") + T(["Prioridade", "Tema"], """Alta|24/01 - Aposentados e Previdência Social
Alta|Janeiro Branco; atualizações do INSS de 2027
Alta|08/01 - direitos das pessoas autistas
Alta|17/01 - Procissão do Mastro
Média|04/01 - acessibilidade; 28/01 - direitos dos trabalhadores
Média|Janeiro Roxo; volta às aulas e inclusão escolar""", (18, 82)) +
 '<p style="margin-top:4mm">Produzir conteúdo informativo, institucional e educativo, sem promessa de resultado, captação indevida ou publicidade mercantilizada. Vincular as campanhas de saúde aos direitos de forma responsável, sem afirmar concessão automática de benefícios.</p>',
 N("Nota: calendário editorial elaborado com informações disponíveis em 28/12/2026. Valores, regras específicas e agendas oficiais de 2027 devem ser conferidos antes da publicação. As prioridades são sugestões editoriais.")),
]
CSS = """@page{size:A4;margin:48mm 20mm 25mm 20mm}*{box-sizing:border-box;margin:0;padding:0}
body{font-family:'Open Sans',sans-serif;color:#5A3A2E;font-size:9.2pt;line-height:1.5;-webkit-print-color-adjust:exact;print-color-adjust:exact}
section{break-after:page}section:last-child{break-after:auto}
.top{display:flex;justify-content:space-between;font-size:7.4pt;letter-spacing:.14em;color:#8D6545;font-weight:600;border-bottom:.3mm solid #C4AE98;padding-bottom:2mm;margin-bottom:4.5mm}
h1{font-size:21pt;font-weight:800;line-height:1.15;color:#5A3A2E;text-transform:uppercase;letter-spacing:-.01em}.sub{color:#8D6545;font-size:9.6pt;margin:1.5mm 0 4.5mm;text-wrap:balance}p b{white-space:nowrap}
table{width:100%;border-collapse:collapse;table-layout:fixed;font-size:8.7pt;line-height:1.35}
th{background:#C4AE98;color:#5A3A2E;text-align:left;font-weight:700;padding:1.7mm 3mm}td{padding:1.55mm 3mm;border-bottom:.2mm solid #E6DACE;vertical-align:top}
tbody tr:nth-child(even) td{background:rgba(196,174,152,.13)}td:first-child{font-weight:700;color:#8D6545;white-space:nowrap}
h2{font-size:10.6pt;font-weight:700;color:#5A3A2E;margin:4.6mm 0 1.4mm;padding-left:2.6mm;border-left:.9mm solid #CD9365;line-height:1.2}p+p{margin-top:1.2mm}
.f{margin-top:4.6mm;font-size:7.6pt;line-height:1.55}.f b{display:block;font-size:7.4pt;letter-spacing:.12em;text-transform:uppercase;color:#8D6545;margin-bottom:.6mm}.f a{display:block;color:#5A3A2E;text-decoration:underline;text-decoration-color:#C4AE98}
.nota{font-size:7.4pt;color:#8D6545;margin-top:2mm!important;line-height:1.45}
.tag{display:inline-block;padding:.2mm 2.4mm;border-radius:3mm;font-size:7.8pt}.tag.a{background:#5A3A2E;color:#fff}.tag.m{border:.25mm solid #8D6545;color:#8D6545}"""
h = f'<!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><title>Calendário sazonal janeiro 2027</title><link href="https://fonts.googleapis.com/css2?family=Open+Sans:wght@400;600;700;800&display=swap" rel="stylesheet"><style>{CSS}</style></head><body>'
for i, (k, t, sub, corpo, nota) in enumerate(S):
    f = ('<div class="f"><b>Fontes e referências</b>' + "".join(f'<a href="{u.replace("&", "&amp;")}">{x}</a>' for x, u in LK[i]) + "</div>") if LK[i] else ""
    h += f'<section><div class="top"><span>{i+1:02d} / {k}</span><span>JANEIRO 2027 | TAMARA CHAGAS ADVOCACIA</span></div><h1>{t}</h1><p class="sub">{sub}</p>{corpo}{f}{nota}</section>'
(A / "calendario.html").write_text(h + "</body></html>", encoding="utf8")
OUT = A / "2027-01-calendario-sazonal-tamara-chagas.pdf"
print(subprocess.run([sys.executable, str(R / "sistema/scripts/timbrado.py"), str(A / "calendario.html"), str(OUT)], capture_output=True, text=True).stdout)
n = fitz.open(OUT); W = lambda p: collections.Counter(re.findall(r"[\wÀ-ÿ]+", p.get_text().lower()))
TB = W(fitz.open(R / "_contexto/marca/papel-timbrado.pdf")[0])
print("páginas", len(n))
for i in range(min(len(n), 7)):
    a, b = W(o[i]), W(n[i]) - TB; a -= collections.Counter([f"{i+1:02d}"])
    y = max(w[3] for w in n[i].get_text("words") if w[3] < 780)
    print(i + 1, "faltando", dict(W(o[i]) - W(n[i])), "| sobrando", dict(b - W(o[i])), "| links", [l["uri"] for l in o[i].get_links()] == [l["uri"] for l in n[i].get_links()], len(n[i].get_links()), "| fim", round(y))
import os
for q in (0, 1):
    ps = [n[i].get_pixmap(dpi=100) for i in range(q * 4, min(q * 4 + 4, len(n)))]
    from PIL import Image
    im = [Image.frombytes("RGB", (p.width, p.height), p.samples) for p in ps]; m = Image.new("RGB", (im[0].width * 2, im[0].height * 2), "#777")
    for j, x in enumerate(im): m.paste(x, (j % 2 * x.width, j // 2 * x.height))
    m.save(os.environ["TEMP"] + f"/cal{q}.png")
