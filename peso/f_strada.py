from strada import *
import scena as S
m=costruisci(); cratere(m); K=gente(m)
auto(m,-2.55,7.5,"#F2C230"); auto(m,-2.55,12,"#D94A3A"); auto(m,2.55,10,"#4FA3C7"); auto(m,-2.55,17,"#EDE6DA")
cam=V((-4.68,.05,1.58)); G=bpy.data.objects.new("G",None); bpy.context.scene.collection.objects.link(G); mn=feltro("manica","#F2B52E",.4)
mano(m,G,-1,cam+V((-.165,.60,-.31)),(.10,.55,.85),(.15,-1,.35),mn,m["p2"],gomito=cam+V((-.26,.12,-.66)))
P=mano(m,G,1,cam+V((.155,.60,-.36)),(-.35,.45,.75),(.75,-.35,.25),mn,m["p2"],presa=True,gomito=cam+V((.26,.10,-.70)))
gelato(m,G,P(.09,.0,-.042)+V((0,0,.045)),(-.06,.02,1))
S.camera(cam,cam+V((0.02,2,-.42)),20,2.8,(-4.62,3.05,1.3)); import sys; fine_render(sys.argv[1],int(sys.argv[2]),int(sys.argv[3]))
