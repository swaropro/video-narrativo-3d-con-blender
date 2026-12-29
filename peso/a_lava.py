from anim import *
import scena as S
from mathutils import noise as N
prep(); ambiente(lin("#7A1E10"),lin("#FFB040"),.045,[tuple(V((0,1,.02)).normalized())],lin("#2A0A10"),1.1); m=comuni(); pelli(m); r=random.Random(8)
b=B("roccia"); v=b.pos(); n=b.noise(v,1.3,8,.6); m["roccia"]=b.fine(b.bsdf(b.mix(n.smooth(.35,.7),lin("#241318"),lin("#5A2E2A")),.85,b.bump(b.noise(v,4.,8,.65),.8,.1)))
# mare di lava: placche scure + fessure incandescenti che scorrono
b=B("lava"); v=b.pos(); x,y,z=b.xyz(v); tm=b.n("Value"); w=b.o(tm); n1=b.noise(b.vec(x+w*.12,y*.8-w*.25,w*.12),1.1,5,.6); vo=b.n("TexVoronoi",feature="DISTANCE_TO_EDGE"); metti(b.nt,b.vec(x+n1*.9+w*.05,y*.75+n1*.9-w*.18,0.),vo.inputs["Vector"]); vo.inputs["Scale"].default_value=1.15
e=b.o(vo); cr=(1.-e.smooth(.015,.11)); cal=(cr*.9+n1.smooth(.5,.72)).sat(); col=b.mix(cal,lin("#E02200"),lin("#FF9A12")); bs=b.bsdf(b.mix(cal,lin("#2A0C0A"),lin("#7A1A02")),.45,b.bump(cal*-1.+n1*.5,.7,.06),emis=col,ef=cal*.95+.03); m["lava"]=b.fine(bs)
valore(tm.id_data,f'nodes["{tm.name}"].outputs[0].default_value',lambda t:t-16)
bm=bmesh.new(); bmesh.ops.create_grid(bm,x_segments=140,y_segments=140,size=1); 
for q in bm.verts: q.co=V((q.co.x*14,q.co.y*14+12,0)); q.co.z=.06*N.noise(q.co*.9)
metti_ogg(ogg("mare",bm,[m["lava"]],True),Matrix())
# volta e isole
bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=6,radius=1)
for q in bm.verts: d=q.co.copy(); p=V((d.x*8,d.y*15+9,d.z*6.5)); q.co=p-d*(N.fractal(p*.3,1.,2.,5)*1.6+abs(N.noise(p*.7))*.8)
metti_ogg(ogg("volta",bm,[m["roccia"]],True),Matrix())
def scoglio(x,y,h,w):
    bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=4,radius=1); s=r.uniform(0,50)
    for q in bm.verts: d=q.co.copy(); q.co=V((d.x*w,d.y*w,d.z*h))*(1+.45*N.fractal(d*1.4+V((s,0,0)),1.,2.,4))
    metti_ogg(ogg("sc",bm,[m["roccia"]],True),Matrix.Translation((x,y,0)))
for a in((-2.6,4.2,1.5,.7),(2.7,5.0,2.0,.8),(-3.2,8,3.2,1.1),(3.4,9,2.6,1.1),(-1.2,10,.7,.9),(1.4,12,1.2,1.),(-1.9,2.3,.35,.4),(1.75,2.6,.3,.35)): scoglio(*a)
for i in range(24):
    x,y=r.uniform(-5,5),r.uniform(5,16); L=r.uniform(.8,2.4); bm=bmesh.new(); cap(bm,[V((x,y,6.4)),V((x,y,5.4-L*.4)),V((x,y,5.-L))],[.5,.28,.03]); S._fine("stal",bm,m["roccia"],0)
