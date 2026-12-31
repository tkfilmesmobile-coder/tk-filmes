"""Carta de Natal da Dra. Tamara (23/12/2026): envelope abre, papel sobe, as palavras surgem junto com a voz (sem mão),
e depois as lembranças da equipe em fotos vivas. Vertical 1080x1920, 30 fps.
Uso: python montar.py clipes | quadros [t1 t2 ...] | video | som"""
import json, os, pathlib, subprocess, sys
import numpy as np, imageio_ffmpeg
from PIL import Image, ImageFilter
from playwright.sync_api import sync_playwright
FF = imageio_ffmpeg.get_ffmpeg_exe(); AQUI = pathlib.Path(__file__).resolve().parent; Q = AQUI / "_q"; M = Q / "mem"
MARCA = AQUI.parent.parent / "marca"; T = pathlib.Path("G:/Meu Drive/Tamara Chagas"); B = T / "CONTEÚDO/B-ROLL"
MUSICA = MARCA / "audio/elegant-piano-leberch-pixabay.mp3"; FPS = 30
NATAL = T / "CONTEÚDO/2026-11 NOVEMBRO/REELS/Natal 2026 - video oficial da decoracao VERTICAL v3 cinematografico (EDITADO).mp4"
EQ = T / "BRUTO/2026-12-14_Retratos-da-equipe-sorrindo/copy_2AB87641-BE37-4EFA-8195-AF83D374943B.mov"; CLI = B / "03_RECEPCAO-CHEIA_so-com-autorizacao/RECEPCAO_cliente-de-rosto-visivel_05.MOV"
VOZ0 = 3.4                      # a voz entra quando o papel já subiu
PARS = ["Este ano, eu não quero pedir nada, eu quero apenas agradecer, agradecer por cada pessoa que cruzou o nosso caminho, por cada família que passou pelo nosso escritório, por cada história que tivemos o privilégio de conhecer e por cada pessoa que depositou em nós a sua confiança.",
 "Quero agradecer também por aqueles que caminharam ao meu lado, pessoas que todos os dias saem das suas casas, deixam suas famílias e dedicam parte das suas vidas a cuidar da história de outras pessoas.",
 "Este foi um ano de muitas conquistas, desafios e aprendizados, mas aprendi que a verdadeira riqueza está nas pessoas que encontramos pelo caminho, nos laços que construímos e nas vidas que, de alguma forma, conseguimos tocar.",
 "Por isso, neste ano, eu não quero pedir, mas agradecer por tudo que vivemos e por todos que fizeram parte da nossa história.",
 "E nunca nos falte sensibilidade para enxergar o próximo, amor pelo que fazemos e gratidão por tudo aquilo que Deus nos permitiu viver.",
 "Com carinho e coração cheio de gratidão,", "Tamara Chagas."]
# lembranças: (tipo, [(arquivo, início, duração no bruto, velocidade)])   L = horizontal inteiro · P = vertical inteiro
MEM = [("L2", [(EQ, 1.6, 3.9, 1), (EQ, 6.3, 3.5, .9)]), ("P1", [(CLI, 1.75, 2.0, .5)]),
       ("L2", [(EQ, 10.9, 3.9, 1), (EQ, 17.0, 3.4, .88)]), ("P2", [(T / "BRUTO/2026-12-10_Danca-da-equipe_vertical/IMG_3092.MOV", 0, 1.35, .36), (T / "BRUTO/2026-12-10_Danca-da-equipe_vertical/IMG_3095.MOV", 0, 2.9, .75)]),
       ("L2", [(EQ, 22.0, 3.7, 1), (EQ, 29.6, 3.8, 1)]), ("P1", [(CLI, 11.25, 1.75, .44)]),
       ("L3", [(EQ, 36.0, 3.6, 1), (EQ, 45.0, 3.8, 1), (EQ, 50.6, 1.8, .47)]), ("P1", [(NATAL, 8.55, 1.6, .4)])]
