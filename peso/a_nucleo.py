from anim import *
import scena as S
from mathutils import noise as N
prep(); ambiente(lin("#3A0F2A"),lin("#FFC060"),.012,[tuple(V((0,1,.0)).normalized())],lin("#160820"),.9); m=comuni(); pelli(m); r=random.Random(5)
C=V((0,11,1.9))
b=B("nuc"); v=b.coord("Object"); x,y,z=b.xyz(v); tm=b.n("Value"); w=b.o(tm); n=b.noise(b.vec(x+w*.15,y,z+w*.1),1.1,8,.62); vo=b.n("TexVoronoi",feature="DISTANCE_TO_EDGE"); metti(b.nt,b.vec(x+n*1.2,y+n*1.2,z+w*.08),vo.inputs["Vector"]); vo.inputs["Scale"].default_value=1.2; e=1.-b.o(vo).smooth(.0,.16); c=(n.smooth(.35,.68)*.8+e*.5).sat()
mn_=b.fine(b.emit(b.mix(c,lin("#FF3C00"),lin("#FFC83A")),c*.95+.42),False); valore(tm.id_data,f'nodes["{tm.name}"].outputs[0].default_value',lambda t:t-21)
bm=bmesh.new(); S._ell(bm,Matrix(),(0,0,0),(3.1,)*3,64); o=S._fine("nucleo",bm,mn_,0); anima(o,lambda t:TRS(C,(0,0,t*14),1+.018*math.sin(t*6)))
# gusci spezzati concentrici
cols=(("#FF8A2E",3.9,.35,1.2),("#C8442A",4.9,.45,.25),("#7A3A4A",6.1,.5,0.),("#4A3A5A",7.5,.6,0.))
for k,(cc,R0,sp,em) in enumerate(cols):
    b=B("gus%d"%k); v=b.coord("Object"); n=b.noise(v,1.4,7,.6); vo=b.n("TexVoronoi",feature="DISTANCE_TO_EDGE"); metti(b.nt,v,vo.inputs["Vector"]); vo.inputs["Scale"].default_value=1.1; e=1.-b.o(vo).smooth(.0,.05); mt=b.fine(b.bsdf(b.mix(n,lin(cc),b.mix(.5,lin(cc),(.05,.02,.03))),.75,b.bump(n,.8,.12),emis=lin("#FF7A1E"),ef=e*(.8+em*.4)+em*.08))
    ng=9+k*2; 
    with Nuovi() as g:
        for i in range(ng):
            if r.random()<.18: continue
            a0=i/ng*math.tau; da=math.tau/ng*.90; bm=bmesh.new(); NU=14; prof=[(R0,-.35-k*.08),(R0+sp,-.35-k*.08),(R0+sp,.35+k*.08),(R0,.35+k*.08)]; rows=[]
            for j in range(NU+1):
                a=a0+da*j/NU; f_=1+.03*N.noise(V((math.cos(a)*3,math.sin(a)*3,k))); rows.append([bm.verts.new((q*f_*math.cos(a),q*f_*math.sin(a),h)) for q,h in prof])
            for p,q in zip(rows,rows[1:]): [bm.faces.new((p[u],p[(u+1)%4],q[(u+1)%4],q[u])) for u in range(4)]
            bm.faces.new(rows[0]); bm.faces.new(rows[-1]); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); smussa(metti_ogg(ogg("gus",bm,[mt]),Matrix()),.09,3)
    ax=[(62,20),(78,-28),(70,38),(84,-10)][k]; sg=1 if k%2 else -1; anima(g.g,lambda t,ax=ax,sg=sg,k=k:Matrix.Translation(C)@Euler((R(ax[0]),R(ax[1]),0)).to_matrix().to_4x4()@Matrix.Rotation(R(sg*(16-k*2)*(t-21)),4,"Z"))
# cose che ti hanno seguito: sassi, bottiglie, cristalli, un cappello
ro=[mat_pieno("r%d"%i,c,.8) for i,c in enumerate(("#6A4A44","#8A5A48","#4A3A44"))]; ve=[mat_pieno("vb%d"%i,c,.06,coat=1.) for i,c in enumerate(("#1E8A54","#A61636","#D9962A"))]; cr=[]
for n_,c_ in(("c1","#2FD6C6"),("c2","#B66BFF")): b=B(n_); cr.append(b.fine(b.bsdf(lin(c_),.08,coat=1.,emis=lin(c_),ef=.7)))
def volo(o,p,sc): 
    w=[r.uniform(-60,60) for _ in range(3)]; d=V((r.uniform(-.12,.12),r.uniform(-.1,.1),r.uniform(.10,.35))); anima(o,lambda t:TRS(V(p)+d*(t-23)+V((0,0,2.2*(1-st(t,20.8,21.5)))),[q*(t-21) for q in w],sc))
