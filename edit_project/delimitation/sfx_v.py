"""Sound effects for the delimitation video, synthesised (no stock library), placed only where something
physically happens on screen. Kept quiet: they sit under the voice, never over it.
Usage: python3 sfx_v.py OUT.wav DURATION_S
"""
import sys, wave
import numpy as np
from scipy import signal

OUT, DUR = sys.argv[1], float(sys.argv[2])
SR = 48000
rng = np.random.default_rng(7)


def bp(x, lo, hi, order=2):
    sos = signal.butter(order, [lo, hi], btype="band", fs=SR, output="sos")
    return signal.sosfilt(sos, x)


def lp(x, fc, order=2):
    return signal.sosfilt(signal.butter(order, fc, fs=SR, output="sos"), x)


def env(n, a, d):  # attack / exponential decay, seconds
    t = np.arange(n) / SR
    return np.minimum(t / max(a, 1e-4), 1) * np.exp(-np.maximum(t - a, 0) / d)


def norm(x, peak):
    return x / (np.abs(x).max() + 1e-9) * peak


def key():  # typewriter key: bright click + small body thump, slight random pitch
    n = int(0.06 * SR)
    c = bp(rng.standard_normal(n), 1800 * rng.uniform(0.85, 1.2), 6000) * env(n, 0.0005, 0.006)
    t = np.arange(n) / SR
    b = np.sin(2 * np.pi * rng.uniform(170, 230) * t) * env(n, 0.001, 0.015)
    return norm(c + 0.5 * b, 1.0)


def swish(d=0.45, lo=300, hi=3500):  # paper / air movement: band noise with a sweep and soft envelope
    n = int(d * SR)
    x = rng.standard_normal(n)
    segs = 12
    out = np.zeros(n)
    for i in range(segs):  # stepped sweep of the band centre
        a, b = i * n // segs, (i + 1) * n // segs
        f = lo + (hi - lo) * np.sin(np.pi * (i + 0.5) / segs)
        out[a:b] = bp(x, f * 0.6, min(f * 1.6, SR / 2 - 100))[a:b]
    e = np.sin(np.pi * np.linspace(0, 1, n)) ** 2.2
    return norm(lp(out, 6000) * e, 1.0)


def slap():  # sheet of paper landing on a pile
    n = int(0.12 * SR)
    x = bp(rng.standard_normal(n), 500, 4000) * env(n, 0.001, 0.02)
    t = np.arange(n) / SR
    return norm(x + 0.4 * np.sin(2 * np.pi * 120 * t) * env(n, 0.001, 0.03), 1.0)


def stamp():  # rubber stamp: dull low thud, short wood knock, no boom
    n = int(0.35 * SR)
    t = np.arange(n) / SR
    f = 95 - 35 * np.minimum(t / 0.08, 1)
    body = np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.002, 0.07)
    knock = bp(rng.standard_normal(n), 400, 2500) * env(n, 0.0005, 0.012)
    return norm(body + 0.6 * knock, 1.0)


def thock():  # soft UI block appearing (the red PASS box)
    n = int(0.15 * SR)
    t = np.arange(n) / SR
    return norm(np.sin(2 * np.pi * 330 * t) * env(n, 0.002, 0.03) + 0.3 * bp(rng.standard_normal(n), 1000, 3000) * env(n, 0.001, 0.008), 1.0)


def scribble(d=0.33):  # marker on paper: band noise with a fast wobble
    n = int(d * SR)
    t = np.arange(n) / SR
    x = bp(rng.standard_normal(n), 2500, 7000)
    wob = 0.55 + 0.45 * np.sin(2 * np.pi * 17 * t) ** 2
    e = np.minimum(t / 0.03, 1) * np.minimum((d - t) / 0.06, 1)
    return norm(x * wob * e, 1.0)


def click():  # lock snapping shut: two small metallic transients
    n = int(0.12 * SR)
    t = np.arange(n) / SR
    def tr(f, dly):
        y = np.zeros(n)
        k = int(dly * SR)
        m = n - k
        tt = t[:m]
        y[k:] = (np.sin(2 * np.pi * f * tt) + 0.5 * np.sin(2 * np.pi * f * 2.7 * tt)) * np.exp(-tt / 0.006)
        return y
    return norm(tr(3200, 0) + 0.8 * tr(2500, 0.035), 1.0)


def tick():
    n = int(0.05 * SR)
    t = np.arange(n) / SR
    return norm(np.sin(2 * np.pi * 1400 * t) * env(n, 0.0005, 0.008), 1.0)


track = np.zeros(int((DUR + 1) * SR))


def put(x, t, db):
    a = int(t * SR)
    b = min(a + len(x), len(track))
    track[a:b] += x[: b - a] * 10 ** (db / 20)


F = 30.0
# intro: "30 November 2026" types on (2 frames/char from frame 6)
for k, ch in enumerate("30 November 2026"):
    if ch != " ":
        put(key(), (6 + 2 * k) / F, -27)
# three Bill pages fly in and land, then the stamp
B0 = 66 / F
for ti in (0, 9, 18):
    put(swish(0.38, 400, 4000), B0 + ti / F - 0.04, -24)
    put(slap(), B0 + (ti + 10) / F, -27)
put(stamp(), B0 + 55 / F, -16)
# "1 December 2026:" types on (1.5 frames/char from frame 3), then the PASS box
C0 = 172 / F
for k, ch in enumerate("1 December 2026:"):
    if ch != " ":
        put(key(), C0 + (3 + 1.5 * k) / F, -28)
put(thock(), C0 + 49 / F, -20)
# news screenshots: slide in + red underline
D0 = 267 / F
for t0 in (0, 32):
    put(swish(0.35, 250, 2500), D0 + t0 / F, -27)
    put(scribble(0.33), D0 + (t0 + 12) / F, -29)
# face -> animation and animation -> animation: soft air whoosh only
for t in (17.9, 68.6, 95.5):
    put(swish(0.5, 200, 2200), t - 0.22, -28)
for t in (43.0, 78.3, 115.6):
    put(swish(0.4, 300, 3000), t - 0.18, -31)
put(tick(), 17.9 + 18.6 + 0.5, -30)          # Rooms: 10 of B = 1 of A
put(click(), 78.3 + 1.0 + 0.5 + 0.15, -22)   # History: 1976 lock
put(click(), 95.5 + 15.6 + 0.5 + 0.8 + 0.15, -22)  # New law: 2051 lock
for t in (95.5, 95.5 + 9.5 + 0.7, 95.5 + 15.6 + 0.5):  # step counter changes
    put(tick(), t, -32)

track = np.clip(track, -1, 1)
w = wave.open(OUT, "w")
w.setnchannels(1)
w.setsampwidth(2)
w.setframerate(SR)
w.writeframes((track * 32767).astype(np.int16).tobytes())
w.close()
print("ok", OUT)
