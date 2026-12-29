import sys,random,math
sys.path.insert(0,"/home/user/video-narrativo-3d-con-blender/due_soli")

from scena import *
from nodi import mat_pieno,mat_stoffa,mat_luce,mat_foto,ambiente,lin,B,metti
import scena as S
R=math.radians
def feltro(n,c,g=.35): return mat_stoffa(n,c,180,.75,g,sheen=.3)
def comuni():
    b=B("pelle"); v=b.coord("Object"); 
    d=dict(nero=mat_pieno("nero","#08080A",.12,coat=1.),bianco=mat_pieno("bianco","#EDE6DA",.6),bocca=mat_pieno("bocca","#1A0808",.4),lingua=mat_pieno("lingua","#D9606A",.4),oro=mat_pieno("oro","#D8A33A",.3,metal=.8))
    for n,c in(("p1","#E3A27E"),("p2","#B97650"),("p3","#7A4A30"),("p4","#F0B99A")): 
        b=B(n); v=b.pos(); d[n]=b.fine(b.bsdf(lin(c),.5,b.bump(b.noise(v,40.,3),.12,.01),sss=.15))
    return d
def cap(bm,p,r): 
    for a,b,q,s in zip(p,p[1:],r,r[1:]): S._capsula(bm,a,b,q,s,14)
def pupazzo(m,M,maglia,pant,pelle,capelli,h=1.,gonna=None,mani=((.34,-.05,.85),(-.34,-.05,.85)),gomiti=None,passo=.0,stile="corti",bocca=0.,extra=(),testa=(0,0),lungo=1.,cr=0.):
    """fronte = -Y. altezza base 1.78; misure in metri"""
    G=bpy.data.objects.new("P",None); bpy.context.scene.collection.objects.link(G); pz=[]
    F=lambda n,bm,mt,v,l=6: pz.append(S._fine(n,bm,mt,v,l))
    bm=bmesh.new()
    for s in(1,-1): cap(bm,[V((s*.09,0,.93)),V((s*.11,-.04-passo*s*.5,.5)),V((s*.12,passo*s*-1,.1))],[.115,.085,.07])
    S._ell(bm,Matrix(),(0,0,.95),(.18,.13,.14)); F("pant",bm,pant,.018)
    bm=bmesh.new()
    for s in(1,-1): S._ell(bm,Matrix(),(s*.12,passo*s*-1-.06,.055),(.07,.15,.06))
    F("scarpe",bm,m["scarpa"],.012)
    bm=bmesh.new(); S._ell(bm,Matrix(),(0,0,1.05),(.19+cr,.14+cr,.2)); S._ell(bm,Matrix(),(0,0,1.28),(.21,.135,.2)); S._ell(bm,Matrix(),(0,0,1.40),(.17,.1,.09))
    if gonna: bmesh.ops.create_cone(bm,cap_ends=True,segments=32,radius1=.30,radius2=.17,depth=.55,matrix=Matrix.Translation((0,0,.80))@Matrix.Diagonal((1,.8,1,1)))
    pun=[]
    for i,s in enumerate((1,-1)):
        a=V((s*.2,0,1.40)); c=V(mani[i]); g=V(gomiti[i]) if gomiti else (a+c)/2+V((s*.12,.05,-.03)); cap(bm,[a,g,g+(c-g)*.86],[.075,.06,.055]); pun.append((g,c,s))
    F("maglia",bm,maglia,.017)
    bm=bmesh.new()
    for g,c,s in pun:
        d=(c-g).normalized(); S._ell(bm,Matrix.Translation(c),(0,0,0),(.05,.04,.055)); up=V((s,0,0)) if abs(d.x)<.7 else V((0,-1,0)); n=d.cross(up).normalized(); w=n.cross(d)
        for j in range(4): o=(j-1.5)*.024; cap(bm,[c+w*o+d*.03,c+w*o*1.5+d*.12],[.014,.011])
        cap(bm,[c,c-w*.07+d*.05],[.016,.012])
    F("mani",bm,pelle,.008,3)
    T=Matrix.Translation((0,0,1.63))@Matrix.Rotation(R(testa[0]),4,"Z")@Matrix.Rotation(R(testa[1]),4,"X")
    bm=bmesh.new(); cap(bm,[V((0,0,1.42)),V((0,0,1.56))],[.055,.05]); E=lambda c,r:S._ell(bm,T,c,r)
    E((0,0,.03),(.115,.125,.15)); E((0,-.03,-.06),(.09,.10,.09)); E((0,-.135,.0),(.022,.035,.028)); [E((s*.118,0,.0),(.018,.03,.04)) for s in(1,-1)]; F("testa",bm,pelle,.007,4)
    bm=bmesh.new(); [S._ell(bm,T,(s*.045,-.118,.045),(.0155,.012,.021)) for s in(1,-1)]; F("occhi",bm,m["nero"],0)
    bm=bmesh.new(); [cap(bm,[T@V((s*.022,-.128,.082+bocca*.12)),T@V((s*.075,-.112,.088+bocca*.02))],[.008,.006]) for s in(1,-1)]; F("ciglia",bm,capelli,0)
    bm=bmesh.new(); S._ell(bm,T,(0,-.118,-.062),(.034 if bocca else .03,.02,.008+bocca*.25)); F("bocca",bm,m["bocca"],0)
    bm=bmesh.new(); E=lambda c,r:S._ell(bm,T,c,r)
    E((0,.025,.075),(.128,.125,.125))
    if stile=="chignon": E((0,.05,.21),(.07,.07,.06)); E((0,.05,.03),(.13,.11,.12)); 
    if stile=="caschetto": E((0,.05,-.02),(.145,.10,.15)); [E((s*.115,-.01,-.03),(.04,.07,.12)) for s in(1,-1)]
    if stile=="ricci":
        r=random.Random(3)
        for _ in range(40): a=r.uniform(0,6.28); e=r.uniform(.0,1.5); E((.12*math.cos(a)*math.cos(e),.03+.12*math.sin(a)*math.cos(e),.07+.13*math.sin(e)),(.045,)*3)
    F("capelli",bm,capelli,.008,3)
    for f in extra: f(pz,T,F)
    for o in pz: o.parent=G
    G.matrix_world=M@Matrix.Scale(h,4); return G
