"""Trilha de Natal do Galeguinho (2026-12-25): "Noite Feliz" (Gruber, 1818, domínio público), arranjo próprio sintetizado:
caixinha de música, piano macio, cordas ao fundo e guizo leve. 40 compassos de 3/4 que fecham junto com o vídeo.
Uso: python scripts/gerar-trilha-natal.py <duração_s>  ->  public/audio/trilha-natal.wav e trilha-natal-voz.wav (sem caixinha forte)"""
import sys,wave,numpy as np
SR=48000; D=float(sys.argv[1]); N=int(SR*D); COMP=40; BAR=(D-1.2)/COMP; BT=BAR/3; rng=np.random.default_rng(25)
M={"C":0,"D":2,"E":4,"F":5,"G":7,"A":9,"B":11}
def hz(n): return 440*2**((M[n[0]]+12*(int(n[1])+1)-69)/12)
MEL=[[("G4",1.5),("A4",.5),("G4",1)],[("E4",3)],[("G4",1.5),("A4",.5),("G4",1)],[("E4",3)],[("D5",2),("D5",1)],[("B4",3)],[("C5",2),("C5",1)],[("G4",3)],
[("A4",2),("A4",1)],[("C5",1.5),("B4",.5),("A4",1)],[("G4",1.5),("A4",.5),("G4",1)],[("E4",3)],[("A4",2),("A4",1)],[("C5",1.5),("B4",.5),("A4",1)],[("G4",1.5),("A4",.5),("G4",1)],[("E4",3)],
[("D5",2),("D5",1)],[("F5",1.5),("D5",.5),("B4",1)],[("C5",3)],[("E5",3)],[("C5",1),("G4",1),("E4",1)],[("G4",1.5),("F4",.5),("D4",1)],[("C4",3)],[("C4",3)]]
AC=dict(C=["C3","G3","C4","E4"],G=["G2","D3","G3","B3"],F=["F2","C3","F3","A3"]); H="CCCCGGCCFFCCFFCCGGCCCGCC"
cx=np.zeros(N); pn=np.zeros(N); cd=np.zeros(N); gz=np.zeros(N)
def add(b,s,t,g):
    i=int(t*SR)
    if 0<=i<N: j=min(N,i+len(s)); b[i:j]+=s[:j-i]*g
def caixa(f):
    t=np.arange(int(SR*2.6))/SR
    return (np.sin(2*np.pi*f*t)*np.exp(-t/.8)+.35*np.sin(2*np.pi*2*f*t)*np.exp(-t/.5)+.22*np.sin(2*np.pi*4.02*f*t)*np.exp(-t/.16))*np.minimum(1,t/.002)
def piano(f):
    t=np.arange(int(SR*2.4))/SR
    return sum(a*np.sin(2*np.pi*f*k*t)*np.exp(-t*(1.1+.7*k)) for k,a in ((1,1),(2,.35),(3,.1)))*np.minimum(1,t/.012)
def corda(f,dur):
    t=np.arange(int(SR*(dur+1)))/SR; e=np.minimum(1,t/.7)*np.clip((dur+1-t)/1,0,1)
    return sum(a*np.sin(2*np.pi*f*k*d*t+p) for d,p in ((1,0),(1.003,1),(.997,2)) for k,a in ((1,.4),(2,.16),(3,.05)))*e
for b in range(COMP):
    c=(b+8)%24; t0=b*BAR; a=AC[H[c]]; x=0
    for n,q in MEL[c]: add(cx,caixa(hz(n)*2),t0+x*BT,.30); x+=q
    for k,i in enumerate((0,1,2,3,2,1)): add(pn,piano(hz(a[i])),t0+k*BT/2+rng.normal(0,.006),.16 if k else .24)
    for n in a[1:]: add(cd,corda(hz(n),BAR),t0,.055)
    for k in range(3):
        r=np.diff(np.diff(rng.standard_normal(int(SR*.16)),prepend=0),prepend=0)*np.exp(-np.arange(int(SR*.16))/SR/.04); add(gz,r,t0+k*BT,.012 if k else .02)
for k,n in enumerate(("C5","E5","G5","C6")): add(cx,caixa(hz(n)*2),COMP*BAR+k*.09,.26)
add(pn,piano(hz("C3")),COMP*BAR,.3)
def sala(x):
    y=x.copy()
    for ms,g in ((37,.28),(61,.22),(97,.17),(149,.12),(223,.08)): k=int(SR*ms/1000); y[k:]+=x[:-k]*g
    return y
e=np.minimum(1,np.arange(N)/(SR*.4))*np.minimum(1,(N-np.arange(N))/(SR*.9)); esc=None
for nome,m in (("trilha-natal",cx+pn+cd+gz),("trilha-natal-voz",cx*.45+pn+cd)):
    m=sala(m)*e; esc=esc or .8/np.abs(m).max(); m=m*esc; est=np.stack([m,np.roll(m,int(SR*.011))*.94+m*.06],1)
    with wave.open(f"public/audio/{nome}.wav","wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(est,-1,1)*32767).astype("<i2").tobytes())
    print(nome,D,"s")