"""Depois do recortar.py: limpa o Duplo, separa o X-Salada em 4 camadas (só o que aparece na foto, nada inventado) e tira duas fatias de bacon soltas. Prepara também as fotos inteiras em tamanho de tela."""
import cv2, numpy as np, os, sys
from scipy.ndimage import gaussian_filter
AQUI=os.path.dirname(os.path.abspath(__file__)); PUB=os.path.join(AQUI,"..","..","public","outdoor"); T=sys.argv[1]
F=r"H:\Meu Drive\PASSAPORTE DO GALEGUINHO\VIDEO EDITADO\JULHO 2026\POSTS"+"\\"
def le(n): return cv2.imread(os.path.join(PUB,n+".png"),-1)
def poli(sh,pts,k,suave=1.6):
    m=np.zeros(sh[:2],np.uint8); cv2.fillPoly(m,[np.round(np.array(pts,float)*k).astype(np.int32)],255); return gaussian_filter(m.astype(np.float32)/255,suave)
def grava(n,im,apara=True):
    if apara:
        ys,xs=np.where(im[:,:,3]>4); im=im[ys.min():ys.max()+1,xs.min():xs.max()+1]
    cv2.imwrite(os.path.join(PUB,n+".png"),im); print(n,im.shape)
# 1. Duplo: restos de tábua embaixo e sombra escura à esquerda
d=cv2.imread(os.path.join(PUB,"duplo.png"),-1); k=d.shape[1]/900; a=d[:,:,3].astype(np.float32)
for p in ([(176,762),(206,735),(250,683),(268,692),(312,713),(330,745),(200,775)],[(620,722),(655,722),(692,742),(762,722),(765,772),(615,772)],[(105,270),(128,280),(133,300),(141,345),(142,380),(160,402),(124,414),(100,412),(100,330)]): a*=1-poli(d.shape,p,k)
d[:,:,3]=a; grava("duplo",d,False)
# 2. Camadas do X-Salada
s=le("salada"); k=s.shape[1]/900; W,H=900,s.shape[0]/k; X=np.arange(s.shape[1])
B1=[(-5,232),(100,235),(125,245),(165,279),(215,271),(240,285),(290,304),(330,301),(350,291),(365,279),(400,276),(440,286),(480,276),(500,290),(525,304),(545,291),(560,273),(600,286),(630,310),(655,301),(670,286),(710,284),(755,271),(785,241),(805,230),(905,190)]
B2=[(-5,372),(100,372),(150,396),(172,396),(186,372),(230,371),(262,378),(270,397),(300,400),(325,407),(352,418),(400,436),(470,441),(540,438),(610,426),(670,406),(707,386),(730,381),(775,380),(800,368),(905,372)]
B3=[(-5,462),(112,478),(130,506),(150,525),(200,536),(235,546),(250,559),(325,563),(350,574),(380,586),(410,588),(440,581),(480,574),(540,576),(600,571),(650,573),(662,556),(720,541),(770,511),(800,484),(905,455)]
def divisa(c,banda=15):
    """máscara do que fica ACIMA da linha; o GrabCut acha a borda real do ingrediente dentro de uma faixa em volta dela"""
    p=np.array(c,float)*k; y=np.interp(X,p[:,0],p[:,1]); Y=np.arange(s.shape[0])[:,None]; f=.5
    t=np.where(Y<y[None,:]-banda*k,cv2.GC_FGD,np.where(Y>y[None,:]+banda*k,cv2.GC_BGD,np.where(Y<y[None,:],cv2.GC_PR_FGD,cv2.GC_PR_BGD))).astype(np.uint8)
    # modelo de cor só da vizinhança (60 px da linha), senão o pão de cima decide o que é carne
    g=cv2.resize(s[:,:,:3],None,fx=f,fy=f,interpolation=cv2.INTER_AREA); tq=cv2.resize(t,(g.shape[1],g.shape[0]),interpolation=cv2.INTER_NEAREST)
    y0=max(0,int((y.min()-45*k)*f)); y1=min(g.shape[0],int((y.max()+45*k)*f)); sub=tq[y0:y1].copy(); cv2.grabCut(g[y0:y1].copy(),sub,None,np.zeros((1,65)),np.zeros((1,65)),6,cv2.GC_INIT_WITH_MASK)
    m=np.zeros(tq.shape,np.uint8); m[:y0]=1; m[y0:y1]=((sub==1)|(sub==3)); m=cv2.medianBlur(m*255,9)
    n,lab,st,_=cv2.connectedComponentsWithStats((m>0).astype(np.uint8)); m=((lab==1+np.argmax(st[1:,4]))*255).astype(np.uint8)
    n,lab,st,_=cv2.connectedComponentsWithStats((m==0).astype(np.uint8)); m[(lab!=1+np.argmax(st[1:,4]))]=255
    return np.clip((gaussian_filter(cv2.resize(m,(s.shape[1],s.shape[0]),interpolation=cv2.INTER_CUBIC).astype(np.float32)/255,2.4)-.5)*2.2+.5,0,1)
D=[divisa(B1),divisa(B2),divisa(B3)]; al=s[:,:,3].astype(np.float32)/255; M=[al*D[0],al*(1-D[0])*D[1],al*(1-D[1])*D[2],al*(1-D[2])]
cs=[]
for j,m in enumerate(M):
    o=s.copy(); o[:,:,3]=m*255; n,lab,st,_=cv2.connectedComponentsWithStats((o[:,:,3]>30).astype(np.uint8))
    for i in range(1,n):
        if st[i,4]<9000: o[:,:,3][lab==i]=0
    cs.append(o); cv2.imwrite(os.path.join(PUB,f"s{j+1}.png"),o)
ab=70; v=np.full((s.shape[0]+3*ab,s.shape[1],3),(31,176,255),np.uint8)
for i in (3,2,1,0):
    o=cs[i]; y=i*ab; A=o[:,:,3:]/255.; r=v[y:y+o.shape[0]]; r[:]=(o[:,:,:3]*A+r*(1-A)).astype(np.uint8)
cv2.imwrite(T+"/r-camadas.jpg",cv2.resize(v,None,fx=.45,fy=.45,interpolation=cv2.INTER_AREA),[1,92])# 3. bacon solto
for n,src,p in (("bacon1","capiana",[(4,388),(60,384),(190,339),(290,309),(340,308),(386,314),(370,331),(250,379),(110,420),(75,424),(8,407)]),("bacon2","duplo",[(631,340),(660,324),(720,346),(782,388),(830,430),(896,492),(884,519),(820,523),(780,506),(742,460),(700,412),(650,386)])):
    o=le(src); kk=o.shape[1]/900; o[:,:,3]=o[:,:,3]*poli(o.shape,p,kk); grava(n,o)
d=cv2.imread(os.path.join(PUB,"duplo.png"),-1);A=d[:,:,3:]/255.;cv2.imwrite(T+"/r-duplo.jpg",cv2.resize((d[:,:,:3]*A+np.array([233,246,255])*(1-A)).astype(np.uint8),None,fx=.45,fy=.45,interpolation=cv2.INTER_AREA))