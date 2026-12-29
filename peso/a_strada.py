from anim import *
import strada; from strada import *
import scena as S
strada.CX,strada.CY=-4.7,.95
m=costruisci(); pelli(m)
R0=lambda t:0. if t<0 else .25*st(t,0,1)+.35*molla(t,1.)+.7*molla(t,2.)+.6*molla(t,3.)+.5*molla(t,4.)+.6*molla(t,6.)
valore(strada.RAG[0].id_data,strada.RAG[0].path_from_id("outputs")+"[0].default_value" if False else f'nodes["{strada.RAG[0].name}"].outputs[0].default_value',R0)
# ---- foglie che cadono
fg=[o for o in bpy.data.objects if o.data and o.data.name=="foglia" and 1.55<o.location.z<4.6 and o.location.y<10.1 and -6.05<o.location.x<-2.4][:]
r=random.Random(9)
for o in fg[:90]:
    M0=o.matrix_world.copy(); l0=M0.to_translation(); q0=M0.to_quaternion(); s0=M0.to_scale(); a=r.uniform(0,6.28); w=r.uniform(1.,2.); v=r.uniform(.25,.5)
    def fn(t,l0=l0,q0=q0,s0=s0,a=a,w=w,v=v):
        z=.17+((l0.z-.17-(t+2.8)*v)%4.4); return Matrix.LocRotScale(V((l0.x+math.sin(t*w+a)*.22,l0.y+math.cos(t*w*.7+a)*.15,z)),q0@Euler((t*w,t*w*.7,a)).to_quaternion(),s0)
    anima(o,fn)
# ---- auto
for x,y,c,v in((-2.55,7.5,"#F2C230",0),(-2.55,34,"#D94A3A",3.4),(2.55,-6,"#4FA3C7",-3.),(-2.55,17,"#EDE6DA",0)):
    with Nuovi() as n: auto(m,x,y,c)
    g=n.g; 
    if v: anima(g,lambda t,v=v:TRS((0,-v*(t+2.8),0)))
# ---- cratere animato
CXY=V((strada.CX,strada.CY,0)); z0=.145; rr=random.Random(4)
sc=lambda t:max(.001,.45*molla(t,2.)+.30*molla(t,3.)+.35*molla(t,4.)+.25*molla(t,6.))
bm=bmesh.new(); bmesh.ops.create_circle(bm,cap_ends=True,segments=40,radius=.50); o=metti_ogg(ogg("buco",bm,[mat_pieno("terra","#1E130B",.95)]),Matrix()); anima(o,lambda t:TRS(CXY+V((0,0,z0+.004 if t>2 else -.5)),s=(sc(t)+.0,)*3)); visibile(o,lambda t:t>=2)
for giro,(r0,r1,n,inc) in enumerate(((.30,.62,11,24),(.60,.98,15,17))):
    for i in range(n):
        a0,a1=[(i+k+rr.uniform(-.12,.12))/n*math.tau for k in(.04,.93)]; am=(a0+a1)/2; bm=bmesh.new(); pr=[(r0*rr.uniform(.8,1.1),a0),(r1*rr.uniform(.9,1.15),a0),(r1*rr.uniform(1.,1.2),am),(r1*rr.uniform(.9,1.15),a1),(r0*rr.uniform(.8,1.1),a1)]
        c=V((math.cos(am),math.sin(am),0))*(r0+r1)/2; vs=[bm.verts.new(V((q*math.cos(a),q*math.sin(a),0))-c) for q,a in pr]; f=bm.faces.new(vs); e=bmesh.ops.extrude_face_region(bm,geom=[f]); bmesh.ops.translate(bm,verts=[x for x in e["geom"] if isinstance(x,bmesh.types.BMVert)],vec=(0,0,.07)); bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
        asse=V((-math.sin(am),math.cos(am),0)); k=inc*rr.uniform(.6,1.3); o=smussa(metti_ogg(ogg("lastra",bm,[m["marcia"]]),Matrix()),.012); ap=2. if giro==0 else 2.9; sf=rr.uniform(0,.12); sp=rr.uniform(.5,1.6); rx=rr.uniform(-300,300)
        def fn(t,c=c,asse=asse,k=k,giro=giro,ap=ap,sf=sf,sp=sp,rx=rx):
            x=molla(t,ap+sf,4,6); s=sc(t)/1.1 if giro==0 else .75+.25*min(1.4,sc(t)); f=st(t,3,6); u=max(0,t-7.05-sf)
            z=z0+lerp(-.13,(-.10-.12*f if giro==0 else .05+.05*f),x)+.03*colpo(t,4,.3)+.03*colpo(t,5,.3)+.04*colpo(t,6,.3)+(sp*2.2*u-4.9*u*u*1.3)
            return Matrix.Translation(CXY+c*(s+u*.5)+V((0,0,z)))@Matrix.Rotation(R(k*x*(1+.5*f)+rx*u),4,asse)
        anima(o,fn)
