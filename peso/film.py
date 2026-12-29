# film.py i n  -> compone i fotogrammi k%n==i in out/ ; film.py prova t1,t2.. -> foglio
import sys,os,json,math,numpy as np,cv2
from testi import post,riga,fo,B_,L_
from PIL import Image,ImageDraw,ImageFont,ImageFilter
H,W=1920,1080; TOT=768; P={int(k):v for k,v in json.load(open("portale.json")).items()}
SC=[("strada",0,192),("metro",192,264),("grotta",264,384),("lava",384,504),("nucleo",504,600),("buco",600,738),("strada",738,768)]
B1=(255,255,255)
#        da    a     chi          colore          righe
BT=[(0.10,2.35,"TU",(108,232,140),[[("«Che buono",0)],[("il ",0),("GELATO!",1),("»",0)]]),
(2.45,4.25,"NONNA",(214,170,240),[[("«Ma quanto hai",0)],[("MANGIATO?!",1),("»",0)]]),
(5.05,7.05,"VIGILE",(130,180,255),[[("«Ehi! Qui non può",0)],[("SOSTARE!",1),("»",0)]]),
(9.55,10.95,"PASSEGGERO",(110,225,210),[[("«E permesso, ",0),("EH!",1),("»",0)]]),
(11.55,12.66,"TALPA",(255,206,70),[[("«Prima ",0),("VOLTA?",1),("»",0)]]),
(12.70,13.68,"TU",(108,232,140),[[("«Come mi ",0),("FERMO?!",1),("»",0)]]),
(13.75,15.15,"TALPA",(255,206,70),[[("«Non ti ",0),("FERMI.",1),("»",0)]]),
(17.30,19.10,"MAGMA",(255,150,80),[[("«Ehi! Uno ",0),("NUOVO!",1),("»",0)]]),
(22.0,24.1,"TU",(108,232,140),[[("«Volevo solo",0)],[("un ",0),("GELATO…",1),("»",0)]]),
(26.4,28.35,"TU",(108,232,140),[[("«",0),("MAMMA MIAAA!",1),("»",0)]]),
(29.75,31.45,"GELATAIO",(140,240,205),[[("«Ecco il tuo",0)],[("GELATO!",1),("»",0)]])]
def st(t,a,b): x=min(1,max(0,(t-a)/(b-a))); return x*x*(3-2*x)
L2=math.log2; LUNA=7.35e22; TERRA=5.97e24
KN=[(0,L2(70)),(16,L2(70)+16),(17,L2(70)+18),(21,L2(LUNA*.4)),(22,L2(LUNA)),(24.2,L2(TERRA)),(26.6,L2(TERRA*100)),(29.4,L2(TERRA*100)),(30.7,L2(70)),(32,L2(70))]
def kg(t): return 2**np.interp(t,[a for a,_ in KN],[b for _,b in KN])
def it(v,d=0): s=f"{v:,.{d}f}"; return s.replace(",","§").replace(".",",").replace("§",".")
def peso(t):
    v=kg(t)
    if v<1000: return it(round(v)),"kg"
    T=v/1000
    if v>=TERRA*.95: e=v/TERRA; e=100 if e>97 else e; return (it(e,1) if e<9.95 else it(e)).replace(",0",""),("Terra" if e<1.05 else "Terre")
    if v>=LUNA*.38: e=v/LUNA; return (it(e,1) if e<9.95 else it(e)).replace(",0",""),("Luna" if .95<e<1.05 else "Lune")
    for s,n in((1e15,"mln di mld t"),(1e9,"mld t"),(1e6,"mln t")):
        if T>=s: e=T/s; return (it(e,1) if e<9.95 else it(e)),n
    return (it(T,1) if T<9.95 else it(T)),"t"
def leggi(n,f):
    p=f"fot/{n}/{f+1000:05d}.png"; a=cv2.imread(p) if os.path.exists(p) and os.path.getsize(p) else None
    if a is None: raise SystemExit(f"manca {p}")
    return a[:,:,::-1]
