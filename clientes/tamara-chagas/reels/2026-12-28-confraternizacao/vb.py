import os,cv2
from PIL import Image,ImageDraw
D='bruto/brinde';F=sorted(os.listdir(D));m=Image.new('RGB',(13*150,max(1,len(F))*285));d=ImageDraw.Draw(m)
for r,n in enumerate(F):
    if n.lower().endswith(('mp4','mov')):
        c=cv2.VideoCapture(f'{D}/{n}');T=c.get(7)/(c.get(5) or 30);print(r,n,round(T,1),c.get(3),c.get(4),round(c.get(5),1))
        for k in range(13):
            t=(k+.3)*T/13;c.set(0,t*1000);ok,x=c.read()
            if ok:
                h,w=x.shape[:2];s=min(148/w,265/h);m.paste(Image.fromarray(cv2.resize(x,(int(w*s),int(h*s)),interpolation=3)[:,:,::-1]),(k*150,r*285+16));d.text((k*150+2,r*285+3),f'{r} {t:.1f}',fill='yellow')
    else:
        g=Image.open(f'{D}/{n}').convert('RGB');print(r,n,g.size);g.thumbnail((400,265));m.paste(g,(0,r*285+16))
m.save(os.environ['TEMP']+'/br.jpg')
