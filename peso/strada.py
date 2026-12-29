from kit import *
import scena as S
CX,CY=-4.7,1.25; RAG=[]
def chioma(m,x,y,seme):
    r=random.Random(seme); bm=bmesh.new(); C0=V((x,y,4.35)); cap(bm,[V((x,y,0)),V((x+.04,y,1.6)),V((x,y,3.0))],[.13,.10,.085]); fg=bpy.data.meshes["foglia"]
    P=[]
    for i in range(15):
        d=V((r.gauss(0,1),r.gauss(0,1),r.uniform(-.3,1.2))).normalized(); q=C0+V((d.x*1.25,d.y*1.25,d.z*1.1)); cap(bm,[V((x,y,2.7)),(V((x,y,3.2))+q)/2+V((0,0,.1)),q],[.06,.035,.012]); P.append(q)
    metti_ogg(ogg("tr",bm,[m["tronco"]],True),Matrix())
    for _ in range(1500):
        d=V([r.gauss(0,1) for _ in range(3)]).normalized()*r.uniform(.45,1.)**.6; q=C0+V((d.x*1.7,d.y*1.7,d.z*1.35)); metti_ogg(fg,Matrix.LocRotScale(q,Euler([r.uniform(0,6.28) for _ in range(3)]),V((1,1,1))*r.uniform(.8,1.5)))
def costruisci():
    prep(); nebbia_giorno(); m=S.materiali(); m.update(comuni()); m["scarpa"]=mat_pieno("scarpa","#2A211C",.4,coat=.3)
    m["muro"]=mat_foto("muro2","plastered_wall_04",.42,rand=["#EFA95A","#E07B5E","#F3D39A","#E9C9A0","#D8694C","#F2DDB8","#9FC0B0"],forza=.35)
    m["legno"]=mat_pieno("legno2","#4A3222",.5,rand=["#2F7A5A","#2E6E8E","#B23A2E","#3F7F5E","#D9A441"])
    b=B("lastre"); v=b.pos(); x,y,z=b.xyz(v); 
    j=(((x*1.0+.4).fract()-.5).abs().gt(.488)).max(((y*.8).fract()-.5).abs().gt(.49)); n=b.noise(v,3.,5)
    cx,cy=CX,CY; rag=b.n('Value'); RAG.append(rag); dx,dy=x-cx,y-cy; rr=(dx*dx+dy*dy).pow(.5)
    vo=b.n("TexVoronoi",feature="DISTANCE_TO_EDGE"); metti(b.nt,b.vec(x+n*.12,y+n*.1,0.),vo.inputs["Vector"]); vo.inputs["Scale"].default_value=3.4
    cre=b.o(vo).lt(.018+0.)*(rr+n*.9).lt(b.o(rag))
    col=b.mix(n,lin("#D9C3A2"),lin("#BFA684")); col=b.mix(j.max(cre),col,lin("#2B211A")); m["marcia"]=b.fine(b.bsdf(col,.8,b.bump(n*.3-j.max(cre)*1.,.5,.02)))
    m["foglia"]=mat_pieno("fog","#6DA52C",.5,rand=["#6DA52C","#8CC63A","#4E8A24","#A6CF45","#5D9A2E"])
    bm=bmesh.new(); vs=[bm.verts.new(p) for p in((0,0,0),(.075,.1,.012),(0,.21,0),(-.075,.1,.012))]; bm.faces.new(vs); ogg("foglia",bm,[m["foglia"]])
    vecchi=S.moduli
    def mod2(mm):
        o=vecchi(mm)
        for k,me in o.items():
            if k.startswith('vetrina'):
                bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.material_index==3],context='FACES'); bm.to_mesh(me); bm.free()
        return o
    S.moduli=mod2; S.citta(m,4); S.moduli=vecchi
    chioma(m,-3.55,9.,2); chioma(m,-3.6,17,5); chioma(m,3.95,11,7); chioma(m,3.95,22,3); S.foglie_aria(m,70,3,((-6,-2.5),(3.2,10),(1.6,4.5)))
    # insegna e tenda a righe
    b=B("righe"); x,y,z=b.xyz(b.pos()); te=b.fine(b.bsdf(b.mix((y*2.2).fract().gt(.5),lin("#E9E2D2"),lin("#1F8F6A")),.8)); bm=bmesh.new()
    scat(bm,(0,0,0),(1.0,4.6,.03),0,Matrix.Translation((-5.55,6.4,2.55))@Matrix.Rotation(R(20),4,"Y"))
    for i in range(20): bmesh.ops.create_cone(bm,cap_ends=True,segments=14,radius1=.115,radius2=.115,depth=.02,matrix=Matrix.Translation((-5.08,4.22+i*.23,2.37))@Matrix.Rotation(R(90),4,"Y"))
    metti_ogg(ogg("tenda",bm,[te]),Matrix())
    t=bpy.data.curves.new("ins","FONT"); t.body="GELATERIA"; t.size=.42; t.extrude=.02; t.align_x="CENTER"; o=bpy.data.objects.new("ins",t); bpy.context.scene.collection.objects.link(o); o.matrix_world=Matrix.Translation((-5.9,6.4,2.95))@Matrix(((0,0,1,0),(1,0,0,0),(0,1,0,0),(0,0,0,1))); t.materials.append(m["bianco"])
    # cono gigante d'insegna
    luce("SUN",(4.2,-4.6,10.5),(0,0,0),"#FFD9A0",6.5,angle=R(.8))
    return m
