"""base di animazione: t in secondi, 24 fps. gli oggetti vengono "cotti" in curve"""
from kit import *
import scena as S, kit, nodi, os, time, talpa as _tp
FPS=24
# --- materiali ancorati all'oggetto (non scivolano quando si muove)
def stoffa_ogg(nome,col,trama=260,rough=.8,pieghe=.5,**k):
    b=B(nome); v=b.coord("Object"); h=b.noise(v,14.,3)*1.+b.noise(v,trama,2)*.08; sp=b.noise(v,9.,3); c=b.mix(sp.smooth(.3,.8)*.35,lin(col),b.mix(1.,lin(col),(.45,.42,.45),"MULTIPLY"))
    return b.fine(b.bsdf(c,rough,b.bump(h,pieghe,.03),**k))
kit.mat_stoffa=stoffa_ogg
def pelli(m):
    for n,c in (("p1","#E3A27E"),("p2","#B97650"),("p3","#7A4A30"),("p4","#F0B99A")):
        b=B(n+"o"); v=b.coord("Object"); m[n]=b.fine(b.bsdf(lin(c),.5,b.bump(b.noise(v,40.,3),.12,.01),sss=.15))
    m["scarpa"]=mat_pieno("scarpa","#2A211C",.4,coat=.3)
# --- funzioni di tempo
def st(t,a,b): x=min(1,max(0,(t-a)/(b-a))); return x*x*(3-2*x)
def lerp(a,b,x): return a+(b-a)*x
def molla(t,t0,f=3.,s=5.): return 0 if t<t0 else 1-math.exp(-s*(t-t0))*math.cos(math.tau*f*(t-t0))
def colpo(t,t0,d=.35): return 0 if t<t0 else math.exp(-(t-t0)/d*3.)
def rumore(t,s=0.): return math.sin(t*2.1+s)*.5+math.sin(t*3.7+s*2.3)*.3+math.sin(t*6.1+s*1.7)*.2
def scossa(t,s=0.): return math.sin(t*61+s)*.6+math.sin(t*97+s*3)*.4
def parla(t,a,b,forza=1.):   # bocca che si muove tra a e b
    if t<a or t>b: return 0.
    return forza*(.25+.75*abs(math.sin((t-a)*math.pi*4.3)))*min(1,(t-a)/.06,(b-t)/.06)
def TRS(l=(0,0,0),r=(0,0,0),s=(1,1,1)): return Matrix.LocRotScale(V(l),Euler([R(q) for q in r]),V(s) if hasattr(s,"__len__") else V((s,s,s)))
# --- registri
OG=[]; CH=[]; VI=[]; VA=[]
def anima(o,fn): OG.append((o,fn)); return o           # fn(t)->Matrix (base)
def chiavi(o,fn): CH.append((o,fn)); return o          # fn(t)->[valori delle shape key 1..n]
def visibile(o,fn): VI.append((o,fn)); return o
def valore(id_,path,fn,idx=0): VA.append((id_,path,idx,fn))
def _curva(id_,path,idx,fr,val,lin_=True):
    if not id_.animation_data: id_.animation_data_create()
    if not id_.animation_data.action: id_.animation_data.action=bpy.data.actions.new("a")
    fc=id_.animation_data.action.fcurve_ensure_for_datablock(id_,path,index=idx); n=len(fr); fc.keyframe_points.add(n); c=np.empty(2*n); c[::2]=fr; c[1::2]=val; fc.keyframe_points.foreach_set("co",c)
    fc.keyframe_points.foreach_set("interpolation",np.full(n,1 if lin_ else 0,dtype=np.int32)); fc.update()
