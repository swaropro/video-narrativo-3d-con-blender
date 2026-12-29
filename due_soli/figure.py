"""Personaggi scolpiti: scheletro in posa -> volumi -> remesh voxel -> superficie continua."""
import bpy, bmesh, math, random
from mathutils import Vector, Matrix
V=Vector
def _capsula(bm,a,b,r1,r2,seg=16):
    a,b=V(a),V(b); d=b-a; L=d.length or 1e-4; q=d.to_track_quat("Z","Y").to_matrix().to_4x4()
    bmesh.ops.create_cone(bm,cap_ends=True,segments=seg,radius1=r1,radius2=r2,depth=L,matrix=Matrix.Translation((a+b)/2)@q)
    for p,r in((a,r1),(b,r2)): bmesh.ops.create_uvsphere(bm,u_segments=seg,v_segments=10,radius=r,matrix=Matrix.Translation(p))
def _ell(bm,M,c,r,seg=20): bmesh.ops.create_uvsphere(bm,u_segments=seg,v_segments=14,radius=1,matrix=M@Matrix.Translation(c)@Matrix.Diagonal((*r,1)))
def _fine(nome,bm,mat,vox=0,liscia=8,col=None):
    me=bpy.data.meshes.new(nome); bm.to_mesh(me); bm.free(); o=bpy.data.objects.new(nome,me); (col or bpy.context.scene.collection).objects.link(o); me.materials.append(mat)
    if vox:
        m=o.modifiers.new("r","REMESH"); m.mode="VOXEL"; m.voxel_size=vox; m.use_smooth_shade=True
        s=o.modifiers.new("s","SMOOTH"); s.factor=.5; s.iterations=liscia
    else:
        for p in me.polygons: p.use_smooth=True
    return o
