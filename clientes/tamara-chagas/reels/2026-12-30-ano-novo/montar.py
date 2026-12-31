"""Mensagem de Ano Novo da Dra. Tamara (30/12/2026). Pedido da Talyta: assets, zoom in/out, efeitos, equipe em camada, câmera lenta, música emocionante.
Camadas: cenário > vídeo da equipe ou título > Dra. Tamara recortada > legenda. uso: python prep.py fr|masc k n|meio|cenas ; python montar.py quadros t1 t2.. | video | som"""
import io, json, pathlib, subprocess, sys, numpy as np
from prep import FF, A, Q, CENAS, MASC
from PIL import Image
from playwright.sync_api import sync_playwright
FPS, FALA, TOTAL = 24, 91.3, 98.4; MARCA = A.parent.parent / "marca"
# "#" = título (linha 1 | linha 2, *dourado*)
T = """Mais um ano|chega ao fim
e, com ele,|a oportunidade
#de olhar|*para trás*
e reconhecer|o quanto
#*crescemos*
2026 foi um ano|de muitos
#*desafios*
#*conquistas*
#*amadurecimento*
#e muito|*aprendizado*
Nem tudo aconteceu|como nós planejamos,
mas cada experiência
contribuiu para que
#chegássemos|*até aqui*
Hoje, mais do que
celebrar o fim|de um ciclo,
celebramos|a oportunidade
#de *começar*|*outro*
Que em 2027
#tenhamos|*coragem*
para tirar os sonhos|do papel,
#*sabedoria*
para enfrentar|os desafios
#e *fé*
para compreender
#que tudo tem|*o seu tempo*
Que seja um ano
#de muita|*prosperidade*
#de muita|*saúde*
#novas|*oportunidades*
e motivos sinceros
#para|*agradecer*
Que a gente aprenda
a respeitar
#o próprio|*tempo*
a celebrar
#as pequenas|*conquistas*
e não perder
#*esperança*
diante|das dificuldades.
Não sabemos
o que o próximo ano|nos reserva,
mas seguimos|com a certeza
#que *Deus*
se fará presente
#em cada *passo*
da nossa|caminhada.
Que 2027 seja
#*maior*
do que os|nossos medos
#e ainda|*mais bonito*
do que os|nossos planos.
Em meu nome,
#em nome de toda|a minha *equipe*
eu desejo a você
#um ano|*abençoado*
#feliz|*ano novo!*""".split("\n")
def monta():
    w = [x for s in json.loads((Q / "an2.json").read_text(encoding="utf-8")) for x in s["w"]]
    w = [x for x in w if x[0] not in (8.32, 74.86)]; k = next(i for i, x in enumerate(w) if "deixar" in x[2]); x = w[k]; w[k:k + 1] = [[x[0], x[0] + .15, "se"], [x[0] + .15, x[1], "fará"]]
    n = lambda s: s.strip(" .,!").lower(); ch = []; k = 0
    for l in T:
        h = l[0] == "#"; l = l.lstrip("#"); ls = []
        for li in l.split("|"):
            ws = []; g = False
            for t in li.split():
                if t[0] == "*": g = True
                c = t.strip("*"); a, b, o = w[k]; k += 1
                if n(c) != n(o): print("legenda ≠ fala:", c, "|", o)
                ws.append(dict(t=c, a=round(a, 2), g=g)); fim = b
                if t[-1] == "*": g = False
            ls.append(ws)
        ch.append(dict(h=h, l=ls, a=ls[0][0]["a"], b=round(fim, 2)))
    assert k == len(w), (k, len(w)); ch[0]["a"] = .12
    for c in ch:
        if c["l"][0][0]["t"] in ("Que", "Não", "Hoje,") and c["a"] > 1: c["a"] += .15
    for i, c in enumerate(ch): c["f"] = round(min(c["b"] + .55, ch[i + 1]["a"] - .03), 2) if i + 1 < len(ch) else TOTAL
    return ch