def cratere(m,forza=1.):
    r=random.Random(4); cx,cy,z0=-4.7,1.25,.145; bm=bmesh.new(); bmesh.ops.create_circle(bm,cap_ends=True,segments=40,radius=.50,matrix=Matrix.Translation((cx,cy,z0+.004))); metti_ogg(ogg("buco",bm,[mat_pieno("terra","#2A1C12",.95)]),Matrix())
    for giro,(r0,r1,n,inc) in enumerate(((.30,.62,11,24),(.60,.98,15,-9))):
        for i in range(n):
            a0,a1=[(i+k+r.uniform(-.12,.12))/n*math.tau for k in(.04,.93)]; am=(a0+a1)/2; bm=bmesh.new(); pr=[(r0*r.uniform(.8,1.1),a0),(r1*r.uniform(.9,1.15),a0),(r1*r.uniform(1.,1.2),am),(r1*r.uniform(.9,1.15),a1),(r0*r.uniform(.8,1.1),a1)]
            c=V((math.cos(am),math.sin(am),0))*(r0+r1)/2; vs=[bm.verts.new(V((q*math.cos(a),q*math.sin(a),0))-c) for q,a in pr]; f=bm.faces.new(vs); e=bmesh.ops.extrude_face_region(bm,geom=[f]); bmesh.ops.translate(bm,verts=[x for x in e["geom"] if isinstance(x,bmesh.types.BMVert)],vec=(0,0,.07)); bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
            asse=V((-math.sin(am),math.cos(am),0)); Mx=Matrix.Translation(V((cx,cy,z0+(-.10 if giro==0 else .0)*forza))+c)@Matrix.Rotation(R(inc*r.uniform(.6,1.3))*-forza*-1,4,asse); smussa(metti_ogg(ogg("lastra",bm,[m["marcia"]]),Mx),.012)
    pt=mat_pieno("sasso","#C9B08C",.85)
    for i in range(55):
        a=r.uniform(0,6.28); q=r.uniform(.4,1.5); bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=1,radius=r.uniform(.012,.045)); [setattr(v,"co",v.co*r.uniform(.7,1.3)) for v in bm.verts]; metti_ogg(ogg("s",bm,[pt]),Matrix.Translation((cx+q*math.cos(a),cy+q*math.sin(a),z0+(r.uniform(.0,.75) if i<32 else .03))))
