# Rotina do portfólio: procura entregas novas no Drive e avisa quando juntar LIMITE delas.
# Roda sozinha (Agendador de Tarefas, "TK - Portfolio entregas novas") ou à mão: python verificar.py
# O que faz:
#   1. catalogar.py (só lê o que é novo ou mudou no Drive e tira os quadros)
#   2. lista o que ainda não foi revisado em pendentes.json e monta as pranchas em revisar/
#   3. ao passar de LIMITE pendentes (e a cada LIMITE a mais), deixa um recado em _memoria/recados/
#      e mostra um aviso do Windows
# O que NÃO faz: não revisa, não publica e não mexe no site. Toda entrega nova passa por revisão
# (paciente e criança ficam fora) antes de ir pro ar; depois disso, montar.py + publicar.py geram o zip.
import datetime
import json
import pathlib
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFont

LIMITE = 10
AQUI = pathlib.Path(__file__).resolve().parent
RAIZ = AQUI.parents[1]
PY = sys.executable
LOG = AQUI / "verificar.log"


def log(msg):
    linha = f"{datetime.datetime.now():%Y-%m-%d %H:%M} {msg}"
    print(linha, flush=True)
    with LOG.open("a", encoding="utf-8") as f:
        f.write(linha + "\n")


def pranchas(itens):
    """mesmas pranchas da revisão de 16/12: 8 vídeos (6 quadros cada) ou 20 artes por imagem"""
    pasta = AQUI / "revisar"
    pasta.mkdir(exist_ok=True)
    for velho in pasta.glob("*.jpg"):
        velho.unlink()
    f = ImageFont.truetype(r"C:\Windows\Fonts\arialbd.ttf", 15)
    vids = [x for x in itens if x["tipo"] == "video"]
    artes = [x for x in itens if x["tipo"] == "arte"]
    for k in range(0, len(vids), 8):
        L = vids[k:k + 8]
        im = Image.new("RGB", (960, len(L) * 306), "white"); d = ImageDraw.Draw(im)
        for i, x in enumerate(L):
            try:
                im.paste(Image.open(AQUI / "folhas" / f"{x['id']}.jpg"), (0, i * 306 + 22))
            except OSError:
                pass
            d.text((4, i * 306 + 3), f"{x['id']} | {x['nicho']} | {x.get('duracao', 0):.0f}s | {x['caminho'][-75:]}", fill="black", font=f)
        im.save(pasta / f"v{k // 8:02d}.jpg", quality=80)
    for k in range(0, len(artes), 20):
        L = artes[k:k + 20]
        im = Image.new("RGB", (1000, 1160), "white"); d = ImageDraw.Draw(im)
        for i, x in enumerate(L):
            c, r = i % 5, i // 5
            try:
                t = Image.open(AQUI / "folhas" / f"{x['id']}.jpg"); t.thumbnail((196, 250)); im.paste(t, (c * 200 + 2, r * 290 + 36))
            except OSError:
                pass
            d.text((c * 200 + 3, r * 290 + 2), x["id"], fill="black", font=f)
        im.save(pasta / f"a{k // 20:02d}.jpg", quality=80)


def avisar_windows(texto):
    ps = ("[Windows.UI.Notifications.ToastNotificationManager, Windows.UI.Notifications, ContentType = WindowsRuntime] > $null;"
          "$x = [Windows.UI.Notifications.ToastNotificationManager]::GetTemplateContent([Windows.UI.Notifications.ToastTemplateType]::ToastText02);"
          "$t = $x.GetElementsByTagName('text'); $t.Item(0).AppendChild($x.CreateTextNode('Portfólio TK')) > $null;"
          f"$t.Item(1).AppendChild($x.CreateTextNode('{texto}')) > $null;"
          "$app = '{1AC14E77-02E7-4E5D-B744-2EB1AE5198B7}\\WindowsPowerShell\\v1.0\\powershell.exe';"
          "[Windows.UI.Notifications.ToastNotificationManager]::CreateToastNotifier($app).Show([Windows.UI.Notifications.ToastNotification]::new($x))")
    subprocess.run(["powershell", "-NoProfile", "-Command", ps], capture_output=True, timeout=60)


def main():
    r = subprocess.run([PY, "-I", str(AQUI / "catalogar.py")], capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode:
        log("catalogar falhou: " + (r.stderr or r.stdout)[-300:].replace("\n", " "))
        return 1
    cat = json.loads((AQUI / "catalogo.json").read_text(encoding="utf-8"))
    revisados = {x["id"] for x in json.loads((AQUI / "revisao.json").read_text(encoding="utf-8"))}
    pend = sorted((x for i, x in cat.items() if i not in revisados and not x.get("erro")), key=lambda x: (x["nicho"], x["caminho"]))
    (AQUI / "pendentes.json").write_text(json.dumps([x["id"] for x in pend]), encoding="utf-8")
    estado_p = AQUI / "aviso.json"
    estado = json.loads(estado_p.read_text(encoding="utf-8")) if estado_p.exists() else {"avisado_em": 0}
    if len(pend) < estado["avisado_em"]:  # revisaram: zera a contagem
        estado["avisado_em"] = 0
    log(f"{len(pend)} entregas novas esperando revisão")
    if len(pend) >= max(LIMITE, estado["avisado_em"] + LIMITE):
        pranchas(pend)
        hoje = datetime.date.today().isoformat()
        nv = sum(x["tipo"] == "video" for x in pend)
        recado = RAIZ / "_memoria" / "recados" / f"{hoje}-portfolio-entregas-novas.md"
        recado.write_text(
            f"de: rotina do portfólio (tk-filmes/portfolio-acervo/verificar.py)\nquando: {hoje}\nprecisa de ação: sim\n\n"
            f"# {len(pend)} entregas novas no Drive pro portfólio\n\n"
            f"{nv} vídeos e {len(pend) - nv} artes ainda não estão no site. As pranchas pra revisão estão em "
            "`tk-filmes/portfolio-acervo/revisar/` (só no PC kumyt).\n\n"
            "Próximo passo: abrir o Claude Code e pedir \"revisa as entregas novas do portfólio\". Ele revisa (paciente e "
            "criança ficam fora), converte, gera o zip e aí é só enviar na Cloudflare (New deployment no projeto black-frog-db5f).\n"
            "Ver `tk-filmes/portfolio-acervo/LEIA-ME.md`.\n", encoding="utf-8")
        avisar_windows(f"{len(pend)} entregas novas no Drive esperando entrar no site.")
        estado["avisado_em"] = len(pend)
        log(f"aviso deixado: {recado.name}")
    estado_p.write_text(json.dumps(estado), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
