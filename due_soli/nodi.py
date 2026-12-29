"""Mini-linguaggio per scrivere shader a nodi come formule + materiali della scena."""
import bpy, math
TEX="/home/user/video-narrativo-3d-con-blender/due_soli/tex/"
def lin(h): h=h.lstrip('#'); return tuple((int(h[i:i+2],16)/255)**2.2 for i in (0,2,4))
class S:
    def __init__(s,nt,k): s.nt=nt; s.k=k
    def _m(s,op,*a,clamp=False):
        n=s.nt.nodes.new("ShaderNodeMath"); n.operation=op; n.use_clamp=clamp
        for i,v in enumerate((s,)+a): metti(s.nt,v,n.inputs[i])
        return S(s.nt,n.outputs[0])
    def __add__(s,o): return s._m("ADD",o)
    __radd__=__add__
    def __mul__(s,o): return s._m("MULTIPLY",o)
    __rmul__=__mul__
    def __sub__(s,o): return s._m("SUBTRACT",o)
    def __rsub__(s,o): return (s*-1.)+o
    def __truediv__(s,o): return s._m("DIVIDE",o)
    def __rtruediv__(s,o): return s._m("POWER",-1.)*o
    def __neg__(s): return s*-1.
    def min(s,o): return s._m("MINIMUM",o)
    def max(s,o): return s._m("MAXIMUM",o)
    def lt(s,o): return s._m("LESS_THAN",o)
    def gt(s,o): return s._m("GREATER_THAN",o)
    def pow(s,o): return s._m("POWER",o)
    def abs(s): return s._m("ABSOLUTE")
    def sign(s): return s._m("SIGN")
    def fract(s): return s._m("FRACT")
    def floor(s): return s._m("FLOOR")
    def exp(s): return s._m("EXPONENT")
    def sin(s): return s._m("SINE")
    def sat(s): return s._m("ADD",0.,clamp=True)
    def smooth(s,a,b):
        n=s.nt.nodes.new("ShaderNodeMapRange"); n.interpolation_type="SMOOTHSTEP"; metti(s.nt,s,n.inputs[0]); n.inputs[1].default_value=a; n.inputs[2].default_value=b
        return S(s.nt,n.outputs[0])
def metti(nt,v,inp):
    if isinstance(v,S): nt.links.new(v.k,inp)
    elif isinstance(v,tuple): inp.default_value=v if len(v)==len(inp.default_value) else (*v,1)
    else: inp.default_value=v
