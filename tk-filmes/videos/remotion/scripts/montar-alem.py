"""Monta public/alem/edicao.json do reels "O marketing vai muito além da internet" (bruto IMG_2095, gravado em
22/11/2026), no estilo novo da TK (tk-filmes/videos/perfil-de-edicao.md, como o depoimento): cartões brancos com
frase de impacto, a lista do que foi feito no projeto entrando na hora em que é dita, inserts curtos do banco de b-roll,
punch-in leve, trilha calma sintetizada + batidas graves.
Sem imagem do evento citado (não achada no Drive em 22/11): o b-roll entra só nas frases gerais, nunca no "nesse projeto".
uso: python scripts/montar-alem.py
"""
import json, subprocess, sys
from montar_base import Reel, R, FPS

r = Reel("alem", legenda_pos="baixo")
a = r.acha
F = Reel.F
som = {"boom": [0.0], "whoosh": [], "drop": [], "abafar": [], "fx_ganho": 0.6, "sobe_db": 10}
extras, inserts = [], []

def capitulo(t0, texto, rotulo, dur=1.5, tam=None):
    extras.append({"tipo": "capitulo", "from": F(t0), "durationInFrames": F(dur), "texto": texto, "rotulo": rotulo, **({"tamanho": tam} if tam else {})})
    som["boom"].append(t0); som["whoosh"].append(t0); som["abafar"].append([t0, t0 + dur])
def insert(t0, t1, src):
    inserts.append({"from": F(t0), "durationInFrames": F(t1) - F(t0), "src": f"alem/{src}.mp4", "modo": "cheio"})

# 0 · gancho: "O marketing vai muito além da internet" (batida no quadro 0)
r.zoom(a("internet"), 1.07, 0.9)
t_exp = a("experiencia")
r.zoom(a("fisica", t_exp), 1.06, 0.9)
# 1 · "e isso também é marketing" → cartão
t_e = a("e", a("comunica", t_exp))
capitulo(t_e - 0.05, "Isso também é [[marketing]].", "parte 1", dur=1.5, tam=150)
# "a forma como você recebe alguém, personaliza materiais físicos, apresenta a sua empresa"
t_rec = a("recebe", t_e); t_pers = a("personaliza", t_rec); t_apr = a("apresenta", t_pers)
r.chips(t_rec - 0.2, r.fim("comunica", t_apr) + 0.4,
        [("como você recebe", t_rec, None), ("materiais físicos", t_pers, None), ("como se apresenta", t_apr, None)])

# 2 · "nesse projeto, por exemplo…" → o que foi feito, item a item
t_nesse = a("nesse", t_apr)
som["boom"].append(t_nesse)
r.zoom(a("manualmente", t_nesse), 1.06, 0.9)
t_card = a("card", t_nesse); t_rot = a("roteiro", t_card); t_mic = a("microfone", t_rot); t_sto = a("stories", t_mic)
t_evento = a("evento", t_sto)
r.cartao(t_card - 0.3, r.fim("figurinhas", t_sto) + 0.6,
         [("cards da apresentação", t_card, "pos"), ("roteiro e perguntas", t_rot, "pos"),
          ("microfone personalizado", t_mic, "pos"), ("stories e figurinhas", t_sto, "pos")],
         titulo="Nesse projeto", etiqueta="feito à mão")

# 3 · "não é sobre o evento mais grandioso, ou gastar mais dinheiro" → b-roll de evento
t_aqui = a("aqui", t_evento)
som["boom"].append(t_aqui)
t_ev2 = a("evento", t_aqui)
insert(t_ev2 - 0.1, r.fim("grandioso", t_ev2) + 0.15, "br-evento")
r.zoom(a("dinheiro", t_ev2), 1.06, 0.9)
# o aprendizado: drop antes de "na verdade, é sobre entender que cada ponto de contato…" e cartão
t_na = a("na", t_ev2); t_cada = a("cada", t_na)
som["drop"].append([t_na - 0.4, t_na - 0.02])
capitulo(t_cada - 0.05, "Cada contato é uma [[oportunidade]].", "o que fica", dur=1.8, tam=140)
t_cons = a("construir", t_cada); t_ger = a("gerar", t_cons); t_fort = a("fortalecer", t_ger)
r.chips(t_cons - 0.2, r.fim("marca", t_fort) + 0.5,
        [("construir valor", t_cons, None), ("gerar percepção", t_ger, None), ("fortalecer a marca", t_fort, None)])

# 4 · fecho: "e é justamente esse tipo de cuidado…" → você conferindo o celular no tripé
t_just = a("justamente", t_fort)
som["boom"].append(a("e", t_fort + 1.0))
t_cuid = a("cuidado", t_just)
insert(t_cuid - 0.35, t_cuid + 1.1, "br-cuidado")
r.zoom(a("estrategica", t_cuid), 1.07, 0.9)
r.zoom(a("verdade", a("marketing", t_cuid)), 1.07, 1.0)

for e in extras: r.figs.append(e)
r.gravar()

ed = json.load(open(R / "public/alem/edicao.json", encoding="utf-8"))
ed["inserts"] = inserts
ed["trilha"] = "alem/trilha.wav"
dur = max(c["from"] + c["durationInFrames"] for c in ed["clipes"]) / FPS
som["dur"] = round(dur, 3)
som["sobe"] = round(r.P[-1]["fim"] + 0.35, 3)
json.dump(ed, open(R / "public/alem/edicao.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
json.dump(som, open(R / "scripts/alem-som.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
subprocess.run([sys.executable, str(R / "scripts/trilha-calma.py"), str(R / "scripts/alem-som.json"), str(R / "public/alem/trilha.wav")], check=True)
for i in inserts: print(f"{i['from'] / FPS:6.1f}s  insert   {i['src']}")
print("batidas:", [round(x, 1) for x in som["boom"]], "· drop:", som["drop"], "· dur:", som["dur"])
