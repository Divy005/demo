#!/usr/bin/env python3
"""Faceless educational short-video generator (YouTube Shorts / Instagram Reels).

Everything is free and runs locally:
  - voice:    Kokoro TTS (open-weight, via kokoro-onnx), no API key
  - visuals:  animated illustrations drawn with Pillow
  - captions: word-by-word highlighted subtitles
  - music:    a soft ambient pad synthesized in code (no copyright issues)
  - encoding: ffmpeg

Usage:
  python make_video.py scripts/sky_blue.json -o output/sky_blue.mp4
"""
import argparse
import json
import math
import os
import random
import re
import subprocess
import sys

import numpy as np
import soundfile as sf
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
SR = 24000
HERE = os.path.dirname(os.path.abspath(__file__))
MODEL_DIR = os.path.join(HERE, "models")

FONT_CANDIDATES = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    "/Library/Fonts/Arial Bold.ttf",
    "C:/Windows/Fonts/arialbd.ttf",
]
FONT_PATH = next((f for f in FONT_CANDIDATES if os.path.exists(f)), None)
GUJ_FONT_PATH = os.path.join(HERE, "fonts", "NotoSansGujarati-Bold.ttf")
_font_cache = {}


def is_guj(text):
    return any("\u0a80" <= c <= "\u0aff" for c in text)


def font(size, guj=False):
    size = max(1, int(size))
    key = (size, guj)
    if key not in _font_cache:
        path = GUJ_FONT_PATH if guj and os.path.exists(GUJ_FONT_PATH) else FONT_PATH
        _font_cache[key] = ImageFont.truetype(path, size) if path else ImageFont.load_default(size)
    return _font_cache[key]


def wfont(word, size):
    """Font for one word: Gujarati font for Gujarati script, Latin font otherwise."""
    return font(size, is_guj(word))


def text_width(text, size, gap=None):
    gap = font(size).getlength(" ") if gap is None else gap
    ws = text.split()
    return sum(wfont(w, size).getlength(w) for w in ws) + gap * max(0, len(ws) - 1)


def draw_mixed(d, cx, y, text, size, fill, stroke=0, stroke_fill=(0, 0, 0)):
    """Draw centered text whose words may mix Gujarati and English."""
    gap = font(size).getlength(" ")
    x = cx - text_width(text, size, gap) / 2
    for w in text.split():
        f = wfont(w, size)
        d.text((x, y), w, font=f, anchor="lm", fill=fill, stroke_width=stroke, stroke_fill=stroke_fill)
        x += f.getlength(w) + gap


def hex_rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def ease(x):
    x = clamp(x)
    return 1 - (1 - x) ** 3


# --------------------------------------------------------------------------- audio

def trim_silence(a, thr=0.008):
    """Cut silence at both ends. Returns (audio, seconds cut from the start)."""
    idx = np.where(np.abs(a) > thr)[0]
    if len(idx) == 0:
        return a, 0.0
    s = max(0, idx[0] - 240)
    return a[s: idx[-1] + 480], s / SR


def split_sentences(text):
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+", text.strip()) if s.strip()]


