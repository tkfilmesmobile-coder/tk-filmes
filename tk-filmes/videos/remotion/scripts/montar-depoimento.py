"""Monta public/depoimento/edicao.json do depoimento sobre o marketing (bruto IMG_1338, diária do Passaporte do
Galeguinho, 05/11/2026), no estilo novo da TK (tk-filmes/videos/perfil-de-edicao.md, como o reels das raízes):
cartões brancos com frase de impacto, inserts curtos, punch-in leve, trilha calma sintetizada + batidas graves.
Pedido da Talyta (17/11): um vídeo só com o feedback.
uso: python scripts/montar-depoimento.py
"""
import json, subprocess, sys
from montar_base import Reel, R, FPS

r = Reel("depoimento", legenda_pos="baixo")
a = r.acha
F = Reel.F
som = {"boom": [0.0], "whoosh": [], "drop": [], "abafar": [], "fx_ganho": 0.6, "sobe_db": 10}
extras, inserts = [], []

def capitulo(t0, texto, rotulo, dur=1.5, tam=None):
    extras.append({"tipo": "capitulo", "from": F(t0), "durationInFrames": F(dur), "texto": texto, "rotulo": rotulo, **({"tamanho": tam} if tam else {})})
    som["boom"].append(t0); som["whoosh"].append(t0); som["abafar"].append([t0, t0 + dur])
def insert(t0, t1, src):
    inserts.append({"from": F(t0), "durationInFrames": F(t1) - F(t0), "src": f"depoimento/{src}.mp4", "modo": "cheio"})

# 0 · abre com a fala dele ("a gente diz: poxa, eu vou gastar com marketing…"), batida no quadro 0
r.zoom(a("marketing"), 1.06, 0.9)
t_pensando = a("pensando")
t_vem = a("vem", t_pensando)
# 1 · "o que é que vem após uma divulgação dessa?" → cartão
capitulo(t_vem - 0.35, "O que vem [[depois]] da divulgação?", "a pergunta", dur=1.8, tam=132)
t_invest = a("investimentos", t_vem); t_empresa = a("empresa", t_invest)
# v2 (17/11): sem o insert da câmara fria (ela não quer mostrar a carne)
r.zoom(t_invest, 1.05, 1.2)
t_result = a("resultado", t_empresa)
r.zoom(t_result, 1.07, 0.9)
# 2 · "não tem como você entregar, entregar, entregar e não receber" → cartão
t_nao = a("nao", t_result); t_entregar = a("entregar", t_nao)
capitulo(a("entregar", t_entregar, 2) - 0.1, "Quem entrega, [[recebe]].", "parte 2", dur=1.4)
# 3 · o aprendizado: drop antes de "o negócio mudou" e cartão; ele volta no "mudou de verdade"
t_negocio = a("negocio", t_entregar); t_mudou2 = a("mudou", t_negocio, 2)
som["drop"].append([t_negocio - 0.75, t_negocio - 0.3])
capitulo(t_negocio - 0.3, "O negócio [[mudou]].", "o que fica", dur=1.5)
r.zoom(t_mudou2, 1.07, 0.9)
# 4 · a dica: batida na virada; "a Talyta aqui, ó" → ela filmando
t_dica = a("dica", t_mudou2)
som["boom"].append(a("entao", t_mudou2))
t_talyta = a("talyta", t_dica); t_aberta = a("aberta", t_talyta)
insert(t_talyta - 0.1, t_aberta - 0.25, "br-talyta")
# v2 (17/11): termina em "ela tem a agenda aberta aí, viu" (ela pediu fechar na agenda aberta), com punch-in no "aberta"
r.zoom(t_aberta, 1.07, 0.9)

for e in extras: r.figs.append(e)
r.gravar()

ed = json.load(open(R / "public/depoimento/edicao.json", encoding="utf-8"))
ed["inserts"] = inserts
ed["trilha"] = "depoimento/trilha.wav"
dur = max(c["from"] + c["durationInFrames"] for c in ed["clipes"]) / FPS
som["dur"] = round(dur, 3)
som["sobe"] = round(r.P[-1]["fim"] + 0.35, 3)
json.dump(ed, open(R / "public/depoimento/edicao.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
json.dump(som, open(R / "scripts/depoimento-som.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
subprocess.run([sys.executable, str(R / "scripts/trilha-calma.py"), str(R / "scripts/depoimento-som.json"), str(R / "public/depoimento/trilha.wav")], check=True)
for i in inserts: print(f"{i['from'] / FPS:6.1f}s  insert   {i['src']}")
print("batidas:", [round(x, 1) for x in som["boom"]], "· drop:", som["drop"], "· dur:", som["dur"])
