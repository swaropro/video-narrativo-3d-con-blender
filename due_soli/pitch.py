import subprocess,sys,numpy as np
for f in sys.argv[1:]:
    a=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",f,"-ac","1","-ar","16000","-f","f32le","-"],capture_output=True).stdout,np.float32)
    P=[]
    for i in range(0,len(a)-1024,512):
        w=a[i:i+1024]*np.hanning(1024)
        if np.sqrt((w**2).mean())<.02: continue
        r=np.fft.irfft(abs(np.fft.rfft(w,4096))**2); r/=r[0]
        k=np.argmax(r[32:230])+32
        if r[k]>.5: P.append(16000/k)
    print(f,round(len(a)/16000,1),"s F0 mediana",np.percentile(P,[25,50,75]).round() if P else None)
