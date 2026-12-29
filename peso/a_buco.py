from anim import *
from strada import *
from talpa import talpa
prep(); ambiente(lin("#120A2E"),lin("#7A3FD0"),0.,[tuple(V((0,1,.0)).normalized())],lin("#050414"),.8); m=S.materiali(); m.update(comuni()); pelli(m); m["scarpa"]=mat_pieno("scarpa","#2A211C",.4,coat=.3); r=random.Random(5)
C0=V((0,3.2,1.62)); Rb=.42
bm=bmesh.new(); S._ell(bm,Matrix(),C0,(Rb,)*3,48); b=B("vuoto"); BUC=S._fine("buco",bm,b.fine(b.emit((0,0,0),0.),False))
cre=lambda t:max(.001,.12*molla(t,25.05,2,5)+.88*st(t,25.3,26.6)+.05*math.sin(t*9)*st(t,25.3,26))
for v in BUC.data.vertices: v.co-=C0
anima(BUC,lambda t:TRS(C0,s=cre(t)))
def anello(nome,r0,r1,M,forza,sfuma):
    N=128; bm=bmesh.new(); vs=[[bm.verts.new((q*math.cos(i/N*math.tau),q*math.sin(i/N*math.tau),0)) for i in range(N)] for q in [r0+(r1-r0)*k/6 for k in range(7)]]
    for k in range(6):
        for i in range(N): bm.faces.new((vs[k][i],vs[k][(i+1)%N],vs[k+1][(i+1)%N],vs[k+1][i]))
    b=B(nome); x,y,z=b.xyz(b.coord("Object")); q=(x*x+y*y).pow(.5); u=((q-r0)/(r1-r0)).sat(); at=b.n("Math"); at.operation="ARCTAN2"; metti(b.nt,y,at.inputs[0]); metti(b.nt,x,at.inputs[1]); an=b.o(at)+q*-2.6
    t=b.noise(b.vec(an.sin()*1.3,(an+1.5708).sin()*1.3,q*9.),2.2,6,.62); f=(1.-u).pow(sfuma)*(.25+t.smooth(.35,.72)*1.6)*u.smooth(0.,.07)
    c=b.mix(u.pow(.6),lin("#FFD27A"),b.mix(u,lin("#FF7A1E"),lin("#D81E8A"))); mt=b.fine(b.mixsh((f*1.6).sat(),b.o(b.n("BsdfTransparent")),b.emit(c,f*forza)),False)
    o=metti_ogg(ogg(nome,bm,[mt],True),M); o.visible_shadow=False; return o
D=Matrix.Translation(C0)@Matrix.Rotation(R(-13),4,"Y")@Matrix.Rotation(R(11),4,"X")
od=anello("disco",Rb*1.18,2.05,D,1.9,1.5); anima(od,lambda t:D@Matrix.Rotation(-(t-25)*2.6,4,"Z")@Matrix.Scale(cre(t),4))
oa=anello("alone",Rb*1.0,Rb*1.75,Matrix(),2.0,2.0); Ma=Matrix.Translation(C0+V((0,.02,0)))@Matrix.Rotation(R(90),4,"X"); anima(oa,lambda t:Ma@Matrix.Rotation(-(t-25)*1.2,4,"Z")@Matrix.Scale(cre(t),4))
bm=bmesh.new()
for i in range(520):
    a=r.uniform(0,6.28); q=r.uniform(2.,16); S._ell(bm,Matrix(),(q*math.cos(a),r.uniform(16,20),1.6+q*math.sin(a)*1.2),(r.choice((.010,.014,.028)),)*3,6)
