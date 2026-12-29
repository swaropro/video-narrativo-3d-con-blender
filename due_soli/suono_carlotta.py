"""Mix: voce + ronzio del tempo fermo + passi/battiti + pianoforte + clacson/frenata + pioggia (tutto il resto e' sintesi)"""
import numpy as np, subprocess
from scipy.signal import butter,sosfilt,fftconvolve
from scipy.io import wavfile
from piano import *
SR=48000; D=FINE+.2; N=int(D*SR); t=np.arange(N)/SR; rg=np.random.default_rng(4)
def carica(f): return np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",f"audio/{f}","-ac","2","-ar",str(SR),"-f","f32le","-"],capture_output=True).stdout,np.float32).reshape(-1,2).astype(float)
def filt(x,a,b,k="band"): return sosfilt(butter(2,(a,b) if k=="band" else a,k,fs=SR,output="sos"),x,axis=0)
def inv(*p): return np.interp(t,[q[0] for q in p],[q[1] for q in p])[:,None]
def metti(M,x,s,g=1.):
    i=int(s*SR); x=x[:max(0,N-i)]; M[i:i+len(x)]+=x*g
ir=rg.normal(0,1,(int(3.2*SR),2))*np.exp(-np.arange(int(3.2*SR))/SR*2.1)[:,None]; ir=filt(ir,180,5200); ir/=np.sqrt((ir**2).sum(0))
def riv(x): return np.stack([fftconvolve(x[:,c],ir[:,c])[:N] for c in(0,1)],1)
# voce: segmenti rimessi sull'orologio del film
v=carica("voce.mp3"); vo=np.zeros((N,2)); G=[0]+[i for i in range(1,len(SEG)) if abs(sposta(i)-sposta(i-1))>1e-6]+[len(SEG)]
for a,b in zip(G,G[1:]):
    s0=max(0,SEG[a][0]-.16); s1=min(len(v)/SR,SEG[b-1][1]+.22); x=v[int(s0*SR):int(s1*SR)].copy(); k=int(.03*SR); x[:k]*=np.linspace(0,1,k)[:,None]; x[-k:]*=np.linspace(1,0,k)[:,None]; metti(vo,x,s0+sposta(a))
vo/=np.sqrt((vo[abs(vo[:,0])>.02]**2).mean())/.11; vo=np.tanh(vo*1.05); vo=vo+riv(vo)*.10
# tempo fermo: bordone + vetro
fz=np.zeros((N,2))
for f,g in((55,.5),(82.4,.35),(110.3,.25),(164.8,.12),(220.5,.06)):
    for c in(0,1): fz[:,c]+=g*np.sin(2*np.pi*f*(1+.0012*(c-.5))*t+c+.6*np.sin(2*np.pi*.07*t+f))*(.75+.25*np.sin(2*np.pi*(.05+f*.0003)*t+c))
aria=filt(rg.normal(0,1,(N,2)),2600,5200)*(.5+.5*np.sin(2*np.pi*.09*t))[:,None]*.05
fine_f=R0-.02; fermo=(fz*.11+aria)*inv((0,0),(1.2,1),(T[29][0]-.3,1),(T[29][1],.25),(T[30][0]-.1,0),(D,0))
# pianoforte
def nota(m,d=3.5,vel=.5):
    f=440*2**((m-69)/12); n=int(d*SR); q=np.arange(n)/SR; x=sum(np.sin(2*np.pi*f*h*np.sqrt(1+.0004*h*h)*q)*np.exp(-q*(1.1+.55*h)*(f/260)**.4)/h**1.55 for h in range(1,9)); x+=filt(rg.normal(0,1,n),300,2500)*np.exp(-q*70)*.25; x*=np.minimum(1,q/.004)*np.minimum(1,(d-q)/.3); p=(m-60)/60; return np.stack([x*(.5-p),x*(.5+p)],1)*vel
