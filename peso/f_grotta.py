from kit import *
import scena as S
prep(); ambiente(lin("#1C3A4A"),lin("#3FB8B0"),.05,[(0,1,.1)],lin("#0C1A26"),1.3); m=comuni()
b=B("roccia"); v=b.pos(); n=b.noise(v,1.6,8,.6); c=b.mix(n.smooth(.35,.7),lin("#4A342A"),lin("#A9744C")); m["roccia"]=b.fine(b.bsdf(c,.8,b.bump(b.noise(v,5.,8,.65),.7,.08)))
from mathutils import noise as N
bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=6,radius=1)
for q in bm.verts:
    d=q.co.copy(); p=V((d.x*3.1,d.y*6.5+3.4,d.z*2.9+1.7)); f=N.fractal(p*.55,1.,2.,5)*.75+abs(N.noise(p*1.4))*.35; q.co=p-d*f
    if q.co.z<.12: q.co.z=.0+N.noise(p*1.8)*.06+N.noise(p*.6)*.08
o=metti_ogg(ogg("grotta",bm,[m["roccia"]],True),Matrix())
r=random.Random(6)
for i in range(34):
    x,y=r.uniform(-2.4,2.4),r.uniform(1.5,8); bm=bmesh.new(); L=r.uniform(.3,1.1); cap(bm,[V((x,y,3.9)),V((x,y,3.9-L*.5)),V((x+.02,y,3.9-L-.3))],[.22,.12,.015]); S._fine("stal",bm,m["roccia"],0)
cr=[]
for n_,c_,e_ in(("c1","#2FD6C6",1.1),("c2","#B66BFF",.9),("c3","#FF7AA8",.8)):
    b=B(n_); cr.append(b.fine(b.bsdf(lin(c_),.08,coat=1.,emis=lin(c_),ef=e_)))
def cristallo(x,y,z,d,L,w,mt):
    bm=bmesh.new(); Q=V(d).to_track_quat("Z","Y").to_matrix().to_4x4(); Q.translation=V((x,y,z)); bmesh.ops.create_cone(bm,cap_ends=True,segments=6,radius1=w*.8,radius2=w,depth=L,matrix=Q@Matrix.Translation((0,0,L/2))); bmesh.ops.create_cone(bm,cap_ends=False,segments=6,radius1=w,radius2=.004,depth=w*2,matrix=Q@Matrix.Translation((0,0,L+w))); smussa(metti_ogg(ogg("cr",bm,[mt]),Matrix()),.008)
for (x,y,z,k,g) in((-1.75,3.4,.0,1.,0),(1.75,3.9,.0,1.1,1),(-1.5,6.2,0,1.2,1),(1.4,6.8,0,1.2,0),(-1.35,2.0,0,.45,2),(1.35,2.1,.0,.45,0),(.0,8.2,.3,1.2,2)):
    for i in range(8): cristallo(x+r.uniform(-.2,.2)*k,y+r.uniform(-.2,.2)*k,z-.05,(r.uniform(-.7,.7)-x*.12,r.uniform(-.5,.3),1),r.uniform(.25,.85)*k,r.uniform(.05,.12)*k,cr[g if r.random()<.75 else (g+1)%3])
# binari e carrello
fe=mat_pieno("ferro","#6E6A66",.35,metal=.9); le=mat_foto("ass","brick_wall_006",.8,(.5,.35,.22)); le=mat_pieno("legno","#8A5A30",.7); bm=bmesh.new()
for s in(1,-1): scat(bm,(s*.34,4.6,.12),(.05,9,.06),0)
metti_ogg(ogg("rot",bm,[fe]),Matrix()); bm=bmesh.new(); [scat(bm,(r.uniform(-.03,.03),.6+i*.42,.07),(1.05,.16,.06),0) for i in range(20)]; smussa(metti_ogg(ogg("trav",bm,[le]),Matrix()),.015)
CY=2.75; bm=bmesh.new(); bz=.32
for s in(1,-1): scat(bm,(s*.44,CY,bz+.27),(.05,.95,.5),0,)
for s in(1,-1): scat(bm,(0,CY+s*.45,bz+.27),(.9,.05,.5),0)
scat(bm,(0,CY,bz+.03),(.86,.9,.06),0); smussa(metti_ogg(ogg("carr",bm,[mat_pieno("rosso","#C93A2B",.4,coat=.5)]),Matrix()),.02,3)
bm=bmesh.new(); [scat(bm,(0,CY+s*.455,bz+z),(1.0,.08,.05),0) for s in(1,-1) for z in(.05,.52)]; [scat(bm,(s*.455,CY,bz+z),(.08,1.,.05),0) for s in(1,-1) for z in(.05,.52)]
for s in(1,-1):
    for y in(-.28,.28): bmesh.ops.create_cone(bm,cap_ends=True,segments=28,radius1=.15,radius2=.15,depth=.07,matrix=Matrix.Translation((s*.34,CY+y,.29))@Matrix.Rotation(R(90),4,"Y"))
smussa(metti_ogg(ogg("fer",bm,[fe]),Matrix()),.012)
from talpa import talpa
talpa(m,Matrix.Translation((0,CY+.02,.62)))
# bandierina
bm=bmesh.new(); cap(bm,[V((-.40,CY+.42,.6)),V((-.42,CY+.42,1.95))],[.014,.012]); S._fine("asta",bm,le,0); bm=bmesh.new(); vs=[bm.verts.new((-.42-i*.045,CY+.42+.03*math.sin(i*.9),z)) for i in range(9) for z in(1.92,1.68)]; [bm.faces.new((vs[2*i],vs[2*i+1],vs[2*i+3],vs[2*i+2])) for i in range(8)]; S._fine("band",bm,mat_pieno("ban","#2FB8A8",.7))
for i in range(60):
    bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=2,radius=r.uniform(.03,.13)); [setattr(q,"co",q.co*r.uniform(.8,1.2)) for q in bm.verts]; x=r.choice((1,-1))*r.uniform(.7,1.9); metti_ogg(ogg("s",bm,[m["roccia"]]),Matrix.Translation((x,r.uniform(1.3,6),.05)))
for i in range(40):
    bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=1,radius=r.uniform(.01,.04)); metti_ogg(ogg("s",bm,[m["roccia"]]),Matrix.Translation((r.uniform(-1,1),r.uniform(2.6,5.5),r.uniform(1.8,3.4))))
luce("AREA",(1.6,.2,3.1),(0,CY,.9),"#FFD39A",140,size=1.2); luce("AREA",(-1.8,1.4,1.6),(0,CY,.9),"#5FE0D8",90,size=1.2); luce("AREA",(0,6.8,3.),(0,4,.5),"#7FD8FF",420,size=2.); luce("AREA",(0,-.6,2.6),(0,1,.8),"#FFB877",45,size=1.)
cam=V((0,.35,1.25)); G=bpy.data.objects.new("G",None); bpy.context.scene.collection.objects.link(G); mn=feltro("manica","#F2B52E",.4)
for s in(1,-1): mano(m,G,s,cam+V((s*.165,.60,-.27)),(-s*.08,.5,.85),(-s*.15,-1,.35),mn,m["p2"],gomito=cam+V((s*.27,.10,-.66)))
S.camera(cam,cam+V((0,2,-.17)),21,2.8,(0,CY-.3,1.1)); fine_render(sys.argv[1],int(sys.argv[2]),int(sys.argv[3]))