class B:
    """costruttore di materiale"""
    def __init__(s,nome):
        s.m=bpy.data.materials.new(nome); s.m.use_nodes=True; s.nt=s.m.node_tree; s.nt.nodes.clear()
    def n(s,t,**k):
        n=s.nt.nodes.new("ShaderNode"+t)
        for a,b in k.items(): setattr(n,a,b)
        return n
    def o(s,n,i=0): return S(s.nt,n.outputs[i])
    def xyz(s,v): n=s.n("SeparateXYZ"); metti(s.nt,v,n.inputs[0]); return [s.o(n,i) for i in range(3)]
    def vec(s,x,y,z):
        n=s.n("CombineXYZ"); [metti(s.nt,v,n.inputs[i]) for i,v in enumerate((x,y,z))]; return s.o(n)
    def coord(s,k="Object"): return s.o(s.n("TexCoord"),k)
    def pos(s): return s.o(s.n("NewGeometry"),"Position")
    def mix(s,f,a,b,modo="MIX"):
        n=s.n("Mix",data_type="RGBA",blend_type=modo); metti(s.nt,f,n.inputs[0]); metti(s.nt,a,n.inputs[6]); metti(s.nt,b,n.inputs[7]); return s.o(n,2)
    def noise(s,v,scala,det=4,rough=.5):
        n=s.n("TexNoise"); metti(s.nt,v,n.inputs["Vector"]); n.inputs["Scale"].default_value=scala; n.inputs["Detail"].default_value=det; n.inputs["Roughness"].default_value=rough; return s.o(n,0)
    def img(s,nome,v,scala,srgb=True,box=False):
        n=s.n("TexImage"); n.image=bpy.data.images.load(TEX+nome+".jpg",check_existing=True)
        n.image.colorspace_settings.name="sRGB" if srgb else "Non-Color"
        if box: n.projection="BOX"; n.projection_blend=.3
        mp=s.n("Mapping"); metti(s.nt,v,mp.inputs[0]); mp.inputs["Scale"].default_value=(scala,)*3; s.nt.links.new(mp.outputs[0],n.inputs[0]); return s.o(n)
    def bump(s,h,forza=.3,dist=.02):
        n=s.n("Bump"); n.inputs["Strength"].default_value=forza; n.inputs["Distance"].default_value=dist; metti(s.nt,h,n.inputs["Height"]); return s.o(n)
    def bsdf(s,col,rough=.6,nor=None,sss=0,metal=0,coat=0,spec=.5,emis=None,ef=0,alpha=None,sheen=0):
        n=s.n("BsdfPrincipled"); I=n.inputs; metti(s.nt,col,I["Base Color"]); metti(s.nt,rough,I["Roughness"]); I["Metallic"].default_value=metal; I["Specular IOR Level"].default_value=spec
        if nor: metti(s.nt,nor,I["Normal"])
        if sss: I["Subsurface Weight"].default_value=sss; I["Subsurface Radius"].default_value=(.02,.008,.004); I["Subsurface Scale"].default_value=1.
        if coat: I["Coat Weight"].default_value=coat; I["Coat Roughness"].default_value=.12
        if sheen: I["Sheen Weight"].default_value=sheen
        if emis is not None: metti(s.nt,emis,I["Emission Color"]); metti(s.nt,ef,I["Emission Strength"])
        if alpha is not None: metti(s.nt,alpha,I["Alpha"])
        return s.o(n)
    def emit(s,c,f=1.): n=s.n("Emission"); metti(s.nt,c,n.inputs[0]); metti(s.nt,f,n.inputs[1]); return s.o(n)
    def mixsh(s,f,a,b): n=s.n("MixShader"); metti(s.nt,f,n.inputs[0]); metti(s.nt,a,n.inputs[1]); metti(s.nt,b,n.inputs[2]); return s.o(n)
    def fine(s,sh,nebbia=True):
        if nebbia:
            g=s.n("Group"); g.node_tree=bpy.data.node_groups["Nebbia"]; metti(s.nt,sh,g.inputs[0]); sh=s.o(g)
        o=s.n("OutputMaterial"); metti(s.nt,sh,o.inputs[0]); return s.m
AMB={}
def ambiente(nebbia,alone,dens,soli,cielo_alto,forza=1.):
    """nebbia aerea analitica (colore che si accende verso i due soli) + cielo coerente"""
    AMB.update(neb=nebbia,alone=alone,dens=dens,soli=soli)
    def colore(b,dirv):   # dirv: direzione di vista normalizzata
        x,y,z=b.xyz(dirv); g=None
        for d in soli:
            k=(x*d[0]+y*d[1]+z*d[2]).max(0.); q=k.pow(14.)*.35+k.pow(160.)*.8
            g=q if g is None else g+q
        return b.mix(g.sat(),nebbia,alone),z
    if "Nebbia" in bpy.data.node_groups: bpy.data.node_groups.remove(bpy.data.node_groups["Nebbia"])
    gt=bpy.data.node_groups.new("Nebbia","ShaderNodeTree")
    gt.interface.new_socket("Sh",in_out="INPUT",socket_type="NodeSocketShader"); gt.interface.new_socket("Sh",in_out="OUTPUT",socket_type="NodeSocketShader")
    b=B.__new__(B); b.nt=gt
    gi=gt.nodes.new("NodeGroupInput"); go=gt.nodes.new("NodeGroupOutput")
    geo=b.n("NewGeometry"); inc=S(gt,geo.outputs["Incoming"]); m=b.n("VectorMath",operation="SCALE"); metti(gt,inc,m.inputs[0]); m.inputs["Scale"].default_value=-1
    c,_=colore(b,b.o(m)); d=b.o(b.n("CameraData"),"View Distance")
    f=(1.-(d*-dens).exp())*b.o(b.n("LightPath"),"Is Camera Ray")
    gt.links.new(b.mixsh(f,S(gt,gi.outputs[0]),b.emit(c,forza)).k,go.inputs[0])
    w=bpy.data.worlds.new("W"); bpy.context.scene.world=w; w.use_nodes=True; w.node_tree.nodes.clear()
    b=B.__new__(B); b.nt=w.node_tree; v=b.coord("Generated"); c,z=colore(b,v)
    nuv=b.noise(b.vec(*(lambda p:(p[0]/(p[2].max(0.)+.12),p[1]/(p[2].max(0.)+.12),0.))(b.xyz(v))),1.1,7,.6).smooth(.42,.75)
    c=b.mix(z.smooth(.0,.55),c,b.mix(nuv*.55,cielo_alto,nebbia))
    bg=b.n("Background"); metti(b.nt,c,bg.inputs[0]); metti(b.nt,(2.1-b.o(b.n("LightPath"),"Is Camera Ray")*1.1)*forza,bg.inputs[1]); ow=b.n("OutputWorld"); b.nt.links.new(bg.outputs[0],ow.inputs[0])