S._fine("stelle",bm,mat_luce("st","#DCE6FF",5.),0)
K=lambda x,z,y,rot,sc:Matrix.Translation((x,y,z))@Euler([R(q) for q in rot]).to_matrix().to_4x4()@Matrix.Scale(sc,4)@Matrix.Translation((0,0,-1.))
f=feltro; gr=lambda pz,T,F:None
def nonna(M):
    lil=f("lilla","#B48CC8")
    def occ(pz,T,F):
        bm=bmesh.new(); S._ell(bm,Matrix(),(0,-.115,1.06),(.125,.085,.24)); S._ell(bm,Matrix(),(0,-.135,.84),(.165,.115,.24)); S._ell(bm,Matrix(),(0,-.12,.95),(.150,.105,.24)); F("grem",bm,f("crema","#E8D4A8"),.014,8); bm=bmesh.new()
        for s in(1,-1):
            for i in range(20): a,b=[k/20*6.283 for k in(i,i+1)]; cap(bm,[T@V((s*.047+.034*math.cos(q),-.142,.043+.032*math.sin(q))) for q in(a,b)],[.004,.004])
        F("occhiali",bm,m["oro"],0)
    pupazzo(m,M,lil,f("scuro","#2B2A33"),m["p4"],f("grigio","#CFCBC6"),1.,gonna=1,mani=((.5,-.2,1.72),(-.5,-.2,1.66)),gomiti=((.42,-.03,1.42),(-.42,-.03,1.40)),stile="chignon",bocca=.13,extra=(occ,),cr=.03,passo=.12)
def vigile(M):
    def ber(pz,T,F):
        bm=bmesh.new(); S._ell(bm,T,(0,.0,.17),(.165,.165,.045)); S._ell(bm,T,(0,.01,.13),(.132,.135,.045)); F("cappello",bm,m["bianco"],.008); bm=bmesh.new(); S._ell(bm,T,(0,-.12,.105),(.10,.08,.012)); F("visiera",bm,m["nero"],0)
    pupazzo(m,M,f("navy","#2A4A9A"),f("navy2","#1C2B57"),m["p1"],f("neroc","#2A1C14"),1.,mani=((.55,-.2,1.62),(-.45,-.25,1.0)),stile="corti",bocca=.12,extra=(ber,),passo=.2)

def cresci(M0,T1,giro=1.6,Tin=25.15):
    """entra dal bordo, galleggia, poi spirala dentro il buco allungandosi verso il centro"""
    l,q,s=M0.decompose(); d=l-C0; r0=min(1.12,math.hypot(d.x,d.z)*.86); a0=math.atan2(d.z,d.x)
    def fn(t):
        e=st(t,Tin-.2,Tin+.9); u=min(1,max(0,(t-(T1-2.3))/2.3)); k=1-u**2.6; ra=r0*(k*(1+1.5*(1-e))); a=a0+giro*(1-e)*.6-.10*(t-26)-giro*2.4*u**2.2
        p=C0+V((ra*math.cos(a),d.y*k-.10*u,ra*math.sin(a)+.03*math.sin(t*3+a0))); al=1+2.6*u**3; sm=(1-u**5)*max(.001,1-.0*u)
        nat=Euler((math.sin(t*2+a0)*.25,-(a-a0)+math.sin(t*1.7+a0)*.2,0)).to_matrix().to_4x4()@q.to_matrix().to_4x4()
        # stiramento lungo il raggio
        ax=V((math.cos(a),0,math.sin(a))); SM=Matrix.Identity(4)
        for i_ in range(3):
            for j_ in range(3): SM[i_][j_]=(1/math.sqrt(al) if i_==j_ else 0)+(al-1/math.sqrt(al))*ax[i_]*ax[j_]
        return Matrix.Translation(p)@SM@nat@Matrix.Diagonal((s.x*max(.02,sm),s.y*max(.02,sm),s.z*max(.02,sm),1))
    return fn
def scioglimento(fn):   # cuoci() vuole TRS: lo stiramento obliquo si approssima con la scomposizione
    return fn
import types
def animato(crea,M0,T1,pesi,n=3,giro=1.6):
    G=attore(crea,n); pose(G,pesi); anima(G,cresci(M0,T1,giro)); visibile_fig(G,T1); return G
