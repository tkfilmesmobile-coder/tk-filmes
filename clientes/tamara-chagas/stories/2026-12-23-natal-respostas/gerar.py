"""Stories "clientes desejam Feliz Natal ao escritório" (Talyta, 23/12/2026), na estética do print que ela mandou:
resposta a story no direct (tela escura, "Respondeu ao seu story", miniatura do story, balão cinza) + resposta do escritório.
Mensagens ILUSTRATIVAS e rostos fictícios (IA, Canva) em rostos/. Só votos de Natal: nada de elogio a serviço, resultado
ou depoimento (OAB). Tem mensagem real de cliente que autorizou? Troque o texto em S. A miniatura é o story da equipe
redesenhado, com o texto corrigido ("DE TODA A EQUIPE"; no original saiu "DE TODA NA EQUIPE")."""
import pathlib
from playwright.sync_api import sync_playwright
from PIL import Image

AQUI = pathlib.Path(__file__).resolve().parent
# id, rosto, balões de quem escreveu (| separa), resposta do escritório (| separa)
S = [
 ("01-equipe", "r1.jpg", "Feliz Natal pra toda a equipe!|Que Deus abençoe cada um de vocês", "Amém! Um Natal de muita paz pra você e sua família 🤍"),
 ("02-doutora", "r2.jpg", "Feliz Natal, doutora Tamara!|Muita saúde pra senhora e pros seus", "Muito obrigada pelo carinho! Que não falte saúde na sua casa também 🎄"),
 ("03-familia", "r4.jpg", "Que mensagem linda! Um Natal cheio de amor pra vocês todos ❤️", "Que alegria ler isso! Um Natal cheio de amor aí também ❤️"),
 ("04-mesa", "r6.jpg", "Obrigado, gente|Feliz Natal e mesa farta pra todos vocês 🙏", "Pra você também! Que seja uma noite abençoada, com a família reunida ✨"),
 ("05-ano-novo", "r5.jpg", "Feliz Natal pro escritório todinho 🎄|E que 2027 venha com muita coisa boa!", "Que venha mesmo! Feliz Natal e um lindo 2027 pra você ✨"),
 ("06-abraco", "r8.jpg", "Um abraço bem apertado em cada um de vocês|Feliz Natal, meus filhos", "Recebido com muito carinho! Um abraço de toda a equipe e um feliz Natal 🤍"),
]
CSS = """*{margin:0;padding:0;box-sizing:border-box}body{width:1080px;height:1920px;overflow:hidden;background:#0b1014;color:#f5f5f5;
font-family:Inter,'Segoe UI Emoji',sans-serif}
.c{position:absolute;left:56px;right:56px;top:250px;height:1400px;display:flex;flex-direction:column;justify-content:center}
.t{margin-left:126px;font-size:38px;color:#a8adb3;margin-bottom:26px}
.st{margin-left:98px;display:flex;gap:30px;margin-bottom:26px}.st i{width:10px;border-radius:5px;background:#24292d}
.mini{width:352px;height:624px;border-radius:46px;background:#000;display:flex;flex-direction:column;align-items:center;justify-content:center;padding-top:70px}
.mini img{width:52px;margin-bottom:8px}.mini b{font:800 14.6px/1 Inter;letter-spacing:-.01em;white-space:nowrap}.mini span{font:400 34px/1 'Space Mono',monospace;margin-top:12px;white-space:nowrap;letter-spacing:-.01em}
.row{display:flex;align-items:flex-end;gap:22px}.av{width:76px;height:76px;border-radius:50%;background-size:cover;flex:none}
.ms{display:flex;flex-direction:column;gap:8px;align-items:flex-start}
.b{background:#24292d;border-radius:46px;padding:28px 38px;font-size:43px;line-height:1.36;max-width:760px;text-wrap:pretty}
.ms .b:not(:last-child){border-bottom-left-radius:14px}.ms .b:not(:first-child){border-top-left-radius:14px}
.eu{align-self:flex-end;background:#7a5c3e;margin-top:44px;max-width:770px}"""
LINK = '<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;800&family=Space+Mono&display=swap" rel="stylesheet">'
with sync_playwright() as p:
    br = p.chromium.launch(); pg = br.new_page(viewport={"width": 1080, "height": 1920}); h = AQUI / "_t.html"
    for id_, rosto, msg, resp in S:
        bal = "".join(f'<div class="b">{m}</div>' for m in msg.split("|"))
        h.write_text(f"""<!doctype html><html><head><meta charset="utf-8">{LINK}<style>{CSS}</style></head><body><div class="c">
<div class="t">Respondeu ao seu story</div><div class="st"><i></i><div class="mini"><img src="arvore.png"><b>DE TODA A EQUIPE PARA A SUA FAMÍLIA</b><span>UM FELIZ NATAL</span></div></div>
<div class="row"><div class="av" style="background-image:url(rostos/{rosto})"></div><div class="ms">{bal}</div></div>
<div class="b eu">{resp}</div></div></body></html>""", encoding="utf-8")
        pg.goto(h.as_uri()); pg.wait_for_load_state("networkidle"); pg.evaluate("document.fonts.ready"); pg.wait_for_timeout(150)
        pg.screenshot(path=str(AQUI / "_t.png")); Image.open(AQUI / "_t.png").convert("RGB").save(AQUI / f"{id_}.jpg", quality=95)
    br.close()
h.unlink(); (AQUI / "_t.png").unlink()
fs = sorted(AQUI.glob("0*.jpg")); m = Image.new("RGB", (3 * 500, 2 * 889))
for i, f in enumerate(fs): m.paste(Image.open(f).resize((490, 871)), (i % 3 * 500, i // 3 * 889))
m.save(AQUI / "_previa.jpg", quality=90)
