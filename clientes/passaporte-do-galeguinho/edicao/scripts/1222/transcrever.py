"""Transcreve os clipes da gravação de 2026-12-22 com UM modelo (rodar large-v3 e medium em paralelo; int8 pra caber na GPU).
Uso: python transcrever.py large-v3 | medium"""
import json,os,site,sys,wave,glob
for sp in site.getsitepackages():
    for sub in ("nvidia/cublas/bin","nvidia/cudnn/bin"):
        d=os.path.join(sp,sub)
        if os.path.isdir(d): os.add_dll_directory(d); os.environ["PATH"]=d+os.pathsep+os.environ["PATH"]
import numpy as np
from faster_whisper import WhisperModel
A=os.path.dirname(os.path.abspath(__file__)); M=sys.argv[1]
m=WhisperModel(M,device="cuda",compute_type="int8_float16"); out={}; txt=[]
for w in sorted(glob.glob(os.path.join(A,"wav","*.wav"))):
    n=os.path.basename(w)[:-4]
    with wave.open(w) as v: x=np.frombuffer(v.readframes(v.getnframes()),np.int16).astype(np.float32)/32768
    s,_=m.transcribe(x,language="pt",word_timestamps=True,beam_size=5,vad_filter=True,condition_on_previous_text=False); s=list(s)
    out[n]=[{"p":p.word.strip(),"ini":round(p.start,3),"fim":round(p.end,3),"prob":round(p.probability,2)} for g in s for p in g.words]
    txt.append(f"== {n} ({len(x)/16000:.1f}s)"); txt+=[f"[{g.start:6.2f}-{g.end:6.2f}] {g.text.strip()}" for g in s]
json.dump(out,open(os.path.join(A,"analise",f"palavras-{M}.json"),"w",encoding="utf-8"),ensure_ascii=False,indent=1)
open(os.path.join(A,"analise",f"txt-{M}.txt"),"w",encoding="utf-8").write("\n".join(txt))