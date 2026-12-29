"""mix circolare di 32 s: tutto cio' che esce dalla fine rientra dall'inizio, cosi' il loop non ha stacchi"""
import numpy as np,subprocess
from scipy.signal import butter,sosfilt,fftconvolve,resample
from scipy.io import wavfile
SR=48000; D=32.; N=int(D*SR); t=np.arange(N)/SR; rg=np.random.default_rng(5)
def carica(f,af="anull"): return np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",f"voci/{f}.mp3","-af",af,"-ac","1","-ar",str(SR),"-f","f32le","-"],capture_output=True).stdout,np.float32).astype(float)
def filt(x,a,b=None,k="band"): return sosfilt(butter(2,(a,b) if k=="band" else a,k,fs=SR,output="sos"),x,axis=0)
def metti(M,x,s,g=1.,pan=0.):
    if x.ndim==1: x=np.stack([x*np.cos((pan+1)*np.pi/4),x*np.sin((pan+1)*np.pi/4)],1)*1.2
    i=(int(round(s*SR))+np.arange(len(x)))%N; np.add.at(M,i,x*g)
def inv(*p): return np.interp(t,[q[0] for q in p],[q[1] for q in p])[:,None]
def bordi(x,a=.01,b=.03): x=x.copy(); n,m=int(a*SR),int(b*SR); x[:n]*=np.linspace(0,1,n); x[-m:]*=np.linspace(1,0,m); return x
def ir(d,k,lo,hi): n=int(d*SR); q=filt(rg.normal(0,1,(n,2))*np.exp(-np.arange(n)/SR*k)[:,None],lo,hi); return q/np.sqrt((q**2).sum(0))
def riv(x,h): 
    y=np.zeros((N,2))
    for c in(0,1): z=fftconvolve(x[:,c],h[:,c]); y[:,c]=z[:N]; q=z[N:]; y[:len(q),c]+=q
    return y
Z=lambda:np.zeros((N,2)); stanza,grotta,vuoto=ir(.5,12,300,6000),ir(2.2,2.6,200,4200),ir(3.5,1.6,120,3500)
# ---------------- voci
V=Z(); VG=Z(); VV=Z()
def voce(f,a,b,dove,g=1.,af="anull",pan=0.,k=1.):
    x=carica(f,af); x=bordi(x[int(a/k*SR):int(b/k*SR)]); e=np.abs(x)>.15*np.abs(x).max(); x=x/np.sqrt((x[e]**2).mean())*.20; x=np.tanh(x*1.1)
    for M,z in((V,1.),(VG,1. if 11<=dove<21 else 0),(VV,1. if dove>=21 and dove<29 else 0)): z and metti(M,x,dove,g*z,pan)
voce("tu",.10,2.42,.05); voce("nonna",.05,1.80,2.45,1.05,pan=-.2); voce("vigile",.05,2.11,5.05,1.05,pan=.2); voce("pass",.05,1.56,9.52,1.25)
voce("talpa",.05,1.25,11.55,1.05); voce("tu",2.98,4.10,12.68); voce("talpa",2.0,3.22,13.72,1.05)
K=1.28; voce("magma",.05,1.72,17.3,1.1,f"asetrate=44100*{K},aresample=44100,atempo={1/K*1.06:.4f}",k=1.06)
voce("tu",4.75,6.70,22.0,.95); voce("tu",6.84,8.50,26.4,1.1); voce("gelataio",.05,1.56,29.75,1.05,pan=-.15)
vo=V+riv(V,stanza)*.10+riv(VG,grotta)*.30+riv(VV,vuoto)*.32
att=np.convolve(np.abs(V).max(1),np.ones(4800)/4800,"same"); duck=1-.55*np.clip(np.convolve(np.clip(att*14,0,1),np.ones(7200)/7200,"same"),0,1)[:,None]
# ---------------- musica: 120 bpm, 16 battute = 32 s esatti
def pluck(m,d=.7,br=.5):
    f=440*2**((m-69)/12); n=int(d*SR); q=np.arange(n)/SR; x=sum(np.sin(2*np.pi*f*h*q+h)*np.exp(-q*(5+3.2*h))/h**(1.7-br) for h in range(1,9)); x[:200]*=np.linspace(0,1,200); return x+filt(rg.normal(0,1,n),1500,6000)*np.exp(-q*160)*.12
def tuba(m,d=.42):
    f=440*2**((m-69)/12); n=int(d*SR); q=np.arange(n)/SR; x=np.tanh(1.8*sum(np.sin(2*np.pi*f*h*q)/h**1.5 for h in range(1,7))); return x*np.minimum(1,q/.015)*np.minimum(1,(d-q)/.08)*np.exp(-q*1.5)
