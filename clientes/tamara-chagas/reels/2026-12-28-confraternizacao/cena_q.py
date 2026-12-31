# quadros seguidos das cenas da festa como estão na v4
import cv2,os
from PIL import Image,ImageDraw
c=cv2.VideoCapture('confraternizacao-v4-leve.mp4');m=Image.new('RGB',(14*135,5*258));d=ImageDraw.Draw(m)
for k in range(70):
    t=47.2+k*.3;c.set(1,int(t*24));ok,x=c.read()
    if ok:m.paste(Image.fromarray(cv2.resize(x,(133,237),interpolation=3)[:,:,::-1]),(k%14*135,k//14*258+16));d.text((k%14*135+3,k//14*258+3),f'{t:.1f}',fill='yellow')
m.save(os.environ['TEMP']+'/q.jpg')
