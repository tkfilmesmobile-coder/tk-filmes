"""Junta os quadros extraídos por ffmpeg em folhas com o tempo escrito. Uso: python folha.py <pasta dos jpg> <saida.jpg> [colunas]"""
import cv2,glob,os,sys,numpy as np
a=[]
for p in sorted(glob.glob(sys.argv[1]+"/*.jpg")):
    im=cv2.imread(p); n,k,pa=os.path.basename(p)[:-4].split("_"); s=(int(k)-1)*float(pa)
    cv2.rectangle(im,(0,0),(im.shape[1],20),(0,0,0),-1); cv2.putText(im,f"{n} {s:.0f}s",(3,15),0,.5,(0,255,255),1); a.append(im)
c=int(sys.argv[3]) if len(sys.argv)>3 else 14
while len(a)%c: a.append(a[0]*0)
cv2.imwrite(sys.argv[2],np.vstack([np.hstack(a[i:i+c]) for i in range(0,len(a),c)]),[1,88])