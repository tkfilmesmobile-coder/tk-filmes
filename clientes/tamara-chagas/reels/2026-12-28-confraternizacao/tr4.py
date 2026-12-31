import sys,wave,json,numpy as np
sys.stdout.reconfigure(encoding="utf8")
from faster_whisper import WhisperModel
m=WhisperModel("medium",device="cpu",compute_type="int8",cpu_threads=5)
X=np.frombuffer(wave.open("_q/v"+sys.argv[1]+".wav").readframes(-1),"<i2").astype("f4")/32768
for r in sys.argv[2:]:
    a,b=map(float,r.split("-"));W=[]
    for k in m.transcribe(X[int(a*16000):int(b*16000)],language="pt",word_timestamps=True,beam_size=2,condition_on_previous_text=False)[0]: W+=[(round(w.start+a,2),round(w.end+a,2),w.word.strip()) for w in k.words]
    json.dump(W,open(f"_q/w{sys.argv[1]}_{int(a)}.json","w",encoding="utf8"),ensure_ascii=False)
    print(r," ".join(f"{w}[{s}-{e}]" for s,e,w in W),flush=True)
