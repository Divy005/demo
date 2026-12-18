"""Channel mascots, drawn in code so they look identical in every video and can lip-sync.

Each character: draw_<id>(t, amp) -> RGBA image (360 x 420), where t is time in seconds and
amp (0..1) is how loud the voice is right now (opens the mouth).
Design notes for each character live in characters/<id>.md at the repo root.
"""
import math

from PIL import Image, ImageDraw

CW, CH = 360, 420
S = 2  # supersampling


class _Blend:
    """ImageDraw stand-in that blends translucent colours instead of punching holes."""

    def __init__(self, img):
        self.img = img
        self.d = ImageDraw.Draw(img)

    def __getattr__(self, name):
        method = getattr(self.d, name)

        def call(*args, **kw):
            cols = [kw.get("fill"), kw.get("outline")]
            if any(isinstance(c, tuple) and len(c) == 4 and c[3] < 255 for c in cols):
                layer = Image.new("RGBA", self.img.size, (0, 0, 0, 0))
                getattr(ImageDraw.Draw(layer), name)(*args, **kw)
                self.img.alpha_composite(layer)
            else:
                method(*args, **kw)
        return call


class Pen:
    def __init__(self):
        self.img = Image.new("RGBA", (CW * S, CH * S), (0, 0, 0, 0))
        self.d = _Blend(self.img)

    def ell(self, x0, y0, x1, y1, **kw):
        if "width" in kw:
            kw["width"] = int(kw["width"] * S)
        self.d.ellipse([x0 * S, y0 * S, x1 * S, y1 * S], **kw)

    def circ(self, x, y, r, **kw):
        self.ell(x - r, y - r, x + r, y + r, **kw)

    def line(self, pts, fill, width):
        self.d.line([(x * S, y * S) for x, y in pts], fill=fill, width=int(width * S), joint="curve")

    def poly(self, pts, **kw):
        if "width" in kw:
            kw["width"] = int(kw["width"] * S)
        self.d.polygon([(x * S, y * S) for x, y in pts], **kw)

    def rrect(self, box, r, **kw):
        if "width" in kw:
            kw["width"] = int(kw["width"] * S)
        self.d.rounded_rectangle([v * S for v in box], radius=r * S, **kw)

    def arc(self, box, a0, a1, fill, width):
        self.d.arc([v * S for v in box], a0, a1, fill=fill, width=int(width * S))

    def done(self):
        return self.img.reduce(S)


def blinking(t, period=3.4, offset=0.0):
    return ((t + offset) % period) < 0.12


def eyes(p, cx, cy, gap, r, t, pupil=(30, 30, 40), look=(4, 0), period=3.4):
    for ex in (cx - gap, cx + gap):
        if blinking(t, period):
            p.line([(ex - r, cy), (ex + r, cy)], (30, 30, 40), 6)
        else:
            p.circ(ex, cy, r, fill=(255, 255, 255))
            p.circ(ex + look[0], cy + look[1] + 2, r * 0.5, fill=pupil)
            p.circ(ex + look[0] + r * 0.2, cy + look[1] - r * 0.2, r * 0.18, fill=(255, 255, 255))


def mouth(p, cx, cy, amp, w=44, dark=(80, 20, 40), tongue=(240, 100, 120), smile=(60, 20, 30)):
    if amp < 0.08:
        p.arc([cx - w * 0.6, cy - 18, cx + w * 0.6, cy + 12], 20, 160, smile, 6)
        return
    mh, mw = 6 + 40 * amp, w + 8 * amp
    p.ell(cx - mw / 2, cy - mh / 2, cx + mw / 2, cy + mh / 2, fill=dark)
    if mh > 22:
        p.ell(cx - mw / 3, cy + mh / 2 - 14, cx + mw / 3, cy + mh / 2 - 2, fill=tongue)


def shadow(p, cx=180, y=400, w=110):
    p.ell(cx - w, y - 10, cx + w, y + 10, fill=(0, 0, 0, 60))


