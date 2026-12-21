"""Bills beat of the delimitation intro (1080x1920, 30 fps, 90 frames = 3 s):
three Bill cover pages fly in over the House one by one, a yellow name label pops for each,
then a red CONTROVERSIAL stamp lands on the stack.
Bill names: PIB FAQ (16 Dec 2026) -- three Bills introduced in the Lok Sabha on 30 Nov 2026.
Cover pages are illustrations: they carry only the Bill's real title; body text is out-of-focus bars.
Usage: python3 intro_bills.py OUT.mp4 [house_still.png]
"""
import os, sys, subprocess
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

OUT = sys.argv[1]
STILL = sys.argv[2] if len(sys.argv) > 2 else None
W, H, FPS, N = 1080, 1920, 30, 90
F = os.path.expanduser("~/.fonts/")
rng = np.random.default_rng(21)

BILLS = [
    ("THE CONSTITUTION (ONE HUNDRED AND THIRTY-SECOND AMENDMENT) BILL, 2026", "The Constitution (132nd Amendment) Bill"),
    ("THE DELIMITATION (SECOND) BILL, 2026", "The Delimitation (Second) Bill"),
    ("THE UNION TERRITORIES LAWS (AMENDMENT) SECOND BILL, 2026", "The Union Territories Laws (Amendment) Second Bill"),
]
T_IN = [0, 9, 18]  # frame each page starts flying in
LAND = 10  # frames to land
STAMP_T = 46


def font(name, size):
    return ImageFont.truetype(F + name, size, layout_engine=ImageFont.Layout.RAQM)


