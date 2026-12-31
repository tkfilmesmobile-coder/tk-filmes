import cv2,os,sys,subprocess,numpy as np,imageio_ffmpeg
from PIL import Image
f=sys.argv[1];T=[float(x) for x in sys.argv[2:]];c=cv2.VideoCapture(f);m=Image.new('RGB',(9*200,-(-len(T)//9)*356))
for k,t in enumerate(T): c.set(1,int(t*24));_,x=c.read();m.paste(Image.fromarray(cv2.resize(x,(200,356),interpolation=3)[:,:,::-1]),(k%9*200,k//9*356))
m.save(os.environ['TEMP']+'/ab.jpg')
a=np.frombuffer(subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(),'-v','error','-i',f,'-ac','1','-ar','16000','-f','f32le','-'],capture_output=True).stdout,'f4')
print(c.get(7)/24,'dB/s',[round(20*np.log10(np.sqrt((a[i:i+16000]**2).mean())+1e-6)) for i in range(0,len(a),16000)],'pico',abs(a).max())
