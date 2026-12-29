import sys; sys.path.insert(0,"/home/user/video-narrativo-3d-con-blender/due_soli"); from scena import *
q=sys.argv[1]; pct=int(sys.argv[2]) if len(sys.argv)>2 else 30; spp=int(sys.argv[3]) if len(sys.argv)>3 else 16
notte=q=="E"; import scena; scena.DENS=.0022 if q=="F" else .0042
m,b,p=base("notte" if notte else "fermo")
passo=dict(gambe=((30,8),(-22,38)),braccia=((-22,8,28,0),(26,8,34,0)))
def bimbo(**k):
    d=dict(loc=(0,0,0),yaw=0,bimbo=True,espr="stupore",gambe=((-14,14),(48,78)),braccia=((28,22,40,0),(-30,20,30,0)),testa=(0,-10,0)); d.update(k); return figura("bimbo",b,**d)
if q=="A":   # il mondo fermo, due soli
    bimbo(testa=(48,-6,0)); palla(m,(.75,3.0,1.25)); corona(m,.42,-.06); foglie_aria(m); albero(m,-4.9,8,2)
    for l,y,a in(((1.0,7,3.1),70,50),((-1.5,9,3.7),20,-15),((.2,12,4.6),120,65),((1.9,10,4.4),100,20),((-.6,6.5,2.6),150,35)): piccione(m,l,y,a)
    cam=(-.9,-5.0,.75); pioggia(m,cam=cam); camera(cam,(.25,6,1.75),25,4.,(0,0,1))
if q=="G":   # primo piano: i due soli negli occhi
    bimbo(yaw=0,testa=(52,-6,0)); foglie_aria(m,160); cam=(.62,1.05,1.12); pioggia(m,1800,cam=cam); camera(cam,(.06,.0,1.07),46,4.,(.1,.08,1.08)); luce("AREA",(1.6,1.6,1.9),(0,0,1.05),"#FFC890",26,size=1.2)
if q=="B":   # oltre la spalla: papà lontano, finestre
    bimbo(); figura("papa",p,loc=(4.4,.35,.14),yaw=180,lean=6,espr="neutro",**passo); foglie_aria(m,160); luce("AREA",(1.2,3.6,3.4),(4.4,.3,1.2),"#FFC890",130,size=1.5); cam=(-1.35,-.95,1.40); pioggia(m,1800,cam=cam); camera(cam,(3.2,.42,1.42),24,5.6,(4.4,.3,1.4))
if q=="C":   # facciata: interior mapping
    foglie_aria(m,120,5,((1,5),(8,20),(3,9))); cam=(-.6,6.5,3.4); pioggia(m,1500,cam=cam); piccione(m,(2.6,10.8,5.4),200,45); camera(cam,(6,14.5,6.1),24)
if q=="D":   # giorno 9: le braccia aperte tra i due soli
    bimbo(testa=(0,-22,0),loc=(-.15,0,0)); figura("papa",p,loc=(1.12,0,0),yaw=180,lean=20,espr="pianto",gambe=((36,30),(-30,30)),braccia=((62,34,14,10),(62,34,14,10)),testa=(0,8,0),dita=1.); luce("AREA",(-1.8,-3.2,2.6),(.5,0,1.1),"#FFB67A",45,size=2.2); corona(m,.27,-.06); foglie_aria(m,200); cam=(.45,-4.3,.95); pioggia(m,cam=cam); camera(cam,(.5,0,1.12),30,5.6,(.4,0,1.1))
if q=="E":   # il tempo riparte
    bimbo(loc=(-.98,0,0),aria=.16,roll=0,lean=-32,yaw=0,espr="urlo",gambe=((52,20),(38,30)),braccia=((95,20,15,0),(80,24,20,0)),testa=(0,10,0)); figura("papa",p,loc=(.55,0,0),yaw=180,lean=38,espr="urlo",gambe=((30,45),(-42,12)),braccia=((66,9,6,0),(60,9,10,0)),testa=(0,-16,0),dita=1.)
    furgone(m,7.5,.35)
    for s in(1,-1): luce("SPOT",(.35+s*.74,7.3,.86),(s*.3,-6,.55),"#FFE6BE",2300,spot_size=R(74),spot_blend=.6,shadow_soft_size=.09)
    foglie_aria(m,120); luce("AREA",(-2.2,-3.4,2.6),(-.3,0,1.),"#8FB0E8",40,size=2.); cam=(-.32,-5.3,.62); pioggia(m,2200,False,cam=cam); camera(cam,(-.2,0,1.14),27,5.6,(0,0,1.))
if q=="F":   # dall'alto: WFC + monti erosi + splatting
    bimbo(testa=(48,-6,0)); figura("papa",p,loc=(4.4,.35,.14),yaw=180,lean=6,**passo); camera((-5,-30,31),(2,60,16),24)
import json; from bpy_extras.object_utils import world_to_camera_view as wc; bpy.context.view_layer.update(); json.dump([[*wc(bpy.context.scene,bpy.context.scene.camera,V(x))] for x in (SOLI if not notte else [(.35+k*.74,7.4,.85) for k in(1,-1)])],open(f"/home/user/video-narrativo-3d-con-blender/due_soli/prove/{q}.json","w"))
rendi(f"/home/user/video-narrativo-3d-con-blender/due_soli/prove/{q}.png",pct,spp)
