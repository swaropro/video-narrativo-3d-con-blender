# rendi.py nome PCT SPP THR elenco|tutto|tutto-  (tempi in secondi; "tutto" riprende i fotogrammi mancanti)
import bpy,sys,os,time
n,pct,spp,thr,sel=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]),sys.argv[5]
bpy.ops.wm.open_mainfile(filepath=f"/home/user/video-narrativo-3d-con-blender/peso/scene/{n}.blend"); s=bpy.context.scene; s.render.resolution_percentage=pct; s.cycles.samples=spp; s.render.threads=thr
T=sel.startswith("tutto"); d=f"/home/user/video-narrativo-3d-con-blender/peso/{'fot' if T else 'prove'}/{n}"; os.makedirs(d,exist_ok=True)
fr=list(range(*dict(strada=(-68,193),metro=(192,265),grotta=(264,385),lava=(384,505),nucleo=(504,601),buco=(600,741))[n])) if T else [round(float(x)*24) for x in sel.split(",")]
if sel=="tutto-": fr=fr[::-1]
s.cycles.max_bounces=2;s.cycles.glossy_bounces=1;s.cycles.transmission_bounces=1;s.cycles.transparent_max_bounces=6 if n=="buco" else 3
if os.environ.get("PROVA"): exec(os.environ["PROVA"])
for f in fr:
    p=f"{d}/{f+1000:05d}.png"
    if T:
        try: os.close(os.open(p,os.O_CREAT|os.O_EXCL))
        except FileExistsError: continue
    t0=time.time(); s.frame_set(f); s.render.filepath=p; bpy.ops.render.render(write_still=True); print("FATTO",n,f,round(time.time()-t0,1),flush=True)
