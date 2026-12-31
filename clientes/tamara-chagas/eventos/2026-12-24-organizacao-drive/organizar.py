# Organiza o Drive da Tamara: move os brutos soltos pra BRUTO/<gravação>/ e copia as entregas de dezembro. Nada é apagado. Registro em registro.csv
import pathlib, shutil, sys, csv, re, datetime, concurrent.futures as F
sys.stdout.reconfigure(encoding="utf8")
A = pathlib.Path(__file__).resolve().parent; C = A.parent.parent; D = pathlib.Path("G:/Meu Drive/Tamara Chagas"); DZ = D / "CONTEÚDO/2026-12 DEZEMBRO"
im = lambda *n: [f"IMG_{x}.MOV" for x in n]
G = {
 "2026-11-23_Perguntas-da-caixinha": ["3A5B1796-879A-4FF5-A28E-03D2252C2607.mov", "9F1C5BED-A13C-472A-AF2E-9D16CE01624D.mov", "F44B5C1C-F02B-471F-A645-F0A7FAA6300C.mov"],
 "2026-11-24_Dor-na-coluna": ["copy_4D1F3B05-873C-4BE1-AF04-9C467E5E8519.mov"],
 "2026-11-27_Golpe-da-falsa-central": ["copy_74C1E6F1-21BE-4306-A842-82F50BD6BCB9.mov"],
 "2026-11-28_Entrevistas-com-clientes_so-com-autorizacao": im(2350, 2351, 2565),
 "2026-12-10_Danca-da-equipe_vertical": im(2872, 2873, 2874, 2875, 2876, 2877, 2878, 3028, 3090, 3092, 3095, 3103, 3104),
 "2026-12-14_Retratos-da-equipe-sorrindo": ["copy_2AB87641-BE37-4EFA-8195-AF83D374943B.mov"],
 "2026-12-16_Entrevistas-de-fim-de-ano_equipe": im(3083, 3084, 3086, 3087, 3088, 3089, 3091, 3093, 3097, 3105),
 "2026-12-16_Homenagem-de-aniversario": im(3094, 3098, 3099, 3100, 3101),
 "2026-12-23_Dra-Tamara_carta-e-mensagem-de-Natal": ["copy_9680F49B-2108-49A8-A1C8-E708202BDF86.mov", "copy_D2CC5E7E-7763-42D8-AD9B-8926A94C670F.mov"]}
reg = []
for p, L in G.items():
    d = D / "BRUTO" / p; d.mkdir(parents=True, exist_ok=True)
    for n in L:
        a, b = D / n, d / n
        if b.exists(): continue
        t = a.stat().st_size; a.rename(b); assert b.stat().st_size == t; reg.append(("movido", n, f"BRUTO/{p}/{n}", t))
N = D / "CONTEÚDO/2026-11 NOVEMBRO/REELS"; v = "Natal 2026 - video oficial da decoracao HORIZONTAL (EDITADO).mp4", "Natal 2026 - video oficial da decoracao HORIZONTAL v2 (EDITADO).mp4", "Natal 2026 - video oficial da decoracao VERTICAL v2 (EDITADO).mp4", "Natal 2026 - video oficial da decoracao (EDITADO).mp4"
o = N / "_versoes-anteriores_Natal-2026"; o.mkdir(exist_ok=True)
for n in v:
    if (N / n).exists(): t = (N / n).stat().st_size; (N / n).rename(o / n); reg.append(("movido", f"CONTEÚDO/2026-11 NOVEMBRO/REELS/{n}", f"CONTEÚDO/2026-11 NOVEMBRO/REELS/{o.name}/{n}", t))
R = C / "reels"; L = R / "2026-12-21-lote-drive"; E, T = "tamarachagas_prev", "dra_tamarachagas_"
cp = [(C / "eventos/2026-12-video-tv-equipe/equipe-tv.mp4", DZ / "VIDEO PARA TV/Nossa equipe - video para TV (EDITADO).mp4")]
for dt, c, s, n in [("09", E, R / "2026-12-09-trend-equipe/trend-equipe-com-audio-ref.mp4", "trend-da-equipe"), ("10", T, R / "2026-12-09-trend-faladeira/trend-com-audio-ref.mp4", "trend-faladeira"), ("14", E, R / "2026-12-14-equipe-fim-de-ano/equipe-fim-de-ano.mp4", "equipe-fim-de-ano"),
  ("21", E, R / "2026-12-21-img3444/reels.mp4", "inss-nao-para-no-fim-de-ano"), ("22", E, L / "A-2026-em-uma-palavra.mp4", "2026-em-uma-palavra"), ("23", E, L / "B-pelo-que-sou-grato.mp4", "pelo-que-sou-grato"), ("24", E, L / "C-para-2027-eu-desejo.mp4", "para-2027-eu-desejo"),
  ("23", T, R / "2026-12-23-carta/carta-de-natal.mp4", "carta-de-natal"), ("24", T, R / "2026-12-23-mensagem-natal/mensagem-de-natal.mp4", "mensagem-de-natal")]: cp.append((s, DZ / f"REELS/2026-12-{dt}_{c}_{n}.mp4"))
