import numpy as np, wave
SR=48000
def load(f):
    w=wave.open(f); return np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float64)/32768
def save(f,x):
    w=wave.open(f,'w'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(x,-1,1)*32767).astype(np.int16).tobytes()); w.close()
o=load('v3/orig48.wav'); c1=load('v3/c1.wav'); c2=load('v3/c2.wav')
def active(x):   # frames with speech
    fr=x[:len(x)//1024*1024].reshape(-1,1024); r=np.sqrt((fr**2).mean(1)); return fr[r>np.percentile(r,40)]
def ltas(x):
    fr=active(x)*np.hanning(1024); return np.sqrt((np.abs(np.fft.rfft(fr,axis=1))**2).mean(0))
fo=ltas(o); fn=ltas(np.concatenate([c1,c2]))
f=np.fft.rfftfreq(1024,1/SR); ratio=20*np.log10(fo/fn)
# smooth on log-frequency, clamp, flatten below 80 Hz / above 12k
sm=np.array([ratio[(f>=fc/1.26)&(f<=fc*1.26)].mean() if fc>0 else 0 for fc in f])
sm-=np.median(sm[(f>300)&(f<3000)]); sm=np.clip(sm,-9,9); sm[f<70]=np.minimum(sm[f<70],0); sm[f>12000]=np.clip(sm[f>12000],-9,3)
for b in (100,250,500,1000,2000,4000,8000): print(b,'Hz',round(float(np.interp(b,f,sm)),1),'dB')
def eq(x):
    X=np.fft.rfft(x); g=10**(np.interp(np.fft.rfftfreq(len(x),1/SR),f,sm)/20); return np.fft.irfft(X*g,len(x))
def rms_active(x): fr=active(x); return np.sqrt((fr**2).mean())
c1e=eq(c1); c2e=eq(c2)
target=rms_active(o)
c1e*=target/rms_active(c1e)*10**(-2.2/20); c2e*=target/rms_active(c2e)
def fade(x,ms=12):
    n=int(SR*ms/1000); x=x.copy(); x[:n]*=np.linspace(0,1,n); x[-n:]*=np.linspace(1,0,n); return x
FPS=30
fr=lambda n:int(round(n/FPS*SR))
A=o[:fr(602)]; C=o[fr(698):fr(2083)]; E=o[fr(2331):fr(3525)]
B=np.zeros(fr(130)); s=c1e[int(0.06*SR):int(4.30*SR)]; B[:len(s)]=fade(s)
D=np.zeros(fr(314)); s=c2e[int(0.06*SR):int(10.36*SR)]; D[:len(s)]=fade(s)
out=np.concatenate([fade(A,5),B,fade(C,5),D,fade(E,5)])
save('v3/speech.wav',out); print('len',len(out)/SR, 'B speech',(4.30-0.06),'of',130/30,' D speech',10.3,'of',314/30)