def cuoci(f0,f1):
    fr=list(range(f0-1,f1+2)); tt=[f/FPS for f in fr]
    for o,fn in OG:
        o.rotation_mode="QUATERNION"; L=[];Q=[];Z=[]; p=None
        for t in tt:
            l,q,s=fn(t).decompose()
            if p and p.dot(q)<0: q=-q
            p=q; L.append(l);Q.append(q);Z.append(s)
        for path,A,n in(("location",L,3),("rotation_quaternion",Q,4),("scale",Z,3)):
            A=np.array([tuple(a) for a in A]); 
            for i in range(n): _curva(o,path,i,fr,A[:,i])
    for o,fn in CH:
        A=np.array([fn(t) for t in tt]); kb=o.data.shape_keys
        for i in range(A.shape[1]):
            if i+1<len(kb.key_blocks): kb.key_blocks[i+1].slider_min=-5; kb.key_blocks[i+1].slider_max=5; _curva(kb,f'key_blocks["{kb.key_blocks[i+1].name}"].value',0,fr,A[:,i])
    for o,fn in VI: _curva(o,"hide_render",0,fr,[0. if fn(t) else 1. for t in tt],False)
    for i,p,k,fn in VA: _curva(i,p,k,fr,[fn(t) for t in tt])
def figli(G): return [o for o in G.children]
def attore(crea,n):
    """crea(i)->G per la posa i (0=base): ne ricava un solo pupazzo con n-1 shape key"""
    base=crea(0); P=figli(base)
    for o in P: o.shape_key_add(name="Basis")
    for i in range(1,n):
        g=crea(i)
        for o,q in zip(P,figli(g)):
            k=o.shape_key_add(name=f"k{i}",from_mix=False)
            if len(q.data.vertices)==len(o.data.vertices): a=np.empty(len(q.data.vertices)*3,dtype=np.float32); q.data.vertices.foreach_get("co",a); k.data.foreach_set("co",a)
            else: print("TOPOLOGIA",o.name,i)
        for q in figli(g): bpy.data.objects.remove(q)
        bpy.data.objects.remove(g)
    return base
def pose(G,fn): [chiavi(o,fn) for o in figli(G)]; return G
def gruppo(oggetti,nome="g"):
    G=bpy.data.objects.new(nome,None); bpy.context.scene.collection.objects.link(G)
    for o in oggetti: o.parent=G
    return G
class Nuovi:
    """with Nuovi() as n: ...  -> n.g raccoglie gli oggetti creati"""
    def __enter__(s): s.p=set(bpy.data.objects); return s
    def __exit__(s,*a): s.g=gruppo([o for o in bpy.data.objects if o not in s.p and o.parent is None])
def solidifica():
    """applica i modificatori alle mesh senza shape key"""
    dg=bpy.context.evaluated_depsgraph_get(); fatti={}
    for o in list(bpy.context.scene.objects):
        if o.type!="MESH" or o.data.shape_keys or not o.modifiers: continue
        me=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data=me
def imposta(pct,spp,thr=4,blur=.5):
    S.SOLO_IMPOSTA=True; S.rendi("//x",pct,spp); s=bpy.context.scene; s.render.threads=thr; s.render.fps=FPS
    s.render.use_motion_blur=blur>0; s.render.motion_blur_shutter=blur or .5; s.cycles.adaptive_threshold=.05; s.cycles.adaptive_min_samples=8; s.cycles.use_light_tree=False; s.render.compositor_device="CPU"
    s.cycles.denoising_prefilter="FAST"; s.cycles.denoising_quality="BALANCED"; s.render.image_settings.compression=15
def gira(nome,f0,f1):
    """costruisce e salva la scena; la rende rendi.py"""
    solidifica(); cuoci(f0,f1); imposta(50,16); os.makedirs("/home/user/video-narrativo-3d-con-blender/peso/scene",exist_ok=True); s=bpy.context.scene; s.frame_start=f0; s.frame_end=f1-1
    bpy.ops.file.pack_all() if False else None; bpy.context.preferences.filepaths.save_version=0; bpy.ops.wm.save_as_mainfile(filepath=f"/home/user/video-narrativo-3d-con-blender/peso/scene/{nome}.blend",compress=False); print("SALVATO",nome,flush=True)
