# Accurate replacement inserts: GI chart (8.1s) and jaggery-vs-sugar table (10s), 1080x1920 @30fps
import numpy as np, subprocess, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W,H,FPS=1080,1920,30
F=lambda n,s: ImageFont.truetype(f'/root/.fonts/{n}.ttf',s)
BG=(14,18,17); GRID=(26,32,30); TXT=(235,235,230); DIM=(140,148,144); ORANGE=(255,168,40); WHITE=(240,236,225); RED=(255,80,70); GREEN=(110,220,120)
def ease(x): x=min(max(x,0),1); return 1-(1-x)**3
def base():
    im=Image.new('RGB',(W,H),BG); d=ImageDraw.Draw(im)
    for x in range(0,W,60): d.line([(x,0),(x,H)],GRID,1)
    for y in range(0,H,60): d.line([(0,y),(W,y)],GRID,1)
    return im
def text(d,xy,s,f,fill,anchor='la',alpha=1):
    c=tuple(int(BG[i]+(fill[i]-BG[i])*alpha) for i in range(3)); d.text(xy,s,font=f,fill=c,anchor=anchor)
def writer(name):
    return subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-',
        '-c:v','libx264','-crf','12','-pix_fmt','yuv420p',name],stdin=subprocess.PIPE)
# ---------------- GI chart ----------------
def chart(dur=8.1):
    X0,X1,Y0,Y1=170,980,1480,620       # plot box (Y0 bottom)
    def px(tmin,v): return X0+(X1-X0)*tmin/120, Y0-(Y0-Y1)*v/100
    def curve(gi,tm):                  # illustrative 2h blood-sugar response, area ~ GI
        return gi*0.95*(tm/40)**1.6*np.exp(-1.6*(tm/40-1)) if tm>0 else 0
    T=np.linspace(0,120,241)
    series=[('Glucose (reference) = 100',100,DIM,0.0,0.4,True),('Jaggery  GI ≈ 84',84,ORANGE,0.3,2.3,False),('White sugar  GI ≈ 65',65,WHITE,4.4,6.2,False)]
    p=writer('gfx_chart.mp4')
    for fi in range(int(dur*FPS)):
        t=fi/FPS; im=base(); d=ImageDraw.Draw(im)
        a=ease(t/0.4)
        text(d,(W/2,470),'GLYCEMIC INDEX (GI)',F('Montserrat-900',58),TXT,'mm',a)
        text(d,(W/2,535),'How much blood sugar rises in 2 hours',F('Poppins-700',34),DIM,'mm',a)
        # axes
        d.line([(X0,Y1-30),(X0,Y0),(X1+20,Y0)],tuple(int(c*a+BG[i]*(1-a)) for i,c in enumerate(TXT)),4)
        for v in (0,25,50,75,100):
            x,y=px(0,v); text(d,(X0-18,y),str(v),F('Poppins-700',30),DIM,'rm',a)
            if v: d.line([(X0,y),(X1,y)],(34,42,40),2)
        for m in (0,30,60,90,120):
            x,y=px(m,0); text(d,(x,Y0+38),f'{m}',F('Poppins-700',30),DIM,'mm',a)
        text(d,((X0+X1)/2,Y0+90),'Minutes after eating',F('Poppins-700',32),DIM,'mm',a)
        for name,gi,col,s,e,dashed in series:
            k=ease((t-s)/(e-s))
            if k<=0: continue
            n=max(2,int(len(T)*k)); pts=[px(m,curve(gi,m)) for m in T[:n]]
            if dashed:
                for j in range(0,len(pts)-1,8): d.line(pts[j:j+5],col,4)
            else:
                glow=Image.new('RGB',(W,H),(0,0,0)); ImageDraw.Draw(glow).line(pts,col,14,joint='curve')
                im=Image.composite(im,im,Image.new('L',(W,H),255)); im=Image.blend(im,Image.composite(glow,im,glow.convert('L').point(lambda v:90 if v else 0)),1)
                d=ImageDraw.Draw(im); d.line(pts,col,7,joint='curve')
            if k>=0.98:
                pk=max(range(len(T)),key=lambda j:curve(gi,T[j])); x,y=px(T[pk],curve(gi,T[pk]))
                la=ease((t-e)/0.35); lab=name; f=F('Poppins-800',34)
                bw=d.textlength(lab,font=f)+36
                if not dashed:
                    d.ellipse([x-10,y-10,x+10,y+10],fill=col)
                    yy=y-60 if gi==84 else y+70
                    d.rounded_rectangle([x-bw/2,yy-30,x+bw/2,yy+30],14,fill=tuple(int(BG[i]+(c-BG[i])*la) for i,c in enumerate(col)))
                    text(d,(x,yy),lab,f,BG,'mm',la)
                else:
                    text(d,(X1-10,y-34),lab,F('Poppins-700',28),DIM,'rm',la)
        # comparison callout
        k=ease((t-6.5)/0.4)
        if k>0:
            f=F('Montserrat-900',46); s='84 vs 65 → about 30% higher'
            bw=d.textlength(s,font=f)+50; cx=W/2; cy=1660
            d.rounded_rectangle([cx-bw/2,cy-45,cx+bw/2,cy+45],22,outline=tuple(int(BG[i]+(c-BG[i])*k) for i,c in enumerate(RED)),width=5)
            text(d,(cx,cy),s,f,RED,'mm',k)
        text(d,(W/2,1800),'Curves are illustrative. GI values vary slightly by source.',F('Poppins-700',24),(95,102,99),'mm',a)
        p.stdin.write(im.tobytes())
    p.stdin.close(); p.wait()