pt=mat_pieno("sasso","#C9B08C",.85)
for i in range(120):
    a=rr.uniform(0,6.28); q=rr.uniform(.2,1.0); bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=1,radius=rr.uniform(.012,.045)*(1.5 if i>80 else 1)); [setattr(v,"co",v.co*rr.uniform(.7,1.3)) for v in bm.verts]; o=metti_ogg(ogg("s",bm,[pt]),Matrix())
    T0=2+(i%5) if i<80 else 7.05+rr.uniform(0,.3); vz=rr.uniform(1.4,3.4)*(1.3 if i>=80 else 1); vr=rr.uniform(.2,1.1); w=rr.uniform(-500,500)
    def fn(t,a=a,q=q,T0=T0,vz=vz,vr=vr,w=w):
        u=max(0,t-T0); tv=2*vz/9.8; z=vz*u-4.9*u*u if u<tv else 0; u=min(u,tv); return TRS((CXY.x+(q+vr*u)*math.cos(a),CXY.y+(q+vr*u)*math.sin(a),z0+.02+z),(w*u,w*u*.7,0))
    anima(o,fn); visibile(o,lambda t,T0=T0:t>=T0)
# ---- personaggi
f=feltro; K={n:f(n,c) for n,c in dict(rosso="#D8422F",verde="#1F7A4C",blu="#2B4FA0",arancio="#EE7A24",viola="#6B3FA0",crema="#E8D4A8",jeans="#33507F",scuro="#2B2A33",rosa="#F08A7C",petrolio="#1E6E73",grigio="#CFCBC6",castano="#5A3218",neroc="#1C1614",biondo="#E2A63E",lilla="#B48CC8",navy="#2A4A9A",navy2="#1C2B57",bianco="#F4EEE2",menta="#7FD0B0").items()}
from vestiti import grembiule,berretto,paletta,crema_gel
def persona(posn,yaw,k0,poses,pesi,**kw):
    """poses: lista di dict (mani,gomiti,passo,bocca,testa) sopra k0"""
    G=attore(lambda i:pupazzo(m,Matrix(),*k0,**{**kw,**(poses[i])}),len(poses)); pose(G,pesi)
    def fn(t): p,z=posn(t); return Matrix.Translation(V(p)+V((0,0,.14+z)))@Matrix.Rotation(R(yaw(t)),4,"Z")@Matrix.Diagonal((1,1,1+.012*math.sin(t*3+p[0]*5),1))
    anima(G,fn); return G
