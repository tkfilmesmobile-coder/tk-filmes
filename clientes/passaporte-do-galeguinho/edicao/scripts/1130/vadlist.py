import json,wave,sys,numpy as np
from faster_whisper.vad import VadOptions, get_speech_timestamps
INV=json.load(open("analise/inventario.json",encoding="utf-8"))
for n in sys.argv[1:]:
    with wave.open(f"analise/wav16k/{n}.wav") as w: a=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768
    rs=[(r["start"]/16000,r["end"]/16000) for r in get_speech_timestamps(a,VadOptions(threshold=0.35,min_silence_duration_ms=100,speech_pad_ms=0,min_speech_duration_ms=60))]
    ws=INV[n+".MOV"]["palavras"]
    print("==",n)
    for x,y in rs:
        pal=" ".join(w["p"] for w in ws if x-0.35<=w["ini"]<y-0.1)
        print(f"  [{x:6.2f}-{y:6.2f}] {pal}")
