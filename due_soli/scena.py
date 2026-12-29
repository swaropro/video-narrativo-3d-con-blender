import bpy, bmesh, math, random, sys, os, numpy as np
sys.path.insert(0,"/home/user/video-narrativo-3d-con-blender/due_soli")
from mathutils import Vector as V, Matrix, Euler
from nodi import *; import nodi; from figure import figura,_capsula,_ell,_fine
import wfc
R=math.radians; C=12.
def ogg(nome,bm,mats,smooth=False):
    me=bpy.data.meshes.new(nome); bm.to_mesh(me); bm.free(); [me.materials.append(m) for m in mats]
    if smooth: [setattr(p,"use_smooth",True) for p in me.polygons]
    return me
def metti_ogg(me,M,nome=None):
    o=bpy.data.objects.new(nome or me.name,me); bpy.context.scene.collection.objects.link(o); o.matrix_world=M; return o
def scat(bm,c,d,mi=0,M=Matrix()):
    r=bmesh.ops.create_cube(bm,size=1,matrix=M@Matrix.Translation(c)@Matrix.Diagonal((*d,1)))
    for f in {f for v in r["verts"] for f in v.link_faces}: f.material_index=mi
def smussa(o,w=.03,s=2):
    m=o.modifiers.new("b","BEVEL"); m.width=w; m.segments=s; m.limit_method="ANGLE"; return o
def materiali():
    m={}
    m["muro"]=mat_foto("muro","plastered_wall_04",.42,rand=["#D9A05B","#C8765A","#E0C79A","#B9A68C","#A9573F","#CFC3A8","#8FA39A"],forza=.6)
    m["mattoni"]=mat_foto("mattoni","brick_wall_006",.6); m["tegole"]=mat_foto("tegole","roof_tiles_14",.45,(1.,.8,.7)); m["pietra"]=mat_foto("pietra","plastered_wall_04",.8,(.75,.72,.68),coord="pos")
    m["marcia"]=mat_foto("marcia","cobblestone_floor_04",.55,(.8,.78,.78),box=False,coord="pos",bagnato=.55); m["cordolo"]=mat_foto("cordolo","plastered_wall_04",.6,(.6,.6,.62),coord="pos",bagnato=.4)
    m["legno"]=mat_pieno("legno","#4A3222",.5,rand=["#2F5A4A","#5A3A22","#7A2E24","#3B4F63","#69705A","#8C6A3A"]); m["ferro"]=mat_pieno("ferro","#15171A",.4,metal=.8); m["strada"]=mat_strada(); m["monti"]=mat_monti(); m["interni"]=mat_interni()
    m["telo"]=mat_pieno("telo","#AA3333",.8,rand=["#A8322A","#E3DCCB","#35607F","#D9A441","#5E7F55"]); m["foglia"]=mat_pieno("foglia","#B5551D",.55,rand=["#B5551D","#D98A1E","#8C3A16","#C9A227","#6E4A1C"]); m["tronco"]=mat_pieno("tronco","#2A211B",.9)
    m["lampione"]=mat_luce("lampione","#FFC27A",9.)
    return m
