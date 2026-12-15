# folha de quadros do outdoor: python folha.py <video> <saida.jpg> [quadros "a:b:passo" ou lista] [larg] [cols]
import cv2,sys,numpy as np
v,o=sys.argv[1:3]; q=sys.argv[3] if len(sys.argv)>3 else "0:450:12"; w=int(sys.argv[4]) if len(sys.argv)>4 else 380; cols=int(sys.argv[5]) if len(sys.argv)>5 else 5
fr=list(range(*map(int,q.split(":")))) if ":" in q else [int(x) for x in q.split(",")]
c=cv2.VideoCapture(v); tudo=[]
while True:
    ok,im=c.read()
    if not ok: break
    tudo.append(cv2.resize(im,(w,w*9//16),interpolation=cv2.INTER_AREA))
ims=[]
for k in fr:
    im=tudo[k].copy(); cv2.rectangle(im,(0,0),(46,17),(0,0,0),-1); cv2.putText(im,str(k),(3,13),0,.45,(0,255,255),1); ims.append(im)
while len(ims)%cols: ims.append(np.zeros_like(ims[0]))
cv2.imwrite(o,np.vstack([np.hstack(ims[i:i+cols]) for i in range(0,len(ims),cols)]),[1,90]); print(len(tudo),"quadros")