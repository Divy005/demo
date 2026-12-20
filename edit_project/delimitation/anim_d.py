"""Delimitation video — editorial explainer style (cream paper, unit dots, hemicycle).
Render: ~/mvenv/bin/manim render -q h --resolution 1080,1920 --fps 30 --disable_caching -o Hook.mp4 --media_dir mm_hook anim_d.py Hook
"""
from manim import *
import numpy as np

config.frame_height = 16
config.frame_width = 9
config.background_color = "#F6F4EE"

INK = "#1A1A1A"
GREY = "#8C8A85"
FAINT = "#DAD7CF"
CORAL = "#EF7F6C"
SKY = "#4FB3E8"
GREEN = "#4DB879"
SANS = "Inter Tight"
MONO = "IBM Plex Mono"
GU = "Noto Sans Gujarati"


def T(s, size=40, font=SANS, color=INK, weight=MEDIUM):
    return Text(s, font=font, font_size=size, color=color, weight=weight)


def grid_patch(cols, rows, step, corner):
    g = VGroup()
    w, h = cols * step, rows * step
    for i in range(cols + 1):
        g.add(Line([i * step, 0, 0], [i * step, h, 0]))
    for j in range(rows + 1):
        g.add(Line([0, j * step, 0], [w, j * step, 0]))
    g.set_stroke(FAINT, 1.2)
    g.move_to(corner, aligned_edge=corner)
    return g


def stat(num, unit, size=96, color=INK):
    n = T(num, size, weight=SEMIBOLD, color=color)
    u = T(unit, size * 0.42, font=GU, color=color, weight=MEDIUM)
    u.next_to(n, DOWN, buff=0.08, aligned_edge=LEFT)
    return VGroup(n, u)


def hemicycle(n=543, r0=0.55, r1=1.35, dot=0.028):
    rows = 9
    radii = np.linspace(r0, r1, rows)
    weights = radii / radii.sum()
    counts = np.floor(weights * n).astype(int)
    counts[-1] += n - counts.sum()
    seats = VGroup()
    for r, c in zip(radii, counts):
        blocks, gap = 4, 0.09  # aisles split the house into 4 wedges
        span = (PI - gap * (blocks - 1)) / blocks
        for k in range(c):
            b, j = divmod(k, int(np.ceil(c / blocks)))
            per = int(np.ceil(c / blocks))
            a = b * (span + gap) + span * (j + 0.5) / per
            seats.add(Circle(dot, stroke_color=INK, stroke_width=1.1).move_to([-r * np.cos(a), -r * np.sin(a), 0]))
    # sort so they pop in from the centre aisle outwards (looks like filling a house)
    seats.submobjects.sort(key=lambda m: abs(m.get_center()[0]))
    speaker = RoundedRectangle(corner_radius=0.18, width=0.5, height=0.42, fill_color=INK, fill_opacity=1, stroke_width=0)
    speaker.move_to([0, -0.12, 0])
    return seats, speaker


def people(n, cols=10, step=0.17, r=0.055, color=INK):
    g = VGroup(*[Dot(radius=r, color=color) for _ in range(n)])
    for i, d in enumerate(g):
        d.move_to([(i % cols) * step, (i // cols) * step, 0])
    return g


class Hook(Scene):
    """1971: 55 crore people, 543 seats  ->  today: 140+ crore people, still 543 seats."""

    def construct(self):
        self.add(grid_patch(5, 4, 0.9, UR * [4.5, 8, 0]), grid_patch(4, 4, 0.9, DL * [4.5, 8, 0]))
        src = T("Source: Census of India", 22, MONO, GREY, NORMAL).to_corner(DL, buff=0.45)
        key = VGroup(Dot(radius=0.07, color=INK), T("= 1 કરોડ લોકો", 22, GU, GREY, NORMAL)).arrange(RIGHT, buff=0.15)
        key.to_corner(DR, buff=0.45)

        yl, x71, x26 = -1.2, -2.0, 2.0
        COLS, STEP = 8, 0.21

        def node(x):
            return VGroup(Circle(0.17, stroke_color=INK, stroke_width=3), Dot(radius=0.1, color=INK)).move_to([x, yl, 0])

        def grid(n, x, color):
            g = people(n, cols=COLS, step=STEP, r=0.07, color=color)
            g.move_to([x, 0, 0]).align_to([0, yl + 0.4, 0], DOWN)
            return g

        def label(num, x, g, color):
            st = stat(num, "કરોડ લોકો", 84, color)
            st.next_to(g, UP, buff=0.3).set_x(x)
            return st

        # ---- 1971 ----
        n71 = node(x71)
        y71 = T("1971", 64, weight=SEMIBOLD).next_to(n71, DOWN, buff=0.3)
        self.play(GrowFromCenter(n71), FadeIn(y71, shift=UP * 0.2), FadeIn(src), FadeIn(key), run_time=0.7)
        p71 = grid(55, x71, INK)
        l71 = label("55", x71, p71, INK)
        self.play(LaggedStart(*[FadeIn(d, scale=0.3) for d in p71], lag_ratio=0.02),
                  FadeIn(l71, shift=DOWN * 0.2), run_time=1.3)

        seats, spk = hemicycle(r0=0.6, r1=2.0, dot=0.021)
        house = VGroup(seats, spk).move_to([1.15, -4.9, 0])
        seat_lbl = stat("543", "લોકસભા સીટ", 100).next_to(house, LEFT, buff=0.35).align_to(house, UP)
        self.play(FadeIn(spk, scale=0.6), run_time=0.3)
        self.play(LaggedStart(*[FadeIn(s, scale=0.2) for s in seats], lag_ratio=0.002),
                  FadeIn(seat_lbl, shift=RIGHT * 0.2), run_time=1.4)
        self.wait(0.3)

        # ---- timeline runs to today ----
        line = Line([x71 + 0.17, yl, 0], [x26 - 0.17, yl, 0], color=INK, stroke_width=3)
        n26 = node(x26)
        y26 = T("આજે", 58, GU, weight=SEMIBOLD).next_to(n26, DOWN, buff=0.3)
        self.play(Create(line), rate_func=rate_functions.ease_in_out_cubic, run_time=0.9)
        self.play(GrowFromCenter(n26), FadeIn(y26, shift=UP * 0.2), run_time=0.5)
        self.play(p71.animate.set_color(FAINT), l71.animate.set_color(GREY), run_time=0.4)

        p26 = grid(140, x26, CORAL)
        l26 = label("140+", x26, p26, CORAL)
        self.play(LaggedStart(*[FadeIn(d, scale=0.3) for d in p26], lag_ratio=0.012),
                  FadeIn(l26, shift=DOWN * 0.2), run_time=1.6)

        # ---- punchline: seats did not move ----
        same = T("હજી પણ", 36, GU, CORAL, SEMIBOLD).next_to(seat_lbl, UP, buff=0.18, aligned_edge=LEFT)
        ul = Line(seat_lbl[0].get_corner(DL) + DOWN * 0.07, seat_lbl[0].get_corner(DR) + DOWN * 0.07, color=CORAL, stroke_width=7)
        self.play(FadeIn(same, shift=DOWN * 0.15), Create(ul), Indicate(seat_lbl[0], color=INK, scale_factor=1.08), run_time=0.8)
        self.wait(1.2)
        self.play(*[FadeOut(m) for m in self.mobjects], run_time=0.5)
