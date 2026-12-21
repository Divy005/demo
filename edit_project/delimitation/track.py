import cv2, numpy as np, mediapipe as mp, json, sys
from mediapipe.tasks.python import vision, BaseOptions
V=sys.argv[1]
lm=vision.FaceLandmarker.create_from_options(vision.FaceLandmarkerOptions(
    base_options=BaseOptions(model_asset_path='/root/models/face_landmarker.task'),running_mode=vision.RunningMode.VIDEO,num_faces=1))
cap=cv2.VideoCapture(V); i=0; out=[]
while True:
    ok,fr=cap.read()
    if not ok: break
    sm=cv2.resize(fr,(960,540))
    r=lm.detect_for_video(mp.Image(image_format=mp.ImageFormat.SRGB,data=cv2.cvtColor(sm,cv2.COLOR_BGR2RGB)),int(i*1000/30))
    if r.face_landmarks:
        L=r.face_landmarks[0]; out.append([i,L[1].x*1920,L[1].y*1080,abs(L[33].x-L[263].x)*1920])
    i+=1
json.dump(out,open('track.json','w')); print('frames',i,'faces',len(out))