def make_music(seconds):
    """Soft ambient pad: slow chord progression of detuned sines."""
    t = np.arange(int(seconds * SR)) / SR
    chords = [[220.0, 261.63, 329.63], [174.61, 220.0, 261.63],
              [196.0, 246.94, 293.66], [164.81, 207.65, 246.94]]
    out = np.zeros_like(t)
    seg = 4.0
    for i, chord in enumerate(chords * int(seconds // (seg * 4) + 1)):
        s, e = i * seg, (i + 1) * seg + 1.0
        m = (t >= s) & (t < e)
        if not m.any():
            break
        lt = t[m] - s
        env = np.sin(np.pi * clamp_arr(lt / (seg + 1.0))) ** 2
        for f in chord:
            out[m] += env * (np.sin(2 * np.pi * f * t[m]) + 0.5 * np.sin(2 * np.pi * f * 1.003 * t[m]))
    out /= np.max(np.abs(out)) + 1e-9
    fade = np.minimum(1, np.minimum(t / 1.5, (seconds - t) / 1.5))
    return out * fade * 0.06


def clamp_arr(a):
    return np.clip(a, 0, 1)


def edge_tts_synth(text, voice, rate):
    """Microsoft Edge online voice (free, no key). Returns audio and per-word timings."""
    import asyncio
    import ssl
    import edge_tts
    import edge_tts.communicate as cm
    ca = os.environ.get("SSL_CERT_FILE") or ("/root/.ccr/ca-bundle.crt" if os.path.exists("/root/.ccr/ca-bundle.crt") else None)
    if ca:
        cm.SSL_CTX = ssl.create_default_context(cafile=ca)
    proxy = os.environ.get("HTTPS_PROXY") or os.environ.get("https_proxy")

    async def run():
        c = edge_tts.Communicate(text, voice, rate=rate, boundary="WordBoundary", proxy=proxy)
        mp3, bounds = bytearray(), []
        async for ch in c.stream():
            if ch["type"] == "audio":
                mp3.extend(ch["data"])
            elif ch["type"] == "WordBoundary":
                bounds.append((ch["text"], ch["offset"] / 1e7, (ch["offset"] + ch["duration"]) / 1e7))
        return bytes(mp3), bounds

    for attempt in range(4):
        try:
            mp3, bounds = asyncio.run(run())
            break
        except Exception as e:  # network hiccup: retry
            if attempt == 3:
                raise
            print(f"    retrying voice ({e})")
    pcm = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", "-", "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"],
                         input=mp3, capture_output=True, check=True).stdout
    return np.frombuffer(pcm, dtype=np.float32).copy(), bounds


def make_synth(cfg):
    engine = cfg.get("engine", "kokoro")
    voice = cfg.get("voice", "af_heart")
    if engine == "edge":
        rate = cfg.get("rate", "+0%")
        return lambda text: edge_tts_synth(text, voice, rate)
    from kokoro_onnx import Kokoro
    k = Kokoro(os.path.join(MODEL_DIR, "kokoro.onnx"), os.path.join(MODEL_DIR, "voices.bin"))
    speed, lang = cfg.get("speed", 1.0), cfg.get("lang", "en-us")

    def synth(text):
        audio, sr = k.create(text, voice=voice, speed=speed, lang=lang)
        assert sr == SR
        return np.asarray(audio, dtype=np.float32), None
    return synth


def build_timeline(cfg):
    synth = make_synth(cfg)

    pieces, words, scenes = [], [], []
    t = 0.3
    for sc in cfg["scenes"]:
        start = t
        for sent in split_sentences(sc["text"]):
            print(f"  voice: {sent}", flush=True)
            audio, bounds = synth(sent)
            audio, lead = trim_silence(audio)
            dur = len(audio) / SR
            pieces.append((t, audio))
            ws = sent.split()
            if bounds and len(bounds) == len(ws):
                # exact word timings from the voice engine
                for i, (w, (_, b0, b1)) in enumerate(zip(ws, bounds)):
                    end = bounds[i + 1][1] - lead if i + 1 < len(bounds) else b1 - lead
                    words.append({"text": w, "start": t + max(0, b0 - lead), "end": t + max(0, end)})
            else:
                # estimate: split the sentence duration by word length
                weights = [len(re.sub(r"\W", "", w)) + 2 + (3 if re.search(r"[,.!?]$", w) else 0) for w in ws]
                total = sum(weights)
                acc = t
                for w, wt in zip(ws, weights):
                    d = dur * wt / total
                    words.append({"text": w, "start": acc, "end": acc + d})
                    acc += d
            words[-1]["sentence_end"] = True
            t += dur + 0.2
        t += 0.3
        scenes.append({**sc, "start": start, "end": t})
    total = t + 0.6
    scenes[-1]["end"] = total

    voice_track = np.zeros(int(total * SR) + SR, dtype=np.float32)
    for st, a in pieces:
        i = int(st * SR)
        voice_track[i:i + len(a)] += a
    voice_track = voice_track[: int(total * SR)]
    voice_track = voice_track / (np.max(np.abs(voice_track)) + 1e-9) * 0.9
    mix = voice_track.copy()
    if cfg.get("music", True):
        mix = mix + make_music(total)
    mix = np.clip(mix, -1, 1)
    return scenes, words, mix, total, voice_track


def caption_chunks(words, max_words=3):
    chunks, cur = [], []
    for w in words:
        cur.append(w)
        if len(cur) >= max_words or re.search(r"[,.!?]$", w["text"]) or w.get("sentence_end"):
            chunks.append(cur)
            cur = []
    if cur:
        chunks.append(cur)
    for i, c in enumerate(chunks):
        nxt = chunks[i + 1][0]["start"] if i + 1 < len(chunks) else c[-1]["end"] + 0.3
        c_end = min(nxt, c[-1]["end"] + 0.35)
        chunks[i] = {"words": c, "start": c[0]["start"], "end": c_end}
    return chunks


# --------------------------------------------------------------------------- drawing

IH = 1000          # illustration area height (placed at y=ILL_Y)
ILL_Y = 520


class Layer:
    """2x supersampled RGBA layer for smooth (anti-aliased) shapes."""

    def __init__(self):
        self.img = Image.new("RGBA", (W * 2, IH * 2), (0, 0, 0, 0))
        self.d = ImageDraw.Draw(self.img)

    def circle(self, x, y, r, fill=None, outline=None, width=1):
        if r <= 0:
            return
        self.d.ellipse([2 * (x - r), 2 * (y - r), 2 * (x + r), 2 * (y + r)],
                       fill=fill, outline=outline, width=int(width * 2))

    def line(self, pts, fill, width):
        self.d.line([(2 * x, 2 * y) for x, y in pts], fill=fill, width=int(width * 2), joint="curve")

    def poly(self, pts, fill=None, outline=None, width=1):
        self.d.polygon([(2 * x, 2 * y) for x, y in pts], fill=fill, outline=outline, width=int(width * 2))

    def rrect(self, box, r, fill):
        self.d.rounded_rectangle([2 * v for v in box], radius=2 * r, fill=fill)

    def text(self, x, y, txt, size, fill, stroke=0, stroke_fill=(0, 0, 0)):
        draw_mixed(self.d, 2 * x, 2 * y, txt, size * 2, fill, int(stroke * 2), stroke_fill)

    def done(self):
        return self.img.reduce(2)


RAINBOW = [(255, 59, 48), (255, 149, 0), (255, 214, 10), (52, 199, 89),
           (10, 132, 255), (88, 86, 214), (175, 82, 222)]


def wave_points(x0, y0, ang, length, wl, amp, phase):
    ca, sa = math.cos(ang), math.sin(ang)
    pts = []
    for i in range(int(length / 4) + 1):
        s = i * 4
        off = amp * math.sin(2 * math.pi * s / wl - phase)
        pts.append((x0 + ca * s - sa * off, y0 + sa * s + ca * off))
    return pts


def v_question(L, lt, dur, p=None):
    p = ease(lt / 0.6)
    pulse = 1 + 0.04 * math.sin(lt * 4)
    L.circle(540, 480, 330 * p * pulse, fill=(255, 255, 255, 35))
    L.circle(540, 480, 250 * p * pulse, fill=(255, 255, 255, 235))
    if p > 0.3:
        L.text(540, 470, "?", 300 * p, (30, 70, 160))
    for i, c in enumerate(RAINBOW):
        a = lt * 1.2 + i * 2 * math.pi / 7
        L.circle(540 + 400 * p * math.cos(a), 480 + 400 * p * math.sin(a), 26, fill=c + (255,))


def v_spectrum(L, lt, dur, p=None):
    p1, p2 = ease(lt / 0.9), ease((lt - 0.9) / 1.2)
    sx, sy, ex, ey = 20, 600, 470, 500
    L.line([(sx, sy), (sx + (ex - sx) * p1, sy + (ey - sy) * p1)], (255, 255, 255, 255), 22)
    L.poly([(540, 300), (370, 640), (710, 640)], fill=(255, 255, 255, 60), outline=(255, 255, 255, 255), width=5)
    if p2 > 0:
        for i, c in enumerate(RAINBOW):
            tx, ty = 1070, 330 + i * 70
            L.line([(600, 500), (600 + (tx - 600) * p2, 500 + (ty - 500) * p2)], c + (255,), 20)
    L.text(540, 820, "white light", 56, (255, 255, 255), 3)


def v_particles(L, lt, dur, p=None):
    rnd = random.Random(7)
    cx, cy, R, A = 580, 560, 190, 360
    L.circle(cx, cy, A * ease(lt / 0.5), fill=(110, 170, 255, 60))
    L.circle(cx, cy, R, fill=(30, 100, 200, 255))
    L.circle(cx - 60, cy - 40, 80, fill=(60, 160, 100, 255))
    L.circle(cx + 80, cy + 70, 55, fill=(60, 160, 100, 255))
    for i in range(50):
        a = rnd.uniform(0, 2 * math.pi)
        r = rnd.uniform(R + 30, A - 20)
        jx, jy = 6 * math.sin(lt * 3 + i), 6 * math.cos(lt * 2.5 + i * 1.7)
        appear = ease((lt - 0.3 - i * 0.02) / 0.4)
        L.circle(cx + r * math.cos(a) + jx, cy + r * math.sin(a) + jy, 11 * appear,
                 fill=(255, 255, 255, 230) if i % 2 else (190, 220, 255, 230))
    L.circle(110, 110, 80, fill=(255, 210, 60, 255))
    p = ease((lt - 0.5) / 1.0)
    L.line([(160, 160), (160 + 200 * p, 160 + 200 * p)], (255, 230, 120, 255), 12)
    L.text(880, 120, "N₂  O₂", 64, (255, 255, 255), 3)
    L.text(cx, 960, "atmosphere", 48, (200, 225, 255), 3)


def v_waves(L, lt, dur, p=None):
    cx, cy = 540, 480
    L.line([(0, cy), (cx - 50, cy)], (255, 255, 255, 255), 10)
    p = ease(lt / 1.2)
    for deg in (-140, -100, -60, 60, 100, 140, 180 + 40, 180 - 40):
        a = math.radians(deg)
        x0, y0 = cx + 60 * math.cos(a), cy + 60 * math.sin(a)
        L.line(wave_points(x0, y0, a, 320 * p + 1, 34, 14, lt * 10), (90, 170, 255, 255), 7)
    red_p = ease((lt - 1.0) / 1.2)
    if red_p > 0:
        L.line(wave_points(cx + 60, cy, 0, 460 * red_p + 1, 140, 34, lt * 5), (255, 80, 70, 255), 9)
    L.circle(cx, cy, 46, fill=(255, 255, 255, 255))
    L.text(540, 70, "blue: short waves → scatter", 46, (120, 190, 255), 3)
    L.text(540, 900, "red: long waves → pass through", 46, (255, 120, 110), 3)


def v_eye(L, lt, dur, p=None):
    p = ease(lt / 0.6)
    cx, cy, hw, hh = 540, 400, 320, 190 * p
    up = [(cx - hw + 2 * hw * u / 40, cy - hh * math.sin(math.pi * u / 40)) for u in range(41)]
    lo = [(cx + hw - 2 * hw * u / 40, cy + hh * math.sin(math.pi * u / 40)) for u in range(41)]
    L.poly(up + lo, fill=(255, 255, 255, 255), outline=(20, 20, 30, 255), width=6)
    if p > 0.5:
        L.circle(cx, cy, 135, fill=(30, 110, 230, 255))
        L.circle(cx, cy, 58, fill=(10, 10, 15, 255))
        L.circle(cx + 40, cy - 45, 22, fill=(255, 255, 255, 230))
    q = ease((lt - 0.8) / 0.8)
    bw, x0, y = 110, 540 - 3.5 * 110, 780
    for i, c in enumerate(RAINBOW):
        alpha = 255
        if i == 6:
            alpha = int(255 - 170 * q)
        L.rrect([x0 + i * bw + 6, y - 45, x0 + (i + 1) * bw - 6, y + 45], 14, c + (alpha,))
    if q > 0:
        bx = x0 + 4.5 * bw
        bob = 12 * math.sin(lt * 6)
        L.poly([(bx - 30, y - 120 + bob), (bx + 30, y - 120 + bob), (bx, y - 65 + bob)], fill=(255, 255, 255, 255))
        L.d.rounded_rectangle([2 * (x0 + 4 * bw + 2), 2 * (y - 49), 2 * (x0 + 5 * bw - 2), 2 * (y + 49)],
                              radius=32, outline=(255, 255, 255, 255), width=10)
        L.text(x0 + 6.5 * bw, y + 95, "violet", 38, (200, 180, 230), 2)


def v_sunset(L, lt, dur, p=None):
    k = clamp(lt / max(dur, 1))
    sy = 420 + 330 * k
    L.circle(540, sy, 230, fill=(255, 170, 80, 60))
    L.circle(540, sy, 150, fill=(255, 140, 50, 255))
    L.rrect([-20, 720, W + 20, IH + 20], 0, (35, 15, 50, 255))
    for i in range(6):
        w = 260 - i * 38
        L.rrect([540 - w / 2, 750 + i * 34, 540 + w / 2, 760 + i * 34], 5, (255, 150, 70, 160 - i * 22))
    p = ease(lt / 1.5)
    pts = [(80 + 900 * u * p, 640 - 160 * math.sin(math.pi * u) * 0.6) for u in [i / 30 for i in range(31)]]
    for i in range(0, len(pts) - 1, 2):
        L.line([pts[i], pts[i + 1]], (255, 255, 255, 200), 6)
    L.text(540, 120, "longer path through air", 48, (255, 255, 255), 3)


def v_cta(L, lt, dur, p=None):
    k = ease(lt / 0.5)
    s = k * (1 + 0.05 * math.sin(lt * 6))
    bw, bh = 300 * s, 95 * s
    L.rrect([540 - bw, 450 - bh, 540 + bw, 450 + bh], int(50 * s), (230, 40, 70, 255))
    if k > 0.5:
        L.text(540, 450, (p or {}).get("button", "FOLLOW"), 100 * s, (255, 255, 255))
        L.text(540, 720, (p or {}).get("sub", "1 science fact every day"), 54, (255, 255, 255), 3)
    for i, c in enumerate(RAINBOW):
        a = -lt * 0.8 + i * 2 * math.pi / 7
        L.circle(540 + 400 * math.cos(a), 450 + 190 * math.sin(a), 16 * k, fill=c + (255,))


# --------------------------------------------------------------------------- reusable, parametrized visuals
# Each takes (L, lt, dur, p): p = the scene's "params" dict from the script JSON.

EMOJI_FONTS = ["/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf",
               "/System/Library/Fonts/Apple Color Emoji.ttc", "C:/Windows/Fonts/seguiemj.ttf"]
EMOJI_FONT = next((f for f in EMOJI_FONTS if os.path.exists(f)), None)
_emoji_cache = {}


def emoji_img(ch):
    if ch not in _emoji_cache:
        im = Image.new("RGBA", (220, 220), (0, 0, 0, 0))
        if EMOJI_FONT:
            size = 109 if "Noto" in EMOJI_FONT else 160
            ImageDraw.Draw(im).text((110, 110), ch, font=ImageFont.truetype(EMOJI_FONT, size),
                                    embedded_color=True, anchor="mm")
        bb = im.getbbox()
        _emoji_cache[ch] = im.crop(bb) if bb else im
    return _emoji_cache[ch]


def put_emoji(L, ch, x, y, size):
    """Paste an emoji centered at (x, y), `size` px tall/wide (1x coordinates)."""
    if size < 2:
        return
    im = emoji_img(ch)
    s = 2 * size / max(im.size)
    im = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.LANCZOS)
    L.img.alpha_composite(im, (max(0, int(2 * x - im.width / 2)), max(0, int(2 * y - im.height / 2))))


