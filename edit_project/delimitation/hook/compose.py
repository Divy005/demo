"""Compose the 10 s newspaper hook (1080x1920, 30 fps) from the clipping PNGs made by shoot.js.
Usage: python3 compose.py ASSET_DIR OUT.mp4 [intro]
"intro" makes the 2.5 s cut used at 4.5-7 s of the date-led intro: c1, then c2 with its highlight, then the ticker.
"""
import sys, json, subprocess
import numpy as np, cv2

A, OUT = sys.argv[1], sys.argv[2]
W, H, FPS, N = 1080, 1920, 30, 300
rng = np.random.default_rng(3)


def load(name):
    im = cv2.imread(f"{A}/{name}", cv2.IMREAD_UNCHANGED).astype(np.float32) / 255
    return im[..., [2, 1, 0, 3]]  # BGRA -> RGBA


# ---------- desk: dark walnut, procedural grain, warm top light ----------
def desk(w, h):
    base = rng.normal(0, 1, (h // 8, w // 64)).astype(np.float32)
    base = cv2.resize(base, (w, h), interpolation=cv2.INTER_CUBIC)
    fine = cv2.GaussianBlur(rng.normal(0, 1, (h, w)).astype(np.float32), (0, 0), sigmaX=18, sigmaY=0.8)
    g = 0.6 * base + 0.4 * fine / fine.std()
    g = (np.sin(g * 3.2) + 1) / 2
    col = np.array([0.20, 0.13, 0.09]) * (0.75 + 0.35 * g[..., None])
    yy, xx = np.mgrid[0:h, 0:w]
    light = 1.15 - 0.75 * np.sqrt(((xx - w * 0.45) / w) ** 2 + ((yy - h * 0.3) / h) ** 2)
    return np.clip(col * light[..., None], 0, 1).astype(np.float32)


DESK = desk(int(W * 1.25), int(H * 1.25))

clips = {k: load(f"{k}.png") for k in ["c1", "c2", "c3"]}
hls = {k: load(f"{k}_hl.png") for k in ["c1", "c2"]}
boxes = json.load(open(f"{A}/boxes.json"))
tlab, trun = load("tlab.png"), load("trun.png")

# position (frame px, centre), base scale, final rotation (deg), drop frame, highlight frame
SPEC = {
    "c1": dict(pos=(545, 600), s=0.52, rot=-2.2, t=4, hl=34),
    "c2": dict(pos=(520, 1130), s=0.55, rot=2.6, t=70, hl=104),
    "c3": dict(pos=(560, 1720), s=0.6, rot=-3.0, t=182, hl=None),
}
TICK_T = 222
INTRO = len(sys.argv) > 3 and sys.argv[3] == "intro"
if INTRO:
    N = 75
    SPEC = {"c1": dict(pos=(545, 600), s=0.52, rot=-2.2, t=0, hl=None),
            "c2": dict(pos=(520, 1130), s=0.55, rot=2.6, t=12, hl=30)}
    TICK_T = 46


def ease_out(x):
    x = np.clip(x, 0, 1)
    return 1 - (1 - x) ** 3


def affine(scale, rot, cx, cy, sw, sh):
    M = cv2.getRotationMatrix2D((sw / 2, sh / 2), rot, scale)
    M[0, 2] += cx - sw / 2
    M[1, 2] += cy - sh / 2
    return M


def camera(f):
    z = 1.0 + 0.07 * (f / N)  # slow push-in
    dx = 10 * np.sin(f / 47)  # handheld drift
    dy = 8 * np.sin(f / 61 + 1)
    u = np.clip((f - 135) / 55.0, 0, 1)  # pan down the desk to make room for the third clipping
    dy += -600 * (u * u * (3 - 2 * u))
    for k, sp in SPEC.items():  # small bump when a clip lands
        d = f - (sp["t"] + 9)
        if 0 <= d < 8:
            dy += 6 * np.exp(-d / 2.5) * np.cos(d * 1.6)
    return z, dx, dy


def to_frame(pt, z, dx, dy):
    return ((pt[0] - W / 2) * z + W / 2 + dx, (pt[1] - H / 2) * z + H / 2 + dy)


def over(dst, src_rgba, M):
    warped = cv2.warpAffine(src_rgba, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
    a = warped[..., 3:4]
    dst[:] = warped[..., :3] * a + dst * (1 - a)
    return warped


def shadow(dst, src_rgba, M, off, blur, strength):
    a = cv2.warpAffine(src_rgba[..., 3], M, (W, H), flags=cv2.INTER_LINEAR)
    a = cv2.GaussianBlur(a, (0, 0), blur)
    a = np.roll(a, (int(off[1]), int(off[0])), axis=(0, 1))[..., None] * strength
    dst[:] = dst * (1 - a)


tmp = OUT + ".raw.mp4"
ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                       "-i", "-", "-c:v", "libx264", "-crf", "12", "-preset", "slow", "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
yy, xx = np.mgrid[0:H, 0:W]
vign = (1 - 0.38 * (((xx - W / 2) / (W / 1.4)) ** 2 + ((yy - H / 2) / (H / 1.4)) ** 2))[..., None].astype(np.float32)
prev = None
for f in range(N):
    z, dx, dy = camera(f)
    dh, dw = DESK.shape[:2]
    ox, oy = (dw - W) / 2 - dx, (dh - H) / 2 - dy
    Md = np.float32([[z, 0, -ox * z + (1 - z) * W / 2], [0, z, -oy * z + (1 - z) * H / 2]])
    fr = cv2.warpAffine(DESK, Md, (W, H), borderMode=cv2.BORDER_REFLECT)

    for k, sp in SPEC.items():
        p = (f - sp["t"]) / 10.0
        if p < 0:
            continue
        e = ease_out(p)
        lift = 1 - e  # 1 = in the air, 0 = on the desk
        img = clips[k]
        if sp["hl"] is not None and f >= sp["hl"]:  # highlighter swipe, left to right over 9 frames
            w = np.clip((f - sp["hl"]) / 9.0, 0, 1)
            bx, by, bw, bh = boxes[k]
            x1 = int(bx + bw * w)
            img = img.copy()
            y0, y1, x0 = int(by), int(by + bh), int(bx)
            img[y0:y1, x0:x1] = hls[k][y0:y1, x0:x1]
        sh, sw = img.shape[:2]
        cx, cy = to_frame((sp["pos"][0], sp["pos"][1] - 40 * lift), z, dx, dy)
        scale = sp["s"] * z * (1 + 0.22 * lift)
        rot = sp["rot"] + 7 * lift * (1 if k != "c2" else -1)
        M = affine(scale, rot, cx, cy, sw, sh)
        shadow(fr, img, M, off=(10 + 40 * lift, 16 + 60 * lift), blur=6 + 22 * lift, strength=0.55 - 0.25 * lift)
        if lift > 0.02:  # fade in while falling
            tmp_fr = fr.copy()
            over(tmp_fr, img, M)
            a = min(1, p * 2.2)
            fr = tmp_fr * a + fr * (1 - a)
        else:
            over(fr, img, M)

    if f >= TICK_T:  # breaking-news strip: slides up, label fixed, text scrolls
        e = ease_out((f - TICK_T) / 9.0)
        s = 0.5
        y = 1450 + (1 - e) * 170
        lw = tlab.shape[1] * s
        Mr = np.float32([[s, 0, lw - (f - TICK_T) * 9.0], [0, s, y]])
        Ml = np.float32([[s, 0, 0], [0, s, y]])
        band = np.zeros((H, W), np.float32)
        band[int(y):int(y + tlab.shape[0] * s)] = 1
        fr[:] = fr * (1 - 0.35 * cv2.GaussianBlur(np.roll(band, 10, axis=0), (0, 0), 8)[..., None])
        fr[int(y) + 3:int(y + trun.shape[0] * s), :] = np.array([0.957, 0.945, 0.918])
        over(fr, trun, Mr)
        over(fr, tlab, Ml)

    fr = fr * vign
    grain = rng.normal(0, 0.018, (H // 2, W // 2)).astype(np.float32)
    fr = fr + cv2.resize(grain, (W, H))[..., None]
    if prev is not None:  # a touch of motion blur
        fr = 0.82 * fr + 0.18 * prev
    prev = fr
    ff.stdin.write((np.clip(fr, 0, 1) * 255).astype(np.uint8).tobytes())
ff.stdin.close()
ff.wait()
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp, "-vf", "eq=contrast=1.04:saturation=1.05", "-c:v", "libx264", "-crf", "16",
                "-preset", "slow", "-pix_fmt", "yuv420p", "-movflags", "+faststart", OUT], check=True)
