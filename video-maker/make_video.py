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
_font_cache = {}


def font(size):
    size = int(size)
    if size not in _font_cache:
        _font_cache[size] = (ImageFont.truetype(FONT_PATH, size) if FONT_PATH
                             else ImageFont.load_default(size))
    return _font_cache[size]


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
    idx = np.where(np.abs(a) > thr)[0]
    if len(idx) == 0:
        return a
    return a[max(0, idx[0] - 240): idx[-1] + 480]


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


def build_timeline(cfg):
    from kokoro_onnx import Kokoro
    k = Kokoro(os.path.join(MODEL_DIR, "kokoro.onnx"), os.path.join(MODEL_DIR, "voices.bin"))
    voice, speed, lang = cfg.get("voice", "af_heart"), cfg.get("speed", 1.0), cfg.get("lang", "en-us")

    pieces, words, scenes = [], [], []
    t = 0.3
    for sc in cfg["scenes"]:
        start = t
        for sent in split_sentences(sc["text"]):
            print(f"  voice: {sent}", flush=True)
            audio, sr = k.create(sent, voice=voice, speed=speed, lang=lang)
            assert sr == SR
            audio = trim_silence(np.asarray(audio, dtype=np.float32))
            dur = len(audio) / SR
            pieces.append((t, audio))
            ws = sent.split()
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
    mix = voice_track / (np.max(np.abs(voice_track)) + 1e-9) * 0.9
    if cfg.get("music", True):
        mix = mix + make_music(total)
    mix = np.clip(mix, -1, 1)
    return scenes, words, mix, total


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
        self.d.text((2 * x, 2 * y), txt, font=font(size * 2), fill=fill, anchor="mm",
                    stroke_width=int(stroke * 2), stroke_fill=stroke_fill)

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


def v_question(L, lt, dur):
    p = ease(lt / 0.6)
    pulse = 1 + 0.04 * math.sin(lt * 4)
    L.circle(540, 480, 330 * p * pulse, fill=(255, 255, 255, 35))
    L.circle(540, 480, 250 * p * pulse, fill=(255, 255, 255, 235))
    if p > 0.3:
        L.text(540, 470, "?", 300 * p, (30, 70, 160))
    for i, c in enumerate(RAINBOW):
        a = lt * 1.2 + i * 2 * math.pi / 7
        L.circle(540 + 400 * p * math.cos(a), 480 + 400 * p * math.sin(a), 26, fill=c + (255,))


def v_spectrum(L, lt, dur):
    p1, p2 = ease(lt / 0.9), ease((lt - 0.9) / 1.2)
    sx, sy, ex, ey = 20, 600, 470, 500
    L.line([(sx, sy), (sx + (ex - sx) * p1, sy + (ey - sy) * p1)], (255, 255, 255, 255), 22)
    L.poly([(540, 300), (370, 640), (710, 640)], fill=(255, 255, 255, 60), outline=(255, 255, 255, 255), width=5)
    if p2 > 0:
        for i, c in enumerate(RAINBOW):
            tx, ty = 1070, 330 + i * 70
            L.line([(600, 500), (600 + (tx - 600) * p2, 500 + (ty - 500) * p2)], c + (255,), 20)
    L.text(540, 820, "white light", 56, (255, 255, 255), 3)


def v_particles(L, lt, dur):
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


def v_waves(L, lt, dur):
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


def v_eye(L, lt, dur):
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


def v_sunset(L, lt, dur):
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


def v_cta(L, lt, dur):
    p = ease(lt / 0.5)
    s = p * (1 + 0.05 * math.sin(lt * 6))
    bw, bh = 300 * s, 95 * s
    L.rrect([540 - bw, 450 - bh, 540 + bw, 450 + bh], int(50 * s), (230, 40, 70, 255))
    if p > 0.5:
        L.text(540, 450, "FOLLOW", 100 * s, (255, 255, 255))
        L.text(540, 720, "1 science fact every day", 54, (255, 255, 255), 3)
    for i, c in enumerate(RAINBOW):
        a = -lt * 0.8 + i * 2 * math.pi / 7
        L.circle(540 + 400 * math.cos(a), 450 + 190 * math.sin(a), 16 * p, fill=c + (255,))


VISUALS = {"question": v_question, "spectrum": v_spectrum, "particles": v_particles, "waves": v_waves,
           "eye": v_eye, "sunset": v_sunset, "cta": v_cta}


def gradient(top, bot):
    top, bot = np.array(hex_rgb(top), float), np.array(hex_rgb(bot), float)
    y = np.linspace(0, 1, H)[:, None]
    col = (top * (1 - y) + bot * y).astype(np.uint8)
    arr = np.repeat(col[:, None, :], W, axis=1)
    return Image.fromarray(arr, "RGB")


def wrap(text, size, maxw):
    f = font(size)
    lines, cur = [], ""
    for w in text.split():
        trial = (cur + " " + w).strip()
        if f.getlength(trial) <= maxw or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    lines.append(cur)
    return lines


def render(cfg, scenes, chunks, total, audio_path, out_path):
    bgs = [gradient(*s["bg"]) for s in scenes]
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
        VISUALS[sc["visual"]](L, lt, sc["end"] - sc["start"])
        ill = L.done()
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
            d.text((W / 2, y0 + i * 104), ln, font=font(88), anchor="mm", fill=(255, 255, 255, int(255 * hp)),
                   stroke_width=7, stroke_fill=(0, 0, 0, int(200 * hp)))
        # captions: karaoke-style word highlight
        while ci < len(chunks) - 1 and t >= chunks[ci + 1]["start"]:
            ci += 1
        ch = chunks[ci]
        if ch["start"] <= t < ch["end"]:
            f = font(80)
            texts = [w["text"].upper() for w in ch["words"]]
            gap = 24
            widths = [f.getlength(x) for x in texts]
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
                    d.text((x, y), texts[i], font=f, anchor="lm",
                           fill=(255, 214, 10, 255) if active else (255, 255, 255, 255),
                           stroke_width=9, stroke_fill=(0, 0, 0, 255))
                    x += widths[i] + gap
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
    scenes, words, mix, total = build_timeline(cfg)
    audio_path = os.path.splitext(out)[0] + ".wav"
    sf.write(audio_path, mix, SR)
    chunks = caption_chunks(words)
    print(f"2/3 Rendering {total:.1f}s of video...")
    render(cfg, scenes, chunks, total, audio_path, out)
    os.remove(audio_path)
    print(f"3/3 Done: {out}")


if __name__ == "__main__":
    main()
