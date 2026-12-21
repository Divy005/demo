"""Assemble the delimitation video (1080x1920, 30 fps) from:
  intro segments (hook/), face-enhanced 9:16 face clips (reframe_enh.py output, ENH-filtered),
  Manim scenes (anim_v.py), keyword captions (ASS), SFX (sfx_v.py) and the cleaned voice.
Output time = recording time (no speech is cut). Boundaries are frame-exact.
Usage: python3 assemble.py WORKDIR SRC.mp4 OUT.mp4
WORKDIR holds: seg_ab.mp4 seg_bills.mp4 seg_c2.mp4, face_*_e.mp4, scenes/<Name>.mp4, sfx.wav, track.json, cropx.json
"""
import sys, json, subprocess, os
import numpy as np, cv2

WD, SRC, OUT = sys.argv[1:4]
W, H, FPS = 1080, 1920, 30
N = 4057

# (out_frame_start, out_frame_end, file, frame offset in that file, kind)
SEG = [
    (0, 66, "seg_ab.mp4", 0, "anim"),
    (66, 172, "seg_bills.mp4", 0, "anim"),
    (172, 267, "seg_ab.mp4", 66, "anim"),
    (267, 330, "seg_c2.mp4", 0, "anim"),
    (330, 537, "face_1_e.mp4", -324, "face"),      # face_1 starts at 10.8 s
    (537, 1290, "scenes/Rooms.mp4", 0, "anim"),
    (1290, 1806, "scenes/India.mp4", 0, "anim"),
    (1806, 2058, "face_2_e.mp4", -1800, "face"),   # 60.0 s
    (2058, 2349, "scenes/Delim.mp4", 0, "anim"),
    (2349, 2796, "scenes/History.mp4", 0, "anim"),
    (2796, 2865, "face_3_e.mp4", -2790, "face"),   # 93.0 s
    (2865, 3468, "scenes/NewLaw.mp4", 0, "anim"),
    (3468, 3690, "scenes/Within.mp4", 0, "anim"),
    (3690, 3870, "face_4a_e.mp4", -3684, "face"),  # 122.8 s
    (3870, N, "face_4b_e.mp4", -3870, "face"),     # 129.0 s
]
# jump-zoom levels on the face (frame ranges), as on the jaggery video
ZOOM = [(330, 417, 1.0), (417, 537, 1.12), (1806, 1941, 1.08), (1941, 2058, 1.0), (2796, 2865, 1.12),
        (3690, 3774, 1.0), (3774, 3879, 1.1), (3879, 3993, 1.0), (3993, N, 1.12)]

tr = np.array(json.load(open(f"{WD}/track.json")))
fy = np.interp(np.arange(N), tr[:, 0], tr[:, 2]) * H / 1080
k = np.exp(-0.5 * (np.arange(-45, 46) / 15) ** 2)
fy = np.convolve(np.pad(fy, 45, mode="edge"), k / k.sum(), "valid")


class Reader:
    def __init__(self, path):
        self.cap = cv2.VideoCapture(path)
        self.pos = 0
        self.path = path

    def get(self, i):
        if i != self.pos:
            self.cap.set(cv2.CAP_PROP_POS_FRAMES, i)
            self.pos = i
        ok, fr = self.cap.read()
        self.pos += 1
        if not ok:  # a scene one frame short (Manim rounding): hold its last frame
            if getattr(self, "last", None) is None:
                raise RuntimeError(f"{self.path}: no frame {i}")
            return self.last.copy()
        self.last = fr
        if fr.shape[:2] != (H, W):
            fr = cv2.resize(fr, (W, H), interpolation=cv2.INTER_AREA)
        return fr


readers = {}
tmp = OUT + ".v.mp4"
ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                       "-c:v", "libx264", "-preset", "medium", "-crf", "12", "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
for f in range(N):
    s0, s1, name, off, kind = next(s for s in SEG if s[0] <= f < s[1])
    if name not in readers:
        readers[name] = Reader(f"{WD}/{name}")
    i = (f - s0) + off + (s0 if kind == "face" else 0)
    if kind == "anim":
        i = f - s0 + off
    fr = readers[name].get(i)
    if kind == "face":
        z = next((zz for a, b, zz in ZOOM if a <= f < b), 1.0)
        if z != 1.0:
            cy = fy[f] - 60
            hh = H / (2 * z)
            cy = min(max(cy, hh), H - hh)
            M = np.float32([[z, 0, W / 2 - z * W / 2], [0, z, H / 2 - z * cy]])
            fr = cv2.warpAffine(fr, M, (W, H), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REFLECT)
    pw = int(W * f / N)  # progress bar, as on the previous video
    cv2.rectangle(fr, (0, H - 14), (W, H), (30, 30, 30), -1)
    cv2.rectangle(fr, (0, H - 14), (pw, H), (0, 215, 255), -1)
    ff.stdin.write(fr.tobytes())
ff.stdin.close()
ff.wait()

# voice: gentle clean-up, then SFX underneath, then captions burned in
af = ("[0:a]aresample=48000,highpass=f=70,afftdn=nf=-28,acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120,"
      "loudnorm=I=-14:TP=-1.5:LRA=9,aresample=48000[v];[2:a]aresample=48000[s];[v][s]amix=inputs=2:normalize=0:duration=first,alimiter=limit=0.89[a]")
# corner logo for the whole video + name bar on the sign-off (both from brand/, same as the jaggery video)
SIGNOFF = 132.47  # lower.mov is 2.77 s; it slides in on "This is Divy on Zero Noise" and is gone by the last frame
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", SRC, "-i", tmp, "-i", f"{WD}/sfx.wav", "-loop", "1", "-i", f"{WD}/badge.png",
                "-itsoffset", str(SIGNOFF), "-i", f"{WD}/lower.mov", "-filter_complex",
                af + f";[1:v]ass={WD}/caps.ass[c];[c][3:v]overlay=0:0:shortest=1[b];[4:v]format=rgba[l];[b][l]overlay=0:0:eof_action=pass,format=yuv420p[vv]",
                "-map", "[vv]", "-map", "[a]", "-t", f"{N / FPS:.3f}",
                "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-maxrate", "12M", "-bufsize", "24M", "-pix_fmt", "yuv420p",
                "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", OUT], check=True)
print("done", OUT)
