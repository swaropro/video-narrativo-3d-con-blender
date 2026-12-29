import bpy,time,sys
bpy.ops.wm.open_mainfile(filepath="/home/user/video-narrativo-3d-con-blender/peso/scene/strada.blend"); s=bpy.context.scene
for f in(60,61,60.25,60.5): t=time.time(); s.frame_set(int(f),subframe=f%1); print("SET",f,round(time.time()-t,2))