# --------------------------------------------------------------------------- Folio (Smart Methods)

def draw_folio(t, amp):
    """Folio: a living spiral notebook with round glasses, a pencil behind the 'ear',
    a red bookmark-ribbon tail and a page corner that flips while it thinks."""
    p = Pen()
    bob = 5 * math.sin(t * 2.6) - 8 * amp
    shadow(p)
    x0, y0, x1, y1 = 75, 95 + bob, 285, 370 + bob
    # ribbon tail
    sway = 14 * math.sin(t * 3)
    p.line([(230, y1 - 10), (240 + sway * 0.5, y1 + 18), (232 + sway, y1 + 32)], (220, 50, 60), 12)
    # legs
    for lx in (140, 220):
        p.line([(lx, y1 - 5), (lx, 392)], (40, 35, 90), 10)
        p.ell(lx - 18, 384, lx + 14, 398, fill=(40, 35, 90))
    # pages edge + cover
    p.rrect([x0 + 10, y0 + 8, x1 + 8, y1 + 6], 22, fill=(250, 248, 240))
    p.rrect([x0, y0, x1, y1], 22, fill=(61, 52, 139), outline=(35, 28, 95), width=5)
    # flipping page corner
    flip = (math.sin(t * 1.7) + 1) / 2
    c = 40 + 25 * flip
    p.poly([(x1, y0 + 4), (x1 - c, y0 + 4), (x1, y0 + 4 + c)], fill=(255, 255, 255))
    # spiral rings
    for i in range(7):
        ry = y0 + 25 + i * 37
        p.ell(x0 - 16, ry - 9, x0 + 16, ry + 9, outline=(200, 200, 210), width=5)
    # pencil behind the top corner
    p.line([(x1 - 60, y0 - 30), (x1 + 25, y0 + 30)], (255, 200, 60), 16)
    p.poly([(x1 + 25, y0 + 30), (x1 + 38, y0 + 50), (x1 + 15, y0 + 40)], fill=(240, 210, 170))
    p.line([(x1 - 60, y0 - 30), (x1 - 50, y0 - 23)], (240, 120, 140), 16)
    # face: round glasses
    cx, cy = 182, 200 + bob
    eyes(p, cx, cy, 45, 26, t, look=(3, 0))
    for ex in (cx - 45, cx + 45):
        p.circ(ex, cy, 36, outline=(255, 214, 10), width=6)
    p.line([(cx - 9, cy - 4), (cx + 9, cy - 4)], (255, 214, 10), 6)
    p.circ(cx - 80, cy + 55, 13, fill=(255, 130, 160, 140))
    p.circ(cx + 80, cy + 55, 13, fill=(255, 130, 160, 140))
    mouth(p, cx, cy + 75, amp, dark=(30, 20, 60), tongue=(240, 110, 140), smile=(250, 240, 255))
    return p.done()


# --------------------------------------------------------------------------- Boxley (Business Models)