MJ=dict(mani=((.30,-.05,.85),(-.30,-.05,.85)))
def cam_(q): return dict(passo=q,mani=((.3,-.05-q*1.4,.86),(-.3,-.05+q*1.4,.86)))
SH=dict(mani=((.2,-.24,1.56),(-.2,-.24,1.56)),gomiti=((.40,-.15,1.22),(-.40,-.15,1.22)),bocca=.13)   # spavento, mani alle guance
# passanti: camminano e poi si fermano a guardare
A=[(-5.62,4.6,8,"verde","crema","p1","biondo","corti",.9,2.6),(-4.05,5.2,-10,"arancio","jeans","p3","neroc","ricci",.8,3.2),(-5.3,7.2,0,"blu","scuro","p2","neroc","corti",.9,3.0),(-4.5,8.4,5,"rosso","jeans","p4","castano","caschetto",.75,3.4),(-5.6,10.4,0,"viola","scuro","p1","castano","caschetto",.8,3.8),(-4.7,12.5,0,"petrolio","crema","p3","neroc","ricci",.8,4.2)]
for x,y,g,a,b,p,c,s,v,ts in A:
    w=camminata((x,y+v*(ts+2.8),0),(x,y,0),-2.8,ts)
    persona(lambda t,w=w:(w(t)[0],w(t)[2]+.05*colpo(t,7.1,.4)),lambda t,g=g,ts=ts:g*st(t,ts-.3,ts+.2),(K[a],K[b],m[p],K[c]),[MJ,cam_(.15),cam_(-.15),SH],lambda t,w=w,ts=ts:[max(0,w(t)[1]),max(0,-w(t)[1]),molla(t,ts+.25,2,6)*.9],stile=s)
# nonna: arriva, si gira, parla 2.4-4.1
w=camminata((-4.35,6.6,0),(-5.04,2.75,0),-2.8,2.0)
NO=dict(gomiti=((.40,-.04,1.14),(-.40,-.04,1.14)),mani=((.26,-.26,1.10),(-.26,-.26,1.10)))
persona(lambda t:(w(t)[0]+V((0,.5*st(t,7.1,7.6),0)),w(t)[2]+.03*sum(colpo(t,2.4+q,.15) for q in(0,.35,.8))+.12*math.sin(math.pi*st(t,7.1,7.5))),lambda t:lerp(4,-6,st(t,2,2.5))+7*st(t,4.8,5.2),(K["lilla"],K["scuro"],m["p4"],K["grigio"]),[NO,dict(NO,passo=.12),dict(NO,passo=-.12),dict(NO,bocca=.12),dict(mani=((.55,-.30,1.46),(-.50,-.36,1.40)),gomiti=((.44,-.05,1.18),(-.44,-.06,1.14)),testa=(0,10)),SH],
  lambda t:[max(0,w(t)[1]),max(0,-w(t)[1]),parla(t,2.45,4.05),(molla(t,2.35,2,6)*(1+.15*math.sin(t*14)*(t<4.1)))*(1-st(t,4.1,4.6)),st(t,4.4,4.8)*(1+.05*math.sin(t*9))],h=.90,gonna=1,stile="chignon",extra=(grembiule(m,K),),cr=.03)
# vigile: 4.3 arriva, 5.0-7.1 parla
wv=camminata((-3.2,6.2,0),(-4.33,2.62,0),2.4,4.9)
persona(lambda t:(wv(t)[0]+V((0,.6*st(t,7.1,7.6),0)),wv(t)[2]+.14*math.sin(math.pi*st(t,7.12,7.55))),lambda t:lerp(-18,6,st(t,4.5,5.)),(K["navy"],K["navy2"],m["p1"],K["neroc"]),[MJ,cam_(.17),cam_(-.17),dict(MJ,bocca=.12),dict(mani=((.13,-.52,1.44),(-.28,-.36,1.16)),gomiti=((.40,-.22,1.25),(-.40,-.06,1.10)),testa=(0,14)),SH],
  lambda t:[max(0,wv(t)[1]),max(0,-wv(t)[1]),parla(t,5.05,7.0),molla(t,4.95,2,6)*(1-st(t,7.05,7.25)),st(t,7.05,7.3)],stile="corti",extra=(berretto(m),))
visibile_da=None
# ---- tu
def zc(t):
    z=1.58-.05*molla(t,2,3,5)-.11*molla(t,3,3,5)-.16*molla(t,4,3,5)-.16*molla(t,5,3,5)-.14*molla(t,6,3,5)-.012*colpo(t,1,.3); u=max(0,t-7.12); return z-2.2*u*u-.25*u+rumore(t*.9)*.006*(t<7)
