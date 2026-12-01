import imageio_ffmpeg,subprocess,wave,json,numpy as np
from faster_whisper import WhisperModel
f=imageio_ffmpeg.get_ffmpeg_exe();m=WhisperModel("medium",device="cpu",compute_type="int8");D=json.load(open("edicao/src/dados.json",encoding="utf-8"))
B={"golpe":"copy_74C1E6F","braco":"9F1C5BED-A13","manicure":"F44B5C1C-F02"}
db=lambda x:round(float(20*np.log10(np.sqrt((x**2).mean())+1e-9)))
def ler(p):
    w=wave.open(p);return np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768
for n in B:
    v=n.capitalize()
    subprocess.run([f,"-y","-loglevel","error","-i",v+".mp4","-c:v","libx264","-crf","21","-preset","medium","-af","loudnorm=I=-14:TP=-1.5:LRA=11","-c:a","aac","-b:a","192k","-ar","48000","-movflags","+faststart",n+"-leve.mp4"])
    subprocess.run([f,"-y","-loglevel","error","-i",n+"-leve.mp4","-vn","-ac","1","-ar","16000","_q/f.wav"]);a=ler("_q/f.wav")
    s,_=m.transcribe(a,language="pt",beam_size=5,condition_on_previous_text=False);print("==",n,round(len(a)/16000,1)," ".join(x.text.strip() for x in s),flush=True)
    b=ler("../2026-12-01-miniserie-ep1/_q/"+B[n]+".wav")
    for c in D[n]["clips"]:
        i,e=int(c["de"]*16000),int(c["ate"]*16000);print("  ",c["de"],c["ate"],"fora/dentro inicio",db(b[max(0,i-800):i]),db(b[i:i+800]),"| dentro/fora fim",db(b[e-800:e]),db(b[e:e+800]))
    d=len(a)/16000;subprocess.run([f,"-y","-loglevel","error","-i",n+"-leve.mp4","-vf",f"fps={14/d:.4f},scale=200:-1,tile=7x2","-frames:v","1",f"_q/t_{n}.jpg"])
subprocess.run([f,"-y","-loglevel","error"]+sum([["-i",f"_q/t_{n}.jpg"] for n in B],[])+["-filter_complex","vstack=3","_q/t.jpg"])