def mano(m,G,s,polso,dirz,dorso,manica,pelle,presa=False,ap=1.,lung=.6,gomito=None):
    """mano in soggettiva; s=+1 destra. dirz: verso le dita, dorso: normale del dorso"""
    d=V(dirz).normalized(); n=(V(dorso)-d*V(dorso).dot(d)).normalized(); w=d.cross(n)*s; p=V(polso); P=lambda a,b,c:p+d*a+w*b+n*c   # w verso il mignolo
    bm=bmesh.new(); Q=Matrix((( *w,0),( *d,0),( *n,0),(0,0,0,1))).transposed(); Q.translation=p
    S._ell(bm,Q,(0,.05,0),(.043,.062,.02)); cap(bm,[P(-.09,0,0),P(.03,0,0)],[.029,.033])
    L=[.078,.088,.082,.062]
    for j in range(4):
        o=-.033+j*.022; f=(j-1.5)*.16*ap
        if presa: q=[P(.095,o,0),P(.125,o,-.028),P(.108,o,-.062),P(.07,o,-.066)]
        else: q=[P(.098,o,0),P(.098+L[j]*.5,o+f*L[j]*.5,-.004),P(.098+L[j],o+f*L[j],-.016)]
        cap(bm,q,[.0125,.0115,.0105,.010][:len(q)])
    q=[P(.02,-.032,-.004),P(.058,-.066,-.012),P(.088,-.078-.01*ap,-.018)] if not presa else [P(.02,-.03,-.01),P(.055,-.052,-.035),P(.085,-.035,-.062)]
    cap(bm,q,[.0165,.0145,.0115]); S._fine("mano",bm,pelle,.0035,4).parent=G
    bm=bmesh.new(); g=V(gomito) if gomito else p-d*lung; e=(g-p).normalized(); cap(bm,[p+e*.055,p+e*.12,g],[.043,.052,.075]); 
    for k in range(3): S._ell(bm,Matrix.Translation(p+e*(.05+k*.012)),(0,0,0),(.046,.046,.046))
    S._fine("manica",bm,manica,.006,4).parent=G
    return P
def gelato(m,G,base,su,giu=0):
    u=V(su).normalized(); b=V(base); Q=u.to_track_quat("Z","Y").to_matrix().to_4x4(); Q.translation=b
    bb=B("cialda"); x,y,z=bb.xyz(bb.coord("Object")); a=bb.o(bb.n("TexCoord"),"Object"); r=((x*180.+z*150.).sin()).max((x*-180.+z*150.).sin()).smooth(.6,.95); cm=bb.fine(bb.bsdf(bb.mix(r,lin("#D99A4E"),lin("#9A5A22")),.7,bb.bump(r*-1.,.5,.004)),False)
    bm=bmesh.new(); bmesh.ops.create_cone(bm,cap_ends=True,segments=40,radius1=.006,radius2=.04,depth=.15,matrix=Matrix.Translation((0,0,0))); o=metti_ogg(ogg("cono",bm,[cm],True),Q); o.parent=G
    def pal(c,r,col,seme):
        rr=random.Random(seme); bm=bmesh.new(); S._ell(bm,Q,c,(r,r,r*.92))
        for i in range(16): a=i/16*6.283; S._ell(bm,Q,(c[0]+r*.93*math.cos(a),c[1]+r*.93*math.sin(a),c[2]-r*.42+rr.uniform(-.004,.004)),(rr.uniform(.008,.014),)*3)
        S._fine("pallina",bm,mat_stoffa("gel"+col,col,240,.45,.5,sss=.2),.0028,3).parent=G
    pal((0,0,.1),.047,"#E8637A",1); pal((.008,0,.165),.042,"#A9C76A",2)
def nebbia_giorno():
    ds=[tuple(V((60,95,60)).normalized())]; ambiente(lin("#A9D0EE"),lin("#FFE6BE"),.0035,ds,lin("#1F78D8"),1.35)
def fine_render(out,pct=50,spp=48):
    S.rendi(out,pct,spp)
def prep(): bpy.ops.wm.read_factory_settings(use_empty=True)