def moduli(m):
    """una mesh per tipo di modulo; facciata su y=0 rivolta a -y; cella 3.0 x 3.1"""
    out={}
    def nuovo(): return bmesh.new()
    mats=[m["pietra"],m["legno"],m["ferro"],m["telo"]]
    def cornice(bm,w,h,z): 
        for s in(1,-1): scat(bm,(s*(w/2+.07),-.05,z),(.14,.14,h+.28),0)
        scat(bm,(0,-.07,z+h/2+.1),(w+.36,.2,.18),0); scat(bm,(0,-.1,z-h/2-.07),(w+.4,.28,.12),0)
        for s in(1,-1): scat(bm,(s*(w/2-.035),-.03,z),(.07,.05,h),1)
        scat(bm,(0,-.03,z),(.06,.05,h),1); scat(bm,(0,-.03,z+h*.18),(w,.045,.05),1); scat(bm,(0,-.03,z+h/2-.03),(w,.05,.07),1); scat(bm,(0,-.03,z-h/2+.03),(w,.05,.07),1)
    def pers(bm,w,h,z,ap):
        for s in(1,-1):
            M=Matrix.Translation((s*(w/2+.06),-.13,z))@Matrix.Rotation(s*R(ap),4,"Z"); scat(bm,(s*w/4,0,0),(w/2,.045,h),1,M)
            for i in range(9): scat(bm,(s*w/4,-.03,-h/2+.12+i*(h-.2)/8.4),(w/2-.14,.03,.09),1,M)
    def ringh(bm,x0,x1):
        scat(bm,((x0+x1)/2,-.5,.12),(x1-x0,.95,.14),0); scat(bm,((x0+x1)/2,-.95,1.12),(x1-x0,.05,.05),2)
        n=int((x1-x0)/.13)
        for i in range(n+1): scat(bm,(x0+(x1-x0)*i/n,-.95,.65),(.018,.018,.95),2)
    for t in ("finestra","persiane","balcone","balc_sx","balc_dx","cieca","panni","fin_terra","porta","vetrina","vetrinafine","vetrinaini"):
        bm=nuovo()
        if t in("finestra","panni","fin_terra"): cornice(bm,1.2,1.7,1.65)
        if t=="fin_terra":
            for i in range(6): scat(bm,(-.5+i*.2,-.12,1.65),(.022,.022,1.7),2)
        if t=="persiane": cornice(bm,1.2,1.7,1.65); pers(bm,1.2,1.7,1.65,14)
        if t in("balcone","balc_sx","balc_dx"):
            cornice(bm,1.2,2.2,1.4); pers(bm,1.2,2.2,1.4,30); a,b={"balcone":(-1.1,1.1),"balc_sx":(-1.1,1.5),"balc_dx":(-1.5,1.1)}[t]; ringh(bm,a,b)
            for i in range(3): scat(bm,(-.8+i*.75,-.82,.3),(.34,.2,.2),3)
        if t=="panni":
            scat(bm,(0,-.75,.72),(2.4,.012,.012),2)
            for i,w in enumerate((.5,.34,.6,.4)): scat(bm,(-.9+i*.6,-.75,.72-w*.6),(.46,.015,w*1.2),3)
        if t=="porta": cornice(bm,1.3,.5,2.55); scat(bm,(0,.0,1.12),(1.3,.1,2.2),1); [scat(bm,(s*.32,-.07,z),(.44,.04,.8),1) for s in(1,-1) for z in(.65,1.6)]; [scat(bm,(s*.76,-.05,1.3),(.2,.18,2.9),0) for s in(1,-1)]
        if t.startswith("vetrina"):
            scat(bm,(0,-.04,.25),(3,.16,.5),1); scat(bm,(0,-.05,2.75),(3,.2,.45),1); [scat(bm,(s*1.45,-.05,1.5),(.1,.16,2.6),1) for s in(1,-1)]
            scat(bm,(0,-.75,2.45),(2.95,1.5,.04),3,Matrix.Translation((0,0,0))@Matrix.Translation((0,0,2.5))@Matrix.Rotation(R(22),4,"X")@Matrix.Translation((0,0,-2.45)))
        out[t]=ogg("mod_"+t,bm,mats)
    def vetro(w,h):
        bm=nuovo(); vs=[bm.verts.new(p) for p in((-w/2,0,-h/2),(w/2,0,-h/2),(w/2,0,h/2),(-w/2,0,h/2))]; bm.faces.new(vs); return ogg(f"vetro{w}",bm,[m["interni"]])
    out["V"]={"f":(vetro(1.2,1.7),1.65),"b":(vetro(1.2,2.2),1.4),"v":(vetro(2.8,2.05),1.5),"p":(vetro(1.3,.5),2.55)}
    return out