def ease_back(x):
    x = clamp(x)
    c1 = 1.70158
    return 1 + (c1 + 1) * (x - 1) ** 3 + c1 * (x - 1) ** 2


def text_left(L, x, y, txt, size, fill, stroke=3):
    L.d.text((2 * x, 2 * y), txt, font=wfont(txt, size * 2), fill=fill, anchor="lm",
             stroke_width=stroke * 2, stroke_fill=(0, 0, 0))


def v_emoji(L, lt, dur, p):
    """1-3 big emoji with labels, e.g. {"items": [{"emoji": "👩", "label": "Alex"}], "vs": true}."""
    items = p.get("items", [])
    n = max(1, len(items))
    size = {1: 300, 2: 230}.get(n, 180)
    xs = [540] if n == 1 else [540 + (i - (n - 1) / 2) * (900 / n) for i in range(n)]
    for i, it in enumerate(items):
        k = ease_back((lt - 0.25 * i) / 0.5)
        bob = 10 * math.sin(lt * 2.5 + i)
        put_emoji(L, it["emoji"], xs[i], 430 + bob, size * k)
        if it.get("label") and k > 0.5:
            L.text(xs[i], 430 + size / 2 + 80, it["label"], 54, hex_rgb(it.get("color", "#ffffff")), 3)
        if it.get("sub") and k > 0.5:
            L.text(xs[i], 430 + size / 2 + 150, it["sub"], 40, (220, 220, 230), 2)
    if p.get("vs") and n == 2 and lt > 0.5:
        L.text(540, 430, "VS", 90 * ease_back((lt - 0.5) / 0.4), (255, 214, 10), 5)


