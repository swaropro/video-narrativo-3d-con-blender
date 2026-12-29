"""Riallinea la voce di Alfio all'orologio del film (piano.py resta intatto: lo usa il rendering)."""
import subprocess,json,numpy as np
from scipy.io import wavfile
from piano import *
SR=48000; LENTO=.94
S=[(0.02,2.07),(2.39,3.51),(3.96,5.02),(5.33,6.01),(6.34,7.69),(8.06,9.52),(9.75,10.71),(11.0,12.46),(12.81,14.03),(14.35,16.24),(16.55,17.4),(17.75,20.52),(20.88,21.43),(21.8,22.74),(22.92,23.44),(23.75,25.34),(25.56,26.47),(26.81,27.76),(28.07,31.26),(31.57,32.42),(32.7,34.94),(35.29,37.32),(37.64,40.07),(40.33,41.42),(41.66,42.51),(42.76,44.27),(44.52,45.78),(46.11,47.17),(47.34,48.08),(48.41,50.17),(50.51,51.24),(51.55,53.86),(54.11,56.45),(56.75,58.55),(58.78,59.71),(60.02,62.07),(62.3,63.58),(63.91,64.91)]
assert len(S)==len(SEG)
v=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i","audio/voce_alfio.mp3","-af",f"aresample={SR},rubberband=tempo={LENTO}:pitchq=quality","-ac","2","-f","f32le","-"],capture_output=True).stdout,np.float32).reshape(-1,2).astype(float)
S=[(a/LENTO,b/LENTO) for a,b in S]; out=np.zeros((int((FINE+.2)*SR),2)); T2=[]
for i,(a,b) in enumerate(S):
    d=b-a
    if i==30: x=T[30][1]-d                                  # "e spinsero" finisce sul clacson
    elif i and SEG[i-1][2][-1] in "," and SEG[i][2][0].islower(): x=T2[-1][1]+min(a-S[i-1][1]+.06,T[i][0]-T[i-1][1]+.05)
    else: x=T[i][0]
    T2.append((round(x,3),round(x+d,3),SEG[i][2]))
    pre=min(.10,(a-S[i-1][1])/2 if i else a); post=min(.16,(S[i+1][0]-b)/2 if i+1<len(S) else .2)
    c=v[int((a-pre)*SR):int((b+post)*SR)].copy(); k=int(.012*SR); r=np.linspace(0,1,k)[:,None]; c[:k]*=r; c[-k:]*=r[::-1]
    j=int((x-pre)*SR); out[j:j+len(c)]+=c
for i in range(1,len(T2)):
    if T2[i][0]<T2[i-1][1]+.05: print("SOVRAPPOSTO",i,T2[i-1],T2[i])
wavfile.write("audio/voce_film.wav",SR,(out/max(1,abs(out).max())*32767).astype(np.int16)); json.dump(T2,open("audio/tempi.json","w"),ensure_ascii=False,indent=0)
print(max(abs(p[0]-q[0]) for p,q in zip(T2,T)),"scarto massimo dell'attacco"); print(max(T2[i+1][0]-T2[i][1] for i in range(29)),"pausa massima prima della spinta")
