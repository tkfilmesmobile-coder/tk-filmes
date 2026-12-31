import sys,os,cv2
from PIL import Image,ImageDraw
from concurrent.futures import ThreadPoolExecutor
N=sys.argv[2:]
def f(n):
    c=cv2.VideoCapture(f'bruto/IMG_{n}.MOV');D=c.get(7)/c.get(5);o=[]
    for k in range(13):
        t=(k+.4)*D/13;c.set(0,t*1000);ok,x=c.read();o.append((t,cv2.resize(x,(148,int(148*x.shape[0]/x.shape[1])),interpolation=3) if ok else None))
    return n,D,o
R=list(ThreadPoolExecutor(3).map(f,N));m=Image.new('RGB',(13*150,len(N)*282));d=ImageDraw.Draw(m)
for r,(n,D,o) in enumerate(R):
    print(n,round(D,1))
    for k,(t,g) in enumerate(o):
        if g is not None:m.paste(Image.fromarray(g[:,:,::-1]),(k*150,r*282+17))
        d.text((k*150+2,r*282+3),f'{n} {t:.1f}',fill='yellow')
m.save(os.environ['TEMP']+f'/{sys.argv[1]}.jpg')