def cassa(f0=52,d=.5,k=9): q=np.arange(int(d*SR))/SR; return np.sin(2*np.pi*(f0*q+f0*.22*(1-np.exp(-q*30))))*np.exp(-q*k)
def shaker(): q=np.arange(int(.07*SR))/SR; return filt(rg.normal(0,1,len(q)),5000,12000)*np.exp(-q*60)
piz,bas,per=Z(),Z(),Z(); C=[(60,64,67,71),(57,60,64,67),(62,65,69,72),(55,59,62,65)]; MEL=[76,79,76,74,72,None,74,76, 72,None,69,72,74,None,None,None, 77,76,74,72,69,None,72,74, 71,74,79,77,74,None,71,None]
for b in range(64):
    s=b*.5; bar=b//4; a=C[bar%4]; mag=1 if (s<8 or s>=29.5) else 0; low=0 if s<8 or s>=29.5 else(-2 if s<11 else -5 if s<16 else -7 if s<21 else -12)
    if s<21 or s>=29.5:
        g=1. if s<16 else .8
        if b%2==0: metti(bas,tuba(a[0]-24+low if b%4==0 else a[2]-36+low),s,.20*g)
        for z in(0,.25): metti(piz,pluck(a[1+(b%2)]+low,.5),s+z if z else s,.07*g*(b%2 or z>0),.3)
        metti(per,shaker(),s+.25,.10*g,.4); metti(per,shaker(),s,.05*g,-.4)
    if mag:
        for j in(0,1):
            n=MEL[(b*2+j)%32]; n and metti(piz,pluck(n,.9,.75),s+j*.25,.17,-.15)
    if 8<=s<21:
        metti(per,cassa(46 if s<16 else 40),s,.28+.02*(s-8)); 
        if b%2==1: metti(per,filt(rg.normal(0,1,int(.18*SR)),300,1800)*np.exp(-np.arange(int(.18*SR))/SR*26),s,.16)
        for j in range(2): metti(piz,pluck((a[0],a[2],a[1]-1,a[2]+1)[(b*2+j)%4]+low,.35,.3),s+j*.25,.13,-.3+.6*j)
mus=piz+riv(piz,stanza)*.15+bas+per
q=mus.copy(); mus=q*(1-inv((0,0),(10.9,0),(11.1,1),(29.4,1),(29.6,0),(32,0)))+(q*.75+riv(q,grotta)*.35)*inv((0,0),(10.9,0),(11.1,1),(29.4,1),(29.6,0),(32,0))
def pad(ns,a,b,g):
    x=Z(); 
    for m in ns:
        for c in(0,1):
            f=440*2**((m-69)/12)*(1+.002*(c-.5)); 
            for h in(1,2,3): x[:,c]+=np.sin(2*np.pi*f*h*t+m*h+c)/h**2*(.8+.2*np.sin(2*np.pi*.23*h*t+m))
    return x*g*inv((0,0),(a,0),(a+.6,1),(b-.4,1),(b,0),(32,0))
pads=pad((33,45,52,57,64),20.8,25.1,.035)+pad((60,64,69,71),21.6,24.9,.022)+pad((29,41,48,53,56),25.0,29.8,.045)
# ---------------- il "raddoppio": un tonfo a ogni secondo, sempre piu' grave e forte
rad=Z()
for k in range(1,21): metti(rad,cassa(74*2**(-min(k,16)/16),.55+.02*k,7.5-.2*k)+0,k,.20+.016*k); metti(rad,pluck(84-k,.25,.2),k,.05)
for k in range(1,7): metti(rad,filt(rg.normal(0,1,int(.16*SR)),500,3500)*np.exp(-np.arange(int(.16*SR))/SR*34),k,.05+.03*k)
# salita finale: contatore che torna a 70 kg (scala che scende)
for j in range(24): metti(rad,pluck(96-j,.18,.4),29.45+j*.052,.07)
# ---------------- effetti
E=Z(); cr,me,bu=carica("sfx_crollo"),carica("sfx_metro"),carica("sfx_buco"); cr/=abs(cr).max(); me/=abs(me).max(); bu/=abs(bu).max()
cep=bordi(cr[int(.3*SR):int(1.1*SR)],.01,.2)
for s,g in((2,.45),(3,.5),(4,.62),(5,.55),(6,.7)): metti(E,cep,s-.03,g)
metti(E,bordi(cr[int(.9*SR):int(3.*SR)],.05,.5),6.35,1.0); metti(E,bordi(cr[int(1.45*SR):int(2.8*SR)],.02,.4),8.95,.85); metti(E,bordi(me[:int(1.75*SR)],.005,.5),9.40,.55); metti(E,bordi(cr[int(1.45*SR):int(2.8*SR)],.02,.4),10.85,.7); metti(E,bordi(cr[int(.9*SR):int(3.*SR)],.05,.5),14.75,.9)
metti(E,np.stack([bu,np.roll(bu,300)],1),24.75,.8)
def soffio(d,f0,f1,g=1.):
    n=int(d*SR); q=np.arange(n)/n; x=rg.normal(0,1,n); y=np.zeros(n); L=2400
    for i in range(0,n,L): f=f0*(f1/f0)**(i/n); y[i:i+L]=filt(x[max(0,i-2400):i+L],f*.6,f*1.6)[-len(x[i:i+L]):]
    return y*np.sin(np.pi*q)**1.5*g
