from PIL import Image, ImageDraw, ImageFont, ImageFilter
import subprocess, math
D='/tmp/claude-0/s/904481835631/scratchpad/brand/'
W,H=1080,1920
logo=Image.open(D+'logo_vec_big.png').convert('RGBA')
# corner badge (static PNG)
b=Image.new('RGBA',(W,H),(0,0,0,0)); sz=86
sh=Image.new('RGBA',(sz+24,sz+24),(0,0,0,0)); ImageDraw.Draw(sh).ellipse([12,14,sz+12,sz+14],fill=(0,0,0,110)); sh=sh.filter(ImageFilter.GaussianBlur(5))
b.alpha_composite(sh,(48-12,250-12)); lg=logo.resize((sz,sz),Image.LANCZOS)
a=lg.getchannel('A').point(lambda v:int(v*0.92)); lg.putalpha(a); b.alpha_composite(lg,(48,250)); b.save(D+'badge.png')
# lower third animation
FB=lambda s: ImageFont.truetype('/usr/share/fonts/truetype/inter/Inter-Bold.ttf',s) if False else ImageFont.truetype(fc('Inter:bold'),s)
def fc(q): return subprocess.run(['fc-match','-f','%{file}',q],capture_output=True,text=True).stdout
f1=ImageFont.truetype(fc('Inter:bold'),50); f2=ImageFont.truetype(fc('Inter:medium'),29)
NF=83; p=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgba','-s',f'{W}x{H}','-r','30','-i','-','-c:v','qtrle','-pix_fmt','argb',D+'lower.mov'],stdin=subprocess.PIPE)
def ease(x): x=min(max(x,0),1); return 1-(1-x)**3
for i in range(NF):
    t=i/30; k=ease(t/0.45); out=1-ease((t-(NF/30-0.3))/0.3)
    fr=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(fr)
    x0=int(70-(1-k)*120); y0=1470; cw,chh=870,150
    alpha=int(255*k*out)
    card=Image.new('RGBA',(cw,chh),(0,0,0,0)); cd=ImageDraw.Draw(card)
    cd.rounded_rectangle([0,0,cw-1,chh-1],30,fill=(18,18,18,int(215))); cd.rounded_rectangle([0,0,10,chh-1],5,fill=(232,160,42,255))
    lg=logo.resize((112,112),Image.LANCZOS); card.alpha_composite(lg,(30,19))
    cd.text((168,30),'Divy Dobariya',font=f1,fill=(245,243,238,255))
    cd.text((170,94),'Zero Noise  ·  Health, Business & Geopolitics',font=f2,fill=(200,196,188,255))
    card.putalpha(card.getchannel('A').point(lambda v:int(v*alpha/255)))
    fr.alpha_composite(card,(x0,y0)); p.stdin.write(fr.tobytes())
p.stdin.close(); p.wait()