def draw_boxley(t, amp):
    """Boxley: a cardboard shop-box with a striped awning hat, packing-tape stripe, a gold
    monocle, and a coin it keeps flipping. It 'unboxes' how companies make money."""
    p = Pen()
    bob = 5 * math.sin(t * 2.4) - 8 * amp
    shadow(p)
    x0, y0, x1, y1 = 70, 140 + bob, 290, 370 + bob
    for lx in (130, 230):
        p.line([(lx, y1 - 4), (lx, 392)], (90, 60, 30), 11)
        p.rrect([lx - 20, 382, lx + 18, 398], 8, fill=(60, 40, 25))
    # arms + coin flip
    p.line([(x0 + 5, y0 + 120), (x0 - 40, y0 + 170)], (150, 100, 55), 12)
    hand_x, hand_y = x1 + 40, y0 + 90
    p.line([(x1 - 5, y0 + 120), (hand_x, hand_y)], (150, 100, 55), 12)
    ph = (t * 1.2) % 1.0
    coin_y = hand_y - 20 - 150 * 4 * ph * (1 - ph)
    squeeze = abs(math.cos(t * 9))
    p.ell(hand_x - 20 * squeeze - 2, coin_y - 20, hand_x + 20 * squeeze + 2, coin_y + 20,
          fill=(255, 200, 40), outline=(200, 140, 20), width=3)
    # box body
    p.rrect([x0, y0, x1, y1], 10, fill=(205, 150, 90), outline=(150, 100, 55), width=5)
    p.rrect([175, y0, 195, y1], 0, fill=(225, 190, 130))
    # awning hat (scalloped stripes)
    ay = y0 - 28
    for i in range(6):
        col = (230, 57, 70) if i % 2 == 0 else (255, 255, 255)
        ax = x0 - 15 + i * 41.5
        p.poly([(ax, ay - 40), (ax + 41.5, ay - 40), (ax + 41.5, ay + 10), (ax, ay + 10)], fill=col)
        p.ell(ax, ay - 8, ax + 41.5, ay + 30, fill=col)
    p.rrect([x0 - 20, ay - 52, x1 + 20, ay - 36], 6, fill=(120, 30, 40))
    # face
    cx, cy = 182, 245 + bob
    eyes(p, cx, cy, 48, 25, t, period=3.9)
    p.circ(cx + 48, cy, 35, outline=(255, 200, 40), width=6)        # monocle
    p.line([(cx + 80, cy + 15), (cx + 95, cy + 70), (cx + 85, cy + 100)], (255, 200, 40), 3)
    p.line([(cx - 72, cy - 42), (cx - 28, cy - 50)], (110, 70, 35), 7)  # eyebrows
    p.line([(cx + 26, cy - 52), (cx + 72, cy - 46)], (110, 70, 35), 7)
    mouth(p, cx, cy + 68, amp, dark=(90, 30, 20), smile=(110, 60, 30))
    return p.done()


# --------------------------------------------------------------------------- Quirk (Curious Science)

def draw_quirk(t, amp):
    """Quirk: a teal water-droplet scientist with lab goggles pushed up on its forehead,
    an electron that orbits it, and bubbles that rise when it gets excited."""
    p = Pen()
    bob = 6 * math.sin(t * 3) - 10 * amp
    shadow(p)
    cx, cy, r = 180, 265 + bob, 115
    # bubbles
    for i in range(4):
        ph = (t * 0.6 + i * 0.25) % 1.0
        bx = 60 + i * 80 + 10 * math.sin(t * 2 + i)
        p.circ(bx, 380 - 330 * ph, 6 + 4 * i % 3, outline=(180, 240, 235, int(200 * (1 - ph))), width=3)
    # orbit (back half)
    oa = t * 2.2
    ex, ey = cx + 170 * math.cos(oa), cy - 10 + 55 * math.sin(oa)
    if math.sin(oa) < 0:
        p.circ(ex, ey, 12, fill=(255, 214, 10))
    p.ell(cx - 170, cy - 65, cx + 170, cy + 45, outline=(255, 255, 255, 120), width=3)
    # droplet body
    p.poly([(cx, cy - r - 85), (cx - r * 0.78, cy - r * 0.55), (cx + r * 0.78, cy - r * 0.55)], fill=(46, 196, 182))
    p.circ(cx, cy, r, fill=(46, 196, 182))
    p.ell(cx - 70, cy - 70, cx - 30, cy - 10, fill=(255, 255, 255, 90))  # shine
    # goggles on forehead
    gy = cy - 70
    p.line([(cx - r + 5, gy + 10), (cx + r - 5, gy + 10)], (40, 50, 70), 12)
    for gx in (cx - 38, cx + 38):
        p.circ(gx, gy, 27, fill=(150, 220, 255, 220), outline=(40, 50, 70), width=7)
    # face
    eyes(p, cx, cy + 5, 40, 24, t, look=(3, 0), period=3.1)
    p.circ(cx - 72, cy + 45, 12, fill=(255, 150, 175))
    p.circ(cx + 72, cy + 45, 12, fill=(255, 150, 175))
    mouth(p, cx, cy + 58, amp, dark=(20, 60, 70), smile=(20, 80, 80))
    # tiny feet
    for fx in (cx - 45, cx + 45):
        p.ell(fx - 22, cy + r - 12, fx + 22, cy + r + 10, fill=(30, 150, 140))
    # orbit (front half)
    if math.sin(oa) >= 0:
        p.circ(ex, ey, 12, fill=(255, 214, 10))
    return p.done()