for s,d,a,b,g in((7.25,.95,1800,300,.5),(9.0,.5,1600,500,.45),(10.8,.5,1500,300,.4),(15.2,1.1,1700,250,.5),(20.4,.9,900,200,.5),(24.5,.7,300,3000,.55),(29.0,1.5,200,2600,.45)): metti(E,soffio(d,a,b),s,g)
# vetri in cantina
for i in range(26): q=np.arange(int(.22*SR))/SR; f=rg.uniform(2200,5600); metti(E,(np.sin(2*np.pi*f*q)+.5*np.sin(2*np.pi*f*1.53*q))*np.exp(-q*rg.uniform(18,40)),8.12+rg.exponential(.22),rg.uniform(.02,.07),rg.uniform(-.8,.8))
# tuffo nella lava + bolle; pop dei mostriciattoli
metti(E,filt(rg.normal(0,1,int(.7*SR)),120,1400)*np.exp(-np.arange(int(.7*SR))/SR*6),16.27,.55)
def pop(f0,f1,d=.11): q=np.arange(int(d*SR))/SR; f=f0*(f1/f0)**(q/d); return np.sin(2*np.pi*np.cumsum(f)/SR)*np.sin(np.pi*q/d)
for s in rg.uniform(16.2,20.8,34): metti(E,pop(rg.uniform(90,220),rg.uniform(260,520),rg.uniform(.06,.14)),s,rg.uniform(.04,.13),rg.uniform(-.8,.8))
for s,f in((11.12,300),(16.95,240),(18.3,340),(18.7,310),(19.2,380),(19.5,350)): metti(E,pop(f,f*2.6,.16),s,.22)
for i in range(8): metti(E,pop(900,420,.05),21.7+i*.36+.42,.05)
metti(E,pop(500,1100,.09),.95,.10); metti(E,pop(1400,700,.12),30.3,.07)
# goccia della grotta
for s in(11.9,12.9,13.6,14.5): q=np.arange(int(.12*SR))/SR; metti(VG,np.sin(2*np.pi*(1300*q+2600*q*q))*np.exp(-q*40),s,.0)
# ambienti
bw=rg.normal(0,1,(N,2)); 
fv=np.fft.rfft(bw,axis=0); bw=np.fft.irfft(fv,N,axis=0)      # rumore periodico: nessuno stacco al loop
def fb(a,b): f=np.fft.rfftfreq(N,1/SR); m=((f>a)&(f<b))/np.maximum(f,40)**.5; y=np.fft.irfft(fv*m[:,None],N,axis=0); return y/y.std()
via=fb(150,2600)*.012*inv((0,1),(7.2,1),(7.8,0),(29.6,0),(30.8,1),(32,1)); uc=Z()
for s in list(np.arange(.4,7,1.1))+[30.6,31.5]:
    for j in range(rg.integers(2,5)): q=np.arange(int(.07*SR))/SR; f=rg.uniform(3200,4800); metti(uc,np.sin(2*np.pi*(f*q+rg.uniform(-6000,9000)*q*q))*np.sin(np.pi*q/.07),s+j*.11,.018,rg.uniform(-.9,.9))
tr=fb(60,500)*.05*inv((0,0),(9.3,0),(9.5,1),(10.9,1),(11.05,0),(32,0))
for s in np.arange(9.6,10.9,.32): metti(E,cassa(90,.08,40),s,.10); metti(E,cassa(80,.08,40),s+.09,.08)
la=fb(35,220)*.075*inv((0,0),(15.6,0),(16.2,1),(20.7,1),(21.3,.6),(24.8,.5),(25.1,0),(32,0)); bh=fb(25,130)*.11*inv((0,0),(24.9,0),(26.5,1),(29.,1.1),(30.1,0),(32,0))
gr=fb(200,900)*.010*inv((0,0),(10.9,0),(11.1,1),(15.4,1),(15.9,0),(32,0))
fx=E*.62+uc+via+tr+la+bh+gr
sil=inv((0,1),(24.80,1),(24.97,.12),(25.12,1),(32,1))   # un attimo di vuoto quando nasce il buco nero
mix=vo*1.0+(mus*.62+pads+rad*.62)*duck*sil+fx*(.35+.65*duck)*sil
g=.13/np.sqrt((mix**2).mean()); mix=np.tanh(mix*g*1.25)*.93
wavfile.write("mix.wav",SR,(np.clip(mix,-1,1)*32767).astype(np.int16))
r=lambda a,b,x:round(20*np.log10(np.sqrt((x[int(a*SR):int(b*SR)]**2).mean())+1e-9),1)
print("voce/resto dB:",[(round(a,1),r(a,b,vo*g),r(a,b,(mix/.93)-vo*g)) for a,b in((.1,2.2),(2.5,4.1),(5.1,7),(9.6,10.9),(11.6,12.6),(12.7,13.6),(13.8,14.9),(17.3,18.9),(22,23.8),(26.4,28),(29.8,31.2))]); print("giunta:",abs(mix[0]-mix[-1]).max(),"salto medio",abs(np.diff(mix[:SR],axis=0)).mean())
