"""Regia: film.py <shot> <cartella> [pct spp] [solo=indici]  - riprende dai fotogrammi mancanti"""
import sys,os,json; sys.path.insert(0,"/home/user/video-narrativo-3d-con-blender/due_soli")
import scena; from scena import *; from scena import _capsula,_ell,_fine; from piano import SHOT,GIORNO
from bpy_extras.object_utils import world_to_camera_view as wc
n=sys.argv[1]; out=sys.argv[2]; pct=int(sys.argv[3]); spp=int(sys.argv[4]); solo=[float(x) for x in sys.argv[5].split(",")] if len(sys.argv)>5 else None
os.makedirs(out,exist_ok=True); _,a,b_,fps=[s for s in SHOT if s[0]==n][0]; DUR=b_-a; N=int(DUR*fps)+2 if n!="s16" else 101
if not solo and all(os.path.exists(f"{out}/{i:04d}.png") for i in range(N)): print("gia fatto"); sys.exit()
tempo={"s16":"notte","s17":"notte","s18":"notte","s19":"oggi"}.get(n,"fermo"); scena.DENS=.0022 if n=="s09" else .0042
m,b,p=base(tempo); mix=lambda a,b,u:tuple(x+(y-x)*u for x,y in zip(a,b)); ease=lambda u:u*u*(3-2*u)
def bimbo(**k):
    d=dict(loc=(0,0,0),yaw=0,bimbo=True,espr="stupore",gambe=((-14,14),(48,78)),braccia=((28,22,40,0),(-30,20,30,0)),testa=(0,-10,0)); d.update(k); return figura("bimbo",b,**d)
PX=lambda g:4.4-(g-1)*.41
def papa(g,**k):
    x=PX(g); s=1 if g%2 else -1; f=min(1,(g-1)/8); L=((30+8*f,8+18*f),(-22-12*f,38+4*f)); Br=((-22-10*f,8,28+50*f,0),(26+18*f,8,34+45*f,0))
    if s<0: L=L[::-1]; Br=Br[::-1]
    d=dict(loc=(x,.35-.35*min(1,(g-1)/7),.14 if x>3.62 else 0),yaw=180,lean=6+12*f,espr="neutro" if g<4 else "urlo",gambe=L,braccia=Br,testa=(0,4*f,0)); d.update(k); return figura("papa",p,**d)
area=lambda loc,mira,col,en,size=1.5: luce("AREA",loc,mira,col,en,size=size)
cam=None; per=None; EV=None
def movi(p0,p1,m0,m1,l0,l1=None,f=5.6,fu=None):
    """camera lineare: niente scatti, il mondo e' fermo"""
    global cam
    l1=l1 or l0; o=camera(p0,m0,l0,f,fu or m0); o.data.dof.use_dof=f is not None
    def c(u):
        P=V(mix(p0,p1,u)); Q=V(mix(m0,m1,u)); o.location=P; o.rotation_euler=(Q-P).to_track_quat("-Z","Y").to_euler(); o.data.lens=l0+(l1-l0)*u; o.data.dof.focus_distance=(V(fu or Q)-P).length
    cam=c
    return [p0,p1,mix(p0,p1,.5)]
def gocce(q,P,ferma=True):
    r=random.getstate; pioggia(m,q,ferma,cam=P[0])
    for o in list(bpy.data.objects):
        if o.name.startswith("goccia") and any((o.location-V(x)).length<1. for x in P): bpy.data.objects.remove(o)
def stormo():
    for l,y,a in(((1.0,7,3.1),70,50),((-1.5,9,3.7),20,-15),((.2,12,4.6),120,65),((1.9,10,4.4),100,20),((-.6,6.5,2.6),150,35)): piccione(m,l,y,a)