# cascate di lava
b=B("casc"); x,y,z=b.xyz(b.pos()); tm=b.n("Value"); w=b.o(tm); n=b.noise(b.vec(x*3.5,y*3.5,z*.5+w*1.6),1.6,5,.6); c=n.smooth(.3,.7); mc=b.fine(b.emit(b.mix(c,lin("#F02800"),lin("#FFB52A")),c*.95+.45)); valore(tm.id_data,f'nodes["{tm.name}"].outputs[0].default_value',lambda t:t-16)
for x,y,w_ in((-4.2,11,.55),(4.4,13,.8),(.6,20,1.3)): bm=bmesh.new(); cap(bm,[V((x,y,0)),V((x,y,3.)),V((x,y+.6,6.6))],[w_*1.3,w_,w_*.8]); S._fine("casc",bm,mc,0)
# mostriciattoli
b=B("crosta"); v=b.coord("Object"); vo=b.n("TexVoronoi",feature="DISTANCE_TO_EDGE"); n=b.noise(v,5.,4); metti(b.nt,b.n("VectorMath") and v,vo.inputs["Vector"]); vo.inputs["Scale"].default_value=4.2; e=1.-b.o(vo).smooth(.015,.10); mcr=b.fine(b.bsdf(b.mix(e,lin("#5A231C"),lin("#8A2A06")),.6,b.bump(e*-1.+n*.4,.6,.03),emis=lin("#FF7A10"),ef=e*1.0))
mlu=mat_luce("fiam","#FF9A1E",1.9)
def mostro(i,seme,occhi=2,corna=True):
    """i: 0 base, 1 bocca aperta, 2 braccia su"""
    with Nuovi() as n:
        br=.34 if i==2 else 0.; bo=1. if i==1 else .12; bm=bmesh.new(); E=lambda c,q:S._ell(bm,Matrix(),c,q)
        E((0,0,.05),(.44,.40,.30)); E((0,0,.34),(.36,.33,.36)); E((0,0,.60),(.27,.25,.24))
        for s in(1,-1): cap(bm,[V((s*.30,-.05,.36)),V((s*.50,-.12,.38+br*.5)),V((s*.52,-.20,.52+br))],[.10,.085,.075]); [cap(bm,[V((s*.52,-.20,.54+br)),V((s*(.52+k*.07),-.23,.67+br))],[.04,.025]) for k in(-1,0,1)]
        if corna: [cap(bm,[V((s*.13,0,.76)),V((s*.22,.0,.93)),V((s*.19,.0,1.03))],[.06,.035,.012]) for s in(1,-1)]
        S._fine("corpo",bm,mcr,.016,5)
        X=[(s*.115,.56) for s in(1,-1)] if occhi==2 else [(0,.58)]; k=1. if occhi==2 else 1.5
        bm=bmesh.new(); [S._ell(bm,Matrix(),(x,-.235,z),(.082*k,.055*k,.095*k),24) for x,z in X]; S._fine("bul",bm,m["bianco"],0)
        bm=bmesh.new(); [S._ell(bm,Matrix(),(x*.86,-.235-.049*k,z+.005),(.036*k,.018*k,.046*k)) for x,z in X]; S._fine("pup",bm,m["nero"],0)
        bm=bmesh.new(); S._ell(bm,Matrix(),(0,-.315,.355),(.11,.06,.012+.075*bo),24); S._fine("boc",bm,mat_luce("gola%d%d"%(seme,i),"#3A0A08",.15) if i==0 else mlu,0)
        bm=bmesh.new(); scat(bm,(-.04,-.365,.385+.05*bo),(.04,.02,.045)); scat(bm,(.045,-.365,.385+.05*bo),(.04,.02,.045)); smussa(metti_ogg(ogg("den",bm,[m["bianco"]]),Matrix()),.006)
    return n.g
def metti_m(x,y,sc,yaw,T0,seme,pesi,occhi=2,corna=True,giu=99):
    G=attore(lambda i:mostro(i,seme,occhi,corna),3); pose(G,pesi)
    def fn(t): x_=molla(t,T0,1.7,5)*(1-st(t,giu,giu+.3)); q=1+.16*math.sin((t-T0)*14)*colpo(t,T0,.6)+.03*math.sin(t*4+seme); return TRS((x,y,-1.15*sc*(1-x_)+.05*math.sin(t*2+seme)),(0,4*math.sin(t*3+seme),yaw),(sc*(2-q),sc*(2-q),sc*q))
    anima(G,fn)
    for k in range(9):   # schizzi quando emerge
        bm=bmesh.new(); S._ell(bm,Matrix(),(0,0,0),(1,1,1),12); o=S._fine("goc",bm,mlu,0); a=r.uniform(0,6.28); vr=r.uniform(.4,1.1); vz=r.uniform(1.8,3.6); q_=r.uniform(.018,.05)
        anima(o,lambda t,a=a,vr=vr,vz=vz,q_=q_:(lambda u:TRS((x+math.cos(a)*(.25*sc+vr*u),y+math.sin(a)*(.25*sc+vr*u),vz*u-4.9*u*u-(.2 if u<=0 else 0)),(0,0,0),q_))(max(0,t-T0)))
