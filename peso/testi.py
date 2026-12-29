import sys; from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageEnhance
import numpy as np, cv2, re
src=open('/home/user/video-narrativo-3d-con-blender/due_soli/montaggio.py').read(); F=eval(re.search(r'\bF=("[^"]+"|\'[^\']+\')',src).group(1))
fo=lambda n,s:ImageFont.truetype(F+n,s)
B_,L_="Inter-Bold.otf","Inter-Light.otf"
import os
if not os.path.exists(F+B_): B_="Inter-SemiBold.otf"
def post(im):
    a=cv2.resize(np.array(im.convert('RGB')),(1080,1920),interpolation=cv2.INTER_LANCZOS4); a=cv2.addWeighted(a,1.4,cv2.GaussianBlur(a,(0,0),1.8),-.4,0); f=a.astype(np.float32); g=cv2.GaussianBlur(np.clip(f-205,0,50)*2.2,(0,0),26); im=Image.fromarray(np.clip(f*1.04+g,0,255).astype(np.uint8)); return ImageEnhance.Color(im).enhance(1.18)
def riga(im,y,pezzi,f,cx=540,ombra=8):
    d=ImageDraw.Draw(im); w=sum(d.textlength(t,font=f) for t,_ in pezzi); x=cx-w/2; S=Image.new("L",im.size,0); s=ImageDraw.Draw(S); xx=x
    for t,_ in pezzi: s.text((xx,y+3),t,font=f,fill=255,stroke_width=3); xx+=d.textlength(t,font=f)
    im.paste((10,8,12),(0,0),S.filter(ImageFilter.GaussianBlur(ombra)).point(lambda v:int(min(255,v*1.5)*.7))); d=ImageDraw.Draw(im)
    for t,c in pezzi: d.text((x,y),t,font=f,fill=c); x+=d.textlength(t,font=f)
def tutto(im,peso,unita,chi,col,righe,titolo=False):
    im=post(im); W=(255,255,255)
    if titolo: riga(im,165,[("E se pesassi il",W)],fo(B_,78)); riga(im,262,[("DOPPIO ogni secondo?",(255,212,74))],fo(B_,70))
    f=fo(L_,112); d=ImageDraw.Draw(im); w=d.textlength(peso,font=f); riga(im,470,[("PESO",(255,255,255))],fo("Inter-SemiBold.otf",28),cx=70+40,ombra=5); riga(im,498,[(peso,W)],f,cx=66+w/2); u=fo(L_,52); wu=d.textlength(unita,font=u); riga(im,552,[(unita,W)],u,cx=66+w+16+wu/2)
    y=1240; f=fo("Inter-SemiBold.otf",30); d=ImageDraw.Draw(im); w=d.textlength(chi,font=f); d.rounded_rectangle((540-w/2-22,y-52,540+w/2+22,y-6),23,fill=col); d.text((540-w/2,y-47),chi,font=f,fill=(20,20,24))
    for i,r in enumerate(righe): riga(im,y+4+i*76,[(t,col if k else W) for t,k in r],fo(B_,66))
    return im
if __name__=="__main__":
    J=[("strada","560","kg","NONNA",(214,170,240),[[("«Ma quanto hai",0)],[("MANGIATO?!",1),("»",0)]],True),("grotta","4.587","t","TALPA",(255,206,70),[[("«Prima ",0),("VOLTA?",1),("»",0)]],False),("buco","100","Terre","TU",(108,232,140),[[("«MAMMA MIAAA!",1),("»",0)]],False)]
    A=[]
    for n,p,u,c,k,r,t in J: im=tutto(Image.open(f"prove/{n}.png"),p,u,c,k,r,t); im.save(f"prove/{n}_finale.png"); A.append(im)
    o=Image.new("RGB",(3240,1920)); [o.paste(a,(i*1080,0)) for i,a in enumerate(A)]; o.save("prove/STILE.png"); o.resize((1620,960)).save("prove/v.png")
