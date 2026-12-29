from anim import *
import scena as S
# un solo pozzo: cantina (z 0..3) e, sotto, il vagone della metro (z -9..-6.6). t = secondi del film (8-11)
prep(); ambiente(lin("#2A1C14"),lin("#FFC98A"),.02,[(0,1,.1)],lin("#120C0A"),.5); m=comuni(); pelli(m); r=random.Random(3)
m["mattoni"]=mat_foto("mattoni","brick_wall_006",.7,(.95,.92,.95)); m["legno"]=mat_pieno("legnoc","#6A4A34",.55); fe=mat_pieno("ferro","#7A7672",.3,metal=.9)
CZ=0.
# --- cantina: volta a botte
bm=bmesh.new(); N=24; P=[(-2.2,0),(-2.2,1.7)]+[(-2.2*math.cos(a),1.7+1.3*math.sin(a)) for a in[i/N*math.pi for i in range(1,N)]]+[(2.2,1.7),(2.2,0)]
f_=[bm.verts.new((x,-1.5,z)) for x,z in P]; b_=[bm.verts.new((x,7,z)) for x,z in P]
for i in range(len(P)-1): bm.faces.new((f_[i],f_[i+1],b_[i+1],b_[i]))
bm.faces.new(b_); o=metti_ogg(ogg("volta",bm,[m["mattoni"]]),Matrix())
# pavimento in assi che si spezza
for i in range(16):
    x=-2.2+i*.295; bm=bmesh.new(); scat(bm,(0,0,0),(.28,8,.07)); 
    if abs(x+.14)<1.: 
        bm.free()
        for j in range(10):
            bm=bmesh.new(); L=.8; scat(bm,(0,0,0),(.28,L,.07)); o=smussa(metti_ogg(ogg("asse",bm,[m["legno"]]),Matrix()),.01); y=-1+j*.8; d=math.hypot(x+.14,y-.6); T0=9.02+d*.05; w=r.uniform(-400,400); vz=max(0,2.6-d*1.6)
            anima(o,lambda t,x=x,y=y,T0=T0,w=w,vz=vz,d=d:(lambda u:TRS((x+.14+u*(x+.14)*.8,y+u*(y-.6)*.4,-.035+vz*u-4.9*u*u*(1 if d<2.4 else 0)),(w*u*(d<2.4),w*u*.4*(d<2.4),0)))(max(0,t-T0)))
    else: smussa(metti_ogg(ogg("asse",bm,[m["legno"]]),Matrix.Translation((x+.14,3,-.035))),.01)
# scaffali con bottiglie
ve=[mat_pieno("vb%d"%i,c,.06,coat=1.) for i,c in enumerate(("#1E5A34","#7A1626","#C98A2A","#2A3F7A","#3B7A4A"))]; ta=mat_pieno("tappo","#D8B98A",.7); et=mat_pieno("etich","#F1E6CC",.7)
def bott():
    bm=bmesh.new(); prof=[(0,0),(.045,0),(.048,.02),(.048,.2),(.02,.27),(.017,.33),(0,.33)]; S_=20; V_=[[bm.verts.new((q*math.cos(i/S_*math.tau),q*math.sin(i/S_*math.tau),z)) for i in range(S_)] for q,z in prof[1:-1]]
    for a,b in zip(V_,V_[1:]):
        for i in range(S_): bm.faces.new((a[i],a[(i+1)%S_],b[(i+1)%S_],b[i]))
    bm.faces.new(V_[0]); 
    for k in(0,): bmesh.ops.create_cone(bm,cap_ends=True,segments=16,radius1=.019,radius2=.019,depth=.05,matrix=Matrix.Translation((0,0,.335)))
    n0=len(bm.faces); bmesh.ops.create_cone(bm,cap_ends=False,segments=24,radius1=.0492,radius2=.0492,depth=.10,matrix=Matrix.Translation((0,0,.12))); bm.faces.ensure_lookup_table()
    for f in bm.faces: 
        z=f.calc_center_median().z; f.material_index=0 if f.index<0 else (1 if z>.305 else 0)
    for f in bm.faces[n0:]: f.material_index=2
    return bm