def sciarpa_a_terra(pts,r=.036):
    q=[V(x) for x in pts]; q=[q[0]*2-q[1]]+q+[q[-1]*2-q[-2]]; pts=[.5*(2*q[i]+(q[i+1]-q[i-1])*t+(2*q[i-1]-5*q[i]+4*q[i+1]-q[i+2])*t*t+(3*q[i]-q[i-1]-3*q[i+1]+q[i+2])*t**3) for i in range(1,len(q)-2) for t in(0,.2,.4,.6,.8)]+[q[-2]]
    bm=bmesh.new(); 
    for a_,b1 in zip(pts,pts[1:]):
        for k in(-2.,-1.2,-.4,.4,1.2,2.): d=(V(b1)-V(a_)); nrm=V((-d.y,d.x,0)).normalized()*k*r; _capsula(bm,V(a_)+nrm,V(b1)+nrm,r*.45,r*.45,8)
    for e_,d_ in((V(pts[0]),V(pts[0])-V(pts[1])),(V(pts[-1]),V(pts[-1])-V(pts[-2]))):
        d_=d_.normalized(); w_=V((-d_.y,d_.x,0))
        if w_.length>.3:
            for k in range(-4,5): _capsula(bm,e_+w_*k*r*.5,e_+w_*k*r*.62+d_*r*2.2+V((0,0,-.012)),r*.17,r*.12,6)
    return _fine("sciarpa",bm,p["sciarpa"],.009,3)
giu=dict(testa=(0,-22,0))
if n=="s01": bimbo(testa=(48,-6,0)); palla(m,(.75,3.0,1.25)); corona(m,.42,-.06); foglie_aria(m); albero(m,-4.9,8,2); stormo(); gocce(2600,movi((-1.0,-5.6,.62),(-.8,-4.3,.85),(.2,6,1.7),(.25,6,1.75),25,f=5.6,fu=(0,0,1)))
if n=="s02": piccione(m,(.28,2.3,2.25),70,48); piccione(m,(-.75,4.2,2.9),20,-10); piccione(m,(.9,6,3.4),120,60); foglie_aria(m,220); albero(m,-4.9,8,2); palla(m,(.75,3.0,1.25)); area((1.5,-.5,2.6),(.2,2.3,2.2),"#FFC890",30,1.2); gocce(6500,movi((-.35,-.1,1.75),(.35,.35,1.95),(.1,4,2.45),(.05,4,2.4),32,f=3.5,fu=(.28,2.3,2.25)))
if n=="s03": bimbo(testa=(48,-6,0)); corona(m,.42,-.06); foglie_aria(m,200); palla(m,(.75,3.0,1.25)); area((-1.4,-1.8,1.3),(.1,0,.5),"#FFB67A",22); gocce(3000,movi((.75,-1.75,.16),(.35,-2.15,.62),(.22,0,.25),(.06,0,.72),28,f=4.,fu=(.2,0,.4)))
if n=="s04": bimbo(testa=(52,-6,0)); foglie_aria(m,160); area((1.6,1.6,1.9),(0,0,1.05),"#FFC890",26,1.2); gocce(2600,movi((.78,1.28,1.14),(.60,1.0,1.10),(.06,0,1.06),(.06,.02,1.08),46,f=4.,fu=(.1,.08,1.08)))
if n in("s05","s06","s07"):
    g=GIORNO.get(n,1); bimbo(); papa(g); foglie_aria(m,160); area((1.2,3.6,3.4),(4.,.3,1.2),"#FFC890",130); k={"s05":0,"s06":.5,"s07":.75}[n]; k1={"s05":.5,"s06":.75,"s07":1}[n]
    A0,A1=(-1.55,-1.02,1.42),(-1.2,-.88,1.36); gocce(2200,movi(mix(A0,A1,k),mix(A0,A1,k1),(3.2,.42,1.36),(3.2,.42,1.36),25,f=5.6,fu=(PX(g),.3,1.4)))
if n=="s08": foglie_aria(m,160,5,((1,5),(8,20),(3,7))); area((2.,7.,6.2),(6,11,4.7),"#FFC08A",40,2.); gocce(1800,movi((2.7,7.4,4.95),(3.0,9.6,4.85),(6,10.3,4.75),(6,12.1,4.75),25,f=None))
if n=="s09": bimbo(testa=(48,-6,0)); papa(3); movi((-5,-31,32),(-3.5,-25,29),(2,60,16),(2,60,15),24,f=None)
if n=="s10": papa(5,testa=(16,2,0)); foglie_aria(m,160); x=PX(5); area((x-1.6,-1.2,2.2),(x,0,1.6),"#FFC890",34); gocce(2600,movi((x-1.75,-.55,1.42),(x-1.35,-.40,1.50),(x-.15,.16,1.52),(x-.15,.16,1.60),36,f=4.,fu=(x-.2,.15,1.6)))
if n=="s11": papa(7,espr="pianto",lacrime=True,testa=(-30,2,0)); foglie_aria(m,120); x=PX(7); area((x-1.4,.9,2.0),(x,0,1.6),"#FFC890",26,1.); area((x-1.2,-1.2,1.5),(x,0,1.55),"#FFB67A",9,1.); gocce(2200,movi((x-1.15,.70,1.50),(x-.98,.60,1.52),(x-.22,.07,1.56),(x-.22,.07,1.57),46,f=5.,fu=(x-.3,.1,1.56)))
def posa9(): return figura("papa",p,loc=(1.12,0,0),yaw=180,lean=20,espr="pianto",gambe=((36,30),(-30,30)),braccia=((62,36,14,10),(62,36,14,10)),testa=(0,8,0),dita=1.)
if n=="s12": bimbo(loc=(-.15,0,0),**giu); posa9(); area((-1.8,-3.2,2.6),(.5,0,1.1),"#FFB67A",45,2.2); corona(m,.27,-.06); foglie_aria(m,200); gocce(2600,movi((.48,-4.9,.92),(.42,-4.0,.97),(.5,0,1.14),(.5,0,1.10),30,f=5.6,fu=(.4,0,1.1)))
if n=="s13": bimbo(loc=(-.15,0,0),espr="sorriso",testa=(30,-14,0)); foglie_aria(m,160); area((1.4,1.5,2.),(0,0,1.05),"#FFC890",26,1.2); gocce(2200,movi((.95,.85,1.0),(.78,.72,1.02),(-.08,.03,1.06),(-.08,.03,1.07),46,f=4.,fu=(.0,.06,1.07)))
P10=dict(yaw=180,lean=30,gambe=((38,34),(-34,24)),braccia=((44,9,10,5),(44,9,10,5)),dita=.8)
if n=="s14": bimbo(loc=(-.15,0,0),espr="sorriso",testa=(0,-24,0),braccia=((40,30,40,0),(20,26,40,0))); figura("papa",p,loc=(.76,0,0),espr="pianto",testa=(0,2,0),lacrime=True,**P10); foglie_aria(m,160); area((-.9,-2.6,1.9),(.1,0,1.),"#FFB67A",28,1.6); gocce(2200,movi((.30,-1.9,1.0),(.16,-1.35,.88),(.24,0,1.12),(.08,0,.92),27,f=4.5,fu=(.05,-.05,.88)))
if n=="s15": bimbo(loc=(-.15,0,0),testa=(0,-14,0)); figura("papa",p,loc=(.76,0,0),espr="urlo",testa=(0,-12,0),**P10); area((-1.8,-3.2,2.6),(.5,0,1.1),"#FFB67A",45,2.2); foglie_aria(m,200); gocce(2600,movi((.10,-5.2,.72),(-.02,-5.25,.66),(.18,0,1.10),(.08,0,1.10),33,33,f=5.6,fu=(.2,0,1.)))
def pioggia_viva(q,P):
    pioggia(m,q,False,cam=P[0]); G=[(o,o.location.copy()) for o in bpy.data.objects if o.name.startswith("goccia")]; rr=random.Random(1); K=[rr.uniform(6.,8.) for _ in G]
    def f(t,vel=1.):
        for (o,l),k in zip(G,K):
            z=(l.z-k*t*vel)%5.6; c=int((l.z-k*t*vel)//5.6); o.location=(l.x+((c*1.7)%1.1),l.y+((c*2.3)%1.3),z)
            o.hide_render=any((o.location-V(x)).length<.9 for x in P)
    return f
if n=="s16":   # il tempo riparte: rallentato, poi a piena velocita'
    P=movi((-.02,-5.25,.66),(-.5,-5.7,.58),(.08,0,1.10),(-.40,0,1.08),33,27,f=5.6,fu=(0,0,1.)); piove=pioggia_viva(2200,P); foglie_aria(m,120); area((-2.2,-3.4,2.6),(-.3,0,1.),"#8FB0E8",40,2.); F=furgone(m,0,.35); sp=[(s,luce("SPOT",(0,0,0),(0,-1,0),"#FFE6BE",2300,spot_size=R(74),spot_blend=.6,shadow_soft_size=.09)) for s in(1,-1)]; st={}
    def per(u,t):
        tt=t*.42 if t<3.2 else 3.2*.42+(t-3.2)*1.0     # tempo del mondo
        y=max(17.5-tt*8.2,-3.); F.location=(.35,y,0)
        for s,l in sp: l.location=(.35+s*.74,y-.2,.86); l.rotation_euler=(V((.35+s*.5,y-14,.35))-l.location).to_track_quat("-Z","Y").to_euler()
        for g in("bimbo","papa"):
            for o in [o for o in bpy.data.objects if o.name.split(".")[0].split("_")[0]==g and (o.type=="EMPTY" or o.parent)]:
                me=o.data; bpy.data.objects.remove(o); me and bpy.data.meshes.remove(me)
        k=min(1.,tt/.45); s=ease(min(1,tt/.28)); lp=lambda A,B:tuple(mix(x,y_,s) for x,y_ in zip(A,B)); vz=.42*tt*3.1-.5*9.8*.36*tt*tt; dx=-1.05*tt
        bimbo(loc=(-.15+max(dx,-2.2),0,0),aria=max(0,vz),espr="urlo",lean=-34*s,gambe=lp(((-14,14),(48,78)),((52,20),(38,30))),braccia=lp(((28,22,40,0),(-30,20,30,0)),((95,20,15,0),(80,24,20,0))),testa=(0,-14+24*s,0))
        figura("papa",p,loc=(.76-.36*ease(min(1,tt/.7)),0,0),yaw=180,espr="urlo",lean=30+10*s,gambe=lp(((38,34),(-34,24)),((30,45),(-42,12))),braccia=lp(((44,9,10,5),(44,9,10,5)),((62,9,2,0),(58,9,4,0))),testa=(0,-12-6*s,0),dita=1.)
        piove(tt); global EV; EV=[(.35+q*.74,y-.1,.85) for q in(1,-1)]
if n=="s17":   # due fari fermi, la sciarpa sull'asfalto
    sciarpa_a_terra([(-.62,-5.75,.03),(-.50,-5.45,.05),(-.28,-5.36,.03),(-.12,-5.52,.07),(-.02,-5.75,.03),(.16,-5.82,.05),(.30,-5.62,.03),(.27,-5.36,.06),(.42,-5.16,.03),(.62,-5.2,.03)],.04); furgone(m,-1.6,.35); P=movi((-.1,-7.75,.80),(-.05,-7.45,.72),(.2,-2.6,.40),(.22,-2.6,.44),26,f=5.,fu=(0,-5.5,.05))
    for s in(1,-1): luce("SPOT",(.35+s*.74,-1.8,.86),(.35+s*.5,-16,.35),"#FFE6BE",420,spot_size=R(74),spot_blend=.6,shadow_soft_size=.09)
    foglie_aria(m,10); area((-1.2,-7.4,1.9),(0,-5.5,0),"#B8C8F0",34,1.); piove=pioggia_viva(2600,P); per=lambda u,t:piove(t+3); EV=[(.35+q*.74,-1.7,.85) for q in(1,-1)]
if n=="s18":   # il bambino sul bordo del marciapiede con la sciarpa di papa'
    figura("bimbo",b,loc=(-3.42,-.3,0),yaw=-12,lean=16,bimbo=True,espr="pianto",lacrime=True,gambe=((104,98),(100,92)),braccia=((62,2,34,16),(62,2,34,16)),testa=(0,20,0))
    sciarpa_a_terra([(-3.02,-.55,.12),(-2.99,-.50,.34),(-2.98,-.42,.50),(-2.98,-.32,.53),(-2.99,-.22,.49),(-3.0,-.15,.32),(-2.98,-.10,.10),(-2.9,-.05,.035),(-2.75,.05,.03)],.03)
    P=movi((-1.55,-2.0,.78),(-1.9,-1.6,.74),(-3.25,-.32,.58),(-3.25,-.32,.60),34,f=4.,fu=(-3.2,-.35,.7)); piove=pioggia_viva(2400,P); foglie_aria(m,8); area((-1.6,.9,2.1),(-3.3,-.3,.6),"#9DB8E6",42,1.4); fr=luce("POINT",(-1.2,2.3,1.0),(0,0,0),"#FF9A2E",60,shadow_soft_size=.2)
    def per(u,t): piove(t+7); fr.data.energy=70 if (t%1.1)<.55 else 6
if n=="s19":   # anni dopo: una mano aperta, e un'ombra accanto
    st=[]; om=figura("ombra",p,loc=(-4.25,.70,.14),yaw=0,gambe=((3,0),(-3,0)),braccia=((4,8,6,0),(6,30,8,0)),testa=(0,8,0))
    for o in om.children: o.visible_camera=False; o.visible_glossy=False; o.visible_diffuse=False
    for o in bpy.data.objects:
        if o.type=="MESH" and o.matrix_world.translation.x<-5: o.visible_shadow=False
        if o.name.startswith("mod_vetrina") and o.matrix_world.translation.x<0: o.hide_render=True
    foglie_aria(m,5); area((-2.2,-3.,2.),(-4.2,0,1.),"#CFE0FF",30,2.); movi((-5.74,.62,2.25),(-5.66,.50,2.05),(-3.3,.30,.62),(-3.1,.32,.45),20,f=8.,fu=(-4.2,.0,1.))
    from piano import T
    tp=T[37][0]-b_+DUR-.1
    def per(u,t):
        om.location.y=.70+2.6*(1-ease(min(1,max(0,(t-tp)/1.3))))
        k=ease(min(1,max(0,(t-3.6)/1.6))); q=round(k,2)
        if st and st[0]==q: return
        st[:]=[q]
        for o in [o for o in bpy.data.objects if o.name.split("_")[0].split(".")[0]=="bimbo"]:
            me=o.data; bpy.data.objects.remove(o); me and bpy.data.meshes.remove(me)
        figura("bimbo",b,sc=1.14,loc=(-4.2,0,.14),yaw=0,bimbo=True,sciarpa=True,espr="sereno",gambe=((2,0),(-2,0)),braccia=((4+6*k,8+34*k,10,0),(4,8,10,0)),testa=(18*k,6,0),dita=k*1.2)
scena.SOLO_IMPOSTA=True; rendi("x",pct,spp); sc=bpy.context.scene
if n=="s16": sc.cycles.samples=spp
idx=[int(round(u*(N-1))) for u in solo] if solo else range(N)
for i in idx:
    f=f"{out}/{i:04d}.png"
    if os.path.exists(f) and not solo: continue
    u=i/(N-1); t0=__import__('time').time()
    if per: per(u,i/fps)
    cam(u); bpy.context.view_layer.update(); L=EV or (SOLI if tempo=="fermo" else [])
    json.dump([[*wc(sc,sc.camera,V(x))] for x in L],open(f"{out}/{i:04d}.json","w"))
    sc.cycles.seed=i; sc.render.filepath=f+".tmp.png"; bpy.ops.render.render(write_still=True); os.replace(f+".tmp.png",f); print("FOT",n,i,N,round(__import__("time").time()-t0,1),flush=True)