PASSO, DURP = 3.0, 4.0
def tempos():
    w = [x for s in json.loads((Q / "n1.json").read_text(encoding="utf-8")) for x in s["w"]]
    tk = [(p, t) for p, par in enumerate(PARS) for t in par.split()]
    assert len(tk) == len(w), (len(tk), len(w))
    for (p, t), x in zip(tk, w):
        a, b = (z.strip(" .,").lower() for z in (t, x[2]))
        if a != b: print("difere:", t, "|", x[2])
    return [dict(p=p, t=t, a=round(VOZ0 + x[0], 2), b=round(VOZ0 + x[1], 2)) for (p, t), x in zip(tk, w)]
W = tempos(); FIMCARTA = W[-1]["b"] + 1.0; MEM0 = FIMCARTA + 1.5; FECHO = MEM0 + PASSO * len(MEM) + .3; TOTAL = FECHO + 4.2
TAM = {"L2": (920, 518), "L3": (800, 450), "P1": (800, 1422), "P2": (450, 800)}
def clipes(so_fundo=False):
    M.mkdir(exist_ok=True)
    ps = []
    for i, (tp, cs) in enumerate([] if so_fundo else MEM):
        if os.environ.get("SO") and str(i) not in os.environ["SO"].split(","): continue
        for j, (f, a, d, v) in enumerate(cs):
            o = M / f"{i}_{j}"; o.mkdir(exist_ok=True)
            for x in o.glob("*.jpg"): x.unlink()
            w, h = TAM[tp]
            suave = f",minterpolate=fps={FPS}:mi_mode=mci:mc_mode=aobmc:vsbmc=1" if v < .8 else f",fps={FPS}"
            ps.append(subprocess.Popen([FF, "-v", "error", "-y", "-threads", "2", "-ss", str(a), "-t", str(d), "-i", str(f), "-vf",
                f"scale={w}:{h}:force_original_aspect_ratio=increase:out_range=pc,crop={w}:{h},setpts=PTS/{v}{suave}", "-q:v", "2", str(o / "%03d.jpg")]))
            if len(ps) == 5: [p.wait() for p in ps]; ps = []
    [p.wait() for p in ps]
    subprocess.run([FF, "-v", "error", "-y", "-ss", "32.5", "-i", str(NATAL), "-frames:v", "1", str(Q / "arv.png")], check=True)
    im = Image.open(Q / "arv.png").convert("RGB").resize((1240, 2204)).filter(ImageFilter.GaussianBlur(16)).point(lambda v: min(255, int(v * 1.55 + 6))); im.save(Q / "arv.jpg", quality=95)
    r = np.random.default_rng(3); n = r.normal(0, 1, (4000, 1000)); g = np.asarray(Image.fromarray((r.random((26, 7)) * 255).astype(np.uint8)).resize((1000, 4000), Image.BICUBIC), float) / 255 - .5
    base = np.array([250, 244, 232.]); px = base + (n * 1.9 + g * 6)[..., None] * [1, 1.05, 1.25]
    Image.fromarray(px.clip(0, 255).astype(np.uint8)).save(Q / "papel.png")
    for d in sorted(M.iterdir()): print(d.name, len(list(d.glob("*.jpg"))), "quadros (precisa ~%d)" % (DURP * FPS))