# ------------------------------------------------------------- INTERIOR MAPPING
def mat_interni(accese=.85,forza=1.15):
    """Finestra piatta: per ogni pixel si interseca il raggio di vista con una stanza virtuale 3.0x2.85x3.4 m (nessuna geometria)."""
    b=B("interni"); px,py,pz=b.xyz(b.coord("Object"))
    vt=b.n("VectorTransform",vector_type="VECTOR",convert_from="WORLD",convert_to="OBJECT"); metti(b.nt,b.o(b.n("NewGeometry"),"Incoming"),vt.inputs[0])
    ix,iy,iz=b.xyz(b.o(vt)); dx,dy,dz=-ix,(-iy).max(1e-3),-iz
    r=b.o(b.n("ObjectInfo"),"Random"); r2=(r*17.31).fract(); r3=(r*71.7).fract(); r4=(r*143.3).fract()
    X=1.5;Z0=-1.35;Z1=1.5;D=3.4
    sx=dx.sign(); tx=(sx*X-px)/(dx+sx*1e-4)
    su=dz.gt(0.); sz=su*2.-1.; tz=((su*(Z1-Z0)+Z0)-pz)/(dz+sz*1e-4); ty=D/dy
    t=tx.min(tz).min(ty); hx,hy,hz=px+dx*t,dy*t,pz+dz*t
    fondo=ty.lt(tx.min(tz)); lato=tx.lt(tz)*(1.-fondo)
    ramp=b.n("ValToRGB"); cr=ramp.color_ramp; cr.interpolation="CONSTANT"; cols=["#B98550","#8C8A5E","#C9A56E","#94452F","#7A6A62","#B8703C"]
    while len(cr.elements)<len(cols): cr.elements.new(.5)
    for i,c in enumerate(cols): cr.elements[i].position=i/len(cols); cr.elements[i].color=(*lin(c),1)
    metti(b.nt,r2,ramp.inputs[0]); muro=b.o(ramp); muro=b.mix(((hx+hy)*9.).sin().gt(.55)*.18*r3.gt(.4),muro,(0.9,.8,.6))
    assi=b.mix(((hx*5.).fract().lt(.06)).max((hy*1.3+(hx*5.).floor()*.37).fract().lt(.02)),lin("#8A5A34"),lin("#4A2D18"))
    pav=b.mix(((hx).abs().lt(.8))*((hy-1.6).abs().lt(.75))*r4.gt(.35),assi,lin("#8E2F2A"))
    c=b.mix(su,pav,(.75,.7,.62)); c=b.mix(lato+fondo,c,muro)
    # quadro e porta sulla parete di fondo, libreria sul lato
    q=fondo*((hx-(r3-.5)*1.2).abs().lt(.42))*((hz-.35).abs().lt(.3)); qi=fondo*((hx-(r3-.5)*1.2).abs().lt(.36))*((hz-.35).abs().lt(.24))
    c=b.mix(q,c,(.06,.035,.02)); c=b.mix(qi,c,b.mix(r4,(.5,.55,.5),(.7,.35,.15)))
    lib=lato*((hy-2.2).abs().lt(.8))*hz.lt(.75)*r2.gt(.35); libri=b.mix(((hz-Z0)*2.6).fract().lt(.1),b.mix((((hy*16.).floor()*12.98+((hz-Z0)*2.6).floor()*7.1).sin()*437.5).fract(),(.32,.07,.05),(.12,.25,.3)),(.1,.055,.03)); c=b.mix(lib,c,libri)
    # piano dell'arredo a 1.9 m: divano/tavolo, lampada, persona
    ta=1.9/dy; ax,az=px+dx*ta,pz+dz*ta; vis=ta.lt(t)
    ld=((ax-(r4-.5)*1.5)*(ax-(r4-.5)*1.5)+(az-.55)*(az-.55)).pow(.5)
    div=vis*((ax+(r3-.5)*1.1).abs().lt(.75))*az.lt(-.62); piede=vis*((ax-(r4-.5)*1.5).abs().lt(.018))*az.lt(.4)
    lx,lz=(ax-(r4-.5)*1.5).abs(),az-.55; paral=vis*lz.abs().lt(.16)*(lx+lz*.45).lt(.2)
    ox=ax-(r2-.5)*1.3; testa=(ox*ox+(az-.16)*(az-.16)).lt(.017); corpo=(ox*ox*7.+(az+.55)*(az+.55)).lt(.34)
    pers=vis*(testa.max(corpo))*r3.gt(.45)
    c=b.mix(div,c,b.mix(r3,lin("#5A3A2A"),lin("#39505A"))); c=b.mix(piede,c,(.03,.02,.015)); c=b.mix(pers,c,(.035,.022,.018))
    luce=.18+1.25/(1.+ld*ld*1.0+(t-ta).abs()*.35*(t-ta).abs()); fc=b.o(b.n("Value")); fc.k.node.outputs[0].default_value=0
    acc=r.lt(accese); inten=acc*luce*forza+.10
    c=b.mix(1.,c,(1.,.72,.42),"MULTIPLY"); inten=inten*(1.-pers*.75)+paral*acc*7.
    c=b.mix(paral,c,(1.,.72,.38))
    # tende a 12 cm dal vetro
    tc=.12/dy; tx_=px+dx*tc; ap=.2+r4*.45; ten=tx_.abs().gt(ap)*r2.gt(.2); pieghe=(tx_*55.).sin()*.25+.7
    c=b.mix(ten,c,b.mix(r3,(.8,.55,.32),(.75,.68,.55))); inten=inten*(1.-ten)+ten*pieghe*(acc*.55*forza+.02)
    gl=b.n("BsdfGlossy"); gl.inputs["Roughness"].default_value=.04; fr=b.n("Fresnel"); fr.inputs[0].default_value=1.5
    return b.fine(b.mixsh((b.o(fr)*1.4).min(.9),b.emit(c,inten),b.o(gl)))
