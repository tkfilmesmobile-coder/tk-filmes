"""Mensagem de Natal da Dra. Tamara pra câmera (23/12/2026), no estilo da referência (Dra. Janaina): legenda fina no centro,
palavra-chave grande em serifa itálica, avanço lento que recomeça a cada frase, base escurecida, logo no fim.
Uso: python montar.py quadros t1 t2... | video | som"""
import io, json, pathlib, subprocess, sys
import imageio_ffmpeg
from PIL import Image
from playwright.sync_api import sync_playwright
FF = imageio_ffmpeg.get_ffmpeg_exe(); AQUI = pathlib.Path(__file__).resolve().parent; Q = AQUI / "_q"; MARCA = AQUI.parent.parent / "marca"
FPS, INI, FIMV = 24, .45, 77.0; FECHO = FIMV - INI; TOTAL = FECHO + 3.6
# um trecho por linha; "#" = destaque (| quebra linha, *grande*); "/" no início = começa um avanço novo da câmera
T = """/Quando eu olho
para tudo que
#*vivemos*|neste ano
/eu percebo que
as nossas
#maiores|*conquistas*
vão muito
#além de|*resultados.*
/Elas estão
#nas *pessoas*
que fizeram parte
da nossa caminhada,
/#em cada|*história*
que conhecemos
#e em cada|*família*
que depositou
#a sua|*confiança*
no nosso trabalho.
/Nesse Natal
eu quero
#*agradecer*|especialmente a vocês
que confiaram em mim
e em toda a
#minha *equipe.*
/Por trás
#de cada|*atendimento,*
#de cada|*ligação,*
#de cada|*processo,*
/existem
#*pessoas*
que também têm
#suas *famílias,*
#seus *sonhos*
#e as suas|próprias *lutas.*
/Pessoas que saem
de casa todos os dias
deixando um
#pedacinho|da sua *vida*
/para dedicar tempo,
#*cuidado*|e atenção
à história de
#outras *famílias.*
/E é isso que torna
o nosso trabalho
tão especial,
#*pessoas*|cuidando de *pessoas.*
/Encerro este ano
com um coração
#cheio de|*gratidão,*
/por aquelas que
#caminham|ao meu *lado,*
por aquelas que
#*confiam*|em nós
/e por tudo que
#*Deus*|nos permitiu
viver até aqui hoje.
/#Que neste|*Natal*
não nos falte
#*amor,*
não nos falte
#saúde, *fé*
/e principalmente
a presença de quem
#mais *amamos.*
/#Da nossa|*família*
#para a|*sua* família,
#um *Feliz Natal!*""".split("\n")
def monta():
    w = [x for s in json.loads((Q / "n2.json").read_text(encoding="utf-8")) for x in s["w"]]; k = 0; ch = []
    w = [x for x in w if x[0] != 40.94]  # ela emenda "tempo e cuida(do) a atenção"; legenda: "tempo, cuidado e atenção"
    for l in T:
        z = l[0] == "/"; l = l.lstrip("/"); h = l[0] == "#"; l = l.lstrip("#"); ls = []
        for li in l.split("|"):
            ws = []; g = False
            for t in li.split():
                if t[0] == "*": g = True
                a, b, orig = w[k]; k += 1; c = t.strip("*"); n = lambda s: s.strip(" .,!").lower()
                if n(c) != n(orig): print("legenda ≠ transcrição:", c, "|", orig.strip())
                ws.append(dict(t=c, a=round(a - INI, 2), b=round(b - INI, 2), g=g))
                if t[-1] == "*": g = False
            ls.append(ws)
        ch.append(dict(z=z, h=h, l=ls, a=ls[0][0]["a"], b=ls[-1][-1]["b"]))
    assert k == len(w), (k, len(w)); ch[0]["a"] = .1; ch[0]["l"][0][0]["a"] = .15
    for i, c in enumerate(ch): c["f"] = min(c["b"] + .45, ch[i + 1]["a"] - .04) if i + 1 < len(ch) else FECHO
    return ch
