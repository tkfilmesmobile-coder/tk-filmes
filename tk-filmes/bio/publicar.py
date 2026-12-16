# Monta o site que vai pra Cloudflare: página da bio + /calculadora/ + /portfolio/, num zip só.
# Uso: python publicar.py     Resultado: tk-filmes/bio/publicar/ (pasta "site" pra conferir e o zip pra enviar)
# Ficam de fora: painel de preços, servidores, testes, anotações internas e todo vídeo sem autorização.
import json
import pathlib
import re
import shutil
import subprocess
import zipfile

BIO = pathlib.Path(__file__).resolve().parent
TK = BIO.parent
CALC, PORT = TK / "calculadora", TK / "site-prototipo-dez"
SAIDA = BIO / "publicar"
SITE, ZIP = SAIDA / "site", SAIDA / "site-tkfilme.zip"
FFMPEG = pathlib.Path.home() / "AppData/Local/Programs/Edvid/ffmpeg.exe"

# Vídeos do portfólio que podem ir ao ar. Só entra aqui o que não mostra ninguém reconhecível
# ou o que a Talyta confirmou que tem autorização (conferido quadro a quadro em 2026-12-12).
LIBERADOS = ["01-tamara", "02-ary", "04-galeguinho", "24-dimitri-cabides", "05-anna", "16-helena-corredor",
             "32-tamara-noel", "18-helena-redario"]
COM_SOM = ["24-dimitri-cabides"]   # a versão com som é outro corte: pode mostrar gente que o trecho mudo não mostra
MOSTRAR_CLIENTE = False            # nome de cliente só com autorização (Brand Book)


def copiar(origem, destino, nomes):
    for nome in nomes:
        alvo = destino / nome
        alvo.parent.mkdir(parents=True, exist_ok=True)
        if (origem / nome).is_dir():
            shutil.copytree(origem / nome, alvo)
        else:
            shutil.copyfile(origem / nome, alvo)


def trocar(arquivo, pares):
    texto = arquivo.read_text(encoding="utf-8")
    for de, para in pares:
        assert texto.count(de) == 1, (arquivo.name, de, texto.count(de))
        texto = texto.replace(de, para)
    arquivo.write_text(texto, encoding="utf-8", newline="\n")


def video(origem, destino):
    """Copia sem recomprimir e sem os dados escondidos do arquivo (aparelho, data, local)."""
    destino.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run([str(FFMPEG), "-v", "error", "-y", "-i", str(origem), "-map", "0:v:0", "-map", "0:a:0?", "-c", "copy",
                    "-map_metadata", "-1", "-movflags", "+faststart", str(destino)], check=True)


shutil.rmtree(SITE, ignore_errors=True)
SITE.mkdir(parents=True)

# 1. página da bio, na raiz
copiar(BIO, SITE, ["index.html", "img", "fontes"])

# 2. calculadora, sem o painel
copiar(CALC, SITE / "calculadora", ["index.html", "calculo.js", "logo.svg", "precos.json", "orcamento"])
trocar(SITE / "calculadora/index.html", [('<meta name="robots" content="noindex"><!-- protótipo: tirar quando for pro ar -->\n', "")])

# 3. portfólio, só com o que está liberado
copiar(PORT, SITE / "portfolio", ["index.html", "logo.svg", "som.js", "vendor"])
trocar(SITE / "portfolio/index.html", [("<title>Site TK Filmes · protótipo</title>", "<title>Portfólio · TK Filmes</title>"),
    ("RAIO = Math.max(16, comp / 2.0);", "RAIO = Math.max(50, comp / 2.0);"),  # com poucos vídeos, a curva fechada escondia a próxima tela
    # celular: a faixa de rolagem (.trilho) fica por cima do canvas, então o dedo nunca chegava nele e o giro não funcionava
    ("canvas.style.touchAction = 'pan-y';", "const trilhoEl = document.querySelector('.trilho'); trilhoEl.style.touchAction = 'pan-y';\n"
     "const naCena = (e) => e.target === canvas || e.target === trilhoEl;"),
    ("canvas.addEventListener('pointerdown', (e) => { if (P > FA && P < FG) arrastando",
     "addEventListener('pointerdown', (e) => { if (naCena(e) && P > FA && P < FG) arrastando"),
    ("addEventListener('pointerup', () => { setTimeout(() => { arrastando = null; }, 0); });",
     "addEventListener('pointerup', () => { setTimeout(() => { arrastando = null; }, 0); });\n"
     "addEventListener('pointercancel', () => { arrastando = null; });"),
    ("canvas.addEventListener('click', () => { if (P > FA",
     "addEventListener('click', (e) => { if (naCena(e) && P > FA")])