P = C / "posts"
for d, dt, n in (("2026-12-08-aviso-conceicao-dia-da-justica", "08", "aviso-conceicao-dia-da-justica"), ("2026-12-17-recesso-maceio", "17", "aviso-recesso-maceio")):
    cp += [(P / d / "post.jpg", DZ / f"FEED/2026-12-{dt}_{E}_{n}.jpg"), (P / d / "story.jpg", DZ / f"STORIES/2026-12-{dt}_{E}_{n}.jpg")]
cp.append((P / "2026-12-17-recesso-maceio/aviso-a4.pdf", DZ / "FEED/2026-12-17_aviso-recesso-maceio_A4-para-imprimir.pdf"))
for s in ("10-duvidas-ep2", "15-caixinha-variada", "17-directs", "21-recesso-directs", "23-natal-respostas"):
    for f in sorted((C / "stories" / f"2026-12-{s}").glob("[0-9]*.jpg")): cp.append((f, DZ / f"STORIES/2026-12-{s[:2]}_{E}_{f.name}"))
def c1(x):
    a, b = x; b.parent.mkdir(parents=True, exist_ok=True)
    if not b.exists() or b.stat().st_size != a.stat().st_size: shutil.copy2(a, b)
    assert a.stat().st_size == b.stat().st_size; return ("copiado", str(a.relative_to(C)), str(b.relative_to(D)), a.stat().st_size)
with F.ThreadPoolExecutor(4) as e: reg += list(e.map(c1, cp))
with open(A / "registro.csv", "a", newline="", encoding="utf8") as f: csv.writer(f, delimiter=";").writerows((datetime.datetime.now().isoformat()[:19], *r) for r in reg)
(D / "_LEIA-ME - onde fica cada coisa.txt").write_text("""DRIVE TAMARA CHAGAS · organizado em 24/12/2026

CONTEÚDO/<ano-mês>/ ......... o que está pronto: FEED, REELS e STORIES. Nome: data_perfil_assunto.
   2026-12 DEZEMBRO/VIDEO PARA TV ... vídeo da equipe, horizontal, pra passar na TV.
CONTEÚDO/B-ROLL/ ............ cenas de apoio dos stories. Material novo sobe em 00_ENTRADA.
BRUTO/<data_gravação>/ ...... gravações originais, uma pasta por assunto:
""" + "\n".join(f"   {p} ({len(l)} {'vídeo' if len(l) == 1 else 'vídeos'})" for p, l in G.items()) + """
   Entrevistas com clientes têm dados pessoais: só usar com autorização de quem aparece.
   Em 2026-12-23, o arquivo copy_D2CC5E7E é só a voz da carta (a imagem é preta mesmo).
DOCUMENTAÇÃO/ ............... contrato, financeiro e notas fiscais.
IDENTIDADE VISUAL/ .......... materiais da marca.

Gravação nova: criar uma pasta em BRUTO com a data e o assunto.
""", encoding="utf-8-sig")
S = [("reels/2026-12-21-lote-drive/montar.py", 'str(D / f"IMG_{n}.MOV")', 'str(D / "BRUTO/2026-12-16_Entrevistas-de-fim-de-ano_equipe" / f"IMG_{n}.MOV")'), ("reels/2026-12-21-lote-drive/montar.py", 'str(D / f"IMG_{n0}.MOV")', 'str(D / "BRUTO/2026-12-16_Entrevistas-de-fim-de-ano_equipe" / f"IMG_{n0}.MOV")'),
 ("reels/2026-12-21-lote-drive/medium.py", 'D / f"IMG_{n}.MOV"', 'next(D.glob(f"BRUTO/*/IMG_{n}.MOV"))'), ("reels/2026-12-21-lote-drive/transcrever.py", 'D.glob("IMG_*.MOV")', 'D.glob("BRUTO/*/IMG_*.MOV")'),
 ("eventos/2026-12-video-tv-equipe/montar.py", 'im = lambda n: T / f"IMG_{n}.MOV"', 'im = lambda n: next(T.glob(f"BRUTO/*/IMG_{n}.MOV"))')]
S += [(f, '/ "copy_2AB87641', '/ "BRUTO/2026-12-14_Retratos-da-equipe-sorrindo/copy_2AB87641') for f in ("reels/2026-12-23-carta/montar.py", "reels/2026-12-23-mensagem-natal/montar.py", "eventos/2026-12-video-tv-equipe/montar.py")]
S += [("reels/2026-12-23-carta/montar.py", f'T / "IMG_{n}.MOV"', f'T / "BRUTO/2026-12-10_Danca-da-equipe_vertical/IMG_{n}.MOV"') for n in (3092, 3095)]
for f, a, b in S:
    t = (C / f).read_bytes().decode("utf8")
    if b not in t: print(f, t.count(a)); (C / f).write_bytes(t.replace(a, b).encode("utf8"))
print(len(reg), "registros;", "soltos na raiz:", [p.name for p in D.iterdir() if p.is_file()])
