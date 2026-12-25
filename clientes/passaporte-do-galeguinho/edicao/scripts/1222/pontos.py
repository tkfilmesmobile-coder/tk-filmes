"""Volume em fatias de 30 ms em volta de cada ponto de corte + espectrograma. Uso: python pontos.py IMG_3486:2.3 ..."""
import json,os,sys,wave,numpy as np,cv2
A=os.path.dirname(os.path.abspath(__file__)); P=json.load(open(A+"/analise/palavras-large-v3.json",encoding="utf-8")); T=[]
for a in sys.argv[1:]:
    n,t=a.split(":"); t=float(t)
    with wave.open(f"{A}/wav/{n}.wav") as w: x=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768
    print("==",a," ".join(f"{p['p']}@{p['ini']:.2f}" for p in P[n] if abs(p['ini']-t)<1.3))
    print("  "+" ".join(f"{s:.2f}:{20*np.log10(np.sqrt((x[int(s*16000):int((s+.03)*16000)]**2).mean()+1e-10)):.0f}" for s in np.arange(max(0,t-.6),min(len(x)/16000-.03,t+.6),.03)))
    i0=max(0,int((t-1)*16000)); y=x[i0:int((t+1)*16000)]; h=80; S=np.array([np.abs(np.fft.rfft(y[i:i+512]*np.hanning(512))) for i in range(0,len(y)-512,h)]).T[::-1]
    im=np.clip((20*np.log10(S+1e-6)+50)*3.2,0,255).astype(np.uint8); im=cv2.applyColorMap(cv2.resize(im[60:],(900,220)),cv2.COLORMAP_INFERNO)
    for k in range(0,21): 
        X=int(k*.1/ (len(y)/16000)*900); cv2.line(im,(X,205),(X,220),(255,255,255),1)
        if k%2==0: cv2.putText(im,f"{i0/16000+k*.1:.1f}",(X+2,218),0,.4,(255,255,255),1)
    cv2.putText(im,a,(5,18),0,.6,(0,255,0),2); T.append(im)
if len(T)%2: T.append(T[0]*0)
cv2.imwrite(A+"/analise/pontos.jpg",np.vstack([np.hstack(T[i:i+2]) for i in range(0,len(T),2)]))