clipes = {c["v"]: c for c in json.loads((PORT / "galeria/clipes.json").read_text(encoding="utf-8"))}
lista = [{"v": v, "cli": clipes[v]["cli"] if MOSTRAR_CLIENTE else "", "tipo": clipes[v]["tipo"]} for v in LIBERADOS]
galeria = SITE / "portfolio/galeria"
for c in lista:
    video(PORT / f"galeria/{c['v']}.mp4", galeria / f"{c['v']}.mp4")
    shutil.copyfile(PORT / f"galeria/{c['v']}.jpg", galeria / f"{c['v']}.jpg")
for v in COM_SOM:
    video(PORT / f"galeria/com-som/{v}.mp4", galeria / f"com-som/{v}.mp4")
(galeria / "clipes.json").write_text(json.dumps(lista, ensure_ascii=False), encoding="utf-8")
# a lista de reserva dentro da página também só pode ter o que está liberado
pagina = SITE / "portfolio/index.html"
texto, n = re.subn(r"let TRABALHOS = \[.*?\n\];", lambda _: "let TRABALHOS = " + json.dumps(lista, ensure_ascii=False) + ";",
                   pagina.read_text(encoding="utf-8"), flags=re.S)
assert n == 1
pagina.write_text(texto, encoding="utf-8", newline="\n")

# 4. arquivos da hospedagem
(SITE / "404.html").write_text('<!doctype html><html lang="pt-BR"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
    '<title>Página não encontrada · TK Filmes</title><body style="margin:0;min-height:100vh;display:grid;place-items:center;background:#241813;color:#FFF9F3;'
    'font:16px/1.6 Montserrat,system-ui,sans-serif;text-align:center"><div><p>Esta página não existe.</p>'
    '<p><a href="/" style="color:#E3B48C">Voltar pro início</a></p></div></body></html>\n', encoding="utf-8")
(SITE / "robots.txt").write_text("User-agent: *\nAllow: /\n", encoding="utf-8")
(SITE / "_headers").write_text("/*\n  X-Content-Type-Options: nosniff\n  X-Frame-Options: SAMEORIGIN\n"
    "  Referrer-Policy: strict-origin-when-cross-origin\n", encoding="utf-8")

# 5. conferência: nada interno pode ter entrado
arquivos = sorted(p for p in SITE.rglob("*") if p.is_file())
proibidos = [p for p in arquivos if p.suffix in {".py", ".md", ".mjs", ".cmd", ".env"} or "painel" in p.parts or "__pycache__" in p.parts
             or (p.suffix == ".mp4" and p.stem not in LIBERADOS)]
assert not proibidos, proibidos
for p in arquivos:
    if p.suffix in {".html", ".json", ".js"}:
        conteudo = p.read_text(encoding="utf-8")
        assert "Meu Drive" not in conteudo and "localhost" not in conteudo and "C:\\" not in conteudo, p
assert len(arquivos) < 1000 and max(p.stat().st_size for p in arquivos) < 25 * 1024 * 1024  # limites da Cloudflare

ZIP.unlink(missing_ok=True)
with zipfile.ZipFile(ZIP, "w", zipfile.ZIP_DEFLATED) as z:
    for p in arquivos:
        z.write(p, p.relative_to(SITE).as_posix())
print(f"{len(arquivos)} arquivos, zip de {ZIP.stat().st_size / 1e6:.1f} MB: {ZIP}")
for p in arquivos:
    print("  ", p.relative_to(SITE).as_posix())
