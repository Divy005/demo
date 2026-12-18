import numpy as np, wave
SR=44100
def save(n,x):
    x=np.clip(x,-1,1); w=wave.open(n,'w'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x*32767).astype(np.int16).tobytes()); w.close()
rng=np.random.default_rng(1)
def whoosh(d=0.38):
    n=int(SR*d); t=np.arange(n)/SR; x=rng.standard_normal(n)
    # sweeping one-pole lowpass -> band-ish noise
    fc=np.interp(t,[0,d*0.6,d],[400,5000,1200]); y=np.zeros(n); a=0
    for i in range(n):
        k=1-np.exp(-2*np.pi*fc[i]/SR); a+=k*(x[i]-a); y[i]=a
    y-=np.convolve(y,np.ones(40)/40,'same')*0.6
    env=np.sin(np.pi*np.clip(t/d,0,1))**2
    return y/np.abs(y).max()*env*0.55
def pop(d=0.09):
    t=np.arange(int(SR*d))/SR; f=np.interp(t,[0,d],[1300,500]); ph=2*np.pi*np.cumsum(f)/SR
    return np.sin(ph)*np.exp(-t*45)*0.45
def hit(d=0.7):
    t=np.arange(int(SR*d))/SR; f=np.interp(t,[0,0.15,d],[110,55,45]); ph=2*np.pi*np.cumsum(f)/SR
    nz=rng.standard_normal(len(t))*np.exp(-t*60)*0.25
    return (np.sin(ph)*np.exp(-t*6)*0.8+nz)
def ding(d=0.5):
    t=np.arange(int(SR*d))/SR
    return (np.sin(2*np.pi*1568*t)+0.5*np.sin(2*np.pi*2349*t))*np.exp(-t*9)*0.22
save('whoosh.wav',whoosh()); save('pop.wav',pop()); save('hit.wav',hit()); save('ding.wav',ding()); print('ok')