def house():
    if STILL:
        im = cv2.cvtColor(cv2.imread(STILL), cv2.COLOR_BGR2RGB).astype(np.float32) / 255
        h, w = im.shape[:2]
        sc = max(W / w, H / h) * 1.08
        im = cv2.resize(im, (int(w * sc), int(h * sc)), interpolation=cv2.INTER_AREA)
    else:  # placeholder hemicycle, same look as intro_ab.py
        w, h = int(W * 1.3), int(H * 1.3)
        p = Image.new("RGB", (w, h), (14, 22, 20))
        d = ImageDraw.Draw(p)
        cx, cy = w * 0.5, h * 0.18
        for r in range(15):
            rad = 260 + r * 95
            n = int(rad / 16)
            for i in range(n):
                a = np.pi * (0.08 + 0.84 * i / n)
                if (i // 7) % 5 == 4:
                    continue
                x, y = cx + rad * np.cos(a), cy + rad * np.sin(a) * 1.25
                d.rounded_rectangle([x - 14, y - 9, x + 14, y + 9], 4, fill=(32, 78, 64))
                if rng.random() < 0.55:
                    c = (230, 225, 215) if rng.random() < 0.6 else (120, 90, 70)
                    d.ellipse([x - 9, y - 30, x + 9, y - 12], fill=c)
        d.rectangle([cx - 120, cy - 200, cx + 120, cy + 40], fill=(90, 70, 40))
        im = np.asarray(p.filter(ImageFilter.GaussianBlur(5))).astype(np.float32) / 255 * 0.8
    g = im.mean(axis=2, keepdims=True)  # mostly black-and-white, like an archive photo
    return (0.8 * g + 0.2 * im) * 0.62


def page(title):
    pw, ph = 900, 1272
    im = Image.new("RGB", (pw, ph), (247, 246, 242))
    d = ImageDraw.Draw(im)
    d.text((pw - 70, 90), "AS INTRODUCED IN LOK SABHA", font=font("PTSerif-Regular.ttf", 22), fill=(60, 60, 60), anchor="rs")
    tf = font("PTSerif-Bold.ttf", 40)
    words, lines, cur = title.split(), [], ""
    for wd in words:
        t = (cur + " " + wd).strip()
        if tf.getlength(t) > pw - 180:
            lines.append(cur)
            cur = wd
        else:
            cur = t
    lines.append(cur)
    y = 300
    for ln in lines:
        d.text((pw / 2, y), ln, font=tf, fill=(25, 25, 25), anchor="ms")
        y += 54
    y += 40
    d.text((pw / 2, y), "A", font=font("PTSerif-Regular.ttf", 28), fill=(40, 40, 40), anchor="ms")
    d.text((pw / 2, y + 44), "BILL", font=font("PTSerif-Bold.ttf", 30), fill=(40, 40, 40), anchor="ms")
    d.line([(pw / 2 - 60, y + 74), (pw / 2 + 60, y + 74)], fill=(80, 80, 80), width=2)
    body = Image.new("L", (pw, ph), 0)  # out-of-focus text bars
    bd = ImageDraw.Draw(body)
    yy = y + 130
    while yy < ph - 120:
        x0 = 90 + (40 if rng.random() < 0.15 else 0)
        x1 = pw - 90 - (rng.integers(0, 380) if rng.random() < 0.2 else rng.integers(0, 30))
        bd.rectangle([x0, yy, x1, yy + 9], fill=150)
        yy += 30 + (26 if rng.random() < 0.12 else 0)
    body = body.filter(ImageFilter.GaussianBlur(3.5))
    im = Image.composite(Image.new("RGB", (pw, ph), (90, 90, 90)), im, body)
    a = np.asarray(im).astype(np.float32) / 255
    return np.dstack([a, np.ones(a.shape[:2], np.float32)])


def label(text):
    size = 40
    while font("Inter-800.ttf", size).getlength(text) > 960:  # all three labels fit inside the 1080 frame
        size -= 1
    f = font("Inter-800.ttf", size)
    tw = f.getlength(text)
    L = Image.new("RGBA", (int(tw + 56), 86), (255, 224, 27, 255))
    ImageDraw.Draw(L).text((28, 43 + size * 0.36), text, font=f, fill=(10, 10, 10, 255), anchor="ls")
    return np.asarray(L).astype(np.float32) / 255


def stamp():
    f = font("PTSerif-Bold.ttf", 118)
    txt = "CONTROVERSIAL"
    tw = int(f.getlength(txt))
    w, h = tw + 80, 190
    L = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(L)
    d.rectangle([8, 8, w - 9, h - 9], outline=255, width=12)
    d.text((w / 2, h / 2 + 40), txt, font=f, fill=255, anchor="ms")
    a = np.asarray(L).astype(np.float32) / 255
    # worn rubber-stamp ink: knock out speckles
    n = cv2.resize(rng.random((h // 3, w // 3)).astype(np.float32), (w, h), interpolation=cv2.INTER_LINEAR)
    fine = rng.random((h, w)).astype(np.float32)
    a = a * np.clip((n - 0.18) * 3, 0, 1) * (fine > 0.12)
    a = cv2.GaussianBlur(a, (0, 0), 0.8)
    col = np.ones((h, w, 3), np.float32) * np.array([0.84, 0.07, 0.10], np.float32)
    return np.dstack([col, a * 0.92])


def ease(x):
    x = np.clip(x, 0, 1)
    return 1 - (1 - x) ** 3


def warp(src, scale, rot, cx, cy):
    h, w = src.shape[:2]
    M = cv2.getRotationMatrix2D((w / 2, h / 2), rot, scale)
    M[0, 2] += cx - w / 2
    M[1, 2] += cy - h / 2
    return cv2.warpAffine(src, M, (W, H), flags=cv2.INTER_AREA if scale < 1 else cv2.INTER_LINEAR)


def over(dst, wr, k=1.0):
    a = wr[..., 3:4] * k
    dst[:] = wr[..., :3] * a + dst * (1 - a)


HOUSE = house()
PAGES = [page(t) for t, _ in BILLS]
LABELS = [label(s) for _, s in BILLS]
STAMP = stamp()
# landing spots: a loose stack, front page last
SPOTS = [dict(x=520, y=760, rot=-5.0), dict(x=560, y=750, rot=3.5), dict(x=540, y=770, rot=-0.8)]
PS = 0.56
LY = [1268, 1372, 1476]

yy, xx = np.mgrid[0:H, 0:W]
vign = (1 - 0.42 * (((xx - W / 2) / (W / 1.3)) ** 2 + ((yy - H / 2) / (H / 1.3)) ** 2))[..., None].astype(np.float32)
ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                       "-i", "-", "-c:v", "libx264", "-crf", "14", "-preset", "slow", "-pix_fmt", "yuv420p", OUT], stdin=subprocess.PIPE)

for f in range(N):
    z = 1.0 + 0.05 * f / N
    hh, hw = HOUSE.shape[:2]
    shake = 0
    if 0 <= f - STAMP_T - 3 < 6:
        shake = 7 * np.exp(-(f - STAMP_T - 3) / 2) * (1 if (f % 2) else -1)
    M = np.float32([[z, 0, W / 2 - z * hw / 2], [0, z, H / 2 - z * hh / 2 + shake]])
    fr = cv2.warpAffine(HOUSE, M, (W, H), borderMode=cv2.BORDER_REFLECT)

    # dark band with thin red rules behind the labels (as in a news lower third)
    if f >= T_IN[0] + LAND:
        k = ease((f - T_IN[0] - LAND) / 6)
        fr[1225:1600] = fr[1225:1600] * (1 - 0.55 * k)
        fr[1221:1225] = fr[1221:1225] * (1 - k) + np.array([0.8, 0.1, 0.1]) * k
        fr[1600:1604] = fr[1600:1604] * (1 - k) + np.array([0.8, 0.1, 0.1]) * k

    for i, pg in enumerate(PAGES):
        p = (f - T_IN[i]) / LAND
        if p < 0:
            continue
        e = ease(p)
        sp = SPOTS[i]
        cx = sp["x"] + (1 - e) * (260 if i % 2 else -260)
        cy = sp["y"] + (1 - e) * 1100
        rot = sp["rot"] + (1 - e) * (18 if i % 2 else -18)
        s = PS * (1 + 0.12 * (1 - e))
        wr = warp(pg, s, rot, cx, cy)
        sh = cv2.GaussianBlur(wr[..., 3], (0, 0), 18 + 20 * (1 - e))
        sh = np.roll(sh, (int(18 + 40 * (1 - e)), int(10)), axis=(0, 1))[..., None]
        fr = fr * (1 - 0.5 * sh)
        over(fr, wr)
        lt = f - (T_IN[i] + LAND - 2)  # label pops as the page lands
        if lt >= 0:
            q = min(1, lt / 5)
            sc = 1.0 + 0.10 * (1 - ease(q))
            lw = warp(LABELS[i], sc, 0, W / 2, LY[i])
            over(fr, lw, min(1, lt / 3))

    t = f - STAMP_T
    if t >= 0:  # stamp slams down
        q = min(1, t / 4)
        sc = 1.0 + 0.9 * (1 - q) ** 2
        wr = warp(STAMP, sc * 0.92, 8, 540, 900)
        over(fr, wr, q)

    fr = fr * vign
    fr = fr + cv2.resize(rng.normal(0, 0.015, (H // 2, W // 2)).astype(np.float32), (W, H))[..., None]
    img = (np.clip(fr, 0, 1) * 255).astype(np.uint8)
    if not STILL:
        cv2.putText(img, "PLACEHOLDER - Sansad TV still", (40, 300), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (150, 150, 150), 2, cv2.LINE_AA)
    ff.stdin.write(img.tobytes())
ff.stdin.close()
ff.wait()
