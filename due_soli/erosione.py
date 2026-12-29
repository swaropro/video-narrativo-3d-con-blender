"""Erosione idraulica a gocce (vettoriale, numpy). Salva quota + maschere per il texture splatting."""
import numpy as np
from scipy.ndimage import gaussian_filter, map_coordinates
R=np.random.default_rng(31)
def fbm(n,ott=7,ridge=True):
    h=np.zeros((n,n)); a=1; f=3
    for o in range(ott):
        g=R.random((f+3,f+3)); yy,xx=np.mgrid[0:n,0:n]/n*f
        v=map_coordinates(g,[yy+1,xx+1],order=3,mode='nearest')
        h+=a*((1-abs(2*v-1))**2 if ridge and o<4 else v); a*=.48; f*=2
    return (h-h.min())/np.ptp(h)
def erodi(h,gocce=260000,lotto=2500,passi=70,inerzia=.06,cap=2.,ero=.32,dep=.28,evap=.018,g=4.):
    n=h.shape[0]; flusso=np.zeros_like(h); sed_map=np.zeros_like(h)
    def camp(a,x,y):
        i=x.astype(int);j=y.astype(int);u=x-i;v=y-j
        return a[j,i]*(1-u)*(1-v)+a[j,i+1]*u*(1-v)+a[j+1,i]*(1-u)*v+a[j+1,i+1]*u*v
    def somma(a,x,y,q):
        i=x.astype(int);j=y.astype(int);u=x-i;v=y-j
        np.add.at(a,(j,i),q*(1-u)*(1-v));np.add.at(a,(j,i+1),q*u*(1-v));np.add.at(a,(j+1,i),q*(1-u)*v);np.add.at(a,(j+1,i+1),q*u*v)
    for b in range(gocce//lotto):
        x=R.uniform(1,n-3,lotto);y=R.uniform(1,n-3,lotto);dx=np.zeros(lotto);dy=dx.copy();vel=np.ones(lotto);acqua=np.ones(lotto);s=np.zeros(lotto);viva=np.ones(lotto,bool)
        gy,gx=np.gradient(h)
        for p in range(passi):
            if not viva.any(): break
            h0=camp(h,x,y); dx=dx*inerzia-camp(gx,x,y)*(1-inerzia); dy=dy*inerzia-camp(gy,x,y)*(1-inerzia)
            l=np.hypot(dx,dy)+1e-9; dx/=l;dy/=l
            nx=np.clip(x+dx,1,n-3);ny=np.clip(y+dy,1,n-3)
            dh=camp(h,nx,ny)-h0
            c=np.maximum(-dh,.002)*vel*acqua*cap
            depo=np.where(dh>0,np.minimum(dh,s),np.maximum(s-c,0)*dep)
            scava=np.where((dh<=0)&(s<c),np.minimum((c-s)*ero,-dh),0)
            q=(depo-scava)*viva
            D=np.zeros_like(h); somma(D,x,y,q*.6)
            for ox,oy in((1,0),(-1,0),(0,1),(0,-1)): somma(D,np.clip(x+ox,1,n-3),np.clip(y+oy,1,n-3),q*.1)
            h+=np.clip(D,-.12,.12)
            somma(flusso,x,y,acqua*viva*.1); somma(sed_map,x,y,depo*viva)
            s=np.clip(s-depo+scava,0,8); vel=np.sqrt(np.clip(vel**2-dh*g,.01,16)); acqua*=1-evap
            viva&=(nx>1.5)&(nx<n-3.5)&(ny>1.5)&(ny<n-3.5); x,y=nx,ny
    return h,flusso,sed_map
if __name__=="__main__":
    n=512; h=fbm(n)*60; prima=h.copy(); h,f,s=erodi(h)
    h=gaussian_filter(h,.6)
    f=np.log1p(f);f/=np.percentile(f,99.7);s=gaussian_filter(s,1);s/=np.percentile(s,99.5)
    np.savez('dati/monti.npz',prima=prima,h=h,flusso=f.clip(0,1),sed=s.clip(0,1))
    print(np.ptp(prima),np.ptp(h),abs(h-prima).mean())
    from PIL import Image
    def ombra(a):
        gy,gx=np.gradient(a);v=(-gx-gy+1.2)/np.sqrt(gx**2+gy**2+1)/1.9;return (v.clip(0,1)*255).astype('u1')
    Image.fromarray(np.hstack([ombra(prima),ombra(h),(f.clip(0,1)*255).astype('u1'),(s.clip(0,1)*255).astype('u1')])).save('prove/erosione.png')