CH = monta()
T0 = pathlib.Path("G:/Meu Drive/Tamara Chagas"); BR = T0 / "CONTEÚDO/B-ROLL"; RC = BR / "03_RECEPCAO-CHEIA_so-com-autorizacao"
REC, CLI, FAC = BR / "02_EQUIPE-TRABALHANDO/EQUIPE_recepcao-parede-do-logo_03_usar-ate-9s.MOV", RC / "RECEPCAO_cliente-de-rosto-visivel_05.MOV", BR / "05_LOCALIZACAO-FACHADA-RUA/LOCAL_fachada_01.MOV"
EQ = T0 / "BRUTO/2026-12-14_Retratos-da-equipe-sorrindo/copy_2AB87641-BE37-4EFA-8195-AF83D374943B.mov"; NAT = T0 / "CONTEÚDO/2026-11 NOVEMBRO/REELS/Natal 2026 - video oficial da decoracao VERTICAL v3 cinematografico (EDITADO).mp4"
FT = MARCA / "fotos"
# cenas por cima da fala: (entra, sai [tempo da gravação], tipo, material). cheia = vídeo vertical; o nº final é a altura (0-1) onde começa
# o desfoque dos clientes da recepção (sem autorização de imagem confirmada, ninguém fica reconhecível). tres = 3 horizontais inteiros.
CENAS = [(8.2, 12.15, "cheia", [(RC / "RECEPCAO_cheia_01.MOV", .6, 1, .33)]), (12.15, 14.1, "cheia", [(RC / "RECEPCAO_cheia_02.MOV", .2, .9, .28)]),
 (14.1, 17.75, "cheia", [(RC / "RECEPCAO_cheia_04.MOV", .3, .95, .27)]), (22.8, 24.4, "cheia", [(REC, 3.5, .95, 0)]),
 (24.95, 26.15, "cheia", [(REC, .3, 1, 0)]), (26.15, 27.35, "larga", [(EQ, 1.7, 1, 0)]), (27.35, 28.45, "cheia", [(REC, 5.9, 1, 0)]),
 (29.2, 34.9, "tres", [(EQ, 6.4, .6, 0), (EQ, 10.9, .7, 0), (EQ, 29.7, .7, 0)]), (35.45, 37.75, "cheia", [(FAC, .1, .9, 0)]),
 (40.4, 42.8, "cheia", [(CLI, 11.35, .65, 0)]), (42.8, 44.7, "cheia", [(RC / "RECEPCAO_cheia_03.MOV", 1.6, .9, .31)]),
 (48.0, 50.2, "cheia", [(CLI, 1.75, .85, 0)]), (55.0, 57.75, "tres", [(EQ, 22.2, 1, 0), (EQ, 17.2, 1, 0), (EQ, 45.0, 1, 0)]),
 (57.75, 60.4, "cheia", [(CLI, 7.35, .8, 0)]), (65.0, 67.1, "cheia", [(NAT, 30.3, .8, 0)]),
 (72.6, 75.6, "fotos", [FT / "vlog-natal/ep02-6643.jpg", FT / "b-roll/equipe-08-recepcao-logo.jpg", FT / "vlog-natal/ep02-6643-70.jpg"])]