def edificio(mod,m,M,seme,negozi,dett=True):
    r=random.Random(seme); pi=r.choice([3,3,4,4,5]); prof=9.; h=pi*3.1+.35
    bm=bmesh.new(); scat(bm,(0,prof/2,h/2),(11.98,prof,h),0); metti_ogg(ogg("casa",bm,[m["mattoni"] if r.random()<.14 else m["muro"]]),M)
    bm=bmesh.new(); scat(bm,(0,-.12,h-.05),(12.1,.5,.22),0); scat(bm,(0,-.06,3.12),(12,.18,.16),0); scat(bm,(0,-.05,.3),(12,.1,.6),0)
    metti_ogg(ogg("fasce",bm,[m["pietra"]]),M)
    bm=bmesh.new(); hh=2.3; vs=[bm.verts.new(p) for p in((-6.1,-.45,h),(6.1,-.45,h),(6.1,prof/2,h+hh),(-6.1,prof/2,h+hh),(6.1,prof+.4,h),(-6.1,prof+.4,h))]
    bm.faces.new(vs[:4]);bm.faces.new((vs[3],vs[2],vs[4],vs[5]));bm.faces.new((vs[1],vs[4],vs[2]));bm.faces.new((vs[0],vs[3],vs[5])); 
    for _ in range(2): x=r.uniform(-4.5,4.5); scat(bm,(x,r.uniform(2.5,4),h+2.1),(.7,.55,1.5),0)
    metti_ogg(ogg("tetto",bm,[m["tegole"]]),M)
    if not dett: return h
    g=wfc.facciata(4,pi,seme,negozi)
    for (cx,p),t in g.items():
        L=M@Matrix.Translation((-4.5+cx*3,0,p*3.1)); metti_ogg(mod[t],L)
        k={"porta":"p","cieca":None}.get(t,"v" if t.startswith("vetrina") else "b" if t.startswith("balc") else "f")
        if k: me,z=mod["V"][k]; metti_ogg(me,L@Matrix.Translation((0,-.012,z)))
    return h
def citta(m,seme=4):
    g,_=wfc.citta(9,11,seme); mod=moduli(m); fr={0:180,1:90,2:0,3:-90}
    bm=bmesh.new(); vs=[bm.verts.new(p) for p in((-90,-60,0),(90,-60,0),(90,112,0),(-90,112,0))]; bm.faces.new(vs); 
    gr=ogg("prato",bm,[m["monti"]]); a=gr.color_attributes.new("splat","FLOAT_COLOR","POINT"); [setattr(d,"color",(.7,.5,0,0)) for d in a.data]; metti_ogg(gr,Matrix.Translation((0,0,-.05)))
    bs=bmesh.new(); bw=bmesh.new(); bk=bmesh.new()
    for (cx,cy),t in g.items():
        x,y=(cx-4)*C,(cy-2)*C; n,k=t[:-1],int(t[-1]); vicino=abs(cx-4)<=1
        if n in("dritta","curva","ti","incrocio"):
            T=wfc.tiles_citta()[t][0]; scat(bs,(x,y,-.02),(7,7,.04))
            for d,(dx,dy) in enumerate(wfc.DIR):
                if T[d]=="r": scat(bs,(x+dx*4.75,y+dy*4.75,-.02),(2.5 if dx else 7,2.5 if dy else 7,.04))
                else: scat(bw,(x+dx*4.8,y+dy*4.8,.07),(2.4 if dx else 7,2.4 if dy else 7,.14)); scat(bk,(x+dx*3.56,y+dy*3.56,.075),(.16 if dx else 7,.16 if dy else 7,.15))
            for dx in(1,-1):
                for dy in(1,-1): scat(bw,(x+dx*4.8,y+dy*4.8,.07),(2.4,2.4,.14))
            for d,(dx,dy) in enumerate(wfc.DIR):
                if T[d]=="r":
                    for s in(1,-1): scat(bk,(x+dx*4.75+(s*3.56 if dy else 0),y+dy*4.75+(s*3.56 if dx else 0),.075),(2.5 if dx else .16,2.5 if dy else .16,.15))
        elif n in("casa","angolo"):
            M=Matrix.Translation((x,y,0))@Matrix.Rotation(R(fr[k]),4,"Z")@Matrix.Translation((0,-6,0)); edificio(mod,m,M,cx*100+cy,vicino or n=="angolo",vicino)
    metti_ogg(ogg("strade",bs,[m["strada"]]),Matrix()); metti_ogg(ogg("marciapiedi",bw,[m["marcia"]]),Matrix()); smussa(metti_ogg(ogg("cordoli",bk,[m["cordolo"]]),Matrix()),.025)
    # lampioni e fili
    bm=bmesh.new(); bl=bmesh.new()
    for i in range(-1,7):
        for s in(1,-1):
            y=i*13+(5 if s>0 else -3.5); _capsula(bm,(s*3.95,y,0),(s*3.95,y,5.),.07,.045,10); _capsula(bm,(s*3.95,y,5.),(s*3.1,y,5.3),.035,.03,8); _capsula(bm,(s*3.95,y,.0),(s*3.95,y,.7),.11,.09,10); _ell(bl,Matrix(),(s*3.05,y,5.2),(.16,.16,.1)); 
        yy=i*12+7; p=[V((-6+12*t,yy+t*2,8.2-3.2*t*(1-t))) for t in[j/14 for j in range(15)]]
        for a,b in zip(p,p[1:]): _capsula(bm,a,b,.012,.012,5)
    metti_ogg(ogg("lampioni",bm,[m["ferro"]],True),Matrix()); return metti_ogg(ogg("luci",bl,[m["lampione"]]),Matrix())