BO=[ogg("bott%d"%i,bott(),[v_,ta,et],True) for i,v_ in enumerate(ve)]
bm=bmesh.new()
for s in(1,-1):
    for y in(1.2,2.9,4.6): scat(bm,(s*1.36,y-.8,1.05),(.36,.06,2.1)); 
    scat(bm,(s*1.36,5.4,1.05),(.36,.06,2.1))
    for z in(.35,.85,1.35,1.85): scat(bm,(s*1.36,2.9,z),(.38,5.1,.04))
smussa(metti_ogg(ogg("scaf",bm,[m["legno"]]),Matrix()),.008)
for s in(1,-1):
    for z in(.37,.87,1.37,1.87):
        for i in range(34):
            if r.random()<.12: continue
            x,y=s*1.30+r.uniform(-.03,.03),.45+i*.148; o=metti_ogg(BO[r.randrange(5)],Matrix()); k=r.random(); T0=8.05+r.uniform(0,.5); w=r.uniform(-300,300)
            if k<.30: anima(o,lambda t,x=x,y=y,z=z,T0=T0,w=w,s=s:(lambda u:TRS((x-s*u*1.1,y,max(z+.9*u-4.9*u*u,-6)),(0,w*u,w*u*.3)))(max(0,t-T0)))
            else: anima(o,lambda t,x=x,y=y,z=z,w=w:TRS((x,y,z),(0,(t>8)*4*math.sin(t*40+w)*(colpo(t,8.05,.6)),0)))
# botti in fondo e salami appesi
bo=mat_pieno("botte","#8A5A3A",.5)
for x,y in((-.95,5.6),(.0,6.),(.95,5.6),(-.5,5.9),(.5,5.9)):
    z=.55 if (x,y) not in((-.5,5.9),(.5,5.9)) else 1.45; bm=bmesh.new(); S._ell(bm,Matrix(),(0,0,0),(.52,.62,.52),32); bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=(0,-.42,0),plane_no=(0,1,0),clear_inner=True); bmesh.ops.holes_fill(bm,edges=bm.edges[:]); G=S._fine("bot",bm,bo); G.location=(x,y,z)
    bm=bmesh.new(); [bmesh.ops.create_cone(bm,cap_ends=False,segments=36,radius1=rr_,radius2=rr_*1.03,depth=.05,matrix=Matrix.Translation((0,yy,0))@Matrix.Rotation(R(-90),4,"X")) for yy,rr_ in((-.38,.425),(-.2,.505))]; g=S._fine("cer",bm,fe); g.location=(x,y,z)
sal=feltro("salame","#9A3A2C",.6)
for i in range(9):
    x,y=r.uniform(-1.1,1.1),r.uniform(1.8,4.8); bm=bmesh.new(); cap(bm,[V((0,0,-.35)),V((0,0,-.7))],[.05,.055]); cap(bm,[V((0,0,0)),V((0,0,-.35))],[.004,.004]); o=S._fine("sal",bm,sal); a=r.uniform(0,6); anima(o,lambda t,x=x,y=y,a=a:TRS((x,y,2.85),(14*math.sin(t*7+a)*(.3+colpo(t,8.05,1.)),8*math.sin(t*6+a),0)))
