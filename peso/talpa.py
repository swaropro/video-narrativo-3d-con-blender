from kit import *
import scena as S
def talpa(m,T,br=0.,bo=1.):
    fe=mat_pieno('ferro','#6E6A66',.35,metal=.9)
    pel=feltro("pelo","#8A6250",.8); ros=mat_pieno("rosa","#F29AA0",.35,sss=.3,coat=.3); gia=mat_pieno("casco","#F6BE22",.3,coat=1.)
    bm=bmesh.new(); E=lambda c,r_:S._ell(bm,T,c,r_)
    E((0,0,.12),(.36,.33,.36)); E((0,-.01,.42),(.31,.29,.30)); E((0,-.16,.42),(.21,.22,.18)); E((0,-.28,.41),(.12,.14,.11)); [E((s*.30,-.20,.22),(.12,.16,.11)) for s in(1,-1)]; cap(bm,[T@V((.28,-.05,.25)),T@V((.46,-.14,.36+br*.5)),T@V((.44+br*.1,-.2,.56+br))],[.11,.09,.075]); S._fine("talpa",bm,pel,.013,5)
    bm=bmesh.new(); E((0,-.43,.44),(.085,.07,.068)); S._fine("naso",bm,ros,0); bm=bmesh.new(); S._ell(bm,T,(.44+br*.1,-.22,.62+br),(.09,.05,.09)); S._ell(bm,T,(-.32,-.36,.20),(.10,.07,.07))
    for j in range(5):
        a=R(-50+j*25); cap(bm,[T@V((.44+br*.1+.07*math.sin(a),-.23,.65+br+.06*math.cos(a))),T@V((.44+br*.1+.17*math.sin(a),-.25,.65+br+.16*math.cos(a)))],[.026,.009]); cap(bm,[T@V((-.39+j*.035,-.40,.19)),T@V((-.41+j*.045,-.46,.11))],[.022,.008])
    S._fine("zampe",bm,ros,.007,3)
    bm=bmesh.new(); [E((s*.125,-.262,.555),(.046,.036,.056)) for s in(1,-1)]; S._fine("oc",bm,m["nero"],0)
    bm=bmesh.new(); E((0,-.345,.315),(.055,.05,.012+.033*bo)); S._fine("bo",bm,m["bocca"],0); bm=bmesh.new(); scat(bm,(0,-.395,.345),(.05,.012,.04),0,T); smussa(metti_ogg(ogg("denti",bm,[m["bianco"]]),Matrix()),.006)
    bm=bmesh.new()
    for s in(1,-1):
        for k in(-1,0,1): cap(bm,[T@V((s*.06,-.40,.40+k*.015)),T@V((s*.33,-.36,.41+k*.075))],[.0035,.0015])
    S._fine("baffi",bm,m["bianco"],0)
    bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=36,v_segments=20,radius=1,matrix=T@Matrix.Translation((0,.03,.63))@Matrix.Diagonal((.32,.32,.25,1))); bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=T@V((0,0,.67)),plane_no=(0,0,1),clear_inner=True)
    S._fine("casco",bm,gia); bm=bmesh.new(); S._ell(bm,T,(0,.0,.67),(.335,.355,.02)); S._ell(bm,T,(0,.03,.76),(.05,.32,.14)); S._fine("tesa",bm,gia)
    bm=bmesh.new(); bmesh.ops.create_cone(bm,cap_ends=True,segments=28,radius1=.075,radius2=.06,depth=.1,matrix=T@Matrix.Translation((0,-.29,.78))@Matrix.Rotation(R(-90),4,"X")); metti_ogg(ogg("torcia",bm,[fe],True),Matrix()); bm=bmesh.new(); S._ell(bm,T,(0,-.335,.78),(.058,.02,.058)); S._fine("lamp",bm,mat_luce("lamp","#FFE7B0",14.),0)
    bm=bmesh.new(); [E((s*.125+.014,-.296,.578),(.013,.008,.015)) for s in(1,-1)]; S._fine("lu",bm,mat_luce("lu","#FFFFFF",2.),0)
    bm=bmesh.new(); [cap(bm,[T@V((s*.07,-.285,.635)),T@V((s*.19,-.25,.625))],[.013,.009]) for s in(1,-1)]; S._fine("cig",bm,m["nero"],0)