metti_m(-.16,2.65,1.12,0,16.95,1,lambda t:[parla(t,17.3,19.0)+.35*st(t,19.1,19.3),molla(t,17.35,2,5)*(1+.3*math.sin(t*14)*(t<20.6))])
metti_m(-1.05,3.3,.85,14,18.3,2,lambda t:[.8*st(t,18.4,18.6)*abs(math.sin(t*5)),st(t,18.5,18.8)*(.6+.5*math.sin(t*13))],occhi=1)
metti_m(1.10,3.6,.95,-14,18.7,3,lambda t:[.7*abs(math.sin(t*6)),st(t,18.9,19.2)*(.6+.5*math.sin(t*12+1))],corna=False)
metti_m(.55,5.6,.8,-5,19.2,4,lambda t:[.6*abs(math.sin(t*5+1)),st(t,19.4,19.7)*(.5+.5*math.sin(t*14+2))]); metti_m(-1.4,6.4,.9,8,19.5,5,lambda t:[.6*abs(math.sin(t*5+2)),st(t,19.6,19.9)*(.5+.5*math.sin(t*13+3))],occhi=1,corna=False)
# bolle e faville
for i in range(46):
    x,y=r.uniform(-2.6,2.6),r.uniform(1.3,8); ph=r.uniform(0,2); pe=r.uniform(1.1,2.2); q=r.uniform(.06,.22); bm=bmesh.new(); S._ell(bm,Matrix(),(0,0,0),(1,1,.8),20); o=S._fine("bol",bm,m["lava"],0); anima(o,lambda t,x=x,y=y,ph=ph,pe=pe,q=q:(lambda u:TRS((x,y,-.02),(0,0,0),max(.001,q*math.sin(min(1,u*1.15)*math.pi*.5) if u<.86 else .001)))(((t+ph)%pe)/pe))
for i in range(150):
    x,y=r.uniform(-3,3),r.uniform(.7,9); v=r.uniform(.5,1.5); ph=r.uniform(0,6); w=r.uniform(1,3); q=r.uniform(.004,.013); bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=1,radius=q); o=metti_ogg(ogg("fav",bm,[mlu]),Matrix()); anima(o,lambda t,x=x,y=y,v=v,ph=ph,w=w:TRS((x+.25*math.sin(t*w+ph),y,(ph+t*v)%4.2)))
for i in range(50):   # tuffo iniziale
    bm=bmesh.new(); S._ell(bm,Matrix(),(0,0,0),(1,1,1.3),12); o=S._fine("tuf",bm,mlu,0); a=r.uniform(-.2,3.4); vr=r.uniform(.5,2.2); vz=r.uniform(2.,5.5); q=r.uniform(.02,.07); anima(o,lambda t,a=a,vr=vr,vz=vz,q=q:(lambda u:TRS((math.cos(a)*(.4+vr*u),.5+math.sin(a)*(.4+vr*u),vz*u-4.9*u*u-(.3 if u<=0 else 0)),(0,0,0),q))(max(0,t-16.28)))
luce("AREA",(0,1.6,-.0),(0,.6,1.2),"#FF6A1E",20,size=2.); luce("AREA",(1.4,.2,3.2),(0,2.3,.5),"#FFE0C0",170,size=1.4); luce("AREA",(-2.2,1.2,2.2),(0,2.3,.6),"#FF5A3A",90,size=1.2); luce("AREA",(0,6,4.5),(0,3,.4),"#FF9A5A",300,size=2.5)
sh=lambda t:1.4*colpo(t,16.28,.4)+.8*st(t,20.3,20.7)
def cz(t): return lerp(2.9,1.05,st(t,15.8,16.28))-.26*colpo(t,16.28,.35)+.035*math.sin(t*2.3)-.95*st(t,20.45,21.05)
pos=lambda t:(scossa(t,1)*.008*sh(t),.05,cz(t)); ypr=lambda t:(rumore(t,2)*1.8+scossa(t)*.6*sh(t)-4*(st(t,18.3,18.6)-st(t,18.9,19.2))*-1,lerp(-30,-9,st(t,16.,16.5))+rumore(t*.8,3)+9*st(t,20.5,21)+scossa(t,2)*.6*sh(t),rumore(t,1)*1.8+scossa(t,3)*.6*sh(t))
def mov(t,l): a=.12*(1-st(t,16.25,16.5))+.05*(st(t,17.,17.15)-st(t,17.7,18))+.15*st(t,20.4,20.7); return TRS((l*.25*a,0,a),(0,-l*80*a if l<0 else 0,0))
O=Occhi(m,pos,ypr,fuoco=lambda t:2.1,mov=mov); gira("lava",384,505)
