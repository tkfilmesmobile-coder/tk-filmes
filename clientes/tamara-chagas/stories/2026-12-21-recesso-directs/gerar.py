"""Stories "dúvidas do direct sobre o recesso" (Talyta, 21/12/2026): mesmo visual da sequência de 17/12 (print só da
mensagem + resposta embaixo, fundo do b-roll escurecido). Pedido novo: a foto do círculo é um ROSTO de verdade, não borrão.
Os rostos são de pessoas fictícias geradas por IA (Canva), em rostos/: nunca usar rosto de equipe ou cliente pra uma
pergunta que a pessoa não fez. Mensagens ilustrativas. REGRA (Talyta, 21/12): nunca orientar o cliente a fazer pedido
pelo Meu INSS ou pela central 135 (isso é trabalho do escritório); 01, 03 e 04 saíram assim e foram refeitos como 01b, 03b e 04b. OAB: resposta geral, sem promessa nem convite."""
import pathlib, base64, io
from playwright.sync_api import sync_playwright
from PIL import Image, ImageFilter

AQUI = pathlib.Path(__file__).resolve().parent
FOTOS = AQUI.parent.parent / "marca" / "fotos" / "b-roll"
PRETO, MARM = 0, 1  # (legado) agora cada story usa uma foto do b-roll de fundo, escurecida (Talyta, 17/12)
BG = [("equipe-08-recepcao-logo.jpg", "50% 30%"), ("estrutura-01-vaso.jpg", "20% 50%"), ("natal-2026-papai-noel.jpg", "50% 50%"),
      ("equipe-07-recepcao-rapaz-b.jpg", "50% 30%"), ("estrutura-01-vaso.jpg", "60% 50%"), ("equipe-02-maos.jpg", "40% 50%"),
      ("equipe-06-recepcao-rapaz-a.jpg", "40% 30%"), ("equipe-03-dupla.jpg", "50% 40%")]

def avatar(arq):  # rosto fictício (IA), nítido
    im = Image.open(AQUI / "rostos" / arq).convert("RGB").resize((160, 160), Image.LANCZOS)
    b = io.BytesIO(); im.save(b, "JPEG", quality=90); return "data:image/jpeg;base64," + base64.b64encode(b.getvalue()).decode()

AV = [f"r{n}.jpg" for n in range(1, 10)]
# id, mensagens (| separa balões), hora, resposta curta, fx (destaque branco), fundo, parágrafos, fonte, frase
S = [
 ("01b-inss-fecha", "oi, boa tarde|com esse recesso o INSS também fecha?", "10:12",
  "Não fecha.", 1, 0,
  ["O recesso de fim de ano é do <b>Judiciário</b>. O INSS segue funcionando normalmente.",
   "✓ Pedidos, perícias e análises continuam acontecendo|✓ As agências só fecham nos feriados e pontos facultativos"],
  "Lei nº 5.010/1966, art. 62, I", "O INSS não tira férias com a Justiça."),
 ("02-processo-anda", "tenho processo contra o INSS na justiça, ele vai andar em dezembro?", "15:47",
  "Fica mais lento.", 0, 0,
  ["Na Justiça, o recesso vai de <b>20 de dezembro a 6 de janeiro</b>. E, em regra, os prazos dos processos ficam suspensos até 20 de janeiro.",
   "✓ Nesse período não acontecem audiências nem sessões de julgamento|✓ Casos urgentes podem ser analisados em regime de plantão"],
  "Lei nº 5.010/1966, art. 62, I · CPC, art. 220, caput e § 2º", "Pausa na Justiça não é processo parado para sempre."),
 ("03b-pericia", "minha perícia do INSS tá marcada pra janeiro, ela continua?", "09:03",
  "Continua, sim.", 1, 0,
  ["A perícia do INSS é feita <b>pelo próprio INSS</b>, não pela Justiça. Por isso, o recesso do Judiciário não muda a data dela.",
   "⚠️ Compareça no dia e no horário marcados, levando seus documentos e exames médicos."],
  "Lei nº 8.213/1991, art. 101", "Data marcada é compromisso mantido."),
 ("04b-dar-entrada", "posso dar entrada na aposentadoria agora no fim do ano?", "20:18",
  "Pode.", 0, 0,
  ["O recesso do Judiciário <b>não impede</b> novos pedidos ao INSS.",
   "✓ Vale para aposentadoria, auxílio, pensão e outros benefícios|✓ A análise do INSS segue normalmente no fim de ano"],
  "Lei nº 5.010/1966, art. 62, I", "Dezembro também é mês de pedir."),
 ("05-recurso-prazo", "o INSS negou meu pedido agora em dezembro. o prazo pra recorrer para no recesso?", "13:29",
  "Não para.", 1, 0,
  ["O prazo para o <b>recurso administrativo</b> no INSS é de 30 dias, contados da ciência da decisão.",
   "⚠️ O recesso é do Judiciário. Os prazos do processo administrativo no INSS continuam correndo normalmente."],
  "Decreto nº 3.048/1999, art. 305, § 1º", "Fim de ano não é motivo para perder prazo."),
 ("06-contribuicao", "preciso contribuir com o INSS em dezembro mesmo com o recesso?", "18:40",
  "Precisa, sim.", 0, 0,
  ["Quem contribui por conta própria tem o <b>vencimento no dia 15 do mês seguinte</b>. A contribuição de dezembro vence em 15 de janeiro.",
   "✓ O recesso do Judiciário não muda esse prazo|✓ Contribuição em dia mantém a sua qualidade de segurado"],
  "Lei nº 8.212/1991, art. 30, II", "Contribuir em dia é se proteger."),
 ("07-pagamento", "o pagamento do meu benefício atrasa no fim de ano?", "07:56",
  "Não por causa do recesso.", 1, 0,
  ["O pagamento segue o <b>calendário do INSS</b>, que define o dia de acordo com o final do número do benefício.",
   "✓ O recesso do Judiciário não muda essas datas"],
  "gov.br, calendário de pagamentos do INSS", "Cada benefício tem o seu dia."),
 ("08-escritorio", "e o escritório, vai funcionar nesse período?", "16:05",
  "Em União, sim.", 0, 0,
  ["Em <b>União dos Palmares</b>, o atendimento segue normalmente durante todo o fim de ano.",
   "O escritório de <b>Maceió</b> está em recesso e volta a funcionar em janeiro."],
  "", "Seguimos com você no fim de ano."),
]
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