# --------------------------------------------------------------------------- Lumi (Kids Stories)

def draw_lumi(t, amp):
    """Lumi: a fluffy lavender moth storyteller with spotted peach wings, feathery antennae
    and a little glowing lantern it carries through every bedtime story."""
    p = Pen()
    bob = 8 * math.sin(t * 2.0) - 6 * amp
    shadow(p, w=90)
    cx, cy = 180, 230 + bob
    flap = 0.85 + 0.15 * math.sin(t * 7)
    # wings
    for side in (-1, 1):
        wx = cx + side * 95 * flap
        p.ell(wx - 85 * flap, cy - 130, wx + 85 * flap, cy + 20, fill=(255, 214, 165), outline=(230, 160, 110), width=4)
        p.ell(wx - 55 * flap, cy + 0, wx + 55 * flap, cy + 110, fill=(255, 190, 150), outline=(230, 160, 110), width=4)
        p.circ(wx, cy - 60, 20, fill=(180, 150, 230))
        p.circ(wx, cy + 55, 12, fill=(180, 150, 230))
    # antennae
    for side in (-1, 1):
        pts = [(cx + side * 20, cy - 95), (cx + side * 45, cy - 150), (cx + side * 70, cy - 175)]
        p.line(pts, (120, 90, 170), 5)
        for k in range(1, 6):
            ax, ay = cx + side * (20 + k * 10), cy - 95 - k * 15
            p.line([(ax, ay), (ax + side * 14, ay + 6)], (120, 90, 170), 3)
    # body
    p.ell(cx - 70, cy - 110, cx + 70, cy + 140, fill=(190, 165, 235), outline=(140, 110, 200), width=4)
    p.ell(cx - 75, cy - 115, cx + 75, cy - 50, fill=(225, 210, 250))  # fluffy collar
    # lantern (glows)
    lx, ly = cx + 110, cy + 120 + 6 * math.sin(t * 2.0 + 1)
    p.line([(cx + 55, cy + 60), (lx, ly - 55)], (140, 110, 200), 9)
    glow = 0.8 + 0.2 * math.sin(t * 5)
    p.circ(lx, ly, 60 * glow, fill=(255, 200, 90, 50))
    p.circ(lx, ly, 38 * glow, fill=(255, 210, 110, 90))
    p.line([(lx, ly - 55), (lx, ly - 32)], (90, 70, 60), 4)
    p.rrect([lx - 22, ly - 32, lx + 22, ly + 30], 10, fill=(255, 225, 140), outline=(120, 80, 50), width=4)
    p.circ(lx, ly, 9, fill=(255, 150, 40))
    # face
    fy = cy - 10
    eyes(p, cx, fy, 32, 24, t, pupil=(50, 30, 80), look=(2, 2), period=4.2)
    p.circ(cx - 52, fy + 38, 12, fill=(255, 130, 170, 160))
    p.circ(cx + 52, fy + 38, 12, fill=(255, 130, 170, 160))
    mouth(p, cx, fy + 52, amp, w=36, dark=(90, 40, 90), smile=(90, 50, 110))
    return p.done()


CHARACTERS = {"folio": draw_folio, "boxley": draw_boxley, "quirk": draw_quirk, "lumi": draw_lumi}


def draw(char_id, t, amp):
    return CHARACTERS[char_id](t, amp)
