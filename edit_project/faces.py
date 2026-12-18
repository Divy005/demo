# per-frame face center (sampled every 3 frames) using OpenCV's bundled Haar cascade -> faces.json
import cv2,json,sys
V=sys.argv[1]; cap=cv2.VideoCapture(V)
cc=cv2.CascadeClassifier(cv2.data.haarcascades+'haarcascade_frontalface_default.xml')
res={};i=0
while True:
    ok=cap.grab()
    if not ok: break
    if i%3==0:
        _,f=cap.retrieve(); s=cv2.resize(f,(270,480)); g=cv2.cvtColor(s,cv2.COLOR_BGR2GRAY)
        d=cc.detectMultiScale(g,1.1,5,minSize=(40,40))
        if len(d):
            x,y,w,h=max(d,key=lambda r:r[2]*r[3]); res[i]=[float((x+w/2)*4),float((y+h/2)*4),float(w*4)]
    i+=1
json.dump({'n':i,'faces':res},open('faces.json','w')); print(i,len(res))
