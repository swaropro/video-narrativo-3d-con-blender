import film,cv2,numpy as np
o=film.leggi
film.leggi=lambda n,f: cv2.resize(cv2.imread("prove/strada/00950.png"),(540,960))[:,:,::-1] if n=="strada" else o(n,f)
for k in (733,735,736,737,738,745):
    q=np.asarray(film.quadro(k)[0]).astype(float); print(k,q.mean((0,1)).round(1), film.P.get(k))
