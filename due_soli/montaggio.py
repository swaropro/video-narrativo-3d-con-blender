"""Montaggio: clip -> 24 fps (flusso ottico sul mondo fermo) -> luce/grana -> titoli, giorni, sottotitoli -> mp4"""
import cv2,json,os,subprocess,sys,numpy as np
from concurrent.futures import ProcessPoolExecutor
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from piano import *; from post import tratta
T=[tuple(q) for q in json.load(open('audio/tempi.json'))]
W,H=1080,1920; FPS=24; F="/usr/share/fonts/opentype/inter/"; 
def font(p,s): return ImageFont.truetype(F+p,s)
R1=[s for s in SHOT if s[0]=="s16"][0][1]; BIANCO=R1+3.55
dis=None
def leggi(n,i):
    d=f"clip/{n}"; k=[f for f in sorted(os.listdir(d)) if f.endswith(".png") and "tmp" not in f]; i=min(max(i,0),int(k[-1][:4])); return cv2.imread(f"{d}/{i:04d}.png"),json.load(open(f"{d}/{i:04d}.json"))
def quadro(n,a,fr,t):
    global dis
    x=(t-a)*fr; i=int(x+1e-6); u=x-i
    A,La=leggi(n,i)
    if fr>=12 or u<.02: return A,La
    B,Lb=leggi(n,i+1)
    if dis is None: dis=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
    ga,gb=[cv2.cvtColor(q,cv2.COLOR_BGR2GRAY) for q in(A,B)]; fa=dis.calc(ga,gb,None); fb=dis.calc(gb,ga,None); h,w=ga.shape; yy,xx=np.mgrid[0:h,0:w].astype(np.float32)
    wa=cv2.remap(A,xx-u*fa[...,0],yy-u*fa[...,1],cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE); wb=cv2.remap(B,xx-(1-u)*fb[...,0],yy-(1-u)*fb[...,1],cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    return cv2.addWeighted(wa,1-u,wb,u,0),[[p+(q-p)*u for p,q in zip(l,m)] for l,m in zip(La,Lb)]
def scritta(im,righe,fo,y,alfa,col=(255,255,255),spazio=1.28,ombra=9):
    if alfa<=0: return im
    L=Image.new("RGBA",(W,H),(0,0,0,0)); S=Image.new("L",(W,H),0); d=ImageDraw.Draw(L); s=ImageDraw.Draw(S); h=fo.size*spazio
    for k,r in enumerate(righe):
        w=d.textlength(r,font=fo); p=((W-w)/2,y+k*h); s.text(p,r,font=fo,fill=255,stroke_width=5); d.text(p,r,font=fo,fill=(*col,int(255*alfa)))
    S=S.filter(ImageFilter.GaussianBlur(ombra)).point(lambda v:int(min(255,v*1.5)*alfa*.78)); im=Image.composite(Image.new("RGB",(W,H),(8,6,10)),im,S); im.paste(L,(0,0),L); return im
def a_capo(t,fo,mx=900):
    d=ImageDraw.Draw(Image.new("L",(1,1))); R=[""]
    for p in t.split():
        q=(R[-1]+" "+p).strip()
        if d.textlength(q,font=fo)>mx and R[-1]: R.append(p)
        else: R[-1]=q
    if len(R)==2 and len(R[1])<len(R[0])*.45:
        p=t.split(); R=min(([" ".join(p[:i])," ".join(p[i:])] for i in range(1,len(p))),key=lambda r:abs(d.textlength(r[0],font=fo)-d.textlength(r[1],font=fo)))
    return R
def fai(j):
    cv2.setNumThreads(1); t=j/FPS; n,a,b,fr=[s for s in SHOT if s[1]<=t+1e-6][-1]
    A,L=quadro(n,a,fr,t); A=tratta(A,L,j); im=cv2.resize(A,(W,H),interpolation=cv2.INTER_LANCZOS4); im=cv2.addWeighted(im,1.35,cv2.GaussianBlur(im,(0,0),1.6),-.35,0)
    f=im.astype(np.float32)
    if n=="s16":  # lampo del clacson, poi bianco
        k=max(0,1-(t-a)/.22)*.55; w=np.clip((t-(BIANCO-.55))/.55,0,1)**2.2; f+=(255-f)*max(k,w)
    if n=="s17": f+=(255-f)*max(0,1-(t-a)/.9)**1.5
    if n in GIORNO: f*=1+.35*max(0,1-(t-a)/.25)                    # battito di luce a ogni passo
    if n=="s19": f+=(255-f)*max(0,1-(t-a)/.7)**1.5
    f*=min(1,t/.6)*min(1,max(0,(FINE-t)/1.1)); im=Image.fromarray(np.clip(f,0,255).astype(np.uint8)[:,:,::-1])
    if n in GIORNO: q=t-a; im=scritta(im,[f"GIORNO {GIORNO[n]}"],font("Inter-Light.otf",64),250,min(1,q/.25)*min(1,max(0,(b-t)/.3)),(255,232,196))
    if n=="s01": im=scritta(im,["IL GIORNO","DEI DUE SOLI"],font("Inter-Light.otf",92),265,np.clip((t-.5)/.6,0,1)*np.clip((b-t-.2)/.5,0,1),(255,236,205),1.2,14)
    fo=font("Inter-SemiBold.otf",58)
    for x,y,s in T:
        if x-.05<=t<y+.24: R=a_capo(s,fo); im=scritta(im,R,fo,1440-(len(R)-1)*36,min(1,(t-x+.05)/.12)*min(1,(y+.24-t)/.12))
    return im
def salva(j): f=f"fot/{j:05d}.jpg"; fai(j).save(f,quality=94,subsampling=0); return j
if __name__=="__main__":
    if len(sys.argv)>1 and sys.argv[1]=="prova":
        for x in sys.argv[2].split(","): fai(int(float(x)*FPS)).save(f"prove/m_{x}.png")
        sys.exit()
    os.makedirs("fot",exist_ok=True); N=int(FINE*FPS)
    with ProcessPoolExecutor(4) as ex:
        for j in ex.map(salva,range(N),chunksize=16):
            if j%240==0: print(j,N,flush=True)
    subprocess.run(["ffmpeg","-y","-v","error","-framerate",str(FPS),"-i","fot/%05d.jpg","-i","audio/mix.wav","-c:v","libx264","-crf","18","-preset","medium","-pix_fmt","yuv420p","-c:a","aac","-b:a","256k","-af","volume=3.5dB,alimiter=limit=0.89:level=false","-ar","48000","-shortest","-movflags","+faststart","IL_GIORNO_DEI_DUE_SOLI.mp4"],check=True)
