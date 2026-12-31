import cv2,os,glob,subprocess,numpy as np,imageio_ffmpeg
from PIL import Image
fs=sorted(glob.glob('stories/*.mp4'));m=Image.new('RGB',(9*200,len(fs)*358))
for r,f in enumerate(fs):
    c=cv2.VideoCapture(f);n=c.get(7)
    for k in range(9):
        c.set(1,int(n*(k+.5)/9));ok,x=c.read()
        if ok:m.paste(Image.fromarray(cv2.resize(x,(198,352),interpolation=3)[:,:,::-1]),(k*200,r*358))
    a=np.frombuffer(subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(),'-v','error','-i',f,'-af','pan=mono|c0=.5*c0+.5*c1','-ar','16000','-f','f32le','-'],capture_output=True).stdout,'f4')
    print(f,round(n/30,1),[round(20*np.log10(np.sqrt((a[i:i+16000]**2).mean())+1e-6)) for i in range(0,len(a),16000)],os.path.getsize(f)//1048576,'MB')
m.save(os.environ['TEMP']+'/ss.jpg')
