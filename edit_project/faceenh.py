import cv2, numpy as np, onnxruntime as ort, mediapipe as mp, sys, subprocess, json, time
from mediapipe.tasks.python import vision, BaseOptions
V,OUT,MODEL=sys.argv[1],sys.argv[2],sys.argv[3]
T0=float(sys.argv[4]) if len(sys.argv)>4 else 0; T1=float(sys.argv[5]) if len(sys.argv)>5 else 1e9
STRENGTH=float(sys.argv[6]) if len(sys.argv)>6 else 0.8
FPS=30; W,H=1080,1920
inserts=json.load(open('plan.json'))['inserts']
so=ort.SessionOptions(); so.intra_op_num_threads=2
sess=ort.InferenceSession(f'/root/models/{MODEL}.onnx',so,providers=['CPUExecutionProvider'])
lm=vision.FaceLandmarker.create_from_options(vision.FaceLandmarkerOptions(
    base_options=BaseOptions(model_asset_path='/root/models/face_landmarker.task'),running_mode=vision.RunningMode.VIDEO,num_faces=1))
TPL=np.array([[192.98138,239.94708],[318.90277,240.1936],[256.63416,314.01935],[201.26117,371.41043],[313.08905,371.15118]],np.float32)
# feathered mask in 512 space
mask=np.zeros((512,512),np.float32); cv2.rectangle(mask,(40,40),(472,490),1,-1)
mask=cv2.GaussianBlur(mask,(0,0),22)
def restore(crop):
    x=cv2.cvtColor(crop,cv2.COLOR_BGR2RGB).astype(np.float32)/255; x=(x-0.5)/0.5; x=x.transpose(2,0,1)[None]
    feed={'input':x}
    if MODEL=='codeformer': feed['weight']=np.array(0.7,np.float64) if sess.get_inputs()[1].type=='tensor(double)' else np.array(0.7,np.float32)
    y=sess.run(['output'],feed)[0][0].transpose(1,2,0)
    y=np.clip((y*0.5+0.5)*255,0,255).astype(np.uint8); return cv2.cvtColor(y,cv2.COLOR_RGB2BGR)
cap=cv2.VideoCapture(V); cap.set(cv2.CAP_PROP_POS_FRAMES,int(T0*FPS)); i=int(T0*FPS)
pr=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-',
    '-c:v','libx264','-preset','medium','-crf','10','-pix_fmt','yuv420p',OUT],stdin=subprocess.PIPE)
pts_s=None; t0=time.time(); n=0
while True:
    ok,fr=cap.read()
    if not ok or i/FPS>=T1: break
    t=i/FPS; out=fr
    if not any(a<=t<b for a,b in inserts):
        r=lm.detect_for_video(mp.Image(image_format=mp.ImageFormat.SRGB,data=cv2.cvtColor(fr,cv2.COLOR_BGR2RGB)),int(t*1000))
        if r.face_landmarks:
            L=r.face_landmarks[0]; P=lambda k:np.array([L[k].x*W,L[k].y*H])
            pts=np.array([(P(33)+P(133))/2,(P(362)+P(263))/2,P(1),P(61),P(291)],np.float32)
            pts_s=pts if pts_s is None or np.abs(pts-pts_s).max()>40 else 0.55*pts+0.45*pts_s   # temporal smoothing
            M,_=cv2.estimateAffinePartial2D(pts_s,TPL,method=cv2.LMEDS)
            crop=cv2.warpAffine(fr,M,(512,512),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)
            rest=restore(crop)
            Mi=cv2.invertAffineTransform(M)
            back=cv2.warpAffine(rest,Mi,(W,H),flags=cv2.INTER_CUBIC)
            m=cv2.warpAffine(mask,Mi,(W,H))[...,None]*STRENGTH
            out=(back*m+fr*(1-m)).astype(np.uint8); n+=1
    pr.stdin.write(out.tobytes()); i+=1
    if i%150==0: print(f't={t:.1f}s  {(time.time()-t0)/max(n,1):.2f}s/face',flush=True)
pr.stdin.close(); pr.wait(); print('done',i,'faces',n,f'{time.time()-t0:.0f}s')
