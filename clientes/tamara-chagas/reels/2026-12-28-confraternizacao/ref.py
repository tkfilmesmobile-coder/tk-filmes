import cv2,sys,os,re,subprocess,imageio_ffmpeg,numpy as np,wave
from PIL import Image,ImageDraw
n=sys.argv[1];f=f'referencia/{n}.mp4';FF=imageio_ffmpeg.get_ffmpeg_exe();T=os.environ['TEMP']
c=cv2.VideoCapture(f);fps=c.get(5);fr=[];p=None;cuts=[0];i=0;last=0
while 1:
    ok,x=c.read()
    if not ok:break
    s=cv2.resize(x,(48,48));h=cv2.calcHist([s],[0,1,2],None,[8]*3,[0,256]*3);h/=h.sum()
    if p is not None:
        d=np.abs(s.astype(int)-ps.astype(int)).mean();q=cv2.compareHist(p.astype('f4'),h.astype('f4'),3)
        if d>28 and q>.35 and i-last>3: cuts.append(i);last=i
    p=h;ps=s;k=300/x.shape[0];fr.append(cv2.resize(x,None,fx=k,fy=k));i+=1
print(n,x.shape if x is not None else fr[0].shape,int(c.get(3)),int(c.get(4)),'fps',round(fps,1),'dur',round(i/fps,1),'cortes',len(cuts)-1,[round(k/fps,1) for k in cuts])
N=36;idx=np.linspace(0,i-1,N).astype(int);w=fr[0].shape[1];col=9 if w<220 else 5
if w>=220: idx=np.linspace(0,i-1,30).astype(int)
m=Image.new('RGB',(col*w,-(-len(idx)//col)*318));d=ImageDraw.Draw(m)
for k,j in enumerate(idx): m.paste(Image.fromarray(fr[j][:,:,::-1]),(k%col*w,k//col*318+18));d.text((k%col*w+4,k//col*318+3),f'{j/fps:.1f}s',fill='yellow')
m.thumbnail((1700,1700));m.save(f'{T}/{n}.jpg')
subprocess.run([FF,'-v','error','-y','-i',f,'-ac','1','-ar','16000',f'referencia/{n}.wav'])
a=np.frombuffer(wave.open(f'referencia/{n}.wav').readframes(-1),'<i2')/32768.
print('volume por s (dB)',[round(20*np.log10(np.sqrt((a[k:k+16000]**2).mean())+1e-6)) for k in range(0,len(a),16000)])