_r=np.random.default_rng(3)
def _ru(n):   # rumore che si ripete senza giunture
    q=np.pad(_r.random((n*2,n)).astype(np.float32),4,mode="wrap"); sx,sy=540/n,1920/(2*n); W2,H2=round((n+8)*sx),round((2*n+8)*sy); z=cv2.resize(q,(W2,H2),interpolation=cv2.INTER_CUBIC); x,y=round(4*sx),round(4*sy); return z[y:y+1920,x:x+540]
RU=[_ru(n) for n in(4,9,20,45)]
def polvere(a,t,col,al,vel=900):
    if al<=.004: return a
    z=0
    for i,(q,w) in enumerate(zip(RU,(.5,.27,.15,.08))): z=z+np.roll(np.roll(q,-int(t*vel*(1+.35*i))%q.shape[0],0),int(t*70*(i+1))%540,1)[:960]*w
    z=cv2.resize(z,(a.shape[1],a.shape[0])); m=np.clip((z-(1.0-al*1.05))*4.2,0,1)[...,None]; m=np.maximum(m,max(0,al-.72)/.28); lum=np.minimum(.62+.75*z,1.13)[...,None]
    return np.clip(a*(1-m)+np.array(col,np.float32)*lum*m,0,255)
def fumo(t):   # (colore, quantita', velocita')
    f=lambda a,b,c,d:st(t,a,b)*(1-st(t,c,d))
    return [((176,146,112),f(7.18,7.76,7.99,8.36),1100),((150,120,96),.62*f(9.0,9.12,9.2,9.5),1500),((190,180,170),.70*f(9.38,9.46,9.5,9.8),1300),((140,112,92),f(10.72,10.98,11.02,11.42),1200),((226,104,40),f(15.42,15.97,16.02,16.40),1000),((255,120,30),f(20.45,20.97,21.02,21.5),700)]