# ------------------------------------------------------------- TEXTURE SPLATTING
def miscela(b,strati,h_blend=.25):
    """strati: [(peso, colore, altezza, rough)] -> miscela pesata sull'altezza (height-blend splatting)"""
    q=[(w+ (h-.5)*.6)*w.gt(.004) for w,_,h,_ in strati]; mx=q[0]
    for x in q[1:]: mx=mx.max(x)
    p=[(x-mx+h_blend).max(0.) for x in q]; tot=p[0]
    for x in p[1:]: tot=tot+x
    acc=p[0]; col,ro,al=strati[0][1],strati[0][3],strati[0][2]
    for x,(w,c,h,r) in zip(p[1:],strati[1:]):
        acc=acc+x; f=x/(acc+1e-5); col=b.mix(f,col,c); ro=ro*(1.-f)+r*f; al=al*(1.-f)+h*f
    return col,ro,al
def strato(b,nome,v,sc,peso,box=False,tinta=None):
    c=b.img(nome+"_diff",v,sc,True,box)
    if tinta: c=b.mix(1.,c,tinta,"MULTIPLY")
    return (peso,c,b.img(nome+"_disp",v,sc,False,box),b.img(nome+"_rough",v,sc,False,box))
def mat_monti():
    b=B("monti"); v=b.pos(); a=b.n("Attribute",attribute_name="splat"); r,g,bl=(lambda n:(b.nt.links.new(a.outputs["Color"],n.inputs[0]),[b.o(n,i) for i in range(3)])[1])(b.n("SeparateColor")); neve=b.o(a,"Alpha")
    st=[strato(b,"leafy_grass",v,.11,r,True,(.9,.95,.7)),strato(b,"brown_mud_leaves_01",v,.09,g,True),strato(b,"aerial_rocks_02",v,.035,bl,True,(1.3,1.25,1.2)),strato(b,"snow_02",v,.05,neve,True)]
    c,ro,h=miscela(b,st); return b.fine(b.bsdf(c,ro,b.bump(h,.8,1.2),spec=.2))