def monti(m):
    d=np.load("/home/user/video-narrativo-3d-con-blender/due_soli/dati/monti.npz"); h=d["h"];f=d["flusso"];s=d["sed"]; n=h.shape[0]; L=1000.; 
    x=np.linspace(-L/2,L/2,n); y=np.linspace(108,108+L,n); X,Y=np.meshgrid(x,y)
    k=np.clip((Y-120)/260,0,1); k=k*k*(3-2*k); valle=1-.75*np.exp(-(X/90)**2)*np.exp(-((Y-108)/420)**2)
    Z=(h*2.1+12)*k*valle+ (Y-108)*.0; gy,gx=np.gradient(Z,L/(n-1)); pend=np.hypot(gx,gy)
    st=lambda v,a,b:(lambda t:t*t*(3-2*t))(np.clip((v-a)/(b-a),0,1))
    roccia=st(pend,.42,.8); neve=st(Z+f*12,82,104)*(1-roccia*.8); fango=np.clip(st(f,.35,.75)+st(s,.3,.8)*.6,0,1)*(1-roccia*.5); erba=np.clip(1-roccia-neve-fango*.8,0,1)
    W=np.stack([erba,fango,roccia*(1-neve*.4),neve],-1); W/=W.sum(-1,keepdims=True)
    me=bpy.data.meshes.new("monti"); i=np.arange(n*n).reshape(n,n); q=np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4)
    me.from_pydata(np.stack([X,Y,Z],-1).reshape(-1,3).tolist(),[],q.tolist()); a=me.color_attributes.new("splat","FLOAT_COLOR","POINT"); a.data.foreach_set("color",W.astype("f4").ravel()); me.materials.append(m["monti"]); me.shade_smooth(); metti_ogg(me,Matrix.Translation((0,0,-.1)))
def albero(m,x,y,seme=1):
    r=random.Random(seme); bm=bmesh.new(); punte=[]
    def ramo(p,d,L,ra,liv):
        q=p+d*L; _capsula(bm,p,q,ra,ra*.72,8)
        if liv>=3: punte.append((p+q)/2)
        if liv==5: punte.append(q); return
        for _ in range(3 if liv<3 else 2): ramo(q,(d+V([r.uniform(-.75,.75) for _ in range(2)]+[r.uniform(-.1,.5)])).normalized(),L*r.uniform(.66,.84),ra*.62,liv+1)
    ramo(V((x,y,0)),V((0.03,0,1)),2.0,.13,0); metti_ogg(ogg("albero",bm,[m["tronco"]],True),Matrix())
    fg=foglia(m)
    for p in punte:
        for _ in range(4): q=p+V([r.gauss(0,.16) for _ in range(3)]); metti_ogg(fg,Matrix.LocRotScale(q,Euler([r.uniform(0,6.28) for _ in range(3)]),V((1,1,1))*r.uniform(.8,1.5)))
