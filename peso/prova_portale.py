import film,cv2
from PIL import Image
o=film.leggi
def L(n,f):
    if n=="strada": return cv2.resize(cv2.imread("prove/strada/00950.png"),(540,960))[:,:,::-1]
    return o(n,f)
film.leggi=L; I=[]
for k in (706,714,720,726,730,733,736,745):
    try: I.append((k,film.fai(k).resize((324,576))))
    except SystemExit as e: print(e)
c=Image.new("RGB",(324*4,1152)); [c.paste(q,(i%4*324,i//4*576)) for i,(k,q) in enumerate(I)]; c.save("prove/foglio.png"); print([k for k,_ in I])