for i in range(80):
    y=r.uniform(1.4,8); x=r.choice((1,-1))*r.uniform(.35,.55)*y*.75; z=1.6+r.uniform(-.62,.70)*y*.8; bm=bmesh.new()
    if i%5==0 and y<5:
        cap(bm,[V((0,0,-.13)),V((0,0,.05)),V((0,0,.10)),V((0,0,.19))],[.048,.048,.018,.017]); o=S._fine("bt",bm,ve[i//5%3],0); volo(o,(x,y,z),1.2)
    elif i%7==0: bmesh.ops.create_cone(bm,cap_ends=True,segments=6,radius1=.05,radius2=.06,depth=.3); bmesh.ops.create_cone(bm,cap_ends=False,segments=6,radius1=.06,radius2=.002,depth=.12,matrix=Matrix.Translation((0,0,.21))); volo(metti_ogg(ogg("cr",bm,[cr[i%2]]),Matrix()),(x,y,z),1.3)
    else:
        bmesh.ops.create_icosphere(bm,subdivisions=2,radius=r.uniform(.04,.16)); s_=r.uniform(0,90)
        for q in bm.verts: q.co*=1+.5*N.noise(q.co*9+V((s_,0,0)))
        volo(metti_ogg(ogg("sa",bm,[ro[i%3]]),Matrix()),(x,y,z),1.)
mlu=mat_luce("fav","#FFC040",2.2); 
for i in range(160):
    x,y=r.uniform(-3,3),r.uniform(1,9); v=r.uniform(.3,1.); ph=r.uniform(0,6); bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=1,radius=r.uniform(.004,.013)); o=metti_ogg(ogg("fv",bm,[mlu]),Matrix()); anima(o,lambda t,x=x,y=y,v=v,ph=ph:TRS((x+.2*math.sin(t+ph),y,-1.4+(ph+t*v)%5.5)))
luce("POINT",(0,6.5,1.9),C,"#FFB050",1500,shadow_soft_size=1.5); luce("AREA",(1.3,-.6,3.0),(0,.7,1.4),"#FFE2C4",62,size=1.); luce("AREA",(-1.6,.2,.6),(0,.7,1.4),"#B06BFF",40,size=1.)
sh=lambda t:.5*colpo(t,21.1,.5)+.9*st(t,24.2,24.9)
pos=lambda t:(.05*math.sin(t*1.1)+scossa(t,1)*.006*sh(t),lerp(0,1.1,st(t,20.5,25.2)),lerp(3.6,1.62,st(t,20.6,21.6))+.04*math.sin(t*1.7))
ypr=lambda t:(rumore(t*.7,2)*2.5+scossa(t)*.5*sh(t),lerp(-20,1,st(t,20.9,21.8))-10*(st(t,22.0,22.4)-st(t,23.7,24.2))+rumore(t*.6,3)+scossa(t,2)*.5*sh(t),4*math.sin(t*1.2)+scossa(t,3)*.6*sh(t))
def mov(t,l):
    if l==1: a=st(t,22.0,22.4)-st(t,23.7,24.2); return TRS((-.045*a,-.03*a,.03*a+.08*(1-st(t,21,21.6))),(3*a,-6*a+2*math.sin(t*2),0))
    a=.09*(1-st(t,21.,21.6))+.05*st(t,24.2,24.6); return TRS((0,0,a+.02*math.sin(t*2)),(0,-90*a*l,0))
O=Occhi(m,pos,ypr,fuoco=lambda t:lerp(3.5,.62,st(t,22.,22.4)-st(t,23.8,24.2)),mov=mov)
# il gelato si scioglie: gocce
gc=[mat_pieno("gg%d"%i,c,.25,coat=.6) for i,c in enumerate(("#E8637A","#A9C76A"))]
for i in range(9):
    bm=bmesh.new(); S._ell(bm,Matrix(),(0,0,0),(1,1,1.5),14); o=S._fine("gc",bm,gc[i%2],0); T0=21.7+i*.36; a=r.uniform(0,6.28); q=r.uniform(.007,.012); base=O.P(.09,0,-.042)+V((.045*math.cos(a),.045*math.sin(a),.12+.05*(i%2)))
    anima(o,lambda t,T0=T0,q=q,base=base:O.mano(t,1)@TRS(base+V((0,0,-.012*min(1,max(0,t-T0+.4)*2)-(1.6*max(0,t-T0)**2))),(0,0,0),q*max(.01,st(t,T0-.5,T0))))
gira("nucleo",504,601)