def foglia(m):
    if "foglia" in bpy.data.meshes: return bpy.data.meshes["foglia"]
    bm=bmesh.new(); P=[(0,0),(.022,.02),(.032,.05),(.02,.085),(0,.11),(-.02,.085),(-.032,.05),(-.022,.02)]; c=bm.verts.new((0,.05,-.008)); vs=[bm.verts.new((a,b,.006*abs(a)/.03)) for a,b in P]
    for i in range(8): bm.faces.new((c,vs[i],vs[(i+1)%8]))
    return ogg("foglia",bm,[m["foglia"]])
def foglie_aria(m,n=260,seme=3,zona=((-5,5),(-6,26),(.1,5))):
    r=random.Random(seme); f=foglia(m)
    for _ in range(n): metti_ogg(f,Matrix.LocRotScale(V([r.uniform(*z) for z in zona]),Euler([r.uniform(0,6.28) for _ in range(3)]),V((1,1,1))*r.uniform(.9,1.7)))
    for _ in range(n*2):
        s=r.choice((1,-1)); metti_ogg(f,Matrix.LocRotScale(V((s*abs(r.gauss(3.35,.45)),r.uniform(-8,30),.012 if True else 0)),Euler((r.uniform(-.2,.2),r.uniform(-.2,.2),r.uniform(0,6.28))),V((1,1,1))*r.uniform(.9,1.6)))
def pioggia(m,n=2600,ferma=True,seme=8,cam=None):
    r=random.Random(seme); bm=bmesh.new()
    if ferma: _ell(bm,Matrix(),(0,0,0),(.0055,.0055,.013),10)
    else: _capsula(bm,(0,0,0),(-.03,0,.42),.0022,.0016,5)
    b=B("goccia"); g=b.n("BsdfGlass"); g.inputs["IOR"].default_value=1.33; g.inputs["Roughness"].default_value=0.
    mt=b.fine(b.mixsh(.35 if ferma else .75,b.o(g),b.emit(nodi.AMB["alone"],1.1 if ferma else .35)),False); me=ogg("goccia",bm,[mt],True)
    for _ in range(n):
        p=V((r.uniform(-5,5),r.uniform(-9,20),r.uniform(.05,5.5)))
        if cam and (p-V(cam)).length<1.1: continue
        o=metti_ogg(me,Matrix.Translation(p)@Matrix.Scale(r.uniform(.7,1.5),4)); o.visible_shadow=False; o.visible_diffuse=False
def corona(m,x,y):
    """schizzo di pozzanghera fermo a mezz'aria"""
    r=random.Random(2); bm=bmesh.new()
    for i in range(34):
        a=i/34*math.tau+r.uniform(-.06,.06); R0=.13+r.uniform(0,.02); L=r.uniform(.05,.17); d=V((math.cos(a),math.sin(a),0)); p=V((x,y,.0))+d*R0; q=p+d*L*.75+V((0,0,L*1.1)); _capsula(bm,p,q,.012,.005,8); _ell(bm,Matrix(),q+d*.02+V((0,0,.02)),(.011,)*3,8)
        if r.random()<.7: _ell(bm,Matrix(),q+d*r.uniform(.05,.2)+V((0,0,r.uniform(.03,.17))),(r.uniform(.005,.012),)*3,8)
    b=B("acqua"); g=b.n("BsdfGlass"); g.inputs["IOR"].default_value=1.33; g.inputs["Roughness"].default_value=0.; _fine("corona",bm,b.fine(b.o(g),False),.006,3)
def piccione(m,loc,yaw,ali,seme=0):
    if "gola" not in m: m["gola"]=mat_pieno("gola","#6E7480",.6); m["ala"]=mat_pieno("ala","#A9AEB6",.7)
    bm=bmesh.new(); M=Matrix.Translation(loc)@Matrix.Rotation(R(yaw),4,"Z")@Matrix.Rotation(R(-18),4,"Y"); _ell(bm,M,(0,0,0),(.15,.065,.06)); _ell(bm,M,(.15,0,.05),(.045,.036,.038)); _capsula(bm,M@V((.18,0,.045)),M@V((.215,0,.035)),.01,.003,6); _ell(bm,M,(-.2,0,.0),(.1,.05,.012))
    for s in(1,-1):
        for i in range(13):
            t=i/12; a=R(ali)*(1+.25*t); p=V((.07-.05*t,s*(.05+.17*t*math.cos(a)),.03+.2*t*math.sin(a))); L=.17+.1*t; q=p+V((-L*(1-.35*t),s*L*.75*t*math.cos(a),L*.75*t*math.sin(a))); d=(M@q)-(M@p); Q=Matrix.Translation(((M@p)+(M@q))/2)@d.to_track_quat('X','Z').to_matrix().to_4x4(); _ell(bm,Q,(0,0,0),(d.length*.56,.026,.006),10)
    _fine("piccione",bm,m["gola"])
def palla(m,loc,r=.13):
    b=B("palla"); x,y,z=b.xyz(b.coord("Object")); f=((x*9.).sin()*(y*9.+1.).sin()+(z*20.)).sin(); c=b.mix(f.gt(.2),(.75,.73,.68),lin("#1F4E8C")); me=bmesh.new(); bmesh.ops.create_uvsphere(me,u_segments=32,v_segments=20,radius=r); metti_ogg(ogg("palla",me,[b.fine(b.bsdf(c,.35))],True),Matrix.Translation(loc)@Euler((.5,.4,.2)).to_matrix().to_4x4())
def furgone(m,y,x=0.):
    """furgone che viene verso -y; il muso e' a y"""
    bi=mat_pieno("bianco","#B9BDC0",.3,coat=.6); ne=mat_pieno("plastica","#0E0F11",.45); ve=mat_pieno("vetro_f","#0A1014",.05,spec=1.); fa=mat_luce("faro","#FFE9C4",60.); cr=mat_pieno("cromo","#AAAAAA",.2,metal=1.)
    P=[(0,.42),(-.06,.55),(-.04,.98),(.12,1.12),(.62,1.28),(1.22,2.02),(1.6,2.28),(2.2,2.36),(5.3,2.36),(5.42,2.2),(5.45,.45)]
    bm=bmesh.new(); W=.98; a=[bm.verts.new((-W*(1 if z<1.35 else 1-.13*(z-1.35)),yy,z)) for yy,z in P]; b=[bm.verts.new((-v.co.x,v.co.y,v.co.z)) for v in a]; n=len(P)
    bm.faces.new(a[::-1]);bm.faces.new(b); [bm.faces.new((a[i],a[(i+1)%n],b[(i+1)%n],b[i])) for i in range(n)]; bmesh.ops.recalc_face_normals(bm,faces=bm.faces); G=bpy.data.objects.new("furgone",None); bpy.context.scene.collection.objects.link(G)
    L=[smussa(metti_ogg(ogg("scocca",bm,[bi]),Matrix()),.09,4)]
    bm=bmesh.new(); vs=[bm.verts.new(p) for p in((-.86,.63,1.315),(.86,.63,1.315),(.79,1.2,2.02),(-.79,1.2,2.02))]; bm.faces.new(vs); bmesh.ops.translate(bm,verts=bm.verts,vec=(0,-.03,.025)); L.append(metti_ogg(ogg("parabrezza",bm,[ve]),Matrix()))
    bm=bmesh.new(); scat(bm,(0,-.06,.5),(1.9,.2,.24),0); scat(bm,(0,-.05,.82),(.92,.08,.2),0); scat(bm,(0,-.1,.62),(.5,.03,.1),1)
    for s in(1,-1): scat(bm,(s*1.12,.75,1.45),(.2,.1,.32),0); scat(bm,(s*.99,1.35,1.72),(.03,.8,.5),0); scat(bm,(s*.35,.9,1.72),(.02,.02,.7),0,Matrix.Translation((0,-.04,0)))
    for i in range(4): scat(bm,(0,-.1,.75+i*.05),(.86,.02,.012),1)
    L.append(smussa(metti_ogg(ogg("dettagli",bm,[ne,cr]),Matrix()),.02))
    bm=bmesh.new(); bf=bmesh.new(); bc=bmesh.new()
    for s in(1,-1):
        for yy in(.95,4.4): bmesh.ops.create_cone(bm,cap_ends=True,segments=32,radius1=.36,radius2=.36,depth=.26,matrix=Matrix.Translation((s*.88,yy,.36))@Matrix.Rotation(R(90),4,"Y"))
        _ell(bf,Matrix(),(s*.74,-.075,.85),(.115,.05,.115)); _ell(bc,Matrix(),(s*.74,-.045,.85),(.17,.06,.155))
    L+= [smussa(metti_ogg(ogg("ruote",bm,[ne]),Matrix()),.05,3),metti_ogg(ogg("fari",bf,[fa],True),Matrix()),metti_ogg(ogg("cornici",bc,[cr],True),Matrix())]
    for o in L: o.parent=G
    G.location=(x,y,0); return G
def luce(tipo,loc,mira,col,en,**k):
    l=bpy.data.lights.new(tipo,tipo); l.color=lin(col); l.energy=en
    for a,b in k.items(): setattr(l,a,b)
    o=bpy.data.objects.new(tipo,l); bpy.context.scene.collection.objects.link(o); o.location=loc; o.rotation_euler=(V(mira)-V(loc)).to_track_quat("-Z","Y").to_euler(); return o
SOLI=[(-4.5,105,15.),(4.5,105,15.)]
DENS=.0042; SOLO_IMPOSTA=False
def base(tempo="fermo",semi=4):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    if tempo=="fermo":
        ds=[tuple(V(p).normalized()) for p in SOLI]; ambiente(lin("#C9774A"),lin("#FFD08A"),DENS,ds,lin("#4C6E8E"),.75)
    elif tempo=="oggi": ds=[tuple(V((-60,95,42)).normalized())]; ambiente(lin("#A9BCCB"),lin("#FFE9C4"),.0035,ds,lin("#3F78B5"),1.0)
    else: ds=[tuple(V((s*.8,14,.0)).normalized()) for s in(-1,1)]; ambiente(lin("#1B2940"),lin("#4A5568"),.02,ds,lin("#0A1220"),1.0)
    m=materiali(); lamp=citta(m,semi); monti(m)
    if tempo=="fermo":
        fs=mat_luce("sole","#FFB95A",5.5)
        for p in SOLI:
            bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=48,v_segments=24,radius=2.9); o=metti_ogg(ogg("sole",bm,[fs],True),Matrix.Translation(p)); o.visible_shadow=False; o.visible_diffuse=False
            q=V(p)+V((0,0,6)); q.x*=3.4; luce("SUN",q,(0,0,0),"#FFC98C",4.6,angle=R(1.2))
    elif tempo=="oggi": luce("SUN",(-7.5,-1.3,5.6),(0,0,0),"#FFE3B8",5.,angle=R(.6))
    else:
        for i in range(-1,4):
            for s in(1,-1): luce("POINT",(s*3.05,i*13+(5 if s>0 else -3.5),5.05),(0,0,0),"#FFB469",95,shadow_soft_size=.15)
    mo=dict(pelle=mat_foto("pelle","plastered_wall_04",2.,(1,1,1)),occhi=mat_pieno("occhi","#CFC6BA",.12,coat=1.),nero=mat_pieno("nero","#050505",.1,coat=1.),lampo=mat_pieno("lampo","#050505",.1,coat=1.))
    b=B("pelle2"); v=b.pos(); c=b.mix(b.noise(v,16.,3).smooth(.35,.75)*.5,lin("#E2A98A"),lin("#C97C66")); mo["pelle"]=b.fine(b.bsdf(c,.5,b.bump(b.noise(v,300.,2),.08,.002),sss=.25))
    b=B("lacrima"); g=b.n("BsdfGlossy"); g.inputs["Roughness"].default_value=.05; mo["lacrima"]=b.fine(b.mixsh(.32,b.o(b.n("BsdfTransparent")),b.o(g)))
    bim=dict(mo,giacca=mat_stoffa("impermeabile","#C62A22",120,.32,.35,coat=.35),pant=mat_stoffa("jeans","#2B3B57"),scarpe=mat_pieno("stivali","#E0B02C",.28,coat=.5),capelli=mat_pieno("cap_b","#5A3318",.5,sheen=.3),iride=mat_pieno("iri_b","#4E7A4A",.15,coat=1.),bocca=mat_pieno("bocca_b","#6E2A26",.5),zaino=mat_stoffa("zaino","#2F6F73"))
    pap=dict(mo,giacca=mat_stoffa("cappotto","#26384F",330,.9,.5,sheen=.4),pant=mat_stoffa("pant_p","#3A3430"),scarpe=mat_pieno("scarpe_p","#24150D",.3,coat=.4),capelli=mat_pieno("cap_p","#2A1A10",.5,sheen=.3),iride=mat_pieno("iri_p","#5A7F4E",.15,coat=1.),bocca=mat_pieno("bocca_p","#5E2320",.5),sciarpa=mat_stoffa("sciarpa","#C9A15A",200))
    bim["sciarpa"]=pap["sciarpa"]; return m,bim,pap
