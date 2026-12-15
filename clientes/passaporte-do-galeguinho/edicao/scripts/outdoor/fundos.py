"""Fundos inteiros do outdoor: 2 closes de foto em 16:9, a foto da sacola (logo + Capiana) e 2 clipes 4K recortados.
Clipe: quadro a quadro em OpenCV (corta, reduz e tira o rosado do celular), 30 fps, h264 quase sem perda."""
import cv2, numpy as np, os, subprocess
AQUI=os.path.dirname(os.path.abspath(__file__)); PUB=os.path.join(AQUI,"..","..","public","outdoor"); FF=os.path.join(os.environ["LOCALAPPDATA"],"CapCut","Apps","9.6.0.4097","ffmpeg.exe")
F=r"H:\Meu Drive\PASSAPORTE DO GALEGUINHO\VIDEO EDITADO\JULHO 2026\POSTS"+"\\"
def foto(n,p,x,y,w,h,W):
    im=cv2.imdecode(np.fromfile(F+p,np.uint8),1)[y:y+h,x:x+w]; c=cv2.resize(im,(W,int(round(W*h/w))),interpolation=cv2.INTER_AREA); cv2.imwrite(os.path.join(PUB,n+".jpg"),c,[1,96]); print(n,c.shape,"de",w)
foto("close-bacon",r"sabado-combo\imagens\hero.jpg",2930,2330,2260,1271,2200)
foto("close-salada",r"vem-viver-a-experiencia\imagens\hero-close.jpg",900,2330,3065,1724,2300)
foto("sacola",r"o-segredo-do-molho\imagens\capa.jpg",0,0,4162,5200,2000)
def clipe(n,src,t0,q,caixa,W,H,bgr,contraste=1.06,sat=1.12):
    c=cv2.VideoCapture(os.path.join(AQUI,"..","1130","bruto",src+".MOV")); c.set(0,t0*1000); saida=os.path.join(PUB,n+".mp4")
    p=subprocess.Popen([FF,"-v","error","-y","-f","rawvideo","-pix_fmt","bgr24","-s",f"{W}x{H}","-r","30","-i","-","-c:v","h264_nvenc","-preset","p7","-rc","vbr","-cq","14","-b:v","40M","-pix_fmt","yuv420p","-vf","scale=out_color_matrix=bt709:out_range=tv","-colorspace","bt709","-color_primaries","bt709","-color_trc","bt709",saida],stdin=subprocess.PIPE)
    x,y,w,h=caixa; k=0
    for _ in range(q):
        ok,im=c.read()
        if not ok: break
        if k==0: print(n,"fonte",im.shape)
        f=cv2.resize(im[y:y+h,x:x+w],(W,H),interpolation=cv2.INTER_AREA).astype(np.float32)/255*np.array(bgr,np.float32)
        if n=='v-mordida':  # a luz da rua esverdeia a camisa branca: tira cor só do verde-amarelado claro (pão e pele ficam)
            hsv=cv2.cvtColor(np.clip(f,0,1),cv2.COLOR_BGR2HSV); hh,ss=hsv[...,0],hsv[...,1]; pes=np.clip((hh-48)/10,0,1)*np.clip((175-hh)/15,0,1)*np.clip((.62-ss)/.15,0,1); pes=cv2.GaussianBlur(pes,(0,0),3); hsv[...,1]=ss*(1-.85*pes); f=cv2.cvtColor(hsv,cv2.COLOR_HSV2BGR)
        g=f.mean(2,keepdims=True); f=g+(f-g)*sat; f=np.clip((f-.5)*contraste+.5,0,1); p.stdin.write((f*255).astype(np.uint8).tobytes()); k+=1
    p.stdin.close(); p.wait(); print(n,k,"quadros")
foto("close-queijo",r"fecha-o-mes\imagens\hero.jpg",1500,1330,2080,1938,1300)
foto("galera",r"domingo-galera\imagens\hero.jpg",1480,0,2640,3100,1150)  # corta o cardápio: tem um QR de Pix legível
foto("molho",r"o-segredo-do-molho\imagens\molho.jpg",0,850,4032,4733,1150)
# versão de 1 minuto
foto("close-file",r"o-segredo-do-molho\imagens\cta.jpg",1250,1850,2560,1440,2200)
foto("close-passaporte",r"passaporte-classico\imagens\hero.jpg",950,2260,2300,1294,2200)
foto("close-salada2",r"vem-viver-a-experiencia\imagens\capa-hero.jpg",1250,2150,3300,1856,2200)
foto("oferta",r"vem-viver-a-experiencia\imagens\capa.jpg",0,700,4032,4838,1150)
# O dono mordendo (IMG_2192) ficou de fora: a luz da rua esverdeia a pele e o painel corta o rosto.
clipe("v-queijo","IMG_2181",5.4,45,(30,1530,1840,1740),1142,1080,(.86,1.0,1.04),1.10,1.16)  # sem as garrafas do fundo