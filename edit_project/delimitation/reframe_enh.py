"""16:9 -> 9:16: face-following crop (full height, 608 px wide), Lanczos upscale to 1080x1920,
then GFPGAN 1.4 face restore blended at STRENGTH (same as the jaggery video).
Usage: python3 reframe_enh.py SRC OUT T0 T1 [STRENGTH]"""
import cv2, numpy as np, onnxruntime as ort, mediapipe as mp, sys, subprocess, json, time
from mediapipe.tasks.python import vision, BaseOptions
V,OUT=sys.argv[1],sys.argv[2]; T0=float(sys.argv[3]); T1=float(sys.argv[4])
STRENGTH=float(sys.argv[5]) if len(sys.argv)>5 else 0.85
FPS=30; W,H=1080,1920; CW=1080*9/16
tr=np.array(json.load(open('track.json'))); N=int(tr[:,0].max())+1
fx=np.interp(np.arange(N),tr[:,0],tr[:,1])
# camera-operator smoothing: 3 s Gaussian, then clamp inside the frame
k=np.exp(-0.5*(np.arange(-90,91)/30)**2); k/=k.sum()
cx=np.convolve(np.pad(fx,90,mode='edge'),k,'valid')
cx=np.clip(cx,CW/2,1920-CW/2)
json.dump(cx.tolist(),open('cropx.json','w'))
so=ort.SessionOptions(); so.intra_op_num_threads=2
sess=ort.InferenceSession('/root/models/gfpgan_1.4.onnx',so,providers=['CPUExecutionProvider'])
lm=vision.FaceLandmarker.create_from_options(vision.FaceLandmarkerOptions(
    base_options=BaseOptions(model_asset_path='/root/models/face_landmarker.task'),running_mode=vision.RunningMode.VIDEO,num_faces=1))
TPL=np.array([[192.98138,239.94708],[318.90277,240.1936],[256.63416,314.01935],[201.26117,371.41043],[313.08905,371.15118]],np.float32)
mask=np.zeros((512,512),np.float32); cv2.rectangle(mask,(40,40),(472,490),1,-1); mask=cv2.GaussianBlur(mask,(0,0),22)
def restore(crop):
    x=cv2.cvtColor(crop,cv2.COLOR_BGR2RGB).astype(np.float32)/255; x=((x-0.5)/0.5).transpose(2,0,1)[None]
    y=sess.run(['output'],{'input':x})[0][0].transpose(1,2,0)
    return cv2.cvtColor(np.clip((y*0.5+0.5)*255,0,255).astype(np.uint8),cv2.COLOR_RGB2BGR)
cap=cv2.VideoCapture(V); i=int(T0*FPS); cap.set(cv2.CAP_PROP_POS_FRAMES,i)
pr=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-',
    '-c:v','libx264','-preset','medium','-crf','10','-pix_fmt','yuv420p',OUT],stdin=subprocess.PIPE)
pts_s=None; t0=time.time(); n=0
while True:
    ok,src=cap.read()
    if not ok or i/FPS>=T1: break
    c=cx[min(i,N-1)]; x0=c-CW/2
    M0=np.float32([[W/CW,0,-x0*W/CW],[0,H/1080,0]])
    fr=cv2.warpAffine(src,M0,(W,H),flags=cv2.INTER_LANCZOS4)
    out=fr
    r=lm.detect_for_video(mp.Image(image_format=mp.ImageFormat.SRGB,data=cv2.cvtColor(fr,cv2.COLOR_BGR2RGB)),int(i*1000/FPS))
    if r.face_landmarks:
        L=r.face_landmarks[0]; P=lambda k:np.array([L[k].x*W,L[k].y*H])
        pts=np.array([(P(33)+P(133))/2,(P(362)+P(263))/2,P(1),P(61),P(291)],np.float32)
        pts_s=pts if pts_s is None or np.abs(pts-pts_s).max()>40 else 0.55*pts+0.45*pts_s
        M,_=cv2.estimateAffinePartial2D(pts_s,TPL,method=cv2.LMEDS)
        rest=restore(cv2.warpAffine(fr,M,(512,512),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT))
        Mi=cv2.invertAffineTransform(M)
        back=cv2.warpAffine(rest,Mi,(W,H),flags=cv2.INTER_CUBIC); m=cv2.warpAffine(mask,Mi,(W,H))[...,None]*STRENGTH
        out=(back*m+fr*(1-m)).astype(np.uint8); n+=1
    pr.stdin.write(out.tobytes()); i+=1
    if i%150==0: print(f't={i/FPS:.1f}s {(time.time()-t0)/max(n,1):.2f}s/face',flush=True)
pr.stdin.close(); pr.wait(); print('done',n,f'{time.time()-t0:.0f}s')