def camera(loc,mira,lens=35,f=None,fuoco=None,roll=0):
    sc=bpy.context.scene; c=bpy.data.cameras.new("c"); o=bpy.data.objects.new("cam",c); sc.collection.objects.link(o); sc.camera=o; o.location=loc; q=(V(mira)-V(loc)).to_track_quat("-Z","Y"); o.rotation_euler=(q.to_matrix()@Matrix.Rotation(R(roll),3,"Z")).to_euler(); c.lens=lens; c.sensor_fit="VERTICAL"; c.sensor_height=24; c.clip_end=5000
    if f: c.dof.use_dof=True; c.dof.aperture_fstop=f; c.dof.focus_distance=(V(fuoco or mira)-V(loc)).length
    return o
def rendi(out,pct=50,spp=40):
    s=bpy.context.scene; s.render.engine="CYCLES"; s.cycles.device="CPU"; s.cycles.samples=spp; s.cycles.use_adaptive_sampling=True; s.cycles.adaptive_threshold=.03; s.cycles.use_denoising=True; s.cycles.denoiser="OPENIMAGEDENOISE"
    s.cycles.max_bounces=3; s.cycles.diffuse_bounces=1; s.cycles.glossy_bounces=2; s.cycles.transmission_bounces=3; s.cycles.transparent_max_bounces=6; s.cycles.caustics_reflective=False; s.cycles.caustics_refractive=False; s.cycles.sample_clamp_indirect=4.
    s.render.resolution_x=1080; s.render.resolution_y=1920; s.render.resolution_percentage=pct; s.view_settings.view_transform="AgX"; s.view_settings.look="AgX - Medium High Contrast"; s.render.threads_mode="FIXED"; s.render.threads=2; s.render.use_persistent_data=True
    s.render.image_settings.file_format="PNG"; s.render.filepath=out; SOLO_IMPOSTA or bpy.ops.render.render(write_still=True); print("FATTO",out,flush=True)
# pose
CORSA=dict(gambe=((34,18),(-28,58)),braccia=((-35,14,70,0),(42,14,75,0)))