def visibile_fig(G,T1): [visibile(o,lambda t:25.0<=t<T1-.02) for o in figli(G)]
NN=[dict(mani=((.5,-.2,1.72),(-.5,-.2,1.66)),gomiti=((.42,-.03,1.42),(-.42,-.03,1.40)),bocca=.13,passo=.14),dict(mani=((.62,-.2,1.30),(-.62,-.2,1.62)),gomiti=((.44,-.03,1.34),(-.44,-.03,1.45)),bocca=.13,passo=-.16),dict(mani=((.5,-.2,1.72),(-.5,-.2,1.66)),gomiti=((.42,-.03,1.42),(-.42,-.03,1.40)),bocca=.05,passo=.14)]
from vestiti import grembiule,berretto,crema_gel
KK={k:feltro(k,c) for k,c in dict(lilla="#B48CC8",scuro="#2B2A33",grigio="#CFCBC6",crema="#E8D4A8",navy="#2A4A9A",navy2="#1C2B57",neroc="#2A1C14",menta="#7FD0B0",bianco="#F4EEE2").items()}
ag=lambda s:(lambda t:[.5+.5*math.sin(t*11+s),.5+.5*math.sin(t*17+s)])
animato(lambda i:pupazzo(m,Matrix(),KK["lilla"],KK["scuro"],m["p4"],KK["grigio"],1.,gonna=1,stile="chignon",extra=(grembiule(m,KK),),cr=.03,**NN[i]),K(-.60,2.62,3.0,(10,-32,14),.56),29.3,ag(0))
animato(lambda i:pupazzo(m,Matrix(),KK["navy"],KK["navy2"],m["p1"],KK["neroc"],1.,extra=(berretto(m),),**NN[i]),K(.62,2.60,3.1,(-8,150,-10),.55),29.0,ag(2))
animato(lambda i:pupazzo(m,Matrix(),KK["bianco"],KK["scuro"],m["p2"],KK["neroc"],1.,extra=(crema_gel(m,KK),),**NN[i]),K(-.95,1.05,3.9,(10,70,20),.52),28.6,ag(4))
def tpp(i):
    with Nuovi() as n: talpa(m,Matrix(),br=.16 if i==1 else 0.,bo=1.1 if i!=2 else .3)
    return n.g
animato(tpp,Matrix.Translation((.60,2.7,.88))@Euler((R(-10),R(28),R(-18))).to_matrix().to_4x4()@Matrix.Scale(.50,4),29.5,ag(1))
with Nuovi() as n: auto(m,0,0,"#F2C230")
G=n.g; anima(G,cresci(Matrix.Translation((-.78,3.3,1.18))@Euler((R(28),R(40),R(35))).to_matrix().to_4x4()@Matrix.Scale(.27,4),29.15)); visibile_fig(G,29.15)
fe=mat_pieno("lamp","#1E4A44",.4,metal=.5); lu=mat_luce("lampb","#FFE0A0",2.2)
for k,(x,z,ro,T1) in enumerate(((.95,3.0,35,28.8),(-1.0,1.75,-60,29.2),(.2,3.35,100,28.4))):
    with Nuovi() as n:
        bm=bmesh.new(); cap(bm,[V((0,0,-2.)),V((0,0,2.)),V((.5,0,2.3)),V((.85,0,2.2))],[.09,.06,.045,.04]); cap(bm,[V((0,0,-2.)),V((0,0,-1.4))],[.16,.12]); S._fine("la",bm,fe,0); bm=bmesh.new(); S._ell(bm,Matrix(),(.9,0,2.08),(.2,.2,.13)); S._fine("lb",bm,lu,0)
    anima(n.g,cresci(Matrix.Translation((x,3.6,z))@Matrix.Rotation(R(ro),4,"Y")@Matrix.Scale(.23,4),T1)); visibile_fig(n.g,T1)
pt=mat_pieno("sasso","#C9B08C",.85)
for i in range(190):
    a=r.uniform(0,6.28); q=r.uniform(.75,2.6); h=r.uniform(-.25,.25); bm=bmesh.new(); w=r.uniform(.02,.10)*(.4+q*.3); bmesh.ops.create_cube(bm,size=1); [setattr(v,"co",V((v.co.x*w*1.6,v.co.y*w,v.co.z*w*.35))*r.uniform(.85,1.15)) for v in bm.verts]
    o=metti_ogg(ogg("s",bm,[pt]),Matrix()); T1=r.uniform(26.8,29.6); wr=[r.uniform(-200,200) for _ in range(3)]
    def fn(t,a=a,q=q,h=h,T1=T1,wr=wr):
        u=min(1,max(0,(t-(T1-2.2))/2.2)); k=1-u**2.2; e=1+1.6*(1-st(t,25,26.2)); ra=q*k*e; an=a+1.1*(t-25)/q**1.2+3.5*u**2.5
        return Matrix.Translation(C0+(D.to_3x3()@V((ra*math.cos(an),ra*math.sin(an),h*k))))@Euler([R(x*(t-25)) for x in wr]).to_matrix().to_4x4()@Matrix.Scale(max(.02,1-u**4),4)
    anima(o,fn)