# ---------------- table ----------------
def table(dur=10.0):
    rows=[('Calories','383 kcal','387 kcal',None),
          ('Glycemic index','≈ 84','≈ 65',None),
          ('Iron','2.6–11 mg','≈ 0 mg',None),
          ('Calcium','40–100 mg','≈ 1 mg',None)]
    p=writer('gfx_table.mp4')
    X=[90,450,770]; top=640; rh=130
    for fi in range(int(dur*FPS)):
        t=fi/FPS; im=base(); d=ImageDraw.Draw(im); a=ease(t/0.4)
        text(d,(W/2,440),'JAGGERY vs SUGAR',F('Montserrat-900',66),TXT,'mm',a)
        text(d,(W/2,515),'per 100 g',F('Poppins-700',36),DIM,'mm',a)
        hf=F('Poppins-800',40)
        text(d,(X[0],top),'',hf,DIM,'lm',a); text(d,(X[1]+130,top),'Jaggery',hf,ORANGE,'mm',a); text(d,(X[2]+130,top),'Sugar',hf,WHITE,'mm',a)
        d.line([(70,top+45),(W-70,top+45)],tuple(int(BG[i]+(c-BG[i])*a) for i,c in enumerate(DIM)),3)
        for r,(name,j,s,_) in enumerate(rows):
            k=ease((t-0.4-r*0.35)/0.4)
            if k<=0: continue
            y=top+45+rh*(r+0.5)+ (1-k)*40
            if r in (2,3) and t>2.6:      # highlight the mineral rows when he talks minerals
                hk=ease((t-2.6)/0.4); d.rounded_rectangle([60,y-rh/2+10,W-60,y+rh/2-10],18,fill=tuple(int(BG[i]+(c-BG[i])*0.18*hk) for i,c in enumerate(ORANGE)))
            text(d,(X[0],y),name,F('Poppins-700',42),TXT,'lm',k)
            text(d,(X[1]+130,y),j,F('Montserrat-900',46),ORANGE,'mm',k)
            text(d,(X[2]+130,y),s,F('Montserrat-900',46),WHITE,'mm',k)
            d.line([(70,y+rh/2),(W-70,y+rh/2)],(40,48,46),2)
        k=ease((t-4.6)/0.4)
        if k>0:
            cy=1330; f1=F('Montserrat-900',48); f2=F('Poppins-700',34)
            d.rounded_rectangle([90,cy-95,W-90,cy+95],26,outline=tuple(int(BG[i]+(c-BG[i])*k) for i,c in enumerate(RED)),width=5)
            text(d,(W/2,cy-30),'1 tsp jaggery < 5% of daily iron',f1,TXT,'mm',k)
            text(d,(W/2,cy+38),'You would need a lot of jaggery to matter',f2,DIM,'mm',k)
        text(d,(W/2,1500),'Approximate values. Sources: IFCT/NIN (India), USDA, GI tables.',F('Poppins-700',24),(95,102,99),'mm',a)
        p.stdin.write(im.tobytes())
    p.stdin.close(); p.wait()
chart(); table(); print('ok')
