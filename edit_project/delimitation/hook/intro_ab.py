"""First 4.5 s of the delimitation intro (1080x1920, 30 fps):
  0-75   "30 November 2026" types on over Parliament shot A
  75-135 "1 December 2026:" + red "LOK SABHA માં PASS" box over Parliament shot B
Until real Sansad TV clips arrive, a dark blurred hemicycle stands in as a placeholder.
Usage: python3 intro_ab.py OUT.mp4 [shotA.mp4 shotB.mp4]
"""
import os, sys, subprocess
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

OUT = sys.argv[1]
SHOTS = sys.argv[2:4] if len(sys.argv) >= 4 else None
W, H, FPS = 1080, 1920, 30
FA, FB = 75, 60
F = os.path.expanduser("~/.fonts/")
rng = np.random.default_rng(11)


def placeholder(mirror, zoom):
    """Dark, defocused hemicycle of green benches with warm 'people' blobs."""
    w, h = int(W * 1.3), int(H * 1.3)
    im = Image.new("RGB", (w, h), (14, 22, 20))
    d = ImageDraw.Draw(im)
    cx, cy = w * 0.5, h * 0.18
    for r in range(15):
        rad = 260 + r * 95
        n = int(rad / 16)
        for i in range(n):
            a = np.pi * (0.08 + 0.84 * i / n)
            if (i // 7) % 5 == 4:
                continue  # aisles
            x, y = cx + rad * np.cos(a), cy + rad * np.sin(a) * 1.25
            d.rounded_rectangle([x - 14, y - 9, x + 14, y + 9], 4, fill=(32, 78, 64))
            if rng.random() < 0.55:
                c = (230, 225, 215) if rng.random() < 0.6 else (120, 90, 70)
                d.ellipse([x - 9, y - 30, x + 9, y - 12], fill=c)
    d.rectangle([cx - 120, cy - 200, cx + 120, cy + 40], fill=(90, 70, 40))  # Speaker's chair
    im = im.filter(ImageFilter.GaussianBlur(9))
    a = np.asarray(im).astype(np.float32) / 255 * 0.55
    if mirror:
        a = a[:, ::-1]
    s = zoom
    a = cv2.resize(a, None, fx=s, fy=s, interpolation=cv2.INTER_CUBIC)
    return a


def shot_frames(path, n):
    cap = cv2.VideoCapture(path)
    out = []
    while len(out) < n:
        ok, fr = cap.read()
        if not ok:
            break
        fr = cv2.cvtColor(fr, cv2.COLOR_BGR2RGB).astype(np.float32) / 255
        h, w = fr.shape[:2]
        sc = max(W / w, H / h) * 1.06
        fr = cv2.resize(fr, (int(w * sc), int(h * sc)), interpolation=cv2.INTER_AREA)
        out.append(cv2.GaussianBlur(fr, (0, 0), 5) * 0.5)
    while len(out) < n:
        out.append(out[-1])
    return out


def crop(src, f, n, z0=1.0, z1=1.05):
    """Slow push-in on a large source image."""
    z = z0 + (z1 - z0) * f / n
    h, w = src.shape[:2]
    cw, ch = W / z, H / z
    x0, y0 = (w - cw) / 2, (h - ch) / 2
    M = np.float32([[W / cw, 0, -x0 * W / cw], [0, H / ch, -y0 * H / ch]])
    return cv2.warpAffine(src, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)


def font(name, size, wght=None):
    f = ImageFont.truetype(F + name, size, layout_engine=ImageFont.Layout.RAQM)
    if wght:
        try:
            f.set_variation_by_axes([wght])
        except Exception:
            pass
    return f


DATE = font("Inter-800.ttf", 92)
BOXL = font("Inter-800.ttf", 82)
BOXG = font("NotoSansGujarati.ttf", 80, 800)
MONO = font("IBMPlexMono-Medium.ttf", 26)


def text_layer(txt, y, cursor):
    """White date line centred at y, with soft dark shadow; returns RGBA float."""
    full_w = DATE.getlength(txt_full[0])
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(L)
    x = (W - full_w) / 2
    d.text((x, y), txt, font=DATE, fill=(255, 255, 255, 255), anchor="ls")
    if cursor:
        cx = x + DATE.getlength(txt) + 10
        d.rectangle([cx, y - 82, cx + 7, y + 14], fill=(255, 255, 255, 255))
    a = np.asarray(L).astype(np.float32) / 255
    sh = cv2.GaussianBlur(a[..., 3], (0, 0), 14)[..., None]
    glow = cv2.GaussianBlur(a[..., 3], (0, 0), 30)[..., None]
    return a, sh, glow


def box_layer():
    parts = [("LOK SABHA ", BOXL), ("માં", BOXG), (" PASS", BOXL)]
    tw = sum(f.getlength(t) for t, f in parts)
    pad_x, bh = 34, 124
    L = Image.new("RGBA", (int(tw + 2 * pad_x), bh), (226, 29, 52, 255))
    d = ImageDraw.Draw(L)
    x = pad_x
    for t, f in parts:
        d.text((x, bh * 0.70), t, font=f, fill=(255, 255, 255, 255), anchor="ls")
        x += f.getlength(t)
    return np.asarray(L).astype(np.float32) / 255


BOX = box_layer()


def over(dst, rgba, x, y, scale=1.0):
    h, w = rgba.shape[:2]
    M = np.float32([[scale, 0, x - w * scale / 2], [0, scale, y - h * scale / 2]])
    wr = cv2.warpAffine(rgba, M, (W, H), flags=cv2.INTER_LINEAR)
    a = wr[..., 3:4]
    dst[:] = wr[..., :3] * a + dst * (1 - a)


if SHOTS:
    bgA, bgB = shot_frames(SHOTS[0], FA), shot_frames(SHOTS[1], FB)
else:
    pa, pb = placeholder(False, 1.0), placeholder(True, 1.25)
    bgA = [crop(pa, f, FA) for f in range(FA)]
    bgB = [crop(pb, f, FB, 1.02, 1.07) for f in range(FB)]

yy, xx = np.mgrid[0:H, 0:W]
vign = (1 - 0.45 * (((xx - W / 2) / (W / 1.3)) ** 2 + ((yy - H / 2) / (H / 1.3)) ** 2))[..., None].astype(np.float32)

ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                       "-i", "-", "-c:v", "libx264", "-crf", "14", "-preset", "slow", "-pix_fmt", "yuv420p", OUT], stdin=subprocess.PIPE)

