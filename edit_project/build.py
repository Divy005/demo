import json, numpy as np, wave, random
random.seed(4)
DUR=117.5
inserts=[[3.467,12.467],[63.167,71.267],[91.067,101.067]]
insert_cuts=[3.467,12.467,63.167,71.267,91.067,101.067]
jump_cuts=[18.433,26.067,28.833,37.667,60.067,77.833,105.9,112.1]   # talking-head take changes / sentence beats
# alternate framing between 1.0 and 1.12 at each talking cut (makes jump cuts look intentional)
bounds=sorted(set([0]+insert_cuts+jump_cuts+[DUR]))
framing=[];lvl=0
for a,b in zip(bounds,bounds[1:]):
    framing.append([a,b,[1.0,1.12][lvl%2]]); lvl+=1
# caption cues: (start,end,main,kicker,color,pos,size,sfx)
Y,R,G,W='&H0000D7FF&','&H003C3CFF&','&H0060E060&','&H00FFFFFF&'
LOW=1570; TOP=330
C=[
 (0.15,2.6,'JAGGERY vs SUGAR','',Y,TOP,118,'hit'),
 (2.70,5.0,'HEALTHY?','JAGGERY =',Y,LOW,150,'pop'),
 (8.60,10.8,'BLOOD SUGAR SPIKE','',R,LOW,104,'pop'),
 (14.9,16.4,'CALORIES','LET\'S COMPARE',Y,LOW,140,'pop'),
 (18.2,20.1,'383 KCAL','100g JAGGERY',Y,LOW,150,'pop'),
 (22.1,23.9,'400 KCAL','100g SUGAR',W,LOW,150,'pop'),
 (25.9,27.3,'NO DIFFERENCE','',R,LOW,124,'pop'),
 (28.85,30.4,'GI INDEX','',Y,LOW,150,'pop'),
 (37.7,39.6,'2 HOURS','WITHIN',Y,LOW,150,'pop'),
 (39.7,41.6,'BLOOD SUGAR','',R,LOW,130,'pop'),
 (46.5,48.6,'GLUCOSE','REFERENCE =',Y,LOW,140,'pop'),
 (57.9,59.3,'100','GI OF GLUCOSE',Y,LOW,190,'pop'),
 (64.0,65.9,'GI ≈ 85','JAGGERY',R,TOP,150,'pop'),
 (68.1,70.0,'GI ≈ 65','SUGAR',G,TOP,150,'pop'),
 (72.8,75.4,'25% FASTER','BLOOD SUGAR RISES',R,LOW,150,'ding'),
 (80.8,82.6,'MINERALS & IRON','"BUT JAGGERY HAS..."',Y,LOW,104,'pop'),
 (83.8,85.1,'YOU\'RE RIGHT','',G,LOW,130,'pop'),
 (93.5,95.0,'VERY LITTLE','THE AMOUNT IS',R,1775,140,'pop'),
 (96.4,98.6,'EAT A LOT','YOU\'D HAVE TO',Y,1775,140,'pop'),
 (98.7,100.9,'DAILY NEED','TO MEET YOUR',Y,1775,130,'pop'),
 (105.3,106.6,'A LITTLE BETTER','JAGGERY IS',G,LOW,112,'pop'),
 (110.8,112.1,'NOT A HEALTH FOOD','',R,LOW,104,'pop'),
 (112.7,115.0,'JAGGERY = SUGAR','',Y,LOW,116,'hit'),
]
punches=[{'s':s,'e':e,'z':1.18} for (s,e,m,k,c,p,z,f) in C if f in('hit','ding') or m in('NO DIFFERENCE','100','VERY LITTLE','NOT A HEALTH FOOD','383 KCAL')]
punches=[p for p in punches if not any(a<=p['s']<b for a,b in inserts)]
plan={'inserts':inserts,'framing':framing,'punches':punches,'cuts':insert_cuts,'flash':[72.8,112.7],'shakes':[72.8,112.7]}
json.dump(plan,open('plan.json','w'),indent=1)
def ts(t): h=int(t//3600); m=int(t%3600//60); s=t%60; return f"{h}:{m:02d}:{s:05.2f}"
ass=["[Script Info]","ScriptType: v4.00+","PlayResX: 1080","PlayResY: 1920","WrapStyle: 2","",
"[V4+ Styles]","Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
"Style: Main,Montserrat Black,140,&H00FFFFFF,&H00FFFFFF,&H00000000,&H90000000,-1,0,0,0,100,100,0,0,1,9,5,5,40,40,40,1",
"Style: Kick,Poppins ExtraBold,66,&H00FFFFFF,&H00FFFFFF,&H00000000,&H90000000,-1,0,0,0,100,100,2,0,1,6,3,5,40,40,40,1",
"","[Events]","Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]
for s,e,m,k,col,y,size,f in C:
    rot=random.choice([-3,-2,2,3])
    pop=r"{\fscx30\fscy30\t(0,110,\fscx115\fscy115)\t(110,190,\fscx100\fscy100)\fad(0,140)"
    ass.append(f"Dialogue: 1,{ts(s)},{ts(e)},Main,,0,0,0,,{pop}\\an5\\pos(540,{y})\\frz{rot}\\fs{size}\\1c{col}}}{m}")
    if k:
        ass.append(f"Dialogue: 0,{ts(s)},{ts(e)},Kick,,0,0,0,,{{\\fad(120,140)\\an5\\pos(540,{y-size*0.5-70:.0f})\\frz{rot}\\move(540,{y-size*0.5-40:.0f},540,{y-size*0.5-70:.0f},0,160)}}{k}")
open('caps.ass','w').write("\n".join(ass)+"\n")
# SFX track
SR=44100; tr=np.zeros(int(SR*DUR)+SR)
def ld(n):
    w=wave.open(n); return np.frombuffer(w.readframes(w.getnframes()),np.int16)/32768
S={n:ld(n+'.wav') for n in ['whoosh','pop','hit','ding']}
def add(n,t,g=1.0):
    a=int(t*SR); x=S[n]*g; tr[a:a+len(x)]+=x
for s,e,m,k,c,y,z,f in C: add(f,max(s-0.01,0),0.7 if f=='pop' else 0.9)
for c in insert_cuts: add('whoosh',c-0.2,0.9)
w=wave.open('sfx_track.wav','w'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((np.clip(tr,-1,1)*32767).astype(np.int16).tobytes()); w.close()
print(len(C),'captions',len(punches),'punches',len(framing),'framing blocks')