CH = monta()
# movimentos de câmera na fala: (início, zoom de partida, zoom de chegada)
Z = [(0, 1.16, 1.02), (8.45, 1.0, 1.1), (15.15, 1.03, 1.17), (21.3, 1.16, 1.03), (28.35, 1.0, 1.1), (33.95, 1.06, 1.18), (39.55, 1.18, 1.02), (46.7, 1.05, 1.05), (51.45, 1.02, 1.13), (58.35, 1.1, 1.24), (62.9, 1.14, 1.0), (67.6, 1.04, 1.16), (74.05, 1.0, 1.12), (78.2, 1.12, 1.18), (82.2, 1.1, 1.02), (86.6, 1.02, 1.12), (89.95, 1.1, 1.0)]
ATRAS = [(.1, 3.3, "2026"), (28.95, 31.75, "2027")]
CSS = """*{margin:0;box-sizing:border-box}body{width:1080px;height:1920px;overflow:hidden;background:#0d0908;position:relative}
.q,.cn,#gr,#es,canvas,#luz,#vin{position:absolute;left:0;top:0;width:1080px;height:1920px}.q{transform-origin:540px 660px;filter:contrast(1.05) saturate(.93) brightness(1.05)}
.cn{overflow:hidden}.cheia img,.atras img{position:absolute;width:1080px;height:1920px;filter:sepia(.12) contrast(1.03)}.atras img{filter:sepia(.18) brightness(.8)}
.grade{background:#140d0b}.grade img{position:absolute;width:352px;height:472px;filter:sepia(.12) brightness(.97);border-radius:10px}
.cards img{position:absolute;width:520px;height:694px;border:12px solid #fffaf0;border-radius:6px;box-shadow:0 34px 80px rgba(0,0,0,.6);filter:sepia(.1)}
#k{-webkit-mask-image:linear-gradient(90deg,transparent,#000 5%,#000 95%,transparent)}#gr{background:linear-gradient(180deg,rgba(0,0,0,0) 46%,rgba(8,3,4,.45) 70%,rgba(8,3,4,.82))}#es{background:rgba(12,6,4,.55)}#vin{background:radial-gradient(ellipse at 50% 42%,rgba(0,0,0,0) 55%,rgba(0,0,0,.42))}
#luz{mix-blend-mode:screen;background:radial-gradient(ellipse 620px 1500px at 50% 50%,rgba(255,176,84,.85),rgba(255,120,40,.28) 45%,rgba(0,0,0,0) 72%)}
.at{position:absolute;left:0;right:0;top:60px;text-align:center;font:400 500px/1 Anton;letter-spacing:-.01em;color:#F8DFA8;text-shadow:0 10px 60px rgba(60,20,0,.55)}
.c{position:absolute;left:40px;right:40px;bottom:440px;text-align:center;color:#fff;font:600 60px/1.16 Montserrat;text-shadow:0 3px 18px rgba(0,0,0,.75),0 0 4px rgba(0,0,0,.4)}
.h .p{font:700 46px/1.2 Montserrat;letter-spacing:.1em;text-transform:uppercase;margin-bottom:8px}.h .m{font:400 170px/1.08 Anton;text-transform:uppercase;white-space:nowrap}.h .m>i{display:inline-block;font-style:normal}
.g{color:#F6D48F}.c i{font-style:normal}.c span{display:inline-block}#lg{position:absolute;left:50%;bottom:235px;height:150px;transform:translateX(-50%)}"""
def pagina():
    dv = ""
    for i, c in enumerate(CH):
        dv += f'<div class="c {"h" if c["h"] else ""}" id="c{i}">'
        for j, l in enumerate(c["l"]):
            gr = c["h"] and (len(c["l"]) == 1 or j == len(c["l"]) - 1)
            dv += f'<div class="{"m" if gr else "p" if c["h"] else ""}"><i>' + " ".join(f'<span class="{"g" if w["g"] else ""}" id="c{i}_{j}_{m}">{w["t"]}</span>' for m, w in enumerate(l)) + "</i></div>"
        dv += "</div>"
    tr = fr = ""; cd = []
    for i, (a, b, tp, ms) in enumerate(CENAS):
        x = f'<div class="cn {tp}" id="n{i}">' + "".join(f'<img id="n{i}_{j}">' for j in range(len(ms))) + "</div>"
        if tp in ("atras", "grade"): tr += x
        else: fr += x
        cd.append(dict(a=a, b=b, tp=tp, n=[len(list((Q / f"cx{i}_{j}").glob("*.jpg"))) for j in range(len(ms))]))
    at = "".join(f'<div class=at id="a{i}">{t}</div>' for i, (_, _, t) in enumerate(ATRAS)); mk = [int(p.stem) for p in (Q / "mk").glob("*.webp")]
    js = f"const C={json.dumps(CH)},K={json.dumps(cd)},Z={json.dumps(Z)},AT={json.dumps(ATRAS)},MK=new Set({mk}),F={FALA},TT={TOTAL},NF={len(list((Q / 'fr').glob('*.jpg')))};" + """
const $=i=>document.getElementById(i),cl=x=>Math.max(0,Math.min(1,x)),pr=(t,a,b)=>cl((t-a)/(b-a)),io=x=>x*x*(3-2*x),ou=x=>1-Math.pow(1-x,3),mix=(a,b,x)=>a+(b-a)*x;
function ajusta(){document.querySelectorAll('.h .m>i').forEach(e=>{let s=230;do{s-=4;e.parentNode.style.fontSize=s+'px'}while(e.offsetWidth>950)});document.querySelectorAll('.c').forEach(e=>e.style.display='none')}
let s0=7;const rnd=()=>(s0=(s0*16807)%2147483647)/2147483647,PO=[...Array(90)].map(()=>[rnd()*1080,rnd()*2100,2+rnd()*9,20+rnd()*70,rnd()*6.28,.25+rnd()*.75]);
async function im(e,s,ds){if(e._s!==s){e._s=s;e.src=s;ds.push(e.decode())}}
async function render(t){const ds=[];let i=0;while(i+1<Z.length&&Z[i+1][0]<=t)i++;const fz=i+1<Z.length?Z[i+1][0]:F,x=pr(t,Z[i][0],fz);let z=mix(Z[i][1],Z[i][2],io(x)*.5+x*.5);
 const f=Math.min(NF,Math.floor(Math.min(t,F)*24+1e-6)+1);let atr=0,front=0,luz=0,gd=0,ga=0,temat=0;
 K.forEach((n,i)=>{const e=$('n'+i),pe=n.tp!='cheia'&&n.tp!='cards',ant=i&&Math.abs(K[i-1].b-n.a)<.01&&K[i-1].tp==n.tp,nx=i+1<K.length&&Math.abs(K[i+1].a-n.b)<.01;let o=(ant?(t>=n.a?1:0):io(pr(t,n.a-.16,n.a+.16)))*(nx?(t<n.b?1:0):n.b>98?1:1-io(pr(t,n.b-.16,n.b+.16)));
  e.style.display=o>0?'':'none';e.style.opacity=n.tp=='cards'?1:o;if(o<=0)return;if(pe){atr=Math.max(atr,o)}else if(n.tp=='cards')$('es').dataset.o=o;else front=Math.max(front,o);if(n.tp=='atras')ga=io(pr(t,n.a-.15,n.a+.7))*(1-io(pr(t,n.b-.45,n.b+.16)));if(n.tp=='grade')gd=io(pr(t,n.a-.1,n.a+.55))*(1-io(pr(t,n.b-.35,n.b+.16)));
  const y=(t-n.a)/(n.b-n.a);n.n.forEach((N,j)=>{const m=$('n'+i+'_'+j);im(m,`cx${i}_${j}/${String(Math.max(1,Math.min(N,Math.floor((t-n.a+.16)*24)+1))).padStart(3,'0')}.jpg`,ds);
   if(n.tp=='cheia')m.style.transform=`scale(${i%2?mix(1.13,1.02,y):mix(1.02,1.13,y)})`;if(n.tp=='atras')m.style.transform=`scale(${mix(1.16,1.04,y)})`;
   if(n.tp=='grade'){const c=j%3,l=Math.floor(j/3),q=ou(pr(t,n.a-.1+j*.045,n.a+.4+j*.045));m.style.left=(4+c*360)+'px';m.style.top=(4+l*480)+'px';m.style.opacity=q;m.style.transform=`scale(${.8+.2*q})`}
   if(n.tp=='cards'){const q=ou(pr(t,n.a+j*.42,n.a+j*.42+.7)),sai=io(pr(t,n.b-.22,n.b+.16)),P=[[40,120,-6],[520,330,5],[190,640,-2]][j];m.style.left=P[0]+'px';m.style.top=P[1]+'px';m.style.opacity=cl(q*1.6)*(1-sai);m.style.transform=`translateY(${(1-q)*380-sai*90}px) rotate(${P[2]*(1+(1-q)*1.6)}deg) scale(${mix(.98,1.05,y)})`}});
  });
 const cd=K.find(n=>n.tp=='cards');$('es').style.opacity=io(pr(t,cd.a-.1,cd.a+.4))*(1-io(pr(t,cd.b-.2,cd.b+.16)));
 AT.forEach((a,i)=>{const e=$('a'+i),o=io(pr(t,a[0],a[0]+.35))*(1-io(pr(t,a[1]-.3,a[1])));e.style.display=o>0?'':'none';if(o>0){temat=1;e.style.opacity=o;e.style.transform=`translateY(${(1-ou(pr(t,a[0],a[0]+.9)))*150}px) scale(${1+.05*pr(t,a[0],a[1])})`}});
 z=mix(mix(z,.84,ga),.66,gd);const ty=gd*430+ga*204,T=`translateY(${ty}px) scale(${z})`,s=String(f).padStart(5,'0');$('v').style.transform=T;im($('v'),'fr/'+s+'.jpg',ds);
 const usa=(atr>0||temat)&&MK.has(f);$('k').style.display=usa?'':'none';if((atr>0||temat)&&!MK.has(f)&&t<F)console.warn('sem recorte '+f);if(usa){$('k').style.transform=T;im($('k'),'mk/'+s+'.webp',ds)}
 for(const a of [5.75,25.2,43.4,84.1,91.3,48.5,8.45,15.15,28.3])luz=Math.max(luz,Math.sin(Math.PI*pr(t,a-.32,a+.4)));$('luz').style.opacity=luz*.6;let lx=0;for(const a of [5.75,25.2,43.4,84.1,91.3,48.5,8.45,15.15,28.3])if(t>a-.35&&t<a+.45)lx=pr(t,a-.32,a+.4);$('luz').style.transform=`translateX(${mix(-900,900,lx)}px) rotate(12deg)`;
 const g=$('po').getContext('2d');g.clearRect(0,0,1080,1920);const op=Math.max(.8*(1-io(pr(t,2.6,4))),io(pr(t,28.7,29.4))*(1-io(pr(t,31.4,32.2))),.6*io(pr(t,69.9,70.6))*(1-io(pr(t,73.6,74.3))),io(pr(t,89.7,90.6)));
 if(op>0){g.globalCompositeOperation='lighter';PO.forEach(p=>{const y=((p[1]-t*p[3])%2100+2100)%2100-90,x=p[0]+Math.sin(t*.7+p[4])*34,a=op*p[5]*(.45+.55*Math.sin(t*2.1+p[4]*3)**2),G=g.createRadialGradient(x,y,0,x,y,p[2]*2.4);G.addColorStop(0,`rgba(255,226,160,${a})`);G.addColorStop(.35,`rgba(255,196,104,${a*.5})`);G.addColorStop(1,'rgba(255,170,60,0)');g.fillStyle=G;g.fillRect(x-30,y-30,60,60)})}
 C.forEach((c,i)=>{const e=$('c'+i),on=t>=c.a-.05&&t<c.f,u=i==C.length-1;e.style.display=on?'':'none';if(!on)return;e.style.opacity=u?1-io(pr(t,TT-.9,TT-.2)):1-io(pr(t,c.f-.1,c.f));
  c.l.forEach((l,j)=>l.forEach((w,m)=>{const q=c.h?pr(t,w.a-.06,w.a+.38):pr(t,c.a-.05,c.a+.16),k=ou(q),s=$(`c${i}_${j}_${m}`);s.style.opacity=cl(q*1.8);s.style.transform=c.h?`translateY(${(1-k)*46}px) scale(${1+.08*(1-k)})`:`translateY(${(1-k)*14}px)`;s.style.filter=c.h&&q<1?`blur(${(1-k)*9}px)`:''}))});
 const l=ou(pr(t,93.2,94.4))*(1-io(pr(t,TT-.9,TT-.2)));$('lg').style.opacity=l;$('pt').style.opacity=io(pr(t,TT-1,TT-.08));await Promise.all(ds)}"""
    (Q / "p.html").write_text(f"""<!doctype html><meta charset=utf8><link href="https://fonts.googleapis.com/css2?family=Anton&family=Montserrat:wght@600;700&display=block" rel=stylesheet><style>{CSS}</style>
<img id=v class=q>{tr}{at}<img id=k class=q>{'<div id=es></div>'}{fr}<div id=luz></div><div id=vin></div><div id=gr></div><canvas id=po width=1080 height=1920></canvas>{dv}<img id=lg src="{(MARCA / 'logo-claro-recortado.png').as_uri()}"><div id=pt class=cn style="background:#000;opacity:0"></div><script>{js}</script>""", encoding="utf-8")
def abre(p):
    b = p.chromium.launch(); g = b.new_page(viewport={"width": 1080, "height": 1920}); g.on("pageerror", lambda e: print("ERRO", e, flush=True)); g.on("console", lambda m: print(m.text, flush=True))
    g.goto((Q / "p.html").as_uri()); g.wait_for_load_state("networkidle"); g.evaluate("Promise.all(['400 90px Anton','600 60px Montserrat','700 46px Montserrat'].map(f=>document.fonts.load(f))).then(ajusta)"); return g
