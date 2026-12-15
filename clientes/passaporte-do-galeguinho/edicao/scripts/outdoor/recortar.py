"""Recorta os lanches das fotos profissionais (até 24 MP) pro vídeo de outdoor 1920x1080.
Contorno à mão (coordenadas na foto reduzida a 1000 px no lado maior) + GrabCut só na faixa do contorno + borda limpa
(a cor de dentro do lanche é puxada pra borda: sem halo preto sobre fundo claro). Foto real, sem IA.
Uso: python recortar.py <saida_conferencia> [nome ...]"""
import cv2, numpy as np, sys, os
from scipy.ndimage import distance_transform_edt, gaussian_filter
AQUI=os.path.dirname(os.path.abspath(__file__)); PUB=os.path.join(AQUI,"..","..","public","outdoor")
F=r"H:\Meu Drive\PASSAPORTE DO GALEGUINHO\VIDEO EDITADO\JULHO 2026\POSTS"+"\\"
L={
"capiana":(F+r"fecha-o-mes\imagens\hero.jpg",[(250,295),(262,245),(290,200),(330,165),(390,143),(470,134),(550,136),(620,147),(680,172),(725,210),(748,255),(753,295),(745,305),(740,318),(720,332),(760,330),(793,355),(770,361),(737,357),(742,385),(737,412),(762,447),(747,452),(750,480),(752,520),(745,555),(715,578),(640,597),(540,609),(450,612),(370,602),(300,578),(255,545),(235,510),(235,470),(247,445),(245,425),(190,441),(135,428),(135,417),(190,411),(270,385),(300,367),(275,352),(278,330),(258,315)]),
"salada":(F+r"vem-viver-a-experiencia\imagens\capa-hero.jpg",[(205,380),(213,340),(240,290),(290,240),(350,208),(420,192),(500,187),(580,193),(650,215),(710,252),(755,300),(780,345),(784,373),(820,357),(840,345),(845,362),(860,375),(833,384),(833,410),(828,440),(805,484),(790,480),(775,462),(770,490),(757,500),(783,525),(790,560),(788,600),(778,650),(745,690),(690,725),(620,745),(540,752),(450,745),(370,730),(290,705),(235,670),(212,635),(210,590),(212,560),(235,545),(255,520),(255,500),(215,475),(170,470),(148,440),(147,482),(138,455),(135,435),(122,425),(130,398),(160,405),(200,395),(225,392)]),
"file":(F+r"o-segredo-do-molho\imagens\cta.jpg",[(240,330),(245,300),(265,260),(300,222),(360,195),(430,180),(500,178),(580,185),(640,205),(700,240),(735,285),(752,340),(768,340),(775,322),(790,320),(808,345),(812,385),(797,400),(795,437),(770,430),(735,437),(755,455),(768,490),(772,540),(798,560),(775,587),(748,600),(735,632),(728,655),(660,687),(580,700),(490,702),(400,692),(330,672),(285,640),(262,620),(210,625),(170,605),(172,570),(200,525),(222,520),(232,500),(230,478),(265,480),(290,455),(258,445),(265,415),(235,400),(222,370),(225,345)]),
"duplo":(F+r"sabado-combo\imagens\hero.jpg",[(523,370),(525,335),(545,295),(585,265),(640,247),(700,241),(765,247),(815,268),(850,300),(867,340),(866,362),(850,378),(855,400),(855,420),(912,488),(895,497),(865,490),(868,520),(858,545),(868,590),(815,608),(780,582),(740,594),(680,595),(610,583),(585,590),(560,608),(520,602),(475,572),(500,525),(530,500),(505,478),(510,455),(540,460),(540,430),(512,405),(525,380)]),
"passaporte":(F+r"passaporte-classico\imagens\hero.jpg",[(152,535),(165,500),(205,455),(240,435),(275,425),(280,400),(330,382),(375,380),(430,385),(470,410),(495,420),(505,450),(540,455),(560,480),(575,530),(575,610),(560,690),(530,750),(470,800),(400,845),(360,850),(330,830),(250,790),(180,745),(152,695),(155,600)]),
# foto cortada à direita: o recorte encosta na borda direita da tela
"bigbacon":(F+r"vem-viver-a-experiencia\imagens\hero-close.jpg",[(265,468),(275,430),(290,385),(320,345),(360,315),(410,290),(470,272),(540,263),(600,261),(720,268),(720,905),(640,912),(540,911),(450,901),(370,890),(310,868),(265,835),(245,800),(243,740),(230,725),(230,690),(250,675),(282,650),(290,628),(222,640),(212,625),(190,628),(195,605),(150,590),(110,575),(102,562),(130,545),(170,530),(200,523),(234,537),(215,530),(175,505),(180,490),(196,488),(188,460),(192,448),(215,468),(250,475)]),
# só existe na arte de outubro (1080 px), fora da área do texto
"batata":(os.path.join(AQUI,"..","..","..","posts","2026-10","2026-10-27-batata-cheddar-bacon.png"),[(x*1.25,y*1.25) for x,y in [(14,455),(13,438),(40,418),(37,398),(52,375),(86,362),(88,350),(104,335),(108,320),(120,318),(150,322),(172,313),(190,313),(192,322),(220,322),(236,318),(234,302),(248,292),(268,276),(284,273),(288,257),(296,257),(310,268),(320,278),(345,276),(355,272),(364,282),(384,292),(380,302),(398,312),(418,311),(434,322),(440,328),(464,328),(476,325),(492,330),(500,348),(514,358),(520,364),(536,360),(550,370),(556,386),(558,412),(566,422),(590,428),(602,442),(598,458),(590,500),(584,555),(572,600),(558,622),(545,642),(515,660),(498,678),(482,685),(462,682),(445,705),(400,709),(372,716),(350,718),(322,704),(305,718),(285,718),(262,706),(205,708),(185,690),(160,690),(135,680),(122,664),(90,652),(76,628),(54,624),(42,592),(28,560),(20,510)]]),
}
BANDA={"bigbacon":10,"batata":5,"capiana":9,"salada":11,"file":12,"duplo":13,"passaporte":9}
def recorta(n):
    p,pol=L[n]; im=cv2.imdecode(np.fromfile(p,np.uint8),1); f=1000/max(im.shape[:2]); P=np.array(pol,np.float64); P[:,0]=np.minimum(P[:,0],im.shape[1]*f)
    x0,y0=P.min(0)-25; x1,y1=P.max(0)+25; x0=max(0,x0); y0=max(0,y0); x1=min(x1,im.shape[1]*f); y1=min(y1,im.shape[0]*f)
    c=im[int(y0/f):int(y1/f),int(x0/f):int(x1/f)]; k=min(1,2200/c.shape[1]); c=cv2.resize(c,None,fx=k,fy=k,interpolation=cv2.INTER_AREA); e=k/f
    Q=np.round((P-[x0,y0])*e).astype(np.int32); m=np.zeros(c.shape[:2],np.uint8); cv2.fillPoly(m,[Q],255)
    b=BANDA[n]*e; di=distance_transform_edt(m>0); de=distance_transform_edt(m==0)
    # GrabCut a 1/2 pra ser rápido; faixa duvidosa só em volta do contorno
    g=cv2.resize(c,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA); t=np.full(m.shape,cv2.GC_BGD,np.uint8); t[de<b]=cv2.GC_PR_BGD; t[m>0]=cv2.GC_PR_FGD; t[di>b]=cv2.GC_FGD
    t=cv2.resize(t,(g.shape[1],g.shape[0]),interpolation=cv2.INTER_NEAREST); B=np.zeros((1,65));G=np.zeros((1,65)); cv2.grabCut(g,t,None,B,G,7,cv2.GC_INIT_WITH_MASK)
    a=((t==1)|(t==3)).astype(np.uint8); a=cv2.morphologyEx(a,cv2.MORPH_OPEN,np.ones((5,5),np.uint8)); a=cv2.morphologyEx(a,cv2.MORPH_CLOSE,np.ones((7,7),np.uint8))
    q,lab,st,_=cv2.connectedComponentsWithStats(a); a=(lab==1+np.argmax(st[1:,4])).astype(np.uint8)
    inv,lb,s2,_=cv2.connectedComponentsWithStats(1-a)
    for i in range(1,inv):
        if s2[i,4]<a.size*.02: a[lb==i]=1
    a=cv2.resize(a.astype(np.float32),(c.shape[1],c.shape[0]),interpolation=cv2.INTER_CUBIC); a=gaussian_filter(a,2.2); d=distance_transform_edt(a>.5)
    al=np.clip((d-1.5)/3.0,0,1); al=gaussian_filter(al,.8)
    nuc=d>7; _,(iy,ix)=distance_transform_edt(~nuc,return_indices=True); lim=c[iy,ix].astype(np.float32); w=np.clip((8-d)/6,0,1)[...,None]
    w[~nuc&(d<=2)]=1; cor=(c*(1-w)+cv2.GaussianBlur(lim,(0,0),1.5)*w); out=np.dstack([np.clip(cor,0,255).astype(np.uint8),(al*255).astype(np.uint8)])
    ys,xs=np.where(al>.02); out=out[max(0,ys.min()-6):ys.max()+6,max(0,xs.min()-6):xs.max()+6]
    cv2.imwrite(os.path.join(PUB,n+".png"),out,[cv2.IMWRITE_PNG_COMPRESSION,6]); print(n,out.shape); return out
for n in (sys.argv[2:] or L):
    o=recorta(n); A=o[:,:,3:]/255.; v=(o[:,:,:3]*A+np.array([20,150,250])*(1-A)).astype(np.uint8); h=900/max(v.shape[:2]); cv2.imwrite(f"{sys.argv[1]}/r-{n}.jpg",cv2.resize(v,None,fx=h,fy=h,interpolation=cv2.INTER_AREA),[1,92])