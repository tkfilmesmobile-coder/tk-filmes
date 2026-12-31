"""Folha de quadros + transcrição rápida (small) de um vídeo novo. uso: python ver.py 3709"""
import sys,os,subprocess,wave,cv2,imageio_ffmpeg
from PIL import Image,ImageDraw
n=sys.argv[1];FF=imageio_ffmpeg.get_ffmpeg_exe()
subprocess.run([FF,"-v","error","-y","-i",f"bruto/IMG_{n}.MOV","-vn","-ac","1","-ar","16000","-af","highpass=f=90,loudnorm=I=-16",f"_q/v{n}.wav"],check=True)
w=wave.open(f"_q/v{n}.wav");D=w.getnframes()/16000;print(n,"dur",round(D,1),flush=True)
c=cv2.VideoCapture(f"bruto/IMG_{n}.MOV");m=Image.new("RGB",(12*150,2*284));d=ImageDraw.Draw(m)
for k in range(24):
    t=(k+.3)*D/24;c.set(0,t*1000);ok,x=c.read()
    if ok:
        h,l=x.shape[:2];s=min(148/l,263/h);m.paste(Image.fromarray(cv2.resize(x,(int(l*s),int(h*s)),interpolation=3)[:,:,::-1]),(k%12*150,k//12*284+18));d.text((k%12*150+3,k//12*284+3),f"{t:.1f}",fill="yellow")
m.save(os.environ["TEMP"]+f"/v{n}.jpg")