luce("POINT",C0+V((0,-.75,.0)),(0,0,0),"#FF9A45",120,shadow_soft_size=.5); luce("AREA",(-2.2,-.6,3.4),C0,"#7C6BFF",140,size=2.); luce("AREA",(2.4,.2,.2),C0,"#FF5FA8",60,size=1.5); luce("AREA",(.6,-.9,2.6),(0,.8,1.3),"#FFD9B0",16,size=1.)
sh=lambda t:.35*st(t,25.2,26.4)+.6*st(t,28,29)
zoom=lambda t:max(0,(t-28.9)/1.7)
pos=lambda t:(scossa(t,1)*.004*sh(t),2.86*min(1,zoom(t))**2.2+.08*st(t,26,28.5),1.62)
ypr=lambda t:(rumore(t*.8,2)*1.6*(1-st(t,28.6,29.2))+scossa(t)*.3*sh(t),rumore(t*.7,3)*1.2*(1-st(t,28.6,29.2))-6*(1-st(t,24.9,25.5))+scossa(t,2)*.3*sh(t),3*math.sin(t*1.3)*(1-st(t,28.6,29.2))-25*min(1,zoom(t))**2)
def mov(t,l):
    a=st(t,26.2,26.7)*(1-st(t,28.9,29.3)); g=st(t,28.75,29.35); return TRS((l*.02*a+l*.10*g,.05*a-.10*g+.012*math.sin(t*23+l)*a,.06*a-.62*g-1.1*st(t,29.15,29.6)),(0,(12*a+3*math.sin(t*19))*(l<0),0))
O=Occhi(m,pos,ypr,lens=20,dof=4,fuoco=lambda t:3.,mov=mov)
# gelato che diventa spaghetto (esteso da 26.2)
def filo(i):
    n=46; bm=bmesh.new(); b0=O.P(.09,0,-.042)+V((0,0,.045)); u_=V((-.06,.02,1)).normalized(); p0=b0+u_*.19; p3=C0-V((0,0,1.62))+V((.05,-.42,-.05)); pr=None
    for j in range(n+1):
        t=j/n; q=p0.lerp(p3,t)+V((.10*math.sin(t*9)*(1-t)*t*2,0,.32*math.sin(t*math.pi)*.6)); w=.026*(1-t)**1.1+.006
        if i==0: q=p0+V((0,0,-.03+.0004*j)); w=.012
        if pr: S._capsula(bm,pr[0],q,pr[1],w,12)
        pr=(q,w)
    g=bpy.data.objects.new("fg",None); bpy.context.scene.collection.objects.link(g); S._fine("filo",bm,mat_pieno("gelfilo","#A9C76A",.4,emis=lin("#A9C76A"),ef=.25),0).parent=g; return g
Gf=attore(filo,2); pose(Gf,lambda t:[st(t,26.0,27.0)*(1-.55*st(t,29.0,29.5))]); anima(Gf,lambda t:O.mano(t,1)@Matrix.Translation((0,0,0)))
anima(O.gel,lambda t:O.mano(t,1)@TRS(O.P(.09,0,-.042)*1.,(0,0,0),1.)@TRS(O.P(.09,0,-.042)*-1.)) if False else None
import json
def proj(t):   # centro e raggio del buco sullo schermo (frazioni di altezza)
    M=O.M(t).inverted(); c=M@C0; d=c.length; f=20/24
    if c.y<.02: return (0,0,9.)
    ra=math.asin(min(.9999,Rb*cre(t)/d)) if d>Rb*cre(t) else math.pi/2; return (c.x/c.y*f,-c.z/c.y*f,math.tan(ra)*f if ra<1.5 else 9.)
json.dump({f:proj(f/24) for f in range(600,745)},open("portale.json","w"))
gira("buco",600,741)
