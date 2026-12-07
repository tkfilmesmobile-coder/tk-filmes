"""Monta public/cem/edicao.json do reels "Um vídeo com 100 visualizações pode vender mais que um com 1 milhão"
(bruto IMG_2096, gravado em 22/11/2026), no estilo novo da TK (tk-filmes/videos/perfil-de-edicao.md, como o
depoimento): cartões brancos com frase de impacto, comparativo dos dois vídeos, inserts curtos do banco de b-roll,
punch-in leve, trilha calma sintetizada + batidas graves.
uso: python scripts/montar-cem.py
"""
import json, subprocess, sys
from montar_base import Reel, R, FPS

r = Reel("cem", legenda_pos="baixo")
a = r.acha
F = Reel.F
som = {"boom": [0.0], "whoosh": [], "drop": [], "abafar": [], "fx_ganho": 0.6, "sobe_db": 10}
extras, inserts = [], []

def capitulo(t0, texto, rotulo, dur=1.5, tam=None):
    extras.append({"tipo": "capitulo", "from": F(t0), "durationInFrames": F(dur), "texto": texto, "rotulo": rotulo, **({"tamanho": tam} if tam else {})})
    som["boom"].append(t0); som["whoosh"].append(t0); som["abafar"].append([t0, t0 + dur])
def insert(t0, t1, src):
    inserts.append({"from": F(t0), "durationInFrames": F(t1) - F(t0), "src": f"cem/{src}.mp4", "modo": "cheio"})

# 0 · gancho: "Vamos ter uma conversa séria?" (batida no quadro 0)
r.zoom(a("seria"), 1.06, 0.9)
t_cem = a("cem")
t_lucr = a("lucrativo", t_cem)
capitulo(t_lucr - 0.2, "100 views podem [[vender mais]].", "a conversa", dur=1.6, tam=150)
t_milhao = a("milhao", t_lucr)
r.zoom(t_milhao, 1.07, 0.9)

# 1 · "eu sei que parece contraditório… apegado a números, visualizações, viralizar, seguidores": métricas riscadas
t_contr = a("contraditorio", t_milhao)
r.zoom(t_contr, 1.06, 0.9)
t_num = a("numeros", t_contr); t_vis = a("visualizacoes", t_num); t_vir = a("viralizar", t_vis); t_seg = a("seguidores", t_vir)
r.cartao(t_num - 0.3, r.fim("seguidores", t_vir) + 0.5,
         [("números", t_num, "neg"), ("visualizações", t_vis, "neg"), ("viralizar", t_vir, "neg"), ("seguidores", t_seg, "neg")],
         etiqueta="métrica de vaidade")

# 2 · "Pensa junto comigo" → você pensando no escritório
t_pensa = a("pensa", t_seg)
t_comigo = a("comigo", t_pensa)
insert(t_pensa - 0.05, r.fim("comigo", t_pensa) + 0.1, "br-pensando")

# 3 · o comparativo: vídeo 1 (1 milhão, nenhuma venda) × vídeo 2 (100 views, duas vendas)
t_lado = a("lado", t_comigo)
som["boom"].append(a("gente", t_comigo))
t_curt = a("curtidas", t_lado); t_coment = a("comentarios", t_curt); t_venda = a("venda", t_coment)
t_outro = a("outro", t_venda)
r.cartao(a("um", t_lado), t_outro - 0.15,
         [("curtidas", t_curt, None), ("comentários", t_coment, None), ("0 vendas", t_venda, "neg")],
         titulo="1 milhão de views", etiqueta="vídeo 1")
t_valor = a("valor", t_outro); t_perc = a("percepcao", t_valor); t_ent = a("entendimento", t_perc); t_fech = a("fecharam", t_ent)
som["boom"].append(t_outro)
r.cartao(t_outro, r.fim("vendas", t_fech) + 0.6,
         [("valor", t_valor, "pos"), ("percepção", t_perc, "pos"), ("entendimento", t_ent, "pos"), ("2 vendas", t_fech, "pos")],
         titulo="100 views", etiqueta="vídeo 2")

# 4 · "nem todo conteúdo precisa viralizar" → cartão
t_nem = a("nem", t_fech)
capitulo(t_nem - 0.1, "Nem todo conteúdo precisa [[viralizar]].", "parte 2", dur=1.7, tam=140)
t_exorb = a("exorbitantes", t_nem)
r.zoom(t_exorb, 1.06, 0.9)

# 5 · "alcançar as pessoas certas… despertando confiança e gerando valor… orçamento, vendas"
t_certas = a("certas", t_exorb)
r.zoom(t_certas, 1.07, 0.9)
t_desp = a("despertando", t_certas); t_conf = a("confianca", t_desp); t_val2 = a("valor", t_conf)
t_orc = a("orcamento", t_val2); t_vend2 = a("vendas", t_orc)
r.chips(t_desp - 0.1, r.fim("vendas", t_orc) + 0.6,
        [("confiança", t_conf, None), ("valor", t_val2, None), ("orçamento", t_orc, None), ("vendas", t_vend2, None)])

# 6 · "visualização é um número que você pode ostentar no celular" → o celular no tripé
t_visu = a("visualizacao", t_vend2)
t_ost = a("ostentar", t_visu)
insert(t_ost - 0.2, r.fim("celular", t_ost) + 0.35, "br-celular")
# o aprendizado: drop antes de "mas conversão é outro tipo de conversa" e cartão
t_mas = a("mas", t_ost); t_conv = a("conversao", t_mas)
som["drop"].append([t_mas - 0.45, t_mas - 0.05])
capitulo(t_conv + 0.15, "Conversão é [[outra conversa]].", "o que fica", dur=1.7, tam=150)

# 7 · fecho: "e o verdadeiro marketing sabe bem do que eu estou falando"
t_verd = a("verdadeiro", t_conv)
som["boom"].append(a("e", t_conv + 1.5))
r.zoom(t_verd, 1.07, 0.9)
r.zoom(a("preparado", t_verd), 1.07, 1.0)

for e in extras: r.figs.append(e)
r.gravar()

ed = json.load(open(R / "public/cem/edicao.json", encoding="utf-8"))
ed["inserts"] = inserts
ed["trilha"] = "cem/trilha.wav"
dur = max(c["from"] + c["durationInFrames"] for c in ed["clipes"]) / FPS
som["dur"] = round(dur, 3)
som["sobe"] = round(r.P[-1]["fim"] + 0.35, 3)
json.dump(ed, open(R / "public/cem/edicao.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
json.dump(som, open(R / "scripts/cem-som.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
subprocess.run([sys.executable, str(R / "scripts/trilha-calma.py"), str(R / "scripts/cem-som.json"), str(R / "public/cem/trilha.wav")], check=True)
for i in inserts: print(f"{i['from'] / FPS:6.1f}s  insert   {i['src']}")
print("batidas:", [round(x, 1) for x in som["boom"]], "· drop:", som["drop"], "· dur:", som["dur"])