def mat_strada(bagnato=1.):
    b=B("strada"); v=b.pos(); x,y,z=b.xyz(v); n1=b.noise(v,.55,5); n2=b.noise(v,.23,4); bordo=(x.abs()).smooth(2.5,3.5)
    st=[strato(b,"asphalt_02",v,.33,(1.-n1.smooth(.5,.68)*.8)),strato(b,"gravel_floor_02",v,.5,n1.smooth(.52,.72)*.75),strato(b,"brown_mud_leaves_01",v,.42,(bordo*b.noise(v,.9,4).smooth(.35,.6)).max(n2.smooth(.68,.75)*.5))]
    c,ro,h=miscela(b,st,.2)
    zebra=(y.abs().lt(1.6))*((x/1.0+.25).fract().lt(.5))*x.abs().lt(3.3); usura=b.noise(v,7.,6,.7).smooth(.33,.5)
    tratt=x.abs().lt(.07)*((y/4.).fract().lt(.5))*y.abs().gt(3.)
    seg=zebra.max(tratt)*usura; c=b.mix(seg*.85,c,(.75,.73,.68))
    poz=(b.noise(v,.42,3)+(h-.5)*-.12).smooth(.5,.57)*bagnato; umido=.55*bagnato
    c=b.mix(poz*.75+umido*.35,c,b.mix(1.,c,(.25,.25,.28),"MULTIPLY")); ro=(ro*(1.-umido*.55))*(1.-poz)+poz*.03
    return b.fine(b.bsdf(c,ro,b.bump(h*(1.-poz),.55,.03),spec=.6))
def mat_foto(nome,tex,sc,tinta=None,box=True,rand=None,bagnato=0.,forza=.5,coord="Object"):
    b=B(nome); v=b.coord(coord) if coord!="pos" else b.pos(); _,c,h,ro=strato(b,tex,v,sc,1.,box)
    if rand:
        rp=b.n("ValToRGB"); cr=rp.color_ramp; cr.interpolation="CONSTANT"
        while len(cr.elements)<len(rand): cr.elements.new(.5)
        for i,k in enumerate(rand): cr.elements[i].position=i/len(rand); cr.elements[i].color=(*lin(k),1)
        metti(b.nt,b.o(b.n("ObjectInfo"),"Random"),rp.inputs[0]); c=b.mix(.85,c,b.mix(1.,b.o(rp),b.mix(.5,(1.,1.,1.),c),"MULTIPLY"))
        p=b.pos(); col=b.noise(b.vec(*(lambda q:(q[0]*2.,q[1]*2.,q[2]*.25))(b.xyz(p))),1.2,5).smooth(.45,.8); c=b.mix(col*.45,c,b.mix(1.,c,(.35,.3,.27),"MULTIPLY"))
    elif tinta: c=b.mix(1.,c,tinta,"MULTIPLY")
    if bagnato: ro=ro*(1.-bagnato)
    return b.fine(b.bsdf(c,ro,b.bump(h,forza,.02)))
def mat_pieno(nome,col,rough=.6,rand=None,**k):
    b=B(nome); c=lin(col) if isinstance(col,str) else col
    if rand:
        rp=b.n("ValToRGB"); cr=rp.color_ramp; cr.interpolation="CONSTANT"
        while len(cr.elements)<len(rand): cr.elements.new(.5)
        for i,q in enumerate(rand): cr.elements[i].position=i/len(rand); cr.elements[i].color=(*lin(q),1)
        metti(b.nt,b.o(b.n("ObjectInfo"),"Random"),rp.inputs[0]); c=b.o(rp)
    return b.fine(b.bsdf(c,rough,**k))
def mat_stoffa(nome,col,trama=260,rough=.8,pieghe=.5,**k):
    b=B(nome); v=b.pos(); h=b.noise(v,14.,3)*1.+b.noise(v,trama,2)*.08; sp=b.noise(v,9.,3); c=b.mix(sp.smooth(.3,.8)*.35,lin(col),b.mix(1.,lin(col),(.45,.42,.45),"MULTIPLY"))
    return b.fine(b.bsdf(c,rough,b.bump(h,pieghe,.03),**k))
def mat_luce(nome,col,f): b=B(nome); return b.fine(b.emit(lin(col),f),False)
