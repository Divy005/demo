"""Keyword captions (face parts only), same look as the jaggery video: straight, pop-in, no sound.
Usage: python3 caps_v.py OUT.ass"""
import sys
Y, R = '&H0000D7FF&', '&H003C3CFF&'
LOW = 1570
C = [  # start, end, main, kicker, colour, size
    (11.36, 13.60, 'DELIMITATION BILL?', 'WHAT IS', Y, 104),
    (15.20, 17.85, 'SAME VALUE?', 'EVERY VOTE =', Y, 132),
    (61.40, 64.60, 'NOT SAME', 'YOUR VOTE VALUE =', R, 140),
    (64.80, 68.50, 'ONE VOTE, ONE VALUE', '', Y, 92),
    (93.30, 95.45, '3 MAIN POINTS', '', Y, 120),
    (123.10, 125.80, 'WHAT DO YOU THINK?', '', Y, 100),
    (129.40, 131.85, 'FAIR BALANCE?', '', Y, 124),
]
def ts(t): return f"{int(t//3600)}:{int(t%3600//60):02d}:{t%60:05.2f}"
ass = ["[Script Info]", "ScriptType: v4.00+", "PlayResX: 1080", "PlayResY: 1920", "WrapStyle: 2", "",
       "[V4+ Styles]",
       "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
       "Style: Main,Montserrat Black,140,&H00FFFFFF,&H00FFFFFF,&H00000000,&H90000000,-1,0,0,0,100,100,0,0,1,9,5,5,40,40,40,1",
       "Style: Kick,Poppins ExtraBold,66,&H00FFFFFF,&H00FFFFFF,&H00000000,&H90000000,-1,0,0,0,100,100,2,0,1,6,3,5,40,40,40,1",
       "", "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]
for s, e, m, k, col, size in C:
    pop = r"{\fscx30\fscy30\t(0,110,\fscx115\fscy115)\t(110,190,\fscx100\fscy100)\fad(0,140)"
    ass.append(f"Dialogue: 1,{ts(s)},{ts(e)},Main,,0,0,0,,{pop}\\an5\\pos(540,{LOW})\\fs{size}\\1c{col}}}{m}")
    if k:
        ass.append(f"Dialogue: 0,{ts(s)},{ts(e)},Kick,,0,0,0,,{{\\fad(120,140)\\an5\\move(540,{LOW-size*0.5-40:.0f},540,{LOW-size*0.5-70:.0f},0,160)}}{k}")
open(sys.argv[1], 'w').write("\n".join(ass) + "\n")
print(len(C), 'captions')
