"""4.5-7 s of the delimitation intro (1080x1920, 30 fps, 75 frames): the user's own screenshots of real news
articles, shown unedited with the outlet credited. Each card slides in, the camera pushes in on the key
figure and a red underline draws on under it (marking only; the article text is never changed).
Usage: python3 intro_c.py SHOT_DIR OUT.mp4
SHOT_DIR holds sandesh.png and ie850.png (crops of the user's screenshots: masthead + headline, no photos).
"""
import os, sys, subprocess
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

SD, OUT = sys.argv[1], sys.argv[2]
W, H, FPS = 1080, 1920, 30
rng = np.random.default_rng(5)
MONO = ImageFont.truetype(os.path.expanduser("~/.fonts/IBMPlexMono-Medium.ttf"), 30)

# start frame, file, underline (x0, x1, y) in screenshot px, credit line
CARDS = [
    dict(t=0, f="sandesh.png", hl=(80, 556, 488, 622), ul=(1555, 1915, 634), credit="Source: Sandesh · 3 Dec 2026"),
    dict(t=32, f="ie850.png", hl=(300, 388, 818, 458), ul=(1112, 1555, 452), credit="Source: The Indian Express"),
]
SCALE = 0.5  # card width on screen = 1000 px
CY = 860


def load(c):
    im = cv2.cvtColor(cv2.imread(f"{SD}/{c['f']}"), cv2.COLOR_BGR2RGB).astype(np.float32) / 255
    h, w = im.shape[:2]
    r = 28  # rounded corners
    m = np.zeros((h, w), np.uint8)
    cv2.rectangle(m, (r, 0), (w - r, h), 255, -1)
    cv2.rectangle(m, (0, r), (w, h - r), 255, -1)
    for cx, cy in [(r, r), (w - r, r), (r, h - r), (w - r, h - r)]:
        cv2.circle(m, (cx, cy), r, 255, -1, cv2.LINE_AA)
    rgba = np.dstack([im, m.astype(np.float32) / 255])
    bg = cv2.GaussianBlur(cv2.resize(im, (W, int(W * h / w * 2.2))), (0, 0), 40)
    bg = cv2.resize(bg, (int(H * 1.2 * w / h), int(H * 1.2)))
    bh, bw = bg.shape[:2]
    bg = bg[(bh - H) // 2:(bh - H) // 2 + H, (bw - W) // 2:(bw - W) // 2 + W] * 0.22
    cr = Image.new("RGBA", (W, 60), (0, 0, 0, 0))
    ImageDraw.Draw(cr).text((48, 40), c["credit"], font=MONO, fill=(235, 235, 235, 230), anchor="ls")
    return rgba, bg.astype(np.float32), np.asarray(cr).astype(np.float32) / 255


for c in CARDS:
    c["rgba"], c["bg"], c["cr"] = load(c)


def ease(x):
    x = np.clip(x, 0, 1)
    return 1 - (1 - x) ** 3


def smooth(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


yy, xx = np.mgrid[0:H, 0:W]
vign = (1 - 0.4 * (((xx - W / 2) / (W / 1.3)) ** 2 + ((yy - H / 2) / (H / 1.3)) ** 2))[..., None].astype(np.float32)
ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                       "-i", "-", "-c:v", "libx264", "-crf", "14", "-preset", "slow", "-pix_fmt", "yuv420p", OUT], stdin=subprocess.PIPE)

for f in range(63):  # 8.9-11.0 s of the recording
    c = CARDS[1] if f >= CARDS[1]["t"] else CARDS[0]
    g = f - c["t"]
    fr = c["bg"].copy()
    img = c["rgba"].copy()
    hx0, hy0, hx1, hy1 = c["hl"]  # yellow highlighter sweeps over "Delimitation Bill" first
    q = smooth((g - 3) / 8)
    if q > 0:
        xe = int(hx0 + (hx1 - hx0) * q)
        img[hy0:hy1, hx0:xe, :3] *= np.array([1.0, 0.91, 0.30], np.float32)
    h, w = img.shape[:2]
    x0, x1, uy = c["ul"]
    p = smooth((g - 13) / 10)  # then the red underline draws on under the number
    if p > 0:
        xe = int(x0 + (x1 - x0) * p)
        cv2.line(img, (x0, uy), (xe, uy), (0.86, 0.12, 0.12, 1.0), 9, cv2.LINE_AA)

    # card placement (world), then camera push-in towards the underlined figure
    slide = 1 - ease(g / 9)
    s = SCALE
    cx, cy = W / 2, CY + 260 * slide
    tx, ty = cx + (((x0 + x1) / 2) - w / 2) * s, cy + (uy - h / 2) * s  # target point in world
    z = 1 + 0.4 * smooth((g - 4) / 26)
    # keep the target drifting toward the frame centre as we zoom
    k = smooth((g - 4) / 26)
    ox, oy = (W / 2 - tx) * k * 0.45, (CY - ty) * k * 0.4
    A = np.float32([[s, 0, cx - w * s / 2], [0, s, cy - h * s / 2]])
    A = np.vstack([A, [0, 0, 1]])
    Z = np.float32([[z, 0, tx - z * tx + ox], [0, z, ty - z * ty + oy], [0, 0, 1]])
    M = (Z @ A)[:2]
    L, R = M[0, 2], M[0, 0] * w + M[0, 2]  # once the card is wider than the frame, never show a gap at its sides
    if R - L > W:
        M[0, 2] += -L if L > 0 else (W - R if R < W else 0)

    a = cv2.warpAffine(img[..., 3], M, (W, H), flags=cv2.INTER_LINEAR)
    sh = np.roll(cv2.GaussianBlur(a, (0, 0), 22), 24, axis=0)[..., None]
    fr = fr * (1 - 0.6 * sh)
    wr = cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_AREA if z * s < 1 else cv2.INTER_LINEAR)
    al = wr[..., 3:4] * min(1, g / 4 + 0.25)
    fr = wr[..., :3] * al + fr * (1 - al)

    fr = fr * vign
    cr = c["cr"]
    y0 = 1640
    fr[y0:y0 + 60] = cr[..., :3] * cr[..., 3:4] + fr[y0:y0 + 60] * (1 - cr[..., 3:4])
    fr = fr + cv2.resize(rng.normal(0, 0.012, (H // 2, W // 2)).astype(np.float32), (W, H))[..., None]
    ff.stdin.write((np.clip(fr, 0, 1) * 255).astype(np.uint8).tobytes())
ff.stdin.close()
ff.wait()
