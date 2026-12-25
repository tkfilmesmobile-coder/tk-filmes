"""Regiões de voz (Silero) de cada clipe, com as palavras do large-v3 que caem em cada uma. Uso: python vad.py IMG_3486 ..."""
import json,os,sys,wave,numpy as np
from faster_whisper.vad import VadOptions,get_speech_timestamps
A=os.path.dirname(os.path.abspath(__file__)); P=json.load(open(A+"/analise/palavras-large-v3.json",encoding="utf-8"))
for n in sys.argv[1:]:
    with wave.open(f"{A}/wav/{n}.wav") as w: x=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768
    print("==",n,f"rms {20*np.log10(np.sqrt((x**2).mean())):.1f} dB")
    for r in get_speech_timestamps(x,VadOptions(threshold=.35,min_silence_duration_ms=100,speech_pad_ms=0,min_speech_duration_ms=60)):
        a,b=r["start"]/16000,r["end"]/16000; print(f"[{a:6.2f}-{b:6.2f}] "+" ".join(p["p"] for p in P[n] if a-.1<=(p["ini"]+p["fim"])/2<b+.1))