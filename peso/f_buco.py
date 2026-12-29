from strada import *
from talpa import talpa
prep(); ambiente(lin("#120A2E"),lin("#7A3FD0"),0.,[tuple(V((0,1,.0)).normalized())],lin("#050414"),.8); m=S.materiali(); m.update(comuni()); m["scarpa"]=mat_pieno("scarpa","#2A211C",.4,coat=.3); r=random.Random(5)
C0=V((0,3.2,1.62)); Rb=.42
bm=bmesh.new(); S._ell(bm,Matrix(),C0,(Rb,)*3,48); b=B("vuoto"); S._fine("buco",bm,b.fine(b.emit((0,0,0),0.),False))
def anello(nome,r0,r1,M,forza,sfuma):
    N=128; bm=bmesh.new(); vs=[[bm.verts.new((q*math.cos(i/N*math.tau),q*math.sin(i/N*math.tau),0)) for i in range(N)] for q in [r0+(r1-r0)*k/6 for k in range(7)]]
    for k in range(6):
        for i in range(N): bm.faces.new((vs[k][i],vs[k][(i+1)%N],vs[k+1][(i+1)%N],vs[k+1][i]))
    b=B(nome); x,y,z=b.xyz(b.coord("Object")); q=(x*x+y*y).pow(.5); u=((q-r0)/(r1-r0)).sat(); at=b.n("Math"); at.operation="ARCTAN2"; metti(b.nt,y,at.inputs[0]); metti(b.nt,x,at.inputs[1]); an=b.o(at)+q*-2.6
    t=b.noise(b.vec(an.sin()*1.3,(an+1.5708).sin()*1.3,q*9.),2.2,6,.62); f=(1.-u).pow(sfuma)*(.25+t.smooth(.35,.72)*1.6)*u.smooth(0.,.07)
    c=b.mix(u.pow(.6),lin("#FFD27A"),b.mix(u,lin("#FF7A1E"),lin("#D81E8A"))); mt=b.fine(b.mixsh((f*1.6).sat(),b.o(b.n("BsdfTransparent")),b.emit(c,f*forza)),False)
    o=metti_ogg(ogg(nome,bm,[mt],True),M); o.visible_shadow=False; return o
D=Matrix.Translation(C0)@Matrix.Rotation(R(-13),4,"Y")@Matrix.Rotation(R(11),4,"X")
anello("disco",Rb*1.18,2.05,D,2.6,1.5); anello("alone",Rb*1.0,Rb*1.75,Matrix.Translation(C0+V((0,.02,0)))@Matrix.Rotation(R(90),4,"X"),2.8,2.0)
bm=bmesh.new()
for i in range(520):
    a=r.uniform(0,6.28); q=r.uniform(2.,16); S._ell(bm,Matrix(),(q*math.cos(a),r.uniform(16,20),1.6+q*math.sin(a)*1.2),(r.choice((.010,.014,.028)),)*3,6)
S._fine("stelle",bm,mat_luce("st","#DCE6FF",5.),0)
K=lambda x,z,y,rot,sc:Matrix.Translation((x,y,z))@Euler([R(q) for q in rot]).to_matrix().to_4x4()@Matrix.Scale(sc,4)@Matrix.Translation((0,0,-1.))
f=feltro; gr=lambda pz,T,F:None
import strada
bpy.ops.object  # niente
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
nonna(K(-.60,2.62,3.0,(10,-32,14),.56)); vigile(K(.62,2.60,3.1,(-8,150,-10),.55)); talpa(m,Matrix.Translation((.60,2.7,.88))@Euler((R(-10),R(28),R(-18))).to_matrix().to_4x4()@Matrix.Scale(.50,4))
auto(m,0,0,"#F2C230")
for o in bpy.context.scene.objects:
    if o.name.split(".")[0] in("auto","vetri","ruote","fari"): o.matrix_world=Matrix.Translation((-.78,3.3,1.18))@Euler((R(28),R(40),R(35))).to_matrix().to_4x4()@Matrix.Scale(.27,4)
pt=mat_pieno("sasso","#C9B08C",.85)
for i in range(130):
    a=r.uniform(0,6.28); q=r.uniform(.7,2.2); bm=bmesh.new(); w=r.uniform(.02,.10)*(.4+q*.35); bmesh.ops.create_cube(bm,size=1); [setattr(v,"co",V((v.co.x*w*1.6,v.co.y*w,v.co.z*w*.35))*r.uniform(.85,1.15)) for v in bm.verts]
    metti_ogg(ogg("s",bm,[pt]),Matrix.Translation(C0+(D.to_3x3()@V((q*math.cos(a),q*math.sin(a),r.uniform(-.25,.25)))))@Euler((r.uniform(0,6),r.uniform(0,6),r.uniform(0,6))).to_matrix().to_4x4())
luce("POINT",C0+V((0,-.75,.0)),(0,0,0),"#FF9A45",150,shadow_soft_size=.5); luce("AREA",(-2.2,-.6,3.4),C0,"#7C6BFF",130,size=2.); luce("AREA",(2.4,.2,.2),C0,"#FF5FA8",55,size=1.5); luce("AREA",(.6,-.9,2.6),(0,.8,1.3),"#FFD9B0",14,size=1.)
cam=V((0,0,1.62)); G=bpy.data.objects.new("G",None); bpy.context.scene.collection.objects.link(G); mn=f("manica","#F2B52E",.4)
mano(m,G,-1,cam+V((-.17,.62,-.27)),(.25,.7,.65),(.1,-1,.5),mn,m["p2"],gomito=cam+V((-.27,.10,-.62)),ap=1.3)
P=mano(m,G,1,cam+V((.165,.62,-.34)),(-.35,.45,.75),(.75,-.35,.25),mn,m["p2"],presa=True,gomito=cam+V((.27,.10,-.70)))
b0=P(.09,0,-.042)+V((0,0,.045)); u=V((-.12,.35,1)).normalized(); gelato(m,G,b0,u)
bm=bmesh.new(); p0=b0+u*.18; p3=C0+V((.05,-.42,-.05)); n=46   # gelato "a spaghetto"
pr=None
for i in range(n+1):
    t=i/n; q=p0.lerp(p3,t)+V((.10*math.sin(t*9)*(1-t)*t*2,0,.32*math.sin(t*math.pi)*.6)); w=.026*(1-t)**1.1+.006
    if pr: S._capsula(bm,pr[0],q,pr[1],w,12)
    pr=(q,w)
S._fine("filo",bm,mat_pieno("gelfilo","#A9C76A",.4,emis=lin("#A9C76A"),ef=.35),0)
S.camera(cam,cam+V((0,2,.0)),20,4,C0); fine_render(sys.argv[1],int(sys.argv[2]),int(sys.argv[3]))
