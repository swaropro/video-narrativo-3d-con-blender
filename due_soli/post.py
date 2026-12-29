"""Alone, raggi di luce dai soli/fari, vignetta e grana. uso: post.py in.png luci.json out.png"""
import cv2, numpy as np, json, sys
def tratta(im,luci,seme=0,raggi=.10):
    H,W=im.shape[:2]; f=im.astype(np.float32)/255; l=f**2.2; lum=l.max(-1,keepdims=True); br=l*np.clip((lum-.7)/.3,0,1)
    k=W/1080; bl=sum(p*cv2.GaussianBlur(br,(0,0),s*k) for s,p in((8,.35),(30,.35),(95,.5)))
    out=l+bl*.38
    for x,y,z in luci:
        if z<0 or not(-.2<x<1.2 and -.2<y<1.2): continue
        c=np.array([x*W,(1-y)*H]); acc=br.copy(); w=1.; tot=1.; q=br
        s=1.
        for i in range(5):
            zoom=1+.05*2**i; M=np.float32([[zoom,0,c[0]*(1-zoom)],[0,zoom,c[1]*(1-zoom)]]); q=(q+cv2.warpAffine(q,M,(W,H)))*.5
        out+=q*raggi
    yy,xx=np.mgrid[0:H,0:W]; r=((xx/W-.5)**2*1.1+(yy/H-.5)**2*.9); out*=(1-.75*r)[...,None]
    out=np.clip(out,0,None); out=1-np.exp(-out*1.35)*(1-0) if False else out/(1+np.maximum(out-.8,0)*.6)
    g=np.random.default_rng(seme).normal(0,.012,(H,W,1)).astype(np.float32); return (np.clip(np.clip(out,0,1)**(1/2.2)+g,0,1)*255).astype(np.uint8)
if __name__=="__main__": cv2.imwrite(sys.argv[3],tratta(cv2.imread(sys.argv[1]),json.load(open(sys.argv[2]))))
