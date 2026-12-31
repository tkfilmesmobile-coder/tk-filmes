import cv2,os,sys,montar3 as M
from PIL import Image,ImageDraw
c=cv2.VideoCapture(sys.argv[1]);P=[(a[0]+a[1])/2 for a in M.C]+[44.8];P.sort();m=Image.new('RGB',(12*160,4*300));d=ImageDraw.Draw(m)
for k,t in enumerate(P[:48]):
    c.set(1,int(t*24));ok,x=c.read()
    if ok:m.paste(Image.fromarray(cv2.resize(x,(158,281),interpolation=3)[:,:,::-1]),(k%12*160,k//12*300+17));d.text((k%12*160+3,k//12*300+3),f'{t:.1f}',fill='yellow')
print(c.get(7)/24);m.save(os.environ['TEMP']+'/f3.jpg')
