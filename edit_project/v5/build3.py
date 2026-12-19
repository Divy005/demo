import json, numpy as np, wave
FPS=30; DUR=3625/FPS
def f(n): return n/FPS
anims=[[f(489),f(732)],[f(1032),f(1382)],[f(1552),f(1809)],[f(1929),f(2431)],[f(2832),f(3132)]]
broll=[[3.467,12.467]]
inserts=broll+anims
def shift(t):  # original timeline -> new timeline
    return t if t<f(602) else (t+34/FPS if t<f(2083) else t+100/FPS)
jump=[18.433]+[shift(x) for x in (26.067,28.833,60.067,105.9,112.1)]
bounds=sorted(set([0]+[x for a in inserts for x in a]+jump+[DUR]))
framing=[]; lvl=0
for a,b in zip(bounds,bounds[1:]):
    if any(s<=a<e for s,e in inserts): framing.append([a,b,1.0]); continue
    framing.append([a,b,[1.0,1.1][lvl%2]]); lvl+=1
Y,R,G,W='&H0000D7FF&','&H003C3CFF&','&H0060E060&','&H00FFFFFF&'
LOW=1570; TOP=330
C=[ # (orig start, orig end, main, kicker, colour, y, size)
 (0.15,2.6,'JAGGERY vs SUGAR','',Y,TOP,118),
 (2.70,5.0,'HEALTHY?','JAGGERY =',Y,LOW,150),
 (8.60,10.8,'BLOOD SUGAR SPIKE','',R,LOW,104),
 (14.9,16.25,'CALORIES','LET\'S COMPARE',Y,LOW,140),
 (25.9,27.3,'NO DIFFERENCE','',R,LOW,124),
 (28.85,30.4,'GI INDEX','',Y,LOW,150),
 (46.5,48.6,'GLUCOSE','REFERENCE =',Y,LOW,140),
 (80.8,82.6,'MINERALS & IRON','"BUT JAGGERY HAS..."',Y,LOW,104),
 (83.8,85.1,'YOU\'RE RIGHT','',G,LOW,130),
 (105.3,106.6,'A LITTLE BETTER','JAGGERY IS',G,LOW,112),
 (110.8,112.1,'NOT A HEALTH FOOD','',R,LOW,104),
 (112.7,113.95,'JAGGERY = SUGAR','',Y,LOW,116),
]
C=[(shift(s),shift(e),*r) for s,e,*r in C]
for s,e,m,*_ in C: assert not any(a<s<b or a<e<b for a,b in anims), m
punches=[{'s':s,'e':e,'z':1.15} for s,e,m,*_ in C if m in('JAGGERY vs SUGAR','NO DIFFERENCE','NOT A HEALTH FOOD','JAGGERY = SUGAR')]
plan={'inserts':inserts,'kb':broll,'framing':framing,'punches':punches,'cuts':[3.467,12.467],'whip':0.18,'whipblur':28,'cutflash':0.0,
      'flash':[],'shakes':[],'hookshake':6}
json.dump(plan,open('plan.json','w'),indent=1)
def ts(t): return f"{int(t//3600)}:{int(t%3600//60):02d}:{t%60:05.2f}"
ass=["[Script Info]","ScriptType: v4.00+","PlayResX: 1080","PlayResY: 1920","WrapStyle: 2","",
"[V4+ Styles]","Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
"Style: Main,Montserrat Black,140,&H00FFFFFF,&H00FFFFFF,&H00000000,&H90000000,-1,0,0,0,100,100,0,0,1,9,5,5,40,40,40,1",
"Style: Kick,Poppins ExtraBold,66,&H00FFFFFF,&H00FFFFFF,&H00000000,&H90000000,-1,0,0,0,100,100,2,0,1,6,3,5,40,40,40,1",
"","[Events]","Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]
for s,e,m,k,col,y,size in C:
    pop=r"{\fscx30\fscy30\t(0,110,\fscx115\fscy115)\t(110,190,\fscx100\fscy100)\fad(0,140)"
    ass.append(f"Dialogue: 1,{ts(s)},{ts(e)},Main,,0,0,0,,{pop}\\an5\\pos(540,{y})\\fs{size}\\1c{col}}}{m}")
    if k: ass.append(f"Dialogue: 0,{ts(s)},{ts(e)},Kick,,0,0,0,,{{\\fad(120,140)\\an5\\move(540,{y-size*0.5-40:.0f},540,{y-size*0.5-70:.0f},0,160)}}{k}")
open('caps3.ass','w').write("\n".join(ass)+"\n")
SR=48000; tr=np.zeros(int(SR*DUR)+SR)
w=wave.open('whoosh.wav'); x=np.frombuffer(w.readframes(w.getnframes()),np.int16)/32768
x=np.interp(np.arange(0,len(x),44100/SR),np.arange(len(x)),x)
for c in plan['cuts']: a=int((c-0.2)*SR); tr[a:a+len(x)]+=x*0.4
o=wave.open('sfx3.wav','w'); o.setnchannels(1); o.setsampwidth(2); o.setframerate(SR); o.writeframes((np.clip(tr,-1,1)*32767).astype(np.int16).tobytes()); o.close()
print(len(C),'captions',len(punches),'punches',[ (round(a,2),round(b,2)) for a,b in anims])