def fmt_num(v, decimals=0):
    return f"{v:,.{decimals}f}"


def v_bars(L, lt, dur, p):
    """Animated horizontal bars. {"items": [{"label", "value", "color", "display", "sub"}], "max", "prefix"}"""
    items = p.get("items", [])
    vmax = p.get("max") or max(it["value"] for it in items)
    n = len(items)
    gap = min(300, 860 / n)
    y0 = 500 - gap * (n - 1) / 2
    stagger = p.get("stagger", 0.9)
    x0, full = 80, 900
    for i, it in enumerate(items):
        y = y0 + i * gap
        g = ease((lt - 0.3 - i * stagger) / p.get("grow", 1.4))
        if g <= 0:
            continue
        col = hex_rgb(it.get("color", "#ffd60a"))
        text_left(L, x0, y - 62, it["label"], 46, (255, 255, 255))
        frac = it["value"] / vmax
        w = full * min(frac, 1.0) * g
        L.rrect([x0, y - 34, x0 + max(w, 36), y + 34], 34, col + (255,))
        if frac > 1 and g > 0.95:
            # bar runs off the chart: flashing arrow
            a = int(155 + 100 * math.sin(lt * 8))
            L.poly([(x0 + full + 20, y - 40), (x0 + full + 70, y), (x0 + full + 20, y + 40)], fill=(255, 255, 255, a))
        if it.get("display"):
            txt = it["display"] if g > 0.9 else ""
        else:
            txt = p.get("prefix", "") + fmt_num(it["value"] * g, p.get("decimals", 0)) + p.get("suffix", "")
        if txt:
            if w > 420:
                L.d.text((2 * (x0 + w - 24), 2 * y), txt, font=wfont(txt, 92), fill=(20, 20, 30), anchor="rm")
            else:
                text_left(L, x0 + max(w, 36) + 22, y, txt, 46, (255, 255, 255))
        if it.get("sub"):
            text_left(L, x0, y + 66, it["sub"], 36, (210, 215, 225), 2)