def quadros(ts, nome="amostra.jpg"):
    n = 8; c = Image.new("RGB", (240 * n, 427 * -(-len(ts) // n)))
    with sync_playwright() as p:
        g = abre(p)
        for i, t in enumerate(ts): g.evaluate("t=>render(t)", t); c.paste(Image.open(io.BytesIO(g.screenshot(type="jpeg", quality=88))).resize((238, 424)), (240 * (i % n), 427 * (i // n)))
    c.save(Q / nome, quality=88)
def parte(k, n):
    N = round(TOTAL * FPS); ff = subprocess.Popen([FF, "-v", "error", "-y", "-f", "image2pipe", "-c:v", "mjpeg", "-r", str(FPS), "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-c:v", "libx264", "-threads", "2", "-crf", "18", "-preset", "veryfast", "-maxrate", "12M", "-bufsize", "24M", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", str(Q / f"p{k}.mp4")], stdin=subprocess.PIPE)
    with sync_playwright() as p:
        g = abre(p)
        for f in range(N * k // n, N * (k + 1) // n): g.evaluate("t=>render(t)", f / FPS); ff.stdin.write(g.screenshot(type="jpeg", quality=94))
    ff.stdin.close(); assert ff.wait() == 0; print("parte", k, flush=True)
def ler(c): return np.frombuffer(subprocess.run([FF, "-v", "error"] + c + ["-ac", "2", "-ar", "48000", "-f", "f32le", "-"], capture_output=True, check=True).stdout, "f4").reshape(-1, 2).astype(float)
def som(saida):
    S = 48000; n = int(TOTAL * S); t = np.arange(n) / S; dB = lambda x: round(float(20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-6)), 1)
    v = ler(["-i", str(Q / "an.mov"), "-t", str(FALA + .1), "-af", "highpass=f=80,afftdn=nr=9:nf=-42,equalizer=f=3200:t=q:w=1:g=2,acompressor=threshold=-22dB:ratio=2.2:attack=8:release=160,loudnorm=I=-16:TP=-1.5:LRA=11"]); voz = np.zeros((n, 2)); voz[:len(v)] = v[:n]; q = int(.12 * S); voz[len(v) - q:len(v)] *= np.linspace(1, 0, q)[:, None]
    # Elegant Piano a partir de 8 s: a parte mais cheia da música (72-104 s) cai do "não sabemos o que o próximo ano nos reserva" até o fim
    m = ler(["-ss", "8", "-t", str(TOTAL + 1), "-i", str(MARCA / "audio/elegant-piano-leberch-pixabay.mp3"), "-af", "aecho=0.85:0.5:70|130|210:0.2|0.14|0.1"])[:n]
    e = np.sqrt(np.convolve((m ** 2).mean(1)[::480], np.ones(700) / 700, "same") + 1e-9); e = np.interp(t, np.arange(len(e)) / 100, 20 * np.log10(e))
    alvo = np.interp(t, [0, 3, 20, 60, 74, 89.8, 91.1, 92.3, TOTAL - 2.2, TOTAL], [-24, -25, -25, -24, -23, -22.5, -23.5, -11.5, -11.5, -12]); m *= (10 ** ((alvo - e) * .85 / 20))[:, None]; m *= np.interp(t, [0, .6, TOTAL - 2, TOTAL], [0, 1, 1, 0])[:, None]
    W = next((A.parent / "2026-10-08-feira-perguntas/edicao/public/sfx").glob("whoosh-grave.wav")); w = ler(["-i", str(W)]); w *= .12 / np.sqrt((w ** 2).mean()); fx = np.zeros((n, 2)); pk = int(np.abs(w).sum(1).argmax())
    for a, g in ((5.75, .45), (25.2, .45), (28.95, .5), (43.4, .45), (48.5, .4), (84.1, .55), (91.55, .5)): i = max(0, int(a * S) - pk); k = min(len(w), n - i); fx[i:i + k] += w[:k] * g
    x = np.tanh((voz + m + fx) * 1.4) * .88; print("voz", dB(voz[S:80 * S]), "música", [dB(m[a * S:(a + 6) * S]) for a in range(0, 97, 8)], "fim", dB(m[92 * S:97 * S]), "pico", round(float(abs(x).max()), 2))
    (Q / "som.f32").write_bytes(x.astype("f4").tobytes())
    if saida: subprocess.run([FF, "-v", "error", "-y", "-i", str(Q / "mudo.mp4"), "-f", "f32le", "-ar", "48000", "-ac", "2", "-i", str(Q / "som.f32"), "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-t", str(TOTAL), "-movflags", "+faststart", str(A / saida)], check=True)
if __name__ == "__main__":
    c = sys.argv[1]
    if c == "quadros": pagina(); quadros([float(x) for x in sys.argv[2:]])
    elif c == "parte": parte(int(sys.argv[2]), int(sys.argv[3]))
    elif c == "som": som(sys.argv[2] if len(sys.argv) > 2 else None)
    elif c == "video":
        pagina(); n = 5; ps = [subprocess.Popen([sys.executable, __file__, "parte", str(k), str(n)]) for k in range(n)]; assert not any([p.wait() for p in ps])
        (Q / "l.txt").write_text("".join(f"file 'p{k}.mp4'\n" for k in range(n))); subprocess.run([FF, "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(Q / "l.txt"), "-c", "copy", str(Q / "mudo.mp4")], check=True); som(sys.argv[2]); print("pronto")
