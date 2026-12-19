import cv2, json, numpy as np, subprocess, sys, math, wave
V=sys.argv[1]; plan=json.load(open('plan.json')); OUT=sys.argv[2]
T0=float(sys.argv[3]) if len(sys.argv)>3 else 0; T1=float(sys.argv[4]) if len(sys.argv)>4 else 1e9
FPS=30; W,H=1080,1920
faces={int(k):v for k,v in json.load(open('faces.json'))['faces'].items()}
cap=cv2.VideoCapture(V); N=int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
inserts=plan['inserts']            # [[s,e],...] no face, no face-zoom
def in_insert(t): return any(s<=t<e for s,e in inserts)
# --- smoothed face centre track
cx=np.full(N,np.nan); cy=np.full(N,np.nan)
for k,(x,y,w) in faces.items():
    if k<N: cx[k]=x; cy[k]=y
idx=np.arange(N); ok=~np.isnan(cx)
cx=np.interp(idx,idx[ok],cx[ok]); cy=np.interp(idx,idx[ok],cy[ok])
def smooth(a,r=20):
    k=np.ones(2*r+1)/(2*r+1); p=np.pad(a,r,mode='edge'); return np.convolve(p,k,'valid')
cx=smooth(cx); cy=smooth(cy)
def ease(x): x=min(max(x,0),1); return x*x*(3-2*x)
def back(x,s=1.7):
    x=min(max(x,0),1)-1; return x*x*((s+1)*x+s)+1
# --- zoom curve
base=np.ones(N)
for s,e,z in plan['framing']:      # jump-cut framing levels
    base[int(s*FPS):int(e*FPS)]=z
punch=np.zeros(N)
for p in plan['punches']:           # {s,e,z}
    a,b=int(p['s']*FPS),int(p['e']*FPS)
    for i in range(max(a-2,0),min(b+8,N)):
        t=i/FPS
        up=back((t-p['s'])/0.22); down=1-ease((t-p['e'])/0.25)
        punch[i]=max(punch[i],(p['z']-1)*min(up,down))
cuts=plan['cuts']; TR=6
flash=set(int(round(c*FPS)) for c in plan.get('flash',[]))
ff=['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-',
    '-c:v','libx264','-preset','medium','-crf','10','-pix_fmt','yuv420p',OUT]
pr=subprocess.Popen(ff,stdin=subprocess.PIPE)
f0=int(T0*FPS); cap.set(cv2.CAP_PROP_POS_FRAMES,f0); i=f0
DUR=N/FPS
while True:
    okk,fr=cap.read()
    if not okk or i/FPS>=T1: break
    t=i/FPS
    ins=in_insert(t)
    z=(1.0 if ins else base[i])+(0 if ins else punch[i])
    if ins: z=1.0+(0.04*((t-[s for s,e in inserts if s<=t<e][0])/8) if any(a<=t<b for a,b in plan.get('kb',inserts)) else 0)
    ccx,ccy=(W/2,H/2) if ins else (cx[i],cy[i]+60)
    # whip-zoom transition around cuts
    blur=0; bright=0
    for c in cuts:
        d=i-c*FPS
        if -TR<=d<0:  q=(d+TR)/TR; z*=1+plan.get('whip',0.35)*q**2; blur=int(plan.get('whipblur',60)*q**2)
        elif 0<=d<TR: q=1-d/TR; z*=1+plan.get('whip',0.35)*q**2; blur=max(blur,int(plan.get('whipblur',60)*q**2))
        if abs(d)<1.5: bright=plan.get('cutflash',0.55) if d>=0 else plan.get('cutflash',0.55)*0.5
    # hook shake (first 0.6s)
    sx=sy=0
    if t<0.6: a=(0.6-t)/0.6*plan.get('hookshake',14); sx=a*math.sin(t*90); sy=a*math.cos(t*73)
    for s in plan.get('shakes',[]):
        if s<=t<s+0.35: a=(s+0.35-t)/0.35*10; sx+=a*math.sin(t*95); sy+=a*math.cos(t*80)
    # crop centre clamp
    hw,hh=W/(2*z),H/(2*z); ccx=min(max(ccx,hw),W-hw); ccy=min(max(ccy,hh),H-hh)
    M=np.array([[z,0,W/2-z*ccx+sx],[0,z,H/2-z*ccy+sy]],np.float32)
    out=cv2.warpAffine(fr,M,(W,H),flags=cv2.INTER_LANCZOS4,borderMode=cv2.BORDER_REFLECT)
    if blur>2:
        k=np.zeros((blur*2+1,1),np.float32); k[:,0]=1/(blur*2+1)   # vertical whip blur
        out=cv2.filter2D(cv2.resize(out,(W//2,H//2)),-1,k); out=cv2.resize(out,(W,H))
    if bright: out=cv2.addWeighted(out,1-bright,np.full_like(out,255),bright,0)
    if i in flash: out=cv2.addWeighted(out,0.35,np.full_like(out,255),0.65,0)
    # progress bar
    pw=int(W*t/DUR); cv2.rectangle(out,(0,H-14),(W,H),(30,30,30),-1); cv2.rectangle(out,(0,H-14),(pw,H),(0,215,255),-1)
    pr.stdin.write(out.tobytes()); i+=1
pr.stdin.close(); pr.wait(); print('frames',i-f0)