def pagina():
    fig = ""
    for i, (tp, cs) in enumerate(MEM):
        w, h = TAM[tp]; fig += f'<div class="pg {tp}" id="pg{i}">'
        for j, _ in enumerate(cs): fig += f'<div class="ft"><img id="m{i}_{j}" width={w} height={h}></div>'
        fig += "</div>"
    pars = ""; k = 0
    for p, par in enumerate(PARS):
        s = ""
        for t in par.split(): s += f'<span class="w" id="w{k}">{t if p < 6 else t.rstrip(".")}</span> '; k += 1
        pars += f'<p class="p{p}">{s}</p>'
    nq = {f"{i}_{j}": len(list((M / f"{i}_{j}").glob("*.jpg"))) for i, (_, cs) in enumerate(MEM) for j in range(len(cs))}
    html = """<!doctype html><meta charset=utf8><link href="https://fonts.googleapis.com/css2?family=La+Belle+Aurore&family=Libre+Baskerville:ital@0;1&display=block" rel=stylesheet>
<style>*{margin:0;box-sizing:border-box}body{width:1080px;height:1920px;overflow:hidden;background:#140d0b;position:relative}
#bg{position:absolute;left:-80px;top:-142px;width:1240px;height:2204px;background:url(arv.jpg)}
#esc{position:absolute;inset:0;background:radial-gradient(ellipse at 50% 45%,rgba(20,8,6,.1),rgba(16,6,5,.55))}
.lz{position:absolute;border-radius:50%;background:radial-gradient(circle,rgba(255,214,150,.75),rgba(255,190,110,0) 70%)}
.cam{position:absolute;left:40px;top:0;width:1000px;transform-origin:50% 0}
#papel{width:1000px;padding:110px 84px 150px;background:url(papel.png);border-radius:5px;color:#43262a;font:400 58px/88px 'La Belle Aurore',cursive}
#papel:after{content:"";position:absolute;inset:0;border-radius:5px;box-shadow:inset 0 0 90px rgba(150,110,70,.20)}
#papel img.s{display:block;height:104px;margin:0 auto 54px;opacity:.8}
#papel p{margin-bottom:44px}.p5{padding-top:10px}.p6{font-size:104px;line-height:130px;text-align:center;margin-top:24px}
.w{display:inline-block;opacity:0}.p6 .w{margin:0 6px}
#env{position:absolute;left:100px;top:0;width:880px;height:600px;perspective:1600px}
#env>div,#env svg{position:absolute}
#pg{position:absolute;inset:0}.pg{position:absolute;inset:0;display:flex;align-items:center;justify-content:center;opacity:0}
.L2,.L3{flex-direction:column;gap:56px}.L3{gap:36px}.P2{gap:30px}
.ft{background:#fffdf8;padding:16px;border-radius:3px;box-shadow:0 26px 70px rgba(40,18,10,.45),0 3px 10px rgba(40,18,10,.25)}
.ft img{display:block;filter:sepia(.16) saturate(.95) contrast(.95) brightness(1.05)}
#veu{position:absolute;inset:0;background:radial-gradient(circle at 80% 8%,rgba(255,205,140,.42),rgba(255,205,140,0) 55%),radial-gradient(circle at 10% 95%,rgba(255,170,120,.26),rgba(255,170,120,0) 50%);mix-blend-mode:screen;opacity:0}
#fim{position:absolute;inset:0;background:url(papel.png) 0 0/1080px auto;opacity:0;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:70px}
#fim b{font:400 150px/1 'La Belle Aurore';color:#5a1a26}#fim img{height:250px}</style>
<div id=bg></div><div id=lzs></div><div id=esc></div>
<div id=envA style="position:absolute;inset:0"></div>
<div class=cam id=cam><div id=papel><img class=s src="SIMB">PARS</div></div>
<div id=envB style="position:absolute;inset:0"></div>
<div id=pgs>FIG</div><div id=veu></div>
<div id=fim><b id=fz>Feliz Natal</b><img id=lg src="LOGO"></div>
<script>
const W=WORDS,F0=FIMC,MEM0=M0,FECHO=FE,PASSO=PS,DURP=DP,NQ=NQS,FPS=30,$=i=>document.getElementById(i);
const cl=(x,a=0,b=1)=>Math.max(a,Math.min(b,x)),pr=(t,a,b)=>cl((t-a)/(b-a)),io=x=>x*x*(3-2*x),ou=x=>1-Math.pow(1-x,3),mix=(a,b,x)=>a+(b-a)*x;
// envelope: fundo + aba (atrás do papel quando aberta) e bolso (na frente)
const EV='#eadcc4';
$('envA').innerHTML=`<div id=e1 style="position:absolute;left:100px;width:880px;height:600px;background:#d3c1a3;border-radius:10px;box-shadow:0 50px 90px rgba(0,0,0,.55)"></div>`;
$('envB').innerHTML=`<svg id=e2 style="position:absolute;left:100px" width=880 height=600 viewBox="0 0 880 600"><defs><linearGradient id=g1 x1=0 y1=0 x2=0 y2=1><stop offset=0 stop-color="#efe3ce"/><stop offset=1 stop-color="#e2d2b7"/></linearGradient><filter id=so x="-10%" y="-20%" width="120%" height="140%"><feDropShadow dx=0 dy=-3 stdDeviation=7 flood-color="#5b3a20" flood-opacity=".28"/></filter></defs>
<path d="M0 10 L450 340 L0 600Z" fill="#e6d8bf"/><path d="M880 10 L430 340 L880 600Z" fill="#e6d8bf"/><path d="M0 592 L400 296 Q440 270 480 296 L880 592 Q880 600 868 600 L12 600 Q0 600 0 592Z" fill="url(#g1)" filter="url(#so)"/></svg>`;
const mk=(id,par)=>{const d=document.createElement('div');d.id=id;d.style.cssText='position:absolute;left:100px;width:880px;height:380px;perspective:1800px;perspective-origin:50% 0';
d.innerHTML=`<svg width=880 height=390 viewBox="0 0 880 390" style="transform-origin:50% 0;overflow:visible"><path d="M8 0 L872 0 Q884 4 874 16 L478 346 Q440 374 402 346 L6 16 Q-4 4 8 0Z" fill="#eadcc4" style="filter:drop-shadow(0 6px 9px rgba(70,40,20,.35))"/></svg>`;$(par).appendChild(d)};
mk('ab1','envA');mk('ab2','envB');
const se=document.createElement('div');se.id='selo';se.style.cssText='position:absolute;left:450px;width:180px;height:180px;border-radius:49% 51% 52% 48%/51% 48% 52% 49%;background:radial-gradient(circle at 35% 30%,#93384a,#641a29 55%,#4c111e);box-shadow:0 8px 18px rgba(50,10,15,.5),inset 0 0 0 13px rgba(255,255,255,.05),inset 0 3px 10px rgba(255,200,200,.35),inset 0 -8px 16px rgba(0,0,0,.35);display:flex;align-items:center;justify-content:center';
se.innerHTML='<img src="SIMB2" style="height:88px;opacity:.9">';$('envB').appendChild(se);
let rs=7;const rnd=()=>(rs=(rs*16807)%2147483647)/2147483647,LZ=[];for(let i=0;i<34;i++){const d=document.createElement('div');d.className='lz';const s=14+rnd()*46;d.style.width=d.style.height=s+'px';$('lzs').appendChild(d);LZ.push([d,rnd()*1080,rnd()*1920,rnd()*6.28,.4+rnd()*.9])}
let CY=[],PH=0;
function prep(){PH=$('papel').offsetHeight;const base=$('papel').getBoundingClientRect().top;const wy=W.map((w,i)=>$('w'+i).getBoundingClientRect().top-base);
 const raw=[],N=Math.ceil(TOT*FPS);let k=0;for(let f=0;f<N+60;f++){const t=f/FPS+.35;while(k+1<W.length&&W[k+1].a<=t)k++;raw.push(Math.min(230,900-wy[k]))}
 const s=.75*FPS,R=Math.ceil(s*3),g=[];let G=0;for(let i=-R;i<=R;i++){const v=Math.exp(-i*i/2/s/s);g.push(v);G+=v}
 for(let f=0;f<N;f++){let a=0;for(let i=-R;i<=R;i++)a+=g[i+R]*raw[cl(f+i,0,raw.length-1)];CY.push(a/G)}
 return {PH,linhas:new Set(wy.map(Math.round)).size}}
async function render(t){
 const f=Math.round(t*FPS);
 $('bg').style.transform=`scale(${1.02+t*.0006}) translateY(${Math.sin(t*.12)*14}px)`;
 LZ.forEach(([d,x,y,p,v])=>{d.style.left=x+Math.sin(t*v*.3+p)*18+'px';d.style.top=y+Math.cos(t*v*.25+p)*16+'px';d.style.opacity=.12+.5*(.5+.5*Math.sin(t*v*1.3+p))});
 // envelope
 const ap=io(pr(t,0,.5)),abre=io(pr(t,.95,1.85)),sai=io(pr(t,2.35,3.5)),ey=690+(1-ou(pr(t,-.4,.7)))*50+sai*1500;
 ['envA','envB'].forEach(e=>{$(e).style.opacity=mix(.35,1,ap);$(e).style.display=t<3.7?'':'none'});
 $('e1').style.top=$('e2').style.top=$('ab1').style.top=$('ab2').style.top=ey+'px';
 const ang=abre*178;$('ab2').style.display=ang<90?'':'none';$('ab1').style.display=ang<90?'none':'';
 ['ab1','ab2'].forEach(a=>{const s=$(a).firstChild;s.style.transform=`rotateX(${ang}deg)`;s.style.filter=`brightness(${1-.22*Math.sin(ang*Math.PI/180)-(ang>90?.1:0)})`});
 const sl=io(pr(t,.6,1.0));$('selo').style.top=ey+262+'px';$('selo').style.opacity=1-sl;$('selo').style.transform=`scale(${1+.18*sl})`;
 // papel
 const sobe=io(pr(t,1.7,3.35)),fora=io(pr(t,F0,F0+1.7));let y=mix(ey+26,CY[Math.min(f,CY.length-1)],sobe),s=mix(.8,1,io(pr(t,2.75,3.6)));
 if(t<2.35)y=mix(716,CY[0],sobe);
 const s2=Math.min(1,1700/PH);s=mix(s,s2,fora);y=mix(y,(1920-PH*s2)/2,fora);
 const c=$('cam');c.style.display=t<1.0?'none':'';c.style.transform=`translateY(${y}px) scale(${s})`;
 c.style.clipPath=t<3.7?`inset(0 -60px ${Math.max(-60,PH-(ey+585-y)/s)}px -60px)`:'none';
 const lem=io(pr(t,MEM0-.3,MEM0+1.2));c.style.filter=lem>0?`blur(${lem*13}px) brightness(${1-.1*lem})`:'';c.style.opacity=1-.25*lem;
 W.forEach((w,i)=>{const e=$('w'+i),d=cl((w.b-w.a)*1.25,.45,.95),p=pr(t,w.a-.08,w.a-.08+d);
  if(e._p===p)return;e._p=p;const q=io(p);e.style.opacity=cl(q*1.6);e.style.filter=p>0&&p<1?`blur(${(1-q)*3}px)`:'';
  const m=p>0&&p<1?`linear-gradient(90deg,#000 ${q*140-40}%,transparent ${q*140}%)`:'';e.style.webkitMaskImage=m});
 // lembranças
 const ds=[];document.querySelectorAll('.pg').forEach((g,i)=>{const a=MEM0+i*PASSO,ul=i==MEMN-1,o=io(pr(t,a,a+1.1))*(ul?1:1-io(pr(t,a+PASSO,a+PASSO+.9)));g.style.opacity=o;g.style.display=o>0?'':'none';if(o<=0)return;
  const x=(t-a)/DURP;g.style.filter=o<1?`blur(${(1-o)*14}px)`:'';g.style.transform=`scale(${1+.045*x})`;
  [...g.children].forEach((c,j)=>{const r=[[-1.6,1.4],[1.1],[1.3,-1.5],[-1.4,1.6],[-1.2,1.7],[-1.1],[-1.3,1.2,-1],[0.9]][i][j];c.style.transform=`translate(${(j%2?1:-1)*(g.children.length>1&&!g.classList.contains('P2')?14:0)}px,${(1-ou(pr(t,a+j*.18,a+j*.18+1.6)))*46}px) rotate(${r}deg)`;
   const im=c.firstChild,n=NQ[i+'_'+j],k=cl(Math.floor((t-a)*FPS)+1,1,n),src=`mem/${i}_${j}/${String(k).padStart(3,'0')}.jpg`;if(im._s!==src){im._s=src;im.src=src;ds.push(im.decode())}})});
 $('veu').style.opacity=lem*(.75+.25*Math.sin(t*.8));
 const fi=io(pr(t,FECHO,FECHO+1.1));$('fim').style.opacity=fi;$('fz').style.opacity=io(pr(t,FECHO+.9,FECHO+1.9));$('lg').style.opacity=io(pr(t,FECHO+1.3,FECHO+2.3));
 await Promise.all(ds)}
</script>"""
    for a, b in {"SIMB2": (MARCA / "simbolo-transparente.png").as_uri(), "SIMB": (MARCA / "simbolo-escuro.png").as_uri(), "LOGO": (MARCA / "logo-escuro-recortado.png").as_uri(), "PARS": pars, "FIG": fig,
                 "WORDS": json.dumps([dict(a=w["a"], b=w["b"]) for w in W]), "FIMC": f"{FIMCARTA:.3f}", "=M0,": f"={MEM0:.3f},", "=FE,": f"={FECHO:.3f},", "=PS,": f"={PASSO},", "=DP,": f"={DURP},",
                 "NQS": json.dumps(nq), "TOT*": f"{TOTAL:.2f}*", "MEMN": str(len(MEM))}.items(): html = html.replace(a, b)
    (Q / "carta.html").write_text(html, encoding="utf-8")