def figura(nome,M,sc=1.,loc=(0,0,0),yaw=0.,lean=0.,gambe=((0,0),(0,0)),braccia=((0,8,10,0),(0,8,10,0)),testa=(0,0,0),aria=0.,roll=0.,espr="neutro",bimbo=False,dita=0.,lacrime=False,sciarpa=False):
    """gambe: (oscillazione, piega) sx,dx; braccia: (avanti, fuori, piega, dentro) ; testa: (yaw,pitch,roll) gradi. avanti=+X"""
    R=math.radians
    if bimbo: H=dict(anca=.56,wa=.075,cos=.27,sti=.25,bus=.36,sp=.135,br=.2,av=.19,col=.05,ts=.158,rt=1.0)
    else: H=dict(anca=.93,wa=.10,cos=.45,sti=.43,bus=.52,sp=.2,br=.30,av=.27,col=.08,ts=.142,rt=1.0)
    A=V((0,0,H["anca"])); Rl=Matrix.Rotation(R(lean),4,"Y")
    su=lambda p:(A+(Rl@(V(p)-A)))
    gin,cav=[],[]
    for s,(a,b) in zip((1,-1),gambe):
        h=A+V((0,s*H["wa"],0)); k=h+V((math.sin(R(a)),s*.03,-math.cos(R(a))))*H["cos"]; c=k+V((math.sin(R(a-b)),0,-math.cos(R(a-b))))*H["sti"]; gin.append((h,k,c,a-b))
    giu=min(c.z for *_,c,_ in gin)-.07*(.8 if bimbo else 1)
    sp,go,ma,dm=[],[],[],[]
    colz=H["anca"]+H["bus"]
    for s,(a,o,b,i) in zip((1,-1),braccia):
        p=su((0,s*H["sp"],colz-.06)); a+=0
        d=V((math.sin(R(a))*math.cos(R(o)),s*math.sin(R(o)),-math.cos(R(a))*math.cos(R(o)))); g=p+d*H["br"]
        a2=a+b; d2=V((math.sin(R(a2))*math.cos(R(o-i)),s*math.sin(R(o-i)),-math.cos(R(a2))*math.cos(R(o-i)))); m=g+d2*H["av"]; sp.append(p);go.append(g);ma.append(m);dm.append(d2)
    k=.75 if bimbo else 1.; vox=.013 if bimbo else .016
    G=bpy.data.objects.new(nome,None); bpy.context.scene.collection.objects.link(G); pz=[]
    nw=bmesh.new
    # pantaloni
    bm=nw(); _ell(bm,Matrix(),A+V((0,0,.02)),(.115*k,.155*k,.12*k))
    for h,kk,c,_ in gin: _capsula(bm,h,kk,.088*k,.066*k); _capsula(bm,kk,c,.066*k,.058*k)
    pz.append(_fine(nome+"_pant",bm,M["pant"],vox))
    # scarpe
    bm=nw()
    for h,kk,c,an in gin:
        F=Matrix.Translation(c)@Matrix.Rotation(R(-an*.75),4,"Y"); _ell(bm,F,(.05*k,0,-.035*k),(.135*k,.052*k,.045*k)); _ell(bm,F,(-.03*k,0,-.005),(.06*k,.05*k,.07*k)); _ell(bm,F,(.045*k,0,-.06*k),(.14*k,.055*k,.02*k))
    pz.append(_fine(nome+"_scarpe",bm,M["scarpe"],vox*.8,4))
    # giacca
    bm=nw(); base=su((0,0,H["anca"]+.0)); mid=su((.01,0,H["anca"]+H["bus"]*.45)); alto=su((0,0,colz-.10)); T=Matrix.Translation(A)@Rl@Matrix.Translation(-A)
    if bimbo:
        _ell(bm,T,(0,0,H["anca"]+.02),(.15,.175,.15)); _ell(bm,T,(0,0,H["anca"]+.16),(.125,.15,.15)); _ell(bm,T,(0,0,colz-.10),(.105,.14,.11))
        _ell(bm,T,(-.10,0,colz-.005),(.085,.115,.07)); bmesh.ops.create_cone(bm,cap_ends=True,segments=28,radius1=.205,radius2=.14,depth=.24,matrix=T@Matrix.Translation((0,0,H["anca"]-.03))@Matrix.Diagonal((.86,1,1,1)))
    else:
        _ell(bm,T,(0,0,H["anca"]+.05),(.135,.18,.16)); _ell(bm,T,(0,0,H["anca"]+.25),(.13,.185,.2)); _ell(bm,T,(.01,0,colz-.13),(.135,.21,.14)); _ell(bm,T,(-.01,0,colz-.02),(.085,.11,.06))
        bmesh.ops.create_cone(bm,cap_ends=True,segments=28,radius1=.235,radius2=.17,depth=.46,matrix=T@Matrix.Translation((-.015,0,H["anca"]-.1))@Matrix.Diagonal((.8,1,1,1)))
    ra=(.062,.05,.052) if bimbo else (.078,.062,.055)
    for p,g,m in zip(sp,go,ma): _capsula(bm,p,g,ra[0],ra[1]); _capsula(bm,g,g+(m-g)*.93,ra[1],ra[2])
    pz.append(_fine(nome+"_giacca",bm,M["giacca"],vox,6))
    # pelle: mani, collo, testa
    bm=nw()
    hk=.72 if bimbo else 1.
    for s,m,d in zip((1,-1),ma,dm):
        q=d.to_track_quat("X","Z").to_matrix().to_4x4(); F=Matrix.Translation(m)@q
        _ell(bm,F,(.045*hk,0,0),(.055*hk,.043*hk,.02*hk))
        for j in range(4):
            y=(-.03+j*.02)*hk; ap=(j-1.5)*.10*dita; L=(.075,.085,.08,.062)[j]*hk
            _capsula(bm,F@V((.08*hk,y,0)),F@V((.08*hk+L,y+ap*.5*hk,-.012*hk)),.0115*hk,.0095*hk,8)
        _capsula(bm,F@V((.02*hk,-s*.035*hk,0)),F@V((.075*hk,-s*(.06+.02*dita)*hk,.0)),.0135*hk,.011*hk,8)
    pz.append(_fine(nome+"_mani",bm,M["pelle"],.0055 if bimbo else .007,3))
    ts=H["ts"]; col0=su((0,0,colz-.05)); C=su((.012,0,colz+H["col"]+ts*.8))
    Tt=Matrix.Translation(C)@Rl@Matrix.Rotation(R(testa[0]),4,"Z")@Matrix.Rotation(R(testa[1]),4,"Y")@Matrix.Rotation(R(testa[2]),4,"X")@Matrix.Diagonal((ts,ts,ts,1))
    bm=nw(); _capsula(bm,col0,C-V((0,0,ts*.4)),.05*k,.047*k); 
    E=lambda c,r:_ell(bm,Tt,c,r)
    if bimbo: E((-.05,0,.12),(.98,.9,.98)); E((.22,0,-.42),(.62,.62,.5)); E((.30,.34,-.34),(.42,.40,.40)); E((.30,-.34,-.34),(.42,.40,.40)); E((.38,0,-.45),(.46,.42,.36)); E((.90,0,-.2),(.12,.12,.10)); E((.5,0,-.74),(.28,.24,.17))
    else: E((-.06,0,.15),(.98,.82,1.0)); E((.2,0,-.5),(.62,.6,.55)); E((.44,.3,-.32),(.32,.28,.28)); E((.44,-.3,-.32),(.32,.28,.28)); E((.86,0,-.05),(.12,.09,.26)); E((.95,0,-.24),(.14,.13,.10)); E((.5,0,-.93),(.3,.32,.18)); E((.66,0,.24),(.22,.55,.1))
    for s in(1,-1):
        q=(.70,.36,-.02,.175) if bimbo else (.74,.31,.06,.125); E((q[0]-.055,s*q[1],q[2]+q[3]*.62),(q[3]*1.1,q[3]*1.22,q[3]*.72)); E((q[0]-.07,s*q[1],q[2]-q[3]*.72),(q[3]*1.05,q[3]*1.2,q[3]*.6))
    for s in(1,-1): E((-.05,s*(.88 if bimbo else .82),-.1),(.16,.09,.24)); None
    te=_fine(nome+"_testa",bm,M["pelle"],.0052,4); pz.append(te)
    # occhi, sopracciglia, bocca
    aper={"neutro":1.,"stupore":1.25,"sereno":.9,"pianto":.85,"urlo":1.2,"sorriso":.92}[espr]
    bm=nw(); bi=nw(); bp=nw(); bl=nw(); bb=nw(); br_=nw()
    ez=-.02 if bimbo else .06; ey=.36 if bimbo else .31; er=.175 if bimbo else .125; ex=.70 if bimbo else .74
    for s in(1,-1):
        c=V((ex,s*ey,ez)); _ell(bm,Tt,c,(er,er,er*aper)); n=V((1,s*.10,0)).normalized()
        _ell(bi,Tt,c+n*er*.62,(er*.46,er*.6,er*.6)); _ell(bp,Tt,c+n*er*.83,(er*.29,er*.33,er*.33)); _ell(bl,Tt,c+n*er*1.03+V((0,s*-.02+.035,.05)),(.02,.026,.026))
        inn=.13 if espr in("pianto","stupore","urlo") else 0.; bz=ez+er*1.55+(.07 if espr in("stupore","urlo") else 0)
        _capsula(bb,Tt@V((ex+.19,s*(ey-.17),bz+inn)),Tt@V((ex+.13,s*(ey+.17),bz-.02)),.030*ts*(1 if bimbo else 1.5),.02*ts*(1 if bimbo else 1.4),8)
    bz_=-.63 if bimbo else -.60; bx=.80
    if espr=="urlo": _ell(br_,Tt,(bx,0,bz_-.06),(.10,.17,.2))
    elif espr=="stupore": _ell(br_,Tt,(bx+.0,0,bz_-.02),(.06,.075,.07))
    elif espr=="pianto": _ell(br_,Tt,(bx+.0,0,bz_-.03),(.09,.17,.08))
    elif espr=="sorriso":
        for j in range(12):
            f=lambda t:Tt@V((bx+.045-.10*t*t,.25*t,bz_-.03+.09*t*t)); _capsula(br_,f(-1+j/6),f(-1+(j+1)/6),.017*ts*1.3,.017*ts*1.3,8)
    else: _ell(br_,Tt,(bx+.02,0,bz_),(.06,.17,.018))
    if lacrime:
        bt=nw()
        for s in(1,-1):
            pt=[Tt@V((x,s*(ey+dy),z)) for z,x,dy in(((-.12,.84,.0),(-.22,.835,.02),(-.34,.82,.03),(-.46,.79,.03)) if bimbo else ((-.06,.80,.0),(-.18,.77,.02),(-.32,.765,.03),(-.44,.73,.03)))]
            for q0,q1 in zip(pt,pt[1:]): _capsula(bt,q0,q1,.022*ts,.022*ts,10)
            _ell(bt,Matrix.Translation(pt[-1]),(0,0,0),(.045*ts,.045*ts,.06*ts))
        pz.append(_fine(nome+"_lacrime",bt,M["lacrima"],.0025,2))
    pz+= [_fine(nome+"_occhi",bm,M["occhi"]),_fine(nome+"_iride",bi,M["iride"]),_fine(nome+"_pupilla",bp,M["nero"]),_fine(nome+"_lampo",bl,M["lampo"]),_fine(nome+"_ciglia",bb,M["capelli"]),_fine(nome+"_bocca",br_,M["bocca"])]
    # capelli a ciocche
    bm=nw(); rnd=random.Random(5 if bimbo else 9)
    E=lambda c,r:_ell(bm,Tt,c,r); E((-.17,0,.27),(.97 if bimbo else 1.01,.93 if bimbo else .89,.95 if bimbo else .99)); E((-.4,0,-.12),(.66,.82 if bimbo else .74,.7))
    for i in range(110 if bimbo else 90):
        an=rnd.uniform(-math.pi,math.pi); el=rnd.uniform(-.25 if abs(an)>1.6 else .5,1.45); d=V((math.cos(an)*math.cos(el),math.sin(an)*math.cos(el)*.93,math.sin(el))); p=V((-.12,0,.2))+d*.95
        flu=V((.45*math.cos(an)+.15,.45*math.sin(an),-.35 if el<1 else -.05))+V([rnd.uniform(-.2,.2) for _ in range(3)]); L=rnd.uniform(.26,.42) if bimbo else rnd.uniform(.16,.28)
        _capsula(bm,Tt@p,Tt@(p+flu.normalized()*L),.105*ts,.03*ts,8)
    pz.append(_fine(nome+"_capelli",bm,M["capelli"],.0065,2))
    if not bimbo:   # barba corta
        bm=nw(); E=lambda c,r:_ell(bm,Tt,c,r); E((.20,0,-.60),(.64,.63,.50)); E((.47,0,-.95),(.32,.35,.20)); [E((.10,s*.62,-.30),(.26,.17,.32)) for s in(1,-1)]
        pz.append(_fine(nome+"_barba",bm,M["capelli"],.006,3))
    if bimbo and "zaino" in M:
        bm=nw(); F=T@Matrix.Translation((-.19,0,H["anca"]+.17)); _ell(bm,F,(0,0,0),(.09,.13,.17)); _ell(bm,F,(-.06,0,-.05),(.05,.095,.08))
        for s in(1,-1): _capsula(bm,F@V((.05,s*.085,.14)),F@V((.2,s*.095,.13)),.017,.017,8); _capsula(bm,F@V((.2,s*.095,.13)),F@V((.31,s*.09,-.03)),.017,.017,8); _capsula(bm,F@V((.31,s*.09,-.03)),F@V((.05,s*.12,-.12)),.015,.015,8)
        pz.append(_fine(nome+"_zaino",bm,M["zaino"],.009,3))
    if sciarpa or not bimbo:
        bm=nw(); k=.78 if bimbo else 1.
        for i in range(16):
            a0,a1=i/16*math.tau,(i+1)/16*math.tau; f=lambda a:su((.0+.088*k*math.cos(a),.098*k*math.sin(a),colz+.012+.02*math.cos(a+2)))
            _capsula(bm,f(a0),f(a1),.034*k,.034*k,10)
        _capsula(bm,su((.10*k,.05,colz-.01)),su((.165*(1.1 if bimbo else 1),.06,colz-.30)),.034,.04,10); pz.append(_fine(nome+"_sciarpa",bm,M["sciarpa"],.011,3))
    for o in pz: o.parent=G
    G.scale=(sc,)*3; G.rotation_euler=(R(roll),0,R(yaw)); G.location=(loc[0],loc[1],loc[2]-giu*sc+aria); return G