def auto(m,x,y,col):
    c=mat_pieno("auto"+col,col,.25,coat=1.); bm=bmesh.new(); 
    scat(bm,(0,0,.62),(1.2,2.7,.42)); scat(bm,(0,.15,1.05),(.98,1.35,.55)); scat(bm,(0,-1.25,.66),(1.0,.5,.36)); scat(bm,(0,1.3,.64),(1.0,.4,.36))
    G=S._fine("auto",bm,c,.04,22); bm=bmesh.new(); scat(bm,(0,.15,1.10),(1.005,.95,.27)); scat(bm,(0,.15,1.10),(.76,1.40,.27)); v=smussa(metti_ogg(ogg("vetri",bm,[m["nero"]]),Matrix()),.04,3); bm=bmesh.new()
    for s in(1,-1):
        for yy in(-1.02,1.02): bmesh.ops.create_cone(bm,cap_ends=True,segments=28,radius1=.3,radius2=.3,depth=.2,matrix=Matrix.Translation((s*.62,yy,.3))@Matrix.Rotation(R(90),4,"Y"))
    w=metti_ogg(ogg("ruote",bm,[m["scarpa"]]),Matrix()); bm=bmesh.new(); [S._ell(bm,Matrix(),(s*.40,-1.47,.70),(.11,.06,.11)) for s in(1,-1)]; f=S._fine("fari",bm,m["bianco"],0)
    for o in(G,v,w,f): o.location=(x,y,0)
def gente(m,extra=True):
    f=feltro; K={n:f(n,c) for n,c in dict(rosso="#D8422F",verde="#1F7A4C",blu="#2B4FA0",arancio="#EE7A24",viola="#6B3FA0",crema="#E8D4A8",jeans="#33507F",scuro="#2B2A33",rosa="#F08A7C",petrolio="#1E6E73",grigio="#CFCBC6",castano="#5A3218",neroc="#1C1614",biondo="#E2A63E",lilla="#B48CC8",navy="#1C2B57").items()}
    def grembiule(pz,T,F):
        bm=bmesh.new(); S._ell(bm,Matrix(),(0,-.115,1.06),(.125,.085,.24)); S._ell(bm,Matrix(),(0,-.135,.84),(.165,.115,.24)); S._ell(bm,Matrix(),(0,-.12,.95),(.150,.105,.24)); F("grem",bm,K["crema"],.014,8)
        bm=bmesh.new()
        for s in(1,-1):
            for i in range(20): a,b=[k/20*6.283 for k in(i,i+1)]; cap(bm,[T@V((s*.047+.034*math.cos(q),-.142,.043+.032*math.sin(q))) for q in(a,b)],[.004,.004])
        F("occhiali",bm,m["oro"],0)
    def berretto(pz,T,F):
        bm=bmesh.new(); S._ell(bm,T,(0,.0,.17),(.165,.165,.045)); S._ell(bm,T,(0,.01,.13),(.132,.135,.045)); F("cappello",bm,m["bianco"],.008); bm=bmesh.new(); S._ell(bm,T,(0,-.12,.105),(.10,.08,.012)); F("visiera",bm,m["nero"],0)
    P=lambda x,y,g=0:Matrix.Translation((x,y,.14))@Matrix.Rotation(R(g),4,"Z")
    pupazzo(m,P(-4.72,3.0,-4),K["lilla"],K["scuro"],m["p4"],K["grigio"],.90,gonna=1,mani=((.52,-.28,1.42),(-.36,-.36,1.28)),gomiti=((.42,-.05,1.18),(-.40,-.06,1.12)),stile="chignon",bocca=.09,extra=(grembiule,),testa=(6,8),cr=.03)
    if extra:
        A=[(-5.62,4.6,8,"verde","crema","p1","biondo","corti",.12),(-4.05,5.2,-10,"arancio","jeans","p3","neroc","ricci",.1),(-5.3,7.2,0,"blu","scuro","p2","neroc","corti",.14),(-4.5,8.4,5,"rosso","jeans","p4","castano","caschetto",.1),(-5.6,10.4,0,"viola","scuro","p1","castano","caschetto",.13),(-4.7,12.5,0,"petrolio","crema","p3","neroc","ricci",.1),(-5.3,15,0,"rosa","jeans","p1","biondo","corti",.12)]
        for x,y,g,a,b,p,c,s,q in A: pupazzo(m,P(x,y,g),K[a],K[b],m[p],K[c],1.,passo=q,stile=s,mani=((.3,-.1-q,.88),(-.3,-.1+q,.88)),bocca=.03 if y<6 else 0)
    return K