def v_curve(L, lt, dur, p):
    """Compound growth: money invested (straight line) vs total value (curve)."""
    monthly, rate, years = p.get("monthly", 200), p.get("rate", 0.08), p.get("years", 40)
    r = rate / 12
    tot, inv, pts_t, pts_i = 0.0, 0.0, [(0, 0)], [(0, 0)]
    for m in range(1, years * 12 + 1):
        tot = tot * (1 + r) + monthly
        inv += monthly
        if m % 6 == 0:
            pts_t.append((m / 12, tot))
            pts_i.append((m / 12, inv))
    ymax = tot * 1.05
    X0, X1, Y0, Y1 = 120, 980, 820, 120
    sx = lambda yr: X0 + (X1 - X0) * yr / years
    sy = lambda v: Y0 - (Y0 - Y1) * v / ymax
    L.line([(X0, Y1 - 20), (X0, Y0), (X1 + 20, Y0)], (255, 255, 255, 160), 4)
    for yr in range(0, years + 1, 10):
        L.text(sx(yr), Y0 + 40, f"{yr}y", 32, (200, 205, 215))
    k = ease((lt - 0.3) / max(1.0, dur * 0.6))
    cnt = max(2, int(len(pts_t) * k))
    t_xy = [(sx(a), sy(b)) for a, b in pts_t[:cnt]]
    i_xy = [(sx(a), sy(b)) for a, b in pts_i[:cnt]]
    L.poly(t_xy + [(t_xy[-1][0], Y0), (X0, Y0)], fill=(255, 196, 0, 60))
    L.line(i_xy, (170, 180, 200, 255), 7)
    L.line(t_xy, (255, 196, 0, 255), 9)
    ex, ey = t_xy[-1]
    L.circle(ex, ey, 14, fill=(255, 255, 255, 255))
    if k > 0.98:
        L.text(sx(years) - 170, sy(pts_t[-1][1]) - 50, "$" + fmt_num(pts_t[-1][1] / 1000) + "K total", 46, (255, 214, 10), 3)
        L.text(sx(years) - 170, sy(pts_i[-1][1]) + 55, "$" + fmt_num(pts_i[-1][1] / 1000) + "K put in", 40, (200, 205, 220), 3)


TOKEN_COLORS = [(255, 107, 107), (255, 179, 71), (255, 214, 10), (88, 214, 141), (77, 171, 247), (151, 117, 250),
                (240, 101, 149)]


def v_tokens(L, lt, dur, p):
    """Splits a sentence into colored token boxes. {"tokens": ["How", " do", ...], "ids": [...]}"""
    toks = p.get("tokens", [])
    ids = p.get("ids", [])
    size = 60
    k = ease((lt - 0.8) / 0.8)               # 0 = joined sentence, 1 = split apart
    pad, gap = 18 * k, 26 * k
    widths = [wfont(t, size).getlength(t.replace(" ", "")) + 2 * pad for t in toks]
    rows, cur, cw = [], [], 0
    for i, w in enumerate(widths):
        if cur and cw + w + gap > 960:
            rows.append(cur)
            cur, cw = [], 0
        cur.append(i)
        cw += w + gap
    rows.append(cur)
    for ri, row in enumerate(rows):
        rw = sum(widths[i] for i in row) + gap * (len(row) - 1)
        x = 540 - rw / 2
        y = 380 + ri * 190 - (len(rows) - 1) * 95
        for i in row:
            col = TOKEN_COLORS[i % len(TOKEN_COLORS)]
            if k > 0:
                L.rrect([x, y - 50, x + widths[i], y + 50], 18, col + (int(255 * k),))
            L.text(x + widths[i] / 2, y, toks[i].replace(" ", ""), size,
                   (20, 20, 30) if k > 0.5 else (255, 255, 255), 0 if k > 0.5 else 3)
            if i < len(ids) and k > 0.9:
                L.text(x + widths[i] / 2, y + 85, str(ids[i]), 34, (200, 205, 220), 2)
            x += widths[i] + gap
    if lt > 1.8 and p.get("caption"):
        L.text(540, 850, p["caption"], 44, (220, 225, 235), 3)


def v_probs(L, lt, dur, p):
    """Next-word prediction: prompt with a blank and probability bars."""
    prompt, opts = p.get("prompt", ""), p.get("options", [])
    fill = lt > p.get("fill_at", 3.0)
    word = opts[0][0] if fill else "____"
    L.rrect([70, 70, 1010, 230], 30, (255, 255, 255, 235))
    full = prompt + " " + word
    L.d.text((2 * 120, 2 * 150), prompt + " ", font=wfont(prompt, 120), fill=(30, 30, 40), anchor="lm")
    px = 120 + wfont(prompt, 60).getlength(prompt + " ")
    L.d.text((2 * px, 2 * 150), word, font=font(120), fill=(20, 160, 90) if fill else (150, 150, 160), anchor="lm")
    for i, (w, pct) in enumerate(opts):
        y = 360 + i * 140
        g = ease((lt - 0.4 - i * 0.25) / 0.9)
        if g <= 0:
            continue
        col = (60, 200, 120) if i == 0 else (90, 120, 170)
        text_left(L, 90, y, w, 52, (255, 255, 255))
        bw = 560 * pct / 100 * g
        L.rrect([330, y - 36, 330 + max(bw, 30), y + 36], 30, col + (255,))
        text_left(L, 330 + max(bw, 30) + 20, y, f"{int(pct * g)}%", 46, (255, 255, 255))


