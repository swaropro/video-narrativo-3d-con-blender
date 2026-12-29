import glob,os,sys
from PIL import Image,ImageDraw
n=sys.argv[1]; L=[f for f in sorted(glob.glob(f'/home/user/video-narrativo-3d-con-blender/peso/fot/{n}/*.png')) if os.path.getsize(f)>0]; q=int(sys.argv[2]) if len(sys.argv)>2 else 12; S=[L[round(i*(len(L)-1)/(q-1))] for i in range(q)] if len(L)>q else L
o=Image.new('RGB',(324*6,576*(-(-len(S)//6))))
for i,f in enumerate(S): im=Image.open(f).convert('RGB').resize((324,576)); ImageDraw.Draw(im).text((6,6),str((int(os.path.basename(f)[:5])-1000)/24)[:6],fill=(255,255,0)); o.paste(im,(i%6*324,i//6*576))
o.save('/home/user/video-narrativo-3d-con-blender/peso/prove/foglio.png'); print(len(L))
