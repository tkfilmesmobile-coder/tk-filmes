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
CALC, PORT, MIDIA = TK / "calculadora", TK / "portfolio-site", TK / "portfolio-acervo/midia"
SAIDA = BIO / "publicar"
SITE, ZIP = SAIDA / "site", SAIDA / "site-tkfilme.zip"
FFMPEG = pathlib.Path.home() / "AppData/Local/Programs/Edvid/ffmpeg.exe"

# O que vai ao ar no portfólio é decidido em tk-filmes/portfolio-acervo/revisao.json (contratos com cláusula de
# imagem, decisão de 2026-12-16; paciente e criança fora). Legenda mostra nicho, estilo e assunto, nunca o cliente.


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

# 3. portfólio: entrada (celular, lente, paredão e portas) + corredores, lendo o acervo revisado
#    (tk-filmes/portfolio-acervo: catalogar.py lê o Drive, revisao.json decide, montar.py converte).
#    Só vai pro ar o que está em algum corredor do acervo.json; paciente e criança já ficaram de fora na revisão.
copiar(PORT, SITE / "portfolio", ["index.html", "logo.svg", "som.js", "vendor", "corredor"])
acervo = json.loads((MIDIA / "acervo.json").read_text(encoding="utf-8"))
usados = {i for ids in acervo["corredores"].values() for i in ids}
assert usados == set(acervo["itens"]), "item no corredor sem ficha (ou ficha sem corredor)"
galeria = SITE / "portfolio/galeria"
LIBERADOS_SLIDES = set()
for i in sorted(usados):
    if acervo["itens"][i]["t"] == "v":
        copiar(MIDIA, galeria, [f"v/{i}.mp4", f"v/{i}.jpg", f"s/{i}.mp4"])
    else:  # arte: a pequena (tela do corredor), a grande (abre no toque) e, se for carrossel, os outros slides
        copiar(MIDIA, galeria, [f"a/{i}.jpg", f"a/{i}-t.jpg"] + [f"a/{k}.jpg" for k in acervo["itens"][i].get("sl", []) if k != i])
        LIBERADOS_SLIDES.update(acervo["itens"][i].get("sl", []))
copiar(MIDIA, galeria, ["mosaico.mp4", "mosaico.jpg", "acervo.json"])
LIBERADOS = usados | LIBERADOS_SLIDES | {f"{i}-t" for i in usados}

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
             or (p.suffix in {".mp4", ".jpg"} and "galeria" in p.parts and p.stem not in LIBERADOS | {"mosaico"})]
assert not proibidos, proibidos
for p in arquivos:
    if p.suffix in {".html", ".json", ".js"}:
        conteudo = p.read_text(encoding="utf-8")
        assert "Meu Drive" not in conteudo and "localhost" not in conteudo and "C:\\" not in conteudo, p
assert len(arquivos) < 20000 and max(p.stat().st_size for p in arquivos) < 25 * 1024 * 1024  # limites da Cloudflare (Workers, plano grátis)

ZIP.unlink(missing_ok=True)
with zipfile.ZipFile(ZIP, "w", zipfile.ZIP_DEFLATED) as z:
    for p in arquivos:  # vídeo e jpg já são comprimidos: guardar sem recomprimir é mais rápido
        z.write(p, p.relative_to(SITE).as_posix(), zipfile.ZIP_STORED if p.suffix in {".mp4", ".jpg"} else zipfile.ZIP_DEFLATED)
print(f"{len(arquivos)} arquivos, {sum(p.stat().st_size for p in arquivos) / 1e6:.0f} MB, zip: {ZIP}")
print("corredores:", {k: len(v) for k, v in acervo["corredores"].items()})