sh=lambda t:sum(colpo(t,k,.25)*(.25+.18*k) for k in(1,2,3,4,5,6))+1.6*colpo(t,7.08,.9)
pos=lambda t:(-4.68+scossa(t,1)*.006*sh(t),.05+.10*st(t,3,6),zc(t))
def ypr(t):
    y=7*st(t,-2.9,-2.6)*(1-st(t,-1.0,-.15))+2*st(t,2.0,2.5)-3.5*st(t,4.4,5.0); p=-12+4*st(t,-2.9,-2.7)*(1-st(t,-1.,-.1))-5*(st(t,1.,1.3)-st(t,2.1,2.5))+11.5*st(t,3.,5.2)-6*(st(t,4.05,4.25)-st(t,4.5,4.8))-22*st(t,7.15,7.6)
    return y+rumore(t*.8,2)*.5+scossa(t)*.5*sh(t),p+rumore(t*.7,5)*.4+scossa(t,2)*.6*sh(t),rumore(t*.6,1)*.6+scossa(t,4)*.5*sh(t)
def mov(t,l):
    pan=st(t,7.05,7.3); eq=st(t,2.,2.3)*.5+st(t,4,4.3)*.5
    if l==1:
        a=st(t,-2.55,-1.75)*(1-st(t,-1.25,-.35)); g=1-st(t,-2.9,-2.3) if t<-1.7 else 0; lec=st(t,.15,.5)*(1-st(t,1.5,1.95)); return TRS((-.10*a-.05*lec+.03*pan,.20*a-.12*lec,.02*a-.22*g+.10*lec+.10*pan),(6*lec,0,8*lec))
    return TRS((-.03*eq,-.0,.05*eq+.10*pan+.03*math.sin(t*9)*pan),(0,-10*eq*(1+.3*math.sin(t*5))-14*pan,0))
def gv(t): 
    # prima dello scambio il cono e' nella mano del gelataio
    a=O.mano(t,1); x=st(t,-1.78,-1.70); tg=O.mano(-1.70,1); hv=V((0,0,-.0)); y=st(t,-2.85,-2.35); da=Matrix.Translation(V((-.16*(1-y),.22*(1-y),-.16*(1-y))))@tg; return a if t>=-1.70 else da.lerp(a,x)
O=Occhi(m,pos,ypr,fuoco=lambda t:lerp(2.6,lerp(1.6,2.7,st(t,1.8,2.3)),st(t,-.4,.1)) if t<0 else lerp(1.6,2.7,st(t,1.8,2.3)),mov=mov,gelvis=gv)
# gelataio: porge il cono (t<0), poi torna alla porta
def pg(t):
    if t<-1.05: return V((-5.13,1.52,0)),0.
    q=wg(t); return q[0],q[2]
wg=camminata((-5.13,1.52,0),(-5.55,3.55,0),-1.05,1.3)
bc=(Matrix.Translation((-5.13,1.52,.14))@Matrix.Rotation(R(24),4,'Z')).inverted()@(O.mano(-1.70,1)@(O.P(.09,.0,-.042)+V((0,0,.02)))); hm=bc-V((.03,-.075,.01)); print('MANO',hm)
porge=dict(mani=(tuple(hm),(-.30,-.1,.95)),gomiti=((.33,-.14,1.16),(-.38,0,1.12)),testa=(0,6))
persona(pg,lambda t:lerp(24,8,st(t,-1.,0.)),(K["bianco"],K["scuro"],m["p2"],K["neroc"]),[MJ,cam_(.14),cam_(-.14),dict(MJ,bocca=.11),porge,dict(mani=((.38,-.18,1.80),(-.3,-.05,.9)),gomiti=((.42,-.05,1.45),(-.36,0,1.12))),SH],
  lambda t:[max(0,wg(t)[1])*(t>-1.05),max(0,-wg(t)[1])*(t>-1.05),parla(t,-2.25,-.75),st(t,-2.7,-2.35)*(1-st(t,-1.15,-.75)),0.,st(t,2.2,2.6)],stile="corti",extra=(crema_gel(m,K),))
gira("strada",-68,193)