luce("AREA",(0,1.,2.7),(0,3,.6),"#FFE3C0",120,size=1.); luce("AREA",(0,-.8,2.4),(0,2.4,1.),"#BFD8FF",70,size=1.); luce("AREA",(0,4.8,2.6),(0,5.8,.8),"#FFB87A",60,size=.8); luce("AREA",(0,.6,-1.),(0,3,Z+2.4) if False else (0,3,-9),"#9FC4FF",85,size=1.5)
# --- metro
Z=-9.; bi=mat_pieno("pannello","#EFE6D2",.35,coat=.4); ar=mat_pieno("sedile","#F07A2A",.4,coat=.5); gr=mat_pieno("pavm","#4A4E58",.6); ve_=mat_pieno("verde","#1F8F7A",.35,coat=.5)
bm=bmesh.new(); H=2.35; W=1.35
scat(bm,(0,3,Z-.05),(2*W,11,.1),1)
for s in(1,-1):
    scat(bm,(s*(W+.03),3,Z+.45),(.06,11,.9),2); scat(bm,(s*(W+.03),3,Z+2.05),(.06,11,.6),0)
    for i in range(8): scat(bm,(s*(W+.03),-2.2+i*1.45,Z+1.35),(.07,.32,.95),0)
scat(bm,(0,8.4,Z+1.2),(2*W,.06,2.4),0); scat(bm,(0,8.35,Z+1.05),(.8,.06,2.),2)
smussa(metti_ogg(ogg("vagone",bm,[bi,gr,ve_]),Matrix()),.015)
bm=bmesh.new(); vs=[(x,z) for x,z in((-W,2.3),(-.95,2.42),(.95,2.42),(W,2.3))]
for y0,y1 in((-2.5,-.35),(1.55,8.4)):
    a=[bm.verts.new((x,y0,Z+z)) for x,z in vs]; b=[bm.verts.new((x,y1,Z+z)) for x,z in vs]; [bm.faces.new((a[i],a[i+1],b[i+1],b[i])) for i in range(3)]
metti_ogg(ogg("tetto",bm,[bi]),Matrix())
for i in range(22):   # lembi di lamiera
    a=i/22*math.tau; bm=bmesh.new(); w=.32; vs=[bm.verts.new(p) for p in((-w/2,0,0),(w/2,0,0),(r.uniform(-.05,.05),-.45,0))]; bm.faces.new(vs); o=metti_ogg(ogg("lem",bm,[bi]),Matrix()); o.modifiers.new("s","SOLIDIFY").thickness=.02; x,y=1.02*math.cos(a),.6+1.0*math.sin(a); inc=r.uniform(50,95)
    anima(o,lambda t,x=x,y=y,a=a,inc=inc:Matrix.Translation((x,y,Z+2.42))@Matrix.Rotation(a-math.pi/2,4,"Z")@Matrix.Rotation(R(-inc*molla(t,9.36,3,7)),4,"X").inverted())
bm=bmesh.new()
for s in(1,-1):
    for i in range(4): y=.6+i*2.; scat(bm,(s*1.08,y,Z+.45),(.5,1.5,.08)); scat(bm,(s*1.29,y,Z+.78),(.07,1.5,.6))
smussa(metti_ogg(ogg("sed",bm,[ar]),Matrix()),.03,3)
bm=bmesh.new(); 
for s in(1,-1): cap(bm,[V((s*.72,-2,Z+2.1)),V((s*.72,8.3,Z+2.1))],[.018]*2); [cap(bm,[V((s*.72,y,Z)),V((s*.72,y,Z+2.35))],[.02]*2) for y in(1.62,3.6,5.6)]
S._fine("pali",bm,fe,0)
for s in(1,-1):
    for i in range(12):
        bm=bmesh.new(); cap(bm,[V((0,0,0)),V((0,0,-.18))],[.006]*2); [cap(bm,[V((.055*math.sin(a),0,-.235+.055*math.cos(a))),V((.055*math.sin(b),0,-.235+.055*math.cos(b)))],[.009]*2) for a,b in[(k/12*6.283,(k+1)/12*6.283) for k in range(12)]]
        o=S._fine("man",bm,ar,0); y=1.3+i*.55; anima(o,lambda t,s=s,y=y:TRS((s*.72,y,Z+2.09),(0,8*math.sin(t*9+y)+20*colpo(t,9.4,.5)*math.sin(t*22),0)))