def abre(p):
    b = p.chromium.launch(); g = b.new_page(viewport={"width": 1080, "height": 1920}); er = []; g.on("pageerror", lambda e: er.append(str(e)))
    g.goto((Q / "carta.html").as_uri()); g.wait_for_load_state("networkidle"); g.evaluate("document.fonts.ready"); g.evaluate("document.querySelectorAll('.w').forEach(e=>e.offsetWidth)")
    print(g.evaluate("prep()"), er, flush=True); return b, g
def quadros(ts):
    pagina(); fs = []
    with sync_playwright() as p:
        b, g = abre(p)
        for t in ts: g.evaluate("t=>render(t)", t); fs.append(Image.open(__import__("io").BytesIO(g.screenshot())).convert("RGB").resize((450, 800))) 
    n = min(6, len(fs)); c = Image.new("RGB", (450 * n, 800 * -(-len(fs) // n)))
    for i, x in enumerate(fs): c.paste(x, (450 * (i % n), 800 * (i // n)))
    c.save(Q / "amostra.jpg", quality=88)
def parte(k, n):
    N = round(TOTAL * FPS); a, z = N * k // n, N * (k + 1) // n
    ff = subprocess.Popen([FF, "-v", "error", "-y", "-f", "image2pipe", "-c:v", "mjpeg", "-r", str(FPS), "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-c:v", "libx264", "-threads", "2",
        "-crf", "17", "-preset", "medium", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", str(Q / f"p{k}.mp4")], stdin=subprocess.PIPE)
    with sync_playwright() as p:
        b, g = abre(p)
        for f in range(a, z): g.evaluate("t=>render(t)", f / FPS); ff.stdin.write(g.screenshot(type="jpeg", quality=95))
    ff.stdin.close(); ff.wait()
def som():
    m0 = MEM0 - .8
    subprocess.run([FF, "-v", "error", "-y", "-i", str(Q / "mudo.mp4"), "-i", str(Q / "n1.mov"), "-i", str(MUSICA), "-filter_complex",
        f"[1:a]highpass=f=70,loudnorm=I=-16:TP=-1.5:LRA=11,aresample=48000,adelay={int(VOZ0*1000)}:all=1,apad[v];"
        f"[2:a]loudnorm=I=-18:TP=-2:LRA=11,aresample=48000,volume='if(lt(t,2.6),0.8,if(lt(t,3.6),0.8-0.56*(t-2.6),if(lt(t,{m0:.2f}),0.24,min(1,0.24+0.38*(t-{m0:.2f})))))':eval=frame,afade=in:d=0.6,afade=out:st={TOTAL-2.6:.2f}:d=2.6[m];"
        "[v][m]amix=inputs=2:duration=longest:normalize=0,alimiter=limit=0.9:level=0[a]", "-map", "0:v", "-map", "[a]", "-t", f"{TOTAL:.3f}", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(AQUI / "carta-de-natal.mp4")], check=True)
if __name__ == "__main__":
    c = sys.argv[1]
    if c == "clipes": clipes()
    elif c == "fundo": clipes(True)
    elif c == "quadros": quadros([float(x) for x in sys.argv[2:]])
    elif c == "parte": parte(int(sys.argv[2]), int(sys.argv[3]))
    elif c == "som": som()
    elif c == "video":
        pagina(); n = 5; ps = [subprocess.Popen([sys.executable, __file__, "parte", str(k), str(n)]) for k in range(n)]
        assert not any([p.wait() for p in ps]); (Q / "l.txt").write_text("".join(f"file 'p{k}.mp4'\n" for k in range(n)))
        subprocess.run([FF, "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(Q / "l.txt"), "-c", "copy", str(Q / "mudo.mp4")], check=True); som()
    print(f"carta até {FIMCARTA:.1f} · lembranças {MEM0:.1f} · fecho {FECHO:.1f} · total {TOTAL:.1f}")