def v_tides(L, lt, dur, p):
    k = ease((lt - 1.0) / 1.8)
    cx, cy, R = 420, 480, 170
    A = 120 * (1 - 0.67 * k)
    L.d.ellipse([2 * (cx - R - A), 2 * (cy - R - 14), 2 * (cx + R + A), 2 * (cy + R + 14)], fill=(70, 150, 255, 150))
    L.circle(cx, cy, R, fill=(30, 100, 200, 255))
    L.circle(cx - 50, cy - 40, 70, fill=(60, 160, 100, 255))
    L.circle(cx + 70, cy + 60, 50, fill=(60, 160, 100, 255))
    a = int(255 * (1 - k))
    if a > 5:
        L.circle(900, cy, 62, fill=(225, 225, 230, a))
        L.circle(880, cy - 15, 12, fill=(190, 190, 200, a))
        L.circle(915, cy + 20, 9, fill=(190, 190, 200, a))
        L.text(900, cy + 110, "Moon", 44, (255, 255, 255, a), 2)
    L.text(540, 880, "tides: 100%" if k < 0.5 else "tides: ~33%", 52, (150, 200, 255), 3)


def v_night(L, lt, dur, p):
    rnd = random.Random(3)
    for i in range(70):
        x, y = rnd.uniform(20, 1060), rnd.uniform(20, 620)
        tw = 0.5 + 0.5 * math.sin(lt * 3 + i)
        L.circle(x, y, 2 + 3 * tw, fill=(255, 255, 255, int(120 + 135 * tw)))
    k = ease((lt - 0.8) / 1.2)
    a = int(255 * (1 - k))
    if a > 5:
        L.circle(780, 220, 150, fill=(255, 255, 220, a // 6))
        L.circle(780, 220, 90, fill=(250, 245, 220, a))
    L.poly([(0, 1000), (0, 760), (200, 700), (420, 760), (650, 690), (880, 750), (1080, 700), (1080, 1000)],
           fill=(15, 15, 30, 255))
    put_emoji(L, "🦉", 260, 640, 150)
    put_emoji(L, "🐢", 820, 770, 110)


def v_tilt(L, lt, dur, p):
    cx, cy, R = 540, 470, 210
    amp = 20 * ease((lt - 1.2) / 2.0)
    th = 23.4 + amp * math.sin((lt - 1.2) * 2.2)
    a = math.radians(th)
    dx, dy = math.sin(a), -math.cos(a)
    L.line([(cx - dx * 330, cy - dy * 330), (cx + dx * 330, cy + dy * 330)], (255, 255, 255, 220), 6)
    L.circle(cx, cy, R, fill=(30, 100, 200, 255))
    L.circle(cx - 60, cy - 30, 80, fill=(60, 160, 100, 255))
    L.circle(cx + 80, cy + 70, 60, fill=(60, 160, 100, 255))
    L.circle(cx + dx * (R - 25), cy + dy * (R - 25), 45, fill=(240, 248, 255, 255))
    L.circle(cx - dx * (R - 25), cy - dy * (R - 25), 45, fill=(240, 248, 255, 255))
    put_emoji(L, "☀️", 110, 110, 150)
    L.text(540, 870, f"tilt: {th:.0f}°", 64, (255, 214, 10) if amp > 3 else (255, 255, 255), 4)


def v_orbit(L, lt, dur, p):
    cx, cy, rx, ry = 540, 470, 420, 270
    for i in range(0, 72):
        if i % 2 == 0:
            a0, a1 = 2 * math.pi * i / 72, 2 * math.pi * (i + 1) / 72
            L.line([(cx + rx * math.cos(a0), cy + ry * math.sin(a0)), (cx + rx * math.cos(a1), cy + ry * math.sin(a1))],
                   (255, 255, 255, 120), 4)
    put_emoji(L, "☀️", cx, cy, 170)
    loop, extra = 4.0, math.radians(30)
    t0 = 0.4
    start = -math.pi / 2
    if lt < t0:
        ang = start
    elif lt < t0 + loop:
        ang = start + 2 * math.pi * (lt - t0) / loop
    else:
        ang = start + 2 * math.pi + extra * ease((lt - t0 - loop) / 0.8)
    if lt > t0 + loop:
        pts = [(cx + rx * math.cos(start + e), cy + ry * math.sin(start + e))
               for e in [extra * ease((lt - t0 - loop) / 0.8) * j / 20 for j in range(21)]]
        L.line(pts, (255, 90, 90, 255), 12)
        L.text(cx + 330, cy - ry - 40, p.get("extra_label", "+6 hours"), 50, (255, 120, 120), 3)
    L.line([(cx, cy - ry - 35), (cx, cy - ry + 35)], (255, 255, 255, 255), 5)
    put_emoji(L, "🌍", cx + rx * math.cos(ang), cy + ry * math.sin(ang), 90)
    L.text(540, 880, p.get("label", "1 orbit = 365.25 days"), 54, (255, 255, 255), 3)


def v_calendar(L, lt, dur, p):
    x0, y0, cs = 130, 60, 117
    L.rrect([x0 - 10, y0, x0 + 7 * cs + 10, y0 + 110 + 5 * cs + 20], 30, (255, 255, 255, 245))
    L.rrect([x0 - 10, y0, x0 + 7 * cs + 10, y0 + 110], 30, (230, 57, 70, 255))
    L.text(540, y0 + 55, p.get("month", "FEBRUARY"), 62, (255, 255, 255))
    for dnum in range(1, 30):
        r, c = divmod(dnum - 1, 7)
        x, y = x0 + c * cs + cs / 2, y0 + 110 + r * cs + cs / 2 + 10
        if dnum == 29:
            k = ease_back((lt - p.get("pop_at", 1.5)) / 0.6)
            if k <= 0:
                continue
            L.circle(x, y, 52 * k, fill=(255, 196, 0, 255))
            L.text(x, y, "29", 54 * k, (30, 30, 40))
        else:
            L.text(x, y, str(dnum), 46, (60, 60, 75))


def v_bigtext(L, lt, dur, p):
    """Lines of big text popping in one after another. {"lines": [{"text", "color", "size"}]}"""
    lines = p.get("lines", [])
    n = len(lines)
    gap = p.get("gap", 170)
    for i, ln in enumerate(lines):
        k = ease_back((lt - 0.3 - i * p.get("stagger", 0.8)) / 0.5)
        if k <= 0:
            continue
        y = 480 - gap * (n - 1) / 2 + i * gap
        size = ln.get("size", 90)
        size = min(size, size * 960 / max(1, text_width(ln["text"], size)))   # shrink to fit
        L.text(540, y, ln["text"], size * k, hex_rgb(ln.get("color", "#ffffff")), 5)


# --------------------------------------------------------------------------- character host

def mouth_envelope(voice, total):
    """Per-frame loudness 0..1 of the voice, used to open the character's mouth."""
    n = int(total * FPS)
    hop = SR // FPS
    env = np.array([np.sqrt(np.mean(voice[i * hop:(i + 1) * hop] ** 2)) if i * hop < len(voice) else 0.0
                    for i in range(n)])
    ref = np.percentile(env[env > 0.01], 90) if np.any(env > 0.01) else 1.0
    env = np.clip(env / ref, 0, 1)
    out = np.zeros_like(env)
    for i in range(n):  # fast attack, slower release
        prev = out[i - 1] if i else 0
        out[i] = env[i] if env[i] > prev else prev * 0.6 + env[i] * 0.4
    return out


def draw_character(t, amp, cfg):
    """A friendly cartoon host. Returns an RGBA image (360x420) to paste on the frame."""
    cw, chh = 360, 420
    L = Image.new("RGBA", (cw * 2, chh * 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(L)
    S = 2
    body = hex_rgb(cfg.get("color", "#ffb703"))
    dark = tuple(int(c * 0.7) for c in body)
    bob = 6 * math.sin(t * 3) - 10 * amp
    cx, cy, r = 180, 250 + bob, 135
    squash = 1 + 0.04 * amp

    def ell(x0, y0, x1, y1, **kw):
        d.ellipse([x0 * S, y0 * S, x1 * S, y1 * S], **kw)

    # shadow
    ell(cx - 110, 395, cx + 110, 415, fill=(0, 0, 0, 60))
    # antenna
    d.line([(cx * S, (cy - r + 10) * S), ((cx + 25) * S, (cy - r - 55) * S)], fill=dark, width=8 * S)
    ell(cx + 25 - 18, cy - r - 55 - 18, cx + 25 + 18, cy - r - 55 + 18, fill=(255, 80, 90))
    # arms (one waves while talking)
    wave = math.sin(t * 8) * 18 * amp
    d.line([((cx - r + 15) * S, cy * S), ((cx - r - 35) * S, (cy + 50) * S)], fill=dark, width=22 * S)
    d.line([((cx + r - 15) * S, cy * S), ((cx + r + 35) * S, (cy - 60 + wave) * S)], fill=dark, width=22 * S)
    ell(cx + r + 35 - 20, cy - 60 + wave - 20, cx + r + 35 + 20, cy - 60 + wave + 20, fill=body)
    # body
    ell(cx - r * squash, cy - r / squash, cx + r * squash, cy + r / squash, fill=body, outline=dark, width=6 * S)
    # eyes (blink every ~3.2 s)
    blink = (t % 3.2) < 0.12
    for ex in (cx - 48, cx + 48):
        ey = cy - 30
        if blink:
            d.line([((ex - 24) * S, ey * S), ((ex + 24) * S, ey * S)], fill=(30, 30, 40), width=7 * S)
        else:
            ell(ex - 28, ey - 32, ex + 28, ey + 32, fill=(255, 255, 255))
            ell(ex - 14 + 4, ey - 14, ex + 14 + 4, ey + 18, fill=(30, 30, 40))
            ell(ex + 2, ey - 10, ex + 12, ey, fill=(255, 255, 255))
    # cheeks
    for ex in (cx - 85, cx + 85):
        ell(ex - 18, cy + 15, ex + 18, cy + 35, fill=(255, 120, 130, 150))
    # mouth: opens with the voice
    mh = 6 + 46 * amp
    mw = 46 + 10 * amp
    my = cy + 45
    if amp < 0.08:
        d.arc([(cx - 32) * S, (my - 22) * S, (cx + 32) * S, (my + 14) * S], 20, 160, fill=(60, 20, 30), width=7 * S)
    else:
        ell(cx - mw / 2, my - mh / 2, cx + mw / 2, my + mh / 2, fill=(90, 20, 40))
        if mh > 24:
            ell(cx - mw / 3, my + mh / 2 - 16, cx + mw / 3, my + mh / 2 - 2, fill=(240, 100, 120))
    return L.reduce(2)


# visuals that fill the full width (kept full size when a character host is shown)
FULL_BLEED = {"sunset", "night"}

VISUALS = {"question": v_question, "spectrum": v_spectrum, "particles": v_particles, "waves": v_waves,
           "eye": v_eye, "sunset": v_sunset, "cta": v_cta, "emoji": v_emoji, "bars": v_bars, "curve": v_curve,
           "tokens": v_tokens, "probs": v_probs, "tides": v_tides, "night": v_night, "tilt": v_tilt,
           "orbit": v_orbit, "calendar": v_calendar, "bigtext": v_bigtext}


def gradient(top, bot):
    top, bot = np.array(hex_rgb(top), float), np.array(hex_rgb(bot), float)
    y = np.linspace(0, 1, H)[:, None]
    col = (top * (1 - y) + bot * y).astype(np.uint8)
    arr = np.repeat(col[:, None, :], W, axis=1)
    return Image.fromarray(arr, "RGB")


def wrap(text, size, maxw):
    lines, cur = [], ""
    for w in text.split():
        trial = (cur + " " + w).strip()
        if text_width(trial, size) <= maxw or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    lines.append(cur)
    return lines


def render(cfg, scenes, chunks, total, audio_path, out_path, mouth=None):
    bgs = [gradient(*s["bg"]) for s in scenes]
    char_cfg = cfg.get("character")
    if char_cfg is True:
        char_cfg = {}
    n = int(total * FPS)
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
           "-r", str(FPS), "-i", "-", "-i", audio_path, "-c:v", "libx264", "-preset", "medium", "-crf", "20",
           "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", out_path]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    handle = cfg.get("handle", "")
    ci = 0
    for fi in range(n):
        t = fi / FPS
        si = next((i for i, s in enumerate(scenes) if s["start"] <= t < s["end"]), len(scenes) - 1)
        sc = scenes[si]
        lt = t - sc["start"]
        frame = bgs[si].copy()
        if si > 0 and lt < 0.35:
            frame = Image.blend(bgs[si - 1], frame, lt / 0.35)

        L = Layer()
        VISUALS[sc["visual"]](L, lt, sc["end"] - sc["start"], sc.get("params", {}))
        ill = L.done()
        if char_cfg is not None:
            if sc["visual"] in FULL_BLEED:
                frame.paste(ill, (0, ILL_Y), ill)
            else:
                # make room for the host: shrink the illustration a bit
                ill = ill.resize((int(W * 0.8), int(IH * 0.8)), Image.BILINEAR)
                frame.paste(ill, (int(W * 0.1), ILL_Y - 20), ill)
            amp = float(mouth[min(fi, len(mouth) - 1)])
            if char_cfg.get("id"):
                import characters  # channel mascots (engine/characters.py)
                ch_img = characters.draw(char_cfg["id"], t, amp)
            else:
                ch_img = draw_character(t, amp, char_cfg)
            frame.paste(ch_img, (W - 360 - 10, 1150), ch_img)
        else:
            frame.paste(ill, (0, ILL_Y), ill)

        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        # progress bar
        d.rectangle([0, 0, W, 12], fill=(255, 255, 255, 60))
        d.rectangle([0, 0, int(W * t / total), 12], fill=(255, 214, 10, 255))
        # headline (slides up + fades in)
        hp = ease(lt / 0.45)
        lines = wrap(sc["headline"], 88, 960)
        y0 = 330 - (len(lines) - 1) * 52 + (1 - hp) * 60
        for i, ln in enumerate(lines):
            draw_mixed(d, W / 2, y0 + i * 104, ln, 88, (255, 255, 255, int(255 * hp)), 7, (0, 0, 0, int(200 * hp)))
        # captions: karaoke-style word highlight
        while ci < len(chunks) - 1 and t >= chunks[ci + 1]["start"]:
            ci += 1
        ch = chunks[ci]
        if ch["start"] <= t < ch["end"]:
            texts = [w["text"].upper() for w in ch["words"]]
            gap = 24
            widths = [wfont(x, 80).getlength(x) for x in texts]
            lines_w, cur, curw = [], [], 0
            for i, wdt in enumerate(widths):
                if cur and curw + gap + wdt > 1000:
                    lines_w.append(cur)
                    cur, curw = [], 0
                cur.append(i)
                curw += wdt + (gap if len(cur) > 1 else 0)
            lines_w.append(cur)
            pop = ease((t - ch["start"]) / 0.15)
            for li, idxs in enumerate(lines_w):
                lw = sum(widths[i] for i in idxs) + gap * (len(idxs) - 1)
                x = (W - lw) / 2
                y = 1610 + li * 100 - (len(lines_w) - 1) * 50 + (1 - pop) * 20
                for i in idxs:
                    w = ch["words"][i]
                    active = w["start"] <= t < (ch["words"][i + 1]["start"] if i + 1 < len(ch["words"]) else ch["end"])
                    d.text((x, y), texts[i], font=wfont(texts[i], 80), anchor="lm",
                           fill=(255, 214, 10, 255) if active else (255, 255, 255, 255),
                           stroke_width=9, stroke_fill=(0, 0, 0, 255))
                    x += widths[i] + gap
        note = sc.get("footnote", cfg.get("footnote"))
        if note:
            nl = wrap(note, 28, 1000)
            for i, ln in enumerate(nl):
                d.text((W / 2, 1790 - (len(nl) - 1 - i) * 34), ln, font=font(28), anchor="mm", fill=(255, 255, 255, 140))
        if handle:
            d.text((W / 2, 1840), handle, font=font(40), anchor="mm", fill=(255, 255, 255, 150))
        frame = Image.alpha_composite(frame.convert("RGBA"), ov).convert("RGB")
        proc.stdin.write(frame.tobytes())
        if fi % (FPS * 5) == 0:
            print(f"  frame {fi}/{n}", flush=True)
    proc.stdin.close()
    if proc.wait() != 0:
        sys.exit("ffmpeg failed")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("script")
    ap.add_argument("-o", "--out", default=None)
    args = ap.parse_args()
    cfg = json.load(open(args.script, encoding="utf-8"))
    out = args.out or os.path.join(HERE, "output", os.path.splitext(os.path.basename(args.script))[0] + ".mp4")
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)

    print("1/3 Generating voiceover...")
    scenes, words, mix, total, voice = build_timeline(cfg)
    audio_path = os.path.splitext(out)[0] + ".wav"
    sf.write(audio_path, mix, SR)
    chunks = caption_chunks(words)
    print(f"2/3 Rendering {total:.1f}s of video...")
    mouth = mouth_envelope(voice, total) if cfg.get("character") else None
    render(cfg, scenes, chunks, total, audio_path, out, mouth)
    os.remove(audio_path)
    print(f"3/3 Done: {out}")


if __name__ == "__main__":
    main()