# luci del tunnel che corrono dietro i finestrini
bm=bmesh.new(); [scat(bm,(s*2.1,-3+i*1.9,Z+1.5+.3*(i%2)),(.03,.75,.1)) for s in(1,-1) for i in range(30)]; o=metti_ogg(ogg("tun",bm,[mat_luce("tun","#FFB45A",9.)]),Matrix()); anima(o,lambda t:TRS((0,-13*(t-9)+0,0)))
bm=bmesh.new(); [scat(bm,(s*2.3,20,Z+1.2),(.05,60,3)) for s in(1,-1)]; metti_ogg(ogg("mur",bm,[mat_pieno("mur","#2A2C36",.9)]),Matrix())
bm=bmesh.new(); [scat(bm,(s*.45,y,Z+2.40),(.16,1.3,.03)) for s in(1,-1) for y in(2.4,4.2,6.,7.6)]; metti_ogg(ogg("neon",bm,[mat_luce("neon","#FFF3DC",5.)]),Matrix())
luce("AREA",(0,3.4,Z+2.3),(0,3.4,Z),"#FFF0D6",62,size=1.6); luce("AREA",(0,.1,Z+2.3),(0,2.4,Z+1.),"#FFE6C4",34,size=1.)
# passeggeri
f=feltro; K={n:f(n,c) for n,c in dict(rosso="#D8422F",verde="#1F7A4C",blu="#2B4FA0",arancio="#EE7A24",viola="#6B3FA0",crema="#E8D4A8",jeans="#33507F",scuro="#2B2A33",rosa="#F08A7C",petrolio="#1E6E73",castano="#5A3218",neroc="#1C1614",biondo="#E2A63E",beige="#C9A878",giallo="#F2C94C").items()}
def pers(x,y,yaw,k0,poses,pesi,**kw):
    G=attore(lambda i:pupazzo(m,Matrix(),*k0,**{**kw,**poses[i]}),len(poses)); pose(G,pesi)
    anima(G,lambda t:Matrix.Translation((x,y,Z+.0+.16*math.sin(math.pi*st(t,9.4,9.72))+.03*abs(math.sin(t*10+x))*(t<9.3)))@Matrix.Rotation(R(yaw+3*math.sin(t*5+y)),4,"Z")); return G
def giornale(pz,T,F):
    bm=bmesh.new(); [scat(bm,(s*.145,-.40,1.22),(.29,.006,.38),0,Matrix.Translation((0,0,0))@Matrix.Rotation(R(s*10),4,"Z")) for s in(1,-1)]; F("gior",bm,m["bianco"],0)
    bm=bmesh.new(); [scat(bm,(s*.145,-.405,1.34-i*.05),(.22,.004,.014 if i else .035),0,Matrix.Rotation(R(s*10),4,"Z")) for s in(1,-1) for i in range(6)]; F("righe",bm,m["nero"],0)
def coppola(pz,T,F):
    bm=bmesh.new(); S._ell(bm,T,(0,-.01,.145),(.15,.17,.05)); S._ell(bm,T,(0,-.13,.12),(.09,.08,.014)); F("cop",bm,K["beige"],.008); bm=bmesh.new(); [cap(bm,[T@V((s*.01,-.146,-.034)),T@V((s*.06,-.130,-.038))],[.014,.007]) for s in(1,-1)]; F("baf",bm,K["neroc"],0)
