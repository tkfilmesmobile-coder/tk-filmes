import sys,wave,json,numpy as np
from faster_whisper import WhisperModel
n,a,b=sys.argv[1],float(sys.argv[2]),float(sys.argv[3])
x=np.frombuffer(wave.open(f"_q/v{n}.wav").readframes(-1),"<i2").astype("f4")/32768;x=x[int(a*16000):int(b*16000)]
m=WhisperModel("small",device="cpu",compute_type="int8",cpu_threads=5);W=[]
s,_=m.transcribe(x,language="pt",word_timestamps=True,beam_size=1,condition_on_previous_text=False,initial_prompt="Confraternização do escritório Tamara Chagas Advocacia. Equipe, doutora Tamara.")
sys.stdout.reconfigure(encoding="utf8")
for k in s:
    w0=[(round(w.start+a,2),round(w.end+a,2),w.word.strip()) for w in k.words];W+=w0;print(f"{k.start+a:.1f}-{k.end+a:.1f} {k.text.strip()}",flush=True)
    json.dump(W,open(f"_q/t{n}_{int(a)}.json","w",encoding="utf8"),ensure_ascii=False)