for f in range(FA + FB):
    if f < FA:
        fr = bgA[f].copy()
        txt_full = ["30 November 2026"]
        n = int(np.clip((f - 6) / 2.0, 0, len(txt_full[0])))
        y = 1000
    else:
        g = f - FA
        fr = bgB[g].copy()
        txt_full = ["1 December 2026:"]
        n = int(np.clip((g - 3) / 1.5, 0, len(txt_full[0])))
        y = 900
    txt = txt_full[0][:n]
    typing = n < len(txt_full[0])
    cursor = typing or (f // 12) % 2 == 0
    if f >= FA and (f - FA) > 40:
        cursor = False  # box takes over
    a, sh, glow = text_layer(txt, y, cursor)
    fr[:] = fr * (1 - 0.55 * sh) + 0.10 * glow
    fr[:] = a[..., :3] * a[..., 3:4] + fr * (1 - a[..., 3:4])

    if f >= FA:
        g = f - FA
        t = g - 30  # box pops after the date has typed
        if t >= 0:
            p = min(1, t / 6)
            sc = 1.12 - 0.12 * (1 - (1 - p) ** 3)
            b = BOX.copy()
            b[..., 3] *= min(1, t / 3)
            over(fr, b, W / 2, 1040, sc)

    fr = fr * vign
    fr = fr + cv2.resize(rng.normal(0, 0.02, (H // 2, W // 2)).astype(np.float32), (W, H))[..., None]
    img = (np.clip(fr, 0, 1) * 255).astype(np.uint8)
    if not SHOTS:  # mark the stand-in so nobody mistakes it for the final
        cv2.putText(img, "PLACEHOLDER - Sansad TV clip", (40, 300), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (150, 150, 150), 2, cv2.LINE_AA)
    ff.stdin.write(img.tobytes())
ff.stdin.close()
ff.wait()