MG=dict(mani=((.24,-.40,1.15),(-.24,-.40,1.15)),gomiti=((.36,-.10,1.12),(-.36,-.10,1.12)))
GA=dict(mani=((.52,-.30,1.52),(-.24,-.40,1.12)),gomiti=((.44,-.08,1.22),(-.36,-.10,1.10)),testa=(0,4))
pers(-.14,2.12,3,(K["petrolio"],K["scuro"],m["p1"],K["neroc"]),[MG,dict(MG,bocca=.12),GA],lambda t:[parla(t,9.55,10.95),molla(t,9.5,2.2,6)*(1+.2*math.sin(t*13))],stile="corti",extra=(giornale,coppola),testa=(0,0))
SH=dict(mani=((.2,-.24,1.56),(-.2,-.24,1.56)),gomiti=((.40,-.15,1.22),(-.40,-.15,1.22)),bocca=.13); MJ=dict(mani=((.3,-.05,.86),(-.3,-.05,.86)))
for x,y,yaw,a,b,p,c,s,h in((.78,3.4,-22,"giallo","jeans","p3","neroc","ricci",.95),(-.82,3.7,18,"rosso","scuro","p4","castano","caschetto",.95),(.35,4.9,-8,"viola","jeans","p1","biondo","caschetto",1.),(-.35,6.0,5,"arancio","scuro","p2","neroc","corti",1.),(.7,6.8,-5,"blu","crema","p4","castano","corti",1.)):
    pers(x,y,yaw,(K[a],K[b],m[p],K[c]),[MJ,SH],lambda t,y=y:[molla(t,9.42+y*.03,2,6)],h=h,stile=s)
# detriti: mattoni e lamiera che cadono con te
for i in range(70):
    bm=bmesh.new(); w=r.uniform(.03,.10); scat(bm,(0,0,0),(w*1.8,w,w*.8)); o=smussa(metti_ogg(ogg("mat",bm,[m["mattoni"] if i%3 else m["legno"]]),Matrix()),.006); a=r.uniform(0,6.28); q=r.uniform(.25,1.1); w=r.uniform(-500,500); giu=i%2; T0=(8.0 if giu else 9.36)+r.uniform(-.15,.25); zz=2.6 if giu else Z+2.4; pav=0.02 if giu else Z+.03
    def fn(t,a=a,q=q,w=w,T0=T0,zz=zz,pav=pav,giu=giu):
        u=max(0,t-T0); z=zz-1.5*u-4.9*u*u; u2=u
        if z<pav: z=pav if not(giu and t>9.05) else pav-4.9*(t-9.05)**2; u2=min(u,(.55))
        return TRS((q*math.cos(a)*(1+u2*.6),.8+q*math.sin(a)*(1+u2*.6),z),(w*u2,w*u2*.6,0))
    anima(o,fn); visibile(o,lambda t,T0=T0:t>=T0)
# camera
def cz(t):
    if t<8.28: return lerp(3.0,1.45,st(t,7.6,8.28)**1.)
    if t<9.02: return 1.45-.22*colpo(t,8.28,.30)
    if t<9.62: u=t-9.02; return 1.45-9.6*(u/.6)**1.7*.0-(1.45-(Z+1.42))*(u/.6)**1.6
    if t<10.95: return Z+1.42-.30*colpo(t,9.62,.32)
    u=t-10.95; return Z+1.42-4.9*u*u-3*u
sh=lambda t:1.4*colpo(t,8.28,.4)+1.8*colpo(t,9.05,.3)+1.6*colpo(t,9.42,.28)+.05*(t>9.6)
pos=lambda t:(scossa(t,1)*.02*sh(t),.1,cz(t))
ypr=lambda t:(rumore(t,2)*1.5+scossa(t)*1.2*sh(t),lerp(-24,-8,st(t,8.15,8.5))-30*st(t,8.9,9.15)+34*st(t,9.45,9.8)-24*st(t,10.85,11.05),rumore(t,1)*1.2+scossa(t,3)*1.4*sh(t)+4*math.sin(t*3)*(t<9.6))
def mov(t,l):
    a=.10*(1-st(t,8.2,8.45))+.14*st(t,8.95,9.1)*(1-st(t,9.6,9.9)); return TRS((l*.03*a*8,0,a),(0,-l*18*a*4 if l<0 else 0,0))
O=Occhi(m,pos,ypr,fuoco=lambda t:2.8 if t<9.2 else 2.3,mov=mov)
gira("metro",192,265)