pn=np.zeros((N,2)); ACC=[(45,57,60,64),(41,57,60,65),(48,55,60,64),(43,55,59,62)]; MEL=[76,72,74,71, 76,77,74,74, 79,76,74,72]
bt=60/58; i=0; s=1.0
while s<T[29][0]-2.2:
    a=ACC[(i//4)%4]; 
    if i%4==0: metti(pn,nota(a[0],6,.42),s)
    metti(pn,nota(a[1+i%3] if i%4 else a[2],3.2,.20+.05*(i%4==0)),s+rg.uniform(0,.02))
    if s>T[9][0] and i%4==2: metti(pn,nota(MEL[(i//4)%len(MEL)],4,.24),s)
    i+=1; s+=bt
s=T[32][0]+.2; i=0      # dopo: stesse note, piu' rade
while s<T[37][1]+.6:
    a=ACC[(i//2)%4]; metti(pn,nota(a[0]+(0 if i%2==0 else 12),6,.34),s); metti(pn,nota(a[1+i%3],4,.2),s+bt); 
    if s>T[35][0]-1: metti(pn,nota(MEL[i%len(MEL)],4.5,.26),s+bt*.5)
    i+=1; s+=bt*2
for k,m in enumerate((48,55,60,64,67,72)): metti(pn,nota(m,6,.32),T[37][1]+.35+k*.13)
pn=pn*.34+riv(pn)*.16; pn*=inv((0,1),(T[29][0]-.8,1),(T[29][1],.0),(T[32][0],0),(T[32][0]+.2,.8),(D-1.4,1),(D,0))
# un colpo sordo a ogni passo di papa'
ps=np.zeros((N,2)); q=np.arange(int(.9*SR))/SR; colpo=(np.sin(2*np.pi*(48*q+9*(1-np.exp(-q*26))))*np.exp(-q*6.5)+filt(rg.normal(0,1,len(q)),90,700)*np.exp(-q*45)*.5); colpo=np.stack([colpo]*2,1)
for n,a,b,f in SHOT:
    if n in GIORNO: metti(ps,colpo,a,.30)
b0=T[27][0]
while b0<T[30][0]-.1: metti(ps,colpo,b0,.26); metti(ps,colpo,b0+.17,.15); b0+=.92
# notte: clacson, frenata, pioggia
nt=np.zeros((N,2)); cl=carica("clacson.mp3"); fr=carica("frenata.mp3"); a=lambda x:np.argmax(abs(x).max(1)>.12*abs(x).max()); cl=cl[a(cl):]; fr=fr[a(fr):]; cl/=abs(cl).max(); fr/=abs(fr).max()
BIANCO=R0+3.55; k=int((BIANCO-R0+.12)*SR); cl=cl[:k]; cl*=np.interp(np.arange(len(cl))/SR,[0,.01,1.5,3.4,3.6,4],[0,.8,.8,1,1,0])[:,None]; cl[-int(.05*SR):]*=np.linspace(1,0,int(.05*SR))[:,None]
metti(nt,cl,R0,1.0); f2=fr[:int(1.9*SR)].copy(); f2[-int(.1*SR):]*=np.linspace(1,0,int(.1*SR))[:,None]; metti(nt,f2,BIANCO-1.65,.85)
bw=rg.normal(0,1,(N,2)); pi=filt(bw,700,9000)*.05+filt(rg.normal(0,1,(N,2)),120,600)*.035
goc=np.zeros((N,2)); 
for x in rg.uniform(R0,T[35][0],900): g=np.arange(700)/SR; w=np.sin(2*np.pi*rg.uniform(1500,4200)*g)*np.exp(-g*rg.uniform(250,600)); pan=rg.random(); metti(goc,np.stack([w*pan,w*(1-pan)],1),x,rg.uniform(.01,.05))
S17=[s for s in SHOT if s[0]=="s17"][0][1]; S19=[s for s in SHOT if s[0]=="s19"][0][1]
pio=(pi+goc)*inv((0,0),(R0-.001,0),(R0+.01,1.1),(BIANCO,1.3),(BIANCO+.03,.0),(S17-.1,0),(S17+.6,.75),(T[34][1],.7),(S19+.2,0),(D,0))
fis=np.sin(2*np.pi*3150*t)[:,None]*np.ones((1,2))*.012*inv((0,0),(BIANCO,0),(BIANCO+.05,1),(S17+.8,0),(D,0))
imp=np.zeros((N,2)); metti(imp,colpo,BIANCO,.55)     # solo un tonfo cupo sul bianco
# finale: uccellini lievi
uc=np.zeros((N,2))
for x in np.arange(S19+.6,D-1.2,1.25):
    for j in range(rg.integers(2,5)): n=int(.075*SR); g=np.arange(n)/SR; f0=rg.uniform(3300,4300); w=np.sin(2*np.pi*(f0*g+9000*g*g*rg.choice((-1,1))))*np.hanning(n); metti(uc,np.stack([w*.3,w],1),x+rg.uniform(0,.3)+j*.11,.018)
uc=uc+riv(uc)*.5
duck=np.convolve((abs(vo).max(1)>.02).astype(float)[::480],np.ones(25)/25,"same"); duck=1-.38*np.interp(np.arange(N),np.arange(len(duck))*480,duck)[:,None]
m=vo*1.0+(fermo*.55+pn*.85)*duck+ps+nt+pio*duck+fis+imp+riv(nt)*.12+uc; m=np.tanh(m*1.02)/np.tanh(1.02); m*=.93/max(.93,abs(m).max())
wavfile.write("audio/mix.wav",SR,(m*32767).astype(np.int16)); print("ok",D,abs(m).max())