def cenas():
    import numpy as np
    ps = []
    import os; so = os.environ.get("SO", "").split(",")
    for i, (a, b, tp, ms) in enumerate(CENAS):
        if so != [""] and str(i) not in so: continue
        for j, m in enumerate(ms):
            if tp == "fotos": Image.open(m).convert("RGB").resize((660, 1173) if Image.open(m).height / Image.open(m).width > 1.6 else (660, 880)).save(Q / f"foto{j}.jpg", quality=93); continue
            f, ini, v, bl = m; o = Q / f"cx{i}_{j}"; o.mkdir(exist_ok=True); [x.unlink() for x in o.glob("*.jpg")]
            w, h = {"cheia": (1080, 1920), "larga": (1080, 608), "tres": (1080, 640)}[tp]; d = (b - a + .5) * v
            vf = f"scale={w}:{h}:force_original_aspect_ratio=increase:out_range=pc,crop={w}:{h},setpts=PTS/{v}," + ("minterpolate=fps=24:mi_mode=mci:mc_mode=aobmc:vsbmc=1" if v < .8 else "fps=24")
            c = [FF, "-v", "error", "-y", "-threads", "2", "-ss", str(ini), "-t", f"{d:.2f}", "-i", str(f)]
            if bl:
                y = np.clip((np.arange(h) / h - bl) / .05, 0, 1); Image.fromarray(np.repeat((y * 255).astype(np.uint8)[:, None], w, 1)).save(Q / f"mk{i}.png")
                c += ["-loop", "1", "-r", "24", "-i", str(Q / f"mk{i}.png"), "-filter_complex", f"[0:v]{vf},format=gbrp,split[x][y];[y]gblur=sigma=19:steps=3[z];[1:v]format=gbrp[k];[x][z][k]maskedmerge,format=yuvj420p", "-shortest"]
            else: c += ["-vf", vf]
            ps.append(subprocess.Popen(c + ["-frames:v", str(int((b - a + .5) * 24)), "-q:v", "2", str(o / "%03d.jpg")]))
            if len(ps) == 5: [p.wait() for p in ps]; ps = []
    [p.wait() for p in ps]
    print({d.name: len(list(d.glob("*.jpg"))) for d in sorted(Q.glob("cx*_*"))})
def pagina():
    dv = ""
    for i, c in enumerate(CH):
        dv += f'<div class="c {"h" if c["h"] else ""}" id="c{i}">' + "".join("<div>" + " ".join(f'<span class="{"g" if w["g"] else ""}" id="c{i}_{j}_{m}">{w["t"]}</span>' for m, w in enumerate(l)) + "</div>" for j, l in enumerate(c["l"])) + "</div>"
    cn = ""
    for i, (a, b, tp, ms) in enumerate(CENAS):
        cn += f'<div class="cn {tp}" id="n{i}">' + ('<i class=fd></i>' if tp in ("fotos", "larga") else "") + "".join(f'<img id="n{i}_{j}"' + (f' src="foto{j}.jpg" class="ft f{j}"' if tp == "fotos" else "") + ">" for j in range(len(ms))) + "</div>"
    cd = [dict(a=round(a - INI, 2), b=round(b - INI, 2), tp=tp, n=[0 if tp == "fotos" else len(list((Q / f"cx{i}_{j}").glob("*.jpg"))) for j in range(len(ms))]) for i, (a, b, tp, ms) in enumerate(CENAS)]
    (Q / "p.html").write_text("""<!doctype html><meta charset=utf8><link href="https://fonts.googleapis.com/css2?family=Jost:wght@300;400&family=Instrument+Serif:ital@1&display=block" rel=stylesheet>
<style>*{margin:0;box-sizing:border-box}body{width:1080px;height:1920px;overflow:hidden;background:#0d0908;position:relative}#v{position:absolute;left:0;top:0;width:1080px;height:1920px;transform-origin:0 0;filter:contrast(1.05) saturate(.94) brightness(1.04)}
#gr{position:absolute;inset:0;background:linear-gradient(180deg,rgba(0,0,0,0) 48%,rgba(8,3,4,.38) 72%,rgba(8,3,4,.72))}
.c{position:absolute;left:50px;right:50px;top:1235px;transform:translateY(-50%);text-align:center;color:#fff;font:300 64px/1.1 Jost;text-shadow:0 2px 14px rgba(0,0,0,.6),0 0 3px rgba(0,0,0,.35);opacity:0}
.h{font:italic 400 100px/.86 'Instrument Serif';letter-spacing:-.025em}.h .g{font-size:158px}span{display:inline-block;padding:.3em .08em;margin:-.3em -.04em}
#fim{position:absolute;inset:0;opacity:0;background:#140d0b}#fim i{position:absolute;inset:0;background:url(arv.jpg) center/cover;filter:brightness(.62)}#fim img{position:absolute;left:50%;top:50%;height:330px;transform:translate(-50%,-50%)}.cn{position:absolute;inset:0;opacity:0;overflow:hidden;background:#140d0b}.cn img{display:block;filter:sepia(.14) saturate(.95) contrast(1.02) brightness(1.02)}.cheia img{width:1080px;height:1920px}
.tres img{width:1080px;height:640px;position:absolute;left:0}.tres img:nth-child(2){top:640px}.tres img:nth-child(3){top:1280px}
.fd{position:absolute;inset:-60px;background:url(arv.jpg) center/cover}.larga img{position:absolute;left:0;top:480px;width:1080px;box-shadow:0 30px 80px rgba(0,0,0,.5)}
.cn .ft{position:absolute;border:16px solid #fffdf8;box-shadow:0 26px 70px rgba(0,0,0,.5)}.f0{left:50px;top:90px;width:560px}.f1{right:45px;top:330px;width:520px}.f2{left:210px;top:860px;width:560px}
#es{position:absolute;inset:0;opacity:0;background:linear-gradient(180deg,rgba(10,4,4,.10),rgba(10,4,4,.2) 40%,rgba(10,4,4,.58) 64%,rgba(10,4,4,.5))}
.t .h,.h.t{font-size:124px}.h.t .g{font-size:204px}.c.t:not(.h){font-size:70px;font-weight:400}
#hl{position:absolute;left:0;right:0;top:215px;text-align:center;color:#fff;font:400 40px/1 Jost;letter-spacing:.34em;text-transform:uppercase;text-shadow:0 2px 16px rgba(0,0,0,.7);opacity:0}#hl b{display:block;font:italic 400 176px/.95 'Instrument Serif';letter-spacing:-.02em;text-transform:none;margin-top:14px}
#ht{position:absolute;left:0;right:0;top:0;height:760px;background:linear-gradient(rgba(10,4,4,.72),rgba(10,4,4,0));opacity:0}</style>
<img id=v><div id=gr></div>CENASHTML<div id=es></div><div id=ht></div><div id=hl>uma mensagem de<b>gratidão</b></div>DV<div id=fim><i></i><img id=lg src="LOGO"></div>
<script>const K=CDADOS,C=DADOS,F=FECHO,$=i=>document.getElementById(i),cl=x=>Math.max(0,Math.min(1,x)),pr=(t,a,b)=>cl((t-a)/(b-a)),io=x=>x*x*(3-2*x),ou=x=>1-Math.pow(1-x,3);
const Z=C.filter(c=>c.z).map(c=>c.a);Z[0]=0;
async function render(t){const f=Math.min(NF,Math.floor(t*24+1e-6)+1),src='fr/'+String(f).padStart(5,'0')+'.jpg';let i=0;while(i+1<Z.length&&Z[i+1]-.06<=t)i++;
 const a=Z[i]-.06,b=i+1<Z.length?Z[i+1]:F,x=pr(t,a,b),z=(i%2?1.055:1)+.075*x+(i==0?.05*(1-ou(pr(t,0,1.1))):0),px=540,py=690,s=1.05;
 $('v').style.transform=`translate(${px-px*z}px,${py-py*z}px) scale(${z}) translate(${-540*(s-1)}px,${-1920*(s-1)}px) scale(${s})`;
 let es=0;const ds=[];K.forEach((n,i)=>{const e=$('n'+i),nx=i+1<K.length&&Math.abs(K[i+1].a-n.b)<.01,o=io(pr(t,n.a-.14,n.a+.14))*(nx?(t>n.b+.16?0:1):1-io(pr(t,n.b-.14,n.b+.14)));e.style.opacity=o;e.style.display=o>0?'':'none';if(o<=0)return;es=Math.max(es,o);
  const x=(t-n.a)/(n.b-n.a+.4),u=n.tp=='cheia'?`scale(${1.02+.07*x})`:'';
  n.n.forEach((N,j)=>{const m=$('n'+i+'_'+j);if(n.tp=='fotos'){const q=ou(pr(t,n.a+j*.45,n.a+j*.45+.8));m.style.opacity=cl(q*1.5);m.style.transform=`translateY(${(1-q)*70}px) rotate(${[-4,3.5,-1.5][j]}deg) scale(${1+.03*x})`;return}
   if(n.tp=='tres'){const q=io(pr(t,n.a+j*.16,n.a+j*.16+.4));m.style.opacity=q}m.style.transform=u||(n.tp=='larga'?`scale(${1+.05*x})`:'');
   const s=`cx${i}_${j}/${String(Math.max(1,Math.min(N,Math.floor((t-n.a+.14)*24)+1))).padStart(3,'0')}.jpg`;if(m._s!==s){m._s=s;m.src=s;ds.push(m.decode())}})});
 $('es').style.opacity=es;const h=io(pr(t,.15,.9))*(1-io(pr(t,3.2,3.8)));$('hl').style.opacity=h;$('ht').style.opacity=h;$('hl').style.transform=`translateY(${(1-ou(pr(t,.15,1.2)))*26}px)`;await Promise.all(ds);
 C.forEach((c,i)=>{const e=$('c'+i),on=t>=c.a-.05&&t<c.f;e.style.display=on?'':'none';if(!on)return;const cb=K.find(n=>c.a+.12>=n.a&&c.a<n.b-.1);e.classList.toggle('t',!!cb);e.style.top=cb&&cb.tp=='tres'?'1280px':cb&&cb.tp=="larga"?"1300px":cb&&cb.tp=="fotos"?"1610px":'';e.style.opacity=io(pr(t,c.a-.05,c.a+.1))*(1-io(pr(t,c.f-.12,c.f)));
  if(!c.h)return;c.l.forEach((l,j)=>l.forEach((w,m)=>{const q=pr(t,w.a-.06,w.a+(w.g?.42:.25)),s=$(`c${i}_${j}_${m}`),k=ou(q);s.style.opacity=cl(q*2.2);s.style.transform=`translateY(${(1-k)*16}px)`;
   s.style.webkitMaskImage=w.g&&q<1?`linear-gradient(100deg,#000 ${k*145-45}%,transparent ${k*145}%)`:''}))});
 const o=io(pr(t,F-.35,F+.35));$('fim').style.opacity=o;const q=ou(pr(t,F+.1,F+1.3));$('lg').style.opacity=q;$('lg').style.filter=`blur(${(1-q)*12}px)`;$('lg').style.transform=`translate(-50%,-50%) scale(${.94+.06*q+.01*(t-F)})`;
 const im=$('v');if(im._s!==src){im._s=src;im.src=src;await im.decode()}}</script>""".replace("DV<", dv + "<").replace("CENASHTML", cn).replace("CDADOS", json.dumps(cd)).replace("LOGO", (MARCA / "logo-claro-recortado.png").as_uri()).replace("DADOS", json.dumps(CH)).replace("F=FECHO", f"F={FECHO}").replace("NF,", f"{len(list((Q / 'fr').glob('*.jpg')))},"), encoding="utf-8")
def extrai(): subprocess.run([FF, "-v", "error", "-y", "-ss", str(INI), "-to", str(FIMV + .4), "-i", str(Q / "n2.mov"), "-vf", f"fps={FPS},scale=out_range=pc", "-q:v", "2", str(Q / "fr/%05d.jpg")], check=True)
def abre(p):
    b = p.chromium.launch(); g = b.new_page(viewport={"width": 1080, "height": 1920}); er = []; g.on("pageerror", lambda e: er.append(str(e)))
    g.goto((Q / "p.html").as_uri()); g.wait_for_load_state("networkidle"); g.evaluate("Promise.all(['300 56px Jost','italic 100px \"Instrument Serif\"'].map(f=>document.fonts.load(f)))"); print(er) if er else 0; return g
def quadros(ts):
    pagina(); n = 6; c = Image.new("RGB", (400 * n, 711 * -(-len(ts) // n)))
    with sync_playwright() as p:
        g = abre(p)
        print("largura máx:", g.evaluate("Math.max(...[...document.querySelectorAll('.c>div')].map(d=>{const r=document.createRange();r.selectNodeContents(d);return r.getBoundingClientRect().width}))"))
        for i, t in enumerate(ts): g.evaluate("t=>render(t)", t); c.paste(Image.open(io.BytesIO(g.screenshot())).convert("RGB").resize((400, 711)), (400 * (i % n), 711 * (i // n)))
    c.save(Q / "amostra.jpg", quality=88)
def parte(k, n):
    N = round(TOTAL * FPS); ff = subprocess.Popen([FF, "-v", "error", "-y", "-f", "image2pipe", "-c:v", "mjpeg", "-r", str(FPS), "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-c:v", "libx264", "-threads", "2", "-crf", "17", "-preset", "medium",
        "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", str(Q / f"p{k}.mp4")], stdin=subprocess.PIPE)
    with sync_playwright() as p:
        g = abre(p)
        for f in range(N * k // n, N * (k + 1) // n): g.evaluate("t=>render(t)", f / FPS); ff.stdin.write(g.screenshot(type="jpeg", quality=95))
    ff.stdin.close(); ff.wait()
def som():
    # crescendo próprio da música cai em 'Encerro este ano...'; sobe nas pausas longas e no fecho
    VM = f'if(lt(t,22),1.0,if(lt(t,50),1.0-0.0187*(t-22),if(lt(t,{FECHO-.4:.2f}),0.476,min(2.4,0.476+1.5*(t-{FECHO-.4:.2f})))))'
    subprocess.run([FF, "-v", "error", "-y", "-i", str(Q / "mudo.mp4"), "-ss", str(INI), "-to", str(FIMV + .08), "-i", str(Q / "n2.mov"), "-ss", "22.5", "-i", str(MARCA / "audio/elegant-piano-leberch-pixabay.mp3"), "-filter_complex",
        f"[1:a]highpass=f=75,afftdn=nr=10:nf=-42,loudnorm=I=-16:TP=-1.5:LRA=11,aresample=48000,afade=in:d=0.08,afade=out:st={FECHO-.1:.2f}:d=0.15,apad[v];"
        f"[2:a]aresample=48000,volume=2dB,aecho=0.85:0.5:70|130|210:0.22|0.15|0.10,volume='{VM}':eval=frame,afade=in:d=0.8,afade=out:st={TOTAL-1.8:.2f}:d=1.8[m];[v][m]amix=inputs=2:duration=longest:normalize=0,alimiter=limit=0.9:level=0[a]",
        "-map", "0:v", "-map", "[a]", "-t", f"{TOTAL:.3f}", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(AQUI / "mensagem-de-natal.mp4")], check=True)
if __name__ == "__main__":
    c = sys.argv[1]
    if c == "quadros":
        if not list((Q / "fr").glob("*.jpg")): extrai()
        quadros([float(x) for x in sys.argv[2:]])
    elif c == "cenas": cenas()
    elif c == "parte": parte(int(sys.argv[2]), int(sys.argv[3]))
    elif c == "som": som()
    elif c == "video":
        pagina(); n = 5; ps = [subprocess.Popen([sys.executable, __file__, "parte", str(k), str(n)]) for k in range(n)]; assert not any([p.wait() for p in ps])
        (Q / "l.txt").write_text("".join(f"file 'p{k}.mp4'\n" for k in range(n))); subprocess.run([FF, "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(Q / "l.txt"), "-c", "copy", str(Q / "mudo.mp4")], check=True); som(); print("OK", TOTAL)
