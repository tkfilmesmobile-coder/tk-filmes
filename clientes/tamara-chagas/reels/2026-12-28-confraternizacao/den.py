import cv2,os,sys
from PIL import Image,ImageDraw
# uso: den.py saida n:ini:fim:passo ...
L=[]
for a in sys.argv[2:]:
    n,i,f,p=a.split(':');c=cv2.VideoCapture(f'bruto/IMG_{n}.MOV');t=float(i);c.set(0,t*1000);fr=c.get(5);k=0;prox=0
    while t+k/fr<float(f):
        ok=c.grab()
        if not ok: break
        if k/fr>=prox:
            _,x=c.retrieve();g=cv2.resize(x,(148,263),interpolation=3);s=cv2.Laplacian(cv2.cvtColor(cv2.resize(x,(540,960)),6),cv2.CV_64F).var();L.append((n,t+k/fr,g,s));prox+=float(p)
        k+=1
m=Image.new('RGB',(13*150,(len(L)+12)//13*282));d=ImageDraw.Draw(m)
for j,(n,t,g,s) in enumerate(L): m.paste(Image.fromarray(g[:,:,::-1]),(j%13*150,j//13*282+17));d.text((j%13*150+2,j//13*282+3),f'{n[2:]} {t:.1f} n{s:.0f}',fill='yellow')
m.save(os.environ['TEMP']+f'/{sys.argv[1]}.jpg')