def quadro(k):
    t=k/24
    for n,a,b in SC:
        if a<=k<b: break
    im=leggi(n,k-(768 if n=="strada" and k>400 else 0)).astype(np.float32)
    if n=="buco" and k>=700:      # portale: la strada dell'inizio dentro il buco
        s=leggi("strada",k-768).astype(np.float32); h,w=im.shape[:2]; cx,cy,r=P[k]; r*=(st(k,699,712)*.97); r=min(r,1.4); z=min(1.,max(.05,3.75*r)); cx,cy=(cx*h+w/2),(cy*h+h/2)
        cxs=lambda q:q; M=np.float32([[z,0,cx-z*w/2],[0,z,cy-z*h*.44]]); 
        if z>=1: M=np.float32([[1,0,(cx-w/2)*0],[0,1,0]])
        else: u=st(z,.6,1.); M[0,2]=M[0,2]*(1-u)+(w-z*w)/2*u; M[1,2]=M[1,2]*(1-u)+(h-z*h)/2*u
        yy,xx=np.mgrid[:h,:w].astype(np.float32); d=np.hypot(xx-cx,yy-cy)/(r*h+1e-3); tw=np.clip(d-.55,0,1)**2*2.2*(1-st(r,.3,.8)); X=cx+(xx-cx)*np.cos(tw)-(yy-cy)*np.sin(tw); Y=cy+(xx-cx)*np.sin(tw)+(yy-cy)*np.cos(tw)
        iM=cv2.invertAffineTransform(M); q=cv2.remap(s,iM[0,0]*X+iM[0,2],iM[1,1]*Y+iM[1,2],cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
        e=max(2,r*h*.05); m=np.clip((r*h-np.hypot(xx-cx,yy-cy))/e,0,1)[...,None]; gl=np.exp(-((np.hypot(xx-cx,yy-cy)-r*h)/(r*h*.12+3))**2)[...,None]*(1-st(r,.35,.9))*st(k,699,706)
        q=q*(1+.12*(1-st(k,706,728))); im=np.clip(im*(1-m)+q*m+gl*np.array((255,214,150),np.float32)*.8,0,255)
    for c,al,v in fumo(t): im=polvere(im,t,c,al,v)
    x=st(t,24.72,24.98) if t<25 else 1-st(t,25.0,25.35)      # implosione: tutto al nero verso il centro
    if x>0:
        h,w=im.shape[:2]; yy,xx=np.mgrid[:h,:w].astype(np.float32); d=np.hypot(xx-w/2,yy-h*.5)/h; R=.95*(1-x) if t<25 else .95*(1-x); m=np.clip((R-d)/.10+.0,0,1)[...,None]; an=np.exp(-((d-R)/.03)**2)[...,None]*x*(1-x)*4; im=np.clip(im*m+an*np.array((255,190,110)),0,255)
    return Image.fromarray(im.astype(np.uint8)),t
def strato(im,a,fn):   # disegna con trasparenza a
    if a<=.01: return im
    c=im.copy(); fn(c); return c if a>=.99 else Image.blend(im,c,a)
def scritte(im,t):
    w0=(255,255,255)
    at=max(1-st(t,4.3,4.7),st(t,31.3,31.75)); 
    def tit(c): riga(c,165,[("E se pesassi il",w0)],fo(B_,78)); riga(c,262,[("DOPPIO ogni secondo?",(255,212,74))],fo(B_,70))
    im=strato(im,at,tit)
    p,u=peso(t%32); bat=math.exp(-(t%1)*7) if t<21 and t>=1 else 0; cx_=st(t,16,16.6)*(1-st(t,30.9,31.4)); col=(255,int(255-29*cx_),int(255-105*cx_))
    dy=-int(300*st(t,29.3,29.7)*(1-st(t,31.0,31.45)))
    def cont(c):
        f=fo(L_,int(112*(1+.07*bat))); d=ImageDraw.Draw(c); w=d.textlength(p,font=f); riga(c,470+dy,[("PESO",w0)],fo("Inter-SemiBold.otf",28),cx=110,ombra=5); riga(c,498+dy-int(5*bat),[(p,col)],f,cx=66+w/2); g=fo(L_,52 if len(u)<7 else 40); wu=d.textlength(u,font=g); riga(c,dy+(552 if len(u)<7 else 562),[(u,col)],g,cx=66+w+16+wu/2)
    im=strato(im,1,cont)
    for a,b,chi,cl,rr in BT:
        if a<=t<b+.12:
            x=min(1,(t-a+1/24)/.14); y0=1240+int(26*(1-x)**2)
            def ba(c):
                f=fo("Inter-SemiBold.otf",30); d=ImageDraw.Draw(c); w=d.textlength(chi,font=f); d.rounded_rectangle((540-w/2-22,y0-52,540+w/2+22,y0-6),23,fill=cl); d.text((540-w/2,y0-47),chi,font=f,fill=(20,20,24))
                for i,r in enumerate(rr): riga(c,y0+4+i*76,[(s,cl if q else w0) for s,q in r],fo(B_,66))
            im=strato(im,min(x,1-st(t,b-.02,b+.12)),ba)
    return im
def fai(k): im,t=quadro(k); return scritte(post(im),t)
if __name__=="__main__":
    if sys.argv[1]=="prova":
        I=[]
        for x in sys.argv[2].split(","):
            try: I.append(fai(int(round(float(x)*24))).resize((324,576)))
            except SystemExit as e: print(e)
        c=min(6,len(I)); o=Image.new("RGB",(324*c,576*-(-len(I)//c))); [o.paste(q,(i%c*324,i//c*576)) for i,q in enumerate(I)]; o.save("prove/foglio.png")
    else:
        cv2.setNumThreads(1); os.makedirs("out",exist_ok=True); i,n=int(sys.argv[1]),int(sys.argv[2])
        for k in range(i,TOT,n): fai(k).save(f"out/{k:05d}.jpg",quality=96,subsampling=0)