# --- soggettiva
class Occhi:
    """camera + mani. pos(t), yaw/pitch/roll(t) in gradi (yaw>0 = sinistra)"""
    def __init__(s,m,pos,ypr,lens=20,dof=2.8,fuoco=lambda t:3.,gel=True,mov=None,gelvis=None):
        s.pos,s.ypr=pos,ypr; c=bpy.data.cameras.new("c"); o=bpy.data.objects.new("cam",c); bpy.context.scene.collection.objects.link(o); bpy.context.scene.camera=o; c.lens=lens; c.sensor_fit="VERTICAL"; c.sensor_height=24; c.clip_end=5000; c.clip_start=.02
        if dof: c.dof.use_dof=True; c.dof.aperture_fstop=dof; valore(c,"dof.focus_distance",fuoco)
        anima(o,lambda t:s.M(t)@Matrix.Rotation(R(90),4,"X")); mn=feltro("manica","#F2B52E",.4); s.G={}
        for lato in(-1,1):
            pr=gel and lato==1
            def crea(i,lato=lato,pr=pr):
                g=bpy.data.objects.new("mano",None); bpy.context.scene.collection.objects.link(g)
                if pr: P=mano(m,g,1,(.155,.60,-.36),(-.35,.45,.75),(.75,-.35,.25),mn,m["p2"],presa=True,gomito=(.26,.10,-.70))
                else:
                    k=(1.,.35,1.7)[i]; P=mano(m,g,lato,(lato*.165,.60,-.31),(-lato*(.10+.05*i),.55,.85 if i!=1 else .6),(-lato*.15,-1,.35),mn,m["p2"],gomito=(lato*.26,.12,-.66),ap=k)
                s.P=P; return g
            G=attore(crea,1 if pr else 3); s.G[lato]=G
            if not pr: pose(G,(lambda t,l=lato:s.dita(t,l)))
            if pr:
                s.gel=bpy.data.objects.new("gelato",None); bpy.context.scene.collection.objects.link(s.gel); gelato(m,s.gel,s.P(.09,.0,-.042)+V((0,0,.045)),(-.06,.02,1))
                anima(s.gel,lambda t:(gelvis or (lambda t:s.mano(t,1)))(t))
            anima(G,lambda t,l=lato:s.mano(t,l))
        s.mov=mov or (lambda t,l:TRS())
    def dita(s,t,l): a=math.sin(t*2.7+l)*.5; return [max(0,a)*.5,max(0,-a)*.6]
    def M(s,t): y,p,r=s.ypr(t); return Matrix.Translation(V(s.pos(t)))@Matrix.Rotation(R(y),4,"Z")@Matrix.Rotation(R(p),4,"X")@Matrix.Rotation(R(r),4,"Y")
    def mano(s,t,l):   # la mano segue lo sguardo solo in parte (pitch) e con ritardo
        y,p,r=s.ypr(t-.06); b=Matrix.Translation(V(s.pos(t)))@Matrix.Rotation(R(y),4,"Z")@Matrix.Rotation(R(p*.75+9),4,"X")
        dz=max(-.10,min(.10,(s.pos(t-.09)[2]-s.pos(t)[2])*.35)); return b@TRS((rumore(t,l)*.008,rumore(t*.8,l+4)*.008,rumore(t*1.1,l+2)*.012+dz),(0,rumore(t*.9,l+1)*2.5,0))@s.mov(t,l)
def camminata(p0,p1,t0,t1,passo=1.75):
    """(posizione, fase -1..1, rimbalzo) lungo un segmento"""
    a,b=V(p0),V(p1); L=(b-a).length
    def f(t):
        x=min(1,max(0,(t-t0)/(t1-t0))); w=math.tau*x*L/1.25; m_=1. if 0<x<1 else 0.; return a.lerp(b,x),math.sin(w)*m_,abs(math.cos(w))*.025*m_
    return f
