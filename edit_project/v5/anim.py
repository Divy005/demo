# Editorial "paper" explainer animations (Manim CE), 1080x1920 @30fps.
# Style: warm paper, black ink type, one accent colour per item, highlighter swipes,
# lines that draw on, numbers that count up. No glows, no neon.
import numpy as np
from manim import *

config.pixel_width = 1080
config.pixel_height = 1920
config.frame_rate = 30
config.frame_height = 16
config.frame_width = 9

PAPER = "#F2EEE5"
INK = "#1D1B18"
MUTED = "#7A746A"
RULE = "#CFC8BA"
RED = "#C8412D"
JAG = "#C27A1E"      # jaggery amber
SUG = "#3F6E9A"      # sugar blue-grey
HL = "#F5D54A"       # highlighter yellow
config.background_color = PAPER

SERIF = "DM Serif Display"
SANS = "Inter"
HAND = "Caveat"


def sans(s, size=40, color=INK, weight=SEMIBOLD):
    return Text(s, font=SANS, font_size=size, color=color, weight=weight)


def serif(s, size=72, color=INK):
    return Text(s, font=SERIF, font_size=size, color=color)


def hand(s, size=64, color=RED):
    return Text(s, font=HAND, font_size=size, color=color, weight=BOLD)


def fit(m, w=8.2):
    if m.width > w: m.scale_to_fit_width(w)
    return m


def highlighter(mob, pad=0.12, color=HL, opacity=0.65):
    r = Rectangle(width=mob.width + 2 * pad, height=mob.height * 0.62 + 2 * pad,
                  fill_color=color, fill_opacity=opacity, stroke_width=0)
    r.move_to(mob.get_center() + DOWN * mob.height * 0.12)
    r.set_z_index(-1)
    return r


def curve_fn(gi):
    return lambda m: gi * 0.95 * (m / 40) ** 1.6 * np.exp(-1.6 * (m / 40 - 1)) if m > 0 else 0


class Base(Scene):
    DUR = 5.0

    def setup(self):
        self.t = 0.0

    def P(self, *anims, rt=0.6, rf=smooth):
        self.play(*anims, run_time=rt, rate_func=rf)
        self.t += rt

    def W(self, until):
        if until - self.t > 1 / 60:
            self.wait(until - self.t)
            self.t = until

    def header(self, kicker, title):
        k = sans(kicker.upper(), 30, RED, BOLD)
        bar = Line(ORIGIN, RIGHT * 0.5, color=RED, stroke_width=6)
        kg = VGroup(bar, k).arrange(RIGHT, buff=0.22).move_to(UP * 6.15)
        t = fit(serif(title, 74)).next_to(kg, DOWN, buff=0.3)
        return kg, t

    def finish(self):
        self.W(self.DUR)


class Calories(Base):
    DUR = 8.1

    def construct(self):
        kg, title = self.header("Calories", "per 100 grams")
        self.P(FadeIn(kg, shift=DOWN * 0.15), FadeIn(title, shift=UP * 0.2), rt=0.5)
        W_MAX = 7.2
        rows = []
        for i, (name, val, col) in enumerate([("Jaggery", 383, JAG), ("Sugar", 387, SUG)]):
            y = 1.9 - i * 3.6
            lab = sans(name, 46, INK, BOLD).move_to([-4.0, y + 0.75, 0], aligned_edge=LEFT)
            track = Rectangle(width=W_MAX, height=0.62, stroke_width=0, fill_color=RULE, fill_opacity=0.45)
            track.move_to([-4.0, y - 0.25, 0], aligned_edge=LEFT)
            bar = Rectangle(width=W_MAX * val / 400, height=0.62, stroke_width=0, fill_color=col, fill_opacity=1)
            bar.move_to([-4.0, y - 0.25, 0], aligned_edge=LEFT)
            vt = ValueTracker(0)
            num = always_redraw(lambda vt=vt, y=y, col=col: VGroup(
                serif(f"{int(round(vt.get_value()))}", 84, INK), sans("kcal", 34, MUTED, MEDIUM)
            ).arrange(RIGHT, buff=0.15, aligned_edge=DOWN).move_to([4.0, y + 0.85, 0], aligned_edge=RIGHT))
            rows.append((lab, track, bar, vt, num, val))
        # jaggery row
        lab, track, bar, vt, num, val = rows[0]
        self.W(0.3)
        self.P(FadeIn(lab, shift=RIGHT * 0.2), FadeIn(track), FadeIn(num), rt=0.5)
        self.W(1.85)
        self.P(GrowFromEdge(bar, LEFT), vt.animate.set_value(val), rt=0.9, rf=rate_functions.ease_out_cubic)
        # sugar row
        lab, track, bar, vt, num, val = rows[1]
        self.W(4.15)
        self.P(FadeIn(lab, shift=RIGHT * 0.2), FadeIn(track), FadeIn(num), rt=0.5)
        self.W(6.25)
        self.P(GrowFromEdge(bar, LEFT), vt.animate.set_value(val), rt=0.9, rf=rate_functions.ease_out_cubic)
        # verdict
        note = hand("practically the same", 78).move_to(DOWN * 4.6)
        line = Line(LEFT * 3.0, RIGHT * 3.0, color=RED, stroke_width=5).next_to(note, DOWN, buff=0.1)
        self.W(7.2)
        self.P(FadeIn(note, shift=UP * 0.15), Create(line), rt=0.6)
        self.finish()


class WhatIsGI(Base):
    DUR = 350 / 30

    def construct(self):
        kg, title = self.header("Glycemic index", "What is GI?")
        self.P(FadeIn(kg, shift=DOWN * 0.15), FadeIn(title, shift=UP * 0.2), rt=0.5)
        # simple bowl icon
        bowl = VGroup(
            Arc(radius=1.3, start_angle=PI, angle=PI, color=INK, stroke_width=7),
            Line(LEFT * 1.55, RIGHT * 1.55, color=INK, stroke_width=7),
        )
        steam = VGroup(*[
            FunctionGraph(lambda x, p=p: 0.12 * np.sin(4 * x + p), x_range=[0, 1.1], color=MUTED, stroke_width=5)
            .rotate(PI / 2).shift(RIGHT * dx + UP * 0.75)
            for dx, p in [(-0.55, 0), (0, 1.5), (0.55, 3)]
        ])
        icon = VGroup(bowl, steam).move_to(UP * 1.6)
        cap = sans("You eat something", 48, INK, MEDIUM).next_to(icon, DOWN, buff=0.6)
        self.W(0.6)
        self.P(Create(bowl), rt=0.8)
        self.P(Create(steam), FadeIn(cap, shift=UP * 0.15), rt=0.6)
        # move to corner, bring in axes
        ax = Axes(x_range=[0, 120, 60], y_range=[0, 100, 50], x_length=7.0, y_length=5.4,
                  axis_config={"color": INK, "stroke_width": 4, "include_tip": False, "include_ticks": True,
                               "tick_size": 0.08}).move_to(DOWN * 1.7 + RIGHT * 0.25)
        xl = VGroup(*[sans(s, 32, MUTED, MEDIUM).next_to(ax.c2p(v, 0), DOWN, buff=0.25)
                      for v, s in [(0, "0"), (60, "1 hr"), (120, "2 hrs")]])
        yl = sans("Blood sugar", 34, MUTED, MEDIUM).rotate(PI / 2).next_to(ax.y_axis, LEFT, buff=0.3)
        self.W(4.0)
        self.P(VGroup(icon, cap).animate.scale(0.5).move_to(UP * 3.3 + LEFT * 2.2), rt=0.6)
        self.P(Create(ax), FadeIn(xl), FadeIn(yl), rt=0.7)
        hl = highlighter(xl[2], 0.1)
        self.W(4.55)
        self.P(GrowFromEdge(hl, LEFT), rt=0.35)
        cv = ax.plot(curve_fn(78), x_range=[0.5, 120], color=INK, stroke_width=8)
        dot = Dot(ax.c2p(0.5, 0), radius=0.11, color=RED)
        self.W(6.4)
        self.add(dot)
        self.P(Create(cv), MoveAlongPath(dot, cv), rt=2.0, rf=linear)
        area = ax.get_area(cv, x_range=[0.5, 120], color=JAG, opacity=0.28)
        msg = VGroup(sans("How much & how fast it rises", 40, INK, MEDIUM), serif("= GI", 70, RED)
                     ).arrange(DOWN, buff=0.25).move_to(DOWN * 5.85)
        self.W(9.7)
        self.P(FadeIn(area), FadeIn(msg[0], shift=UP * 0.15), rt=0.6)
        self.W(10.95)
        self.P(FadeIn(msg[1], scale=1.1), rt=0.4)
        self.finish()


def gi_axes():
    ax = Axes(x_range=[0, 120, 30], y_range=[0, 100, 25], x_length=7.0, y_length=7.0,
              axis_config={"color": INK, "stroke_width": 4, "include_tip": False, "tick_size": 0.08}
              ).move_to(DOWN * 0.35 + RIGHT * 0.35)
    grid = VGroup(*[DashedLine(ax.c2p(0, v), ax.c2p(120, v), color=RULE, stroke_width=2, dash_length=0.12)
                    for v in (25, 50, 75, 100)])
    ylab = VGroup(*[sans(str(v), 28, MUTED, MEDIUM).next_to(ax.c2p(0, v), LEFT, buff=0.2) for v in (0, 25, 50, 75, 100)])
    xlab = VGroup(*[sans(str(v), 28, MUTED, MEDIUM).next_to(ax.c2p(v, 0), DOWN, buff=0.22) for v in (0, 30, 60, 90, 120)])
    xt = sans("Minutes after eating", 32, MUTED, MEDIUM).next_to(xlab, DOWN, buff=0.25)
    return ax, VGroup(grid, ax, ylab, xlab, xt)


def tag(text, col, fg=PAPER, size=34):
    t = sans(text, size, fg, BOLD)
    box = RoundedRectangle(corner_radius=0.14, width=t.width + 0.45, height=t.height + 0.32,
                           fill_color=col, fill_opacity=1, stroke_width=0)
    return VGroup(box, t.move_to(box))


class Reference(Base):
    DUR = 257 / 30

    def construct(self):
        kg, title = self.header("The reference", "Pure glucose")
        ax, chart = gi_axes()
        self.P(FadeIn(kg, shift=DOWN * 0.15), FadeIn(title, shift=UP * 0.2), rt=0.5)
        self.P(FadeIn(chart), rt=0.6)
        g = ax.plot(curve_fn(100), x_range=[0.5, 120], color=INK, stroke_width=6)
        gd = DashedVMobject(g, num_dashes=46)
        self.W(2.2)
        self.P(Create(gd), rt=1.8, rf=linear)
        lab = sans("Pure glucose", 34, INK, BOLD).next_to(ax.c2p(40, 95), UP, buff=0.25)
        self.P(FadeIn(lab, shift=UP * 0.1), rt=0.4)
        big = VGroup(sans("GI of glucose", 42, INK, MEDIUM), serif("= 100", 96, INK)).arrange(DOWN, buff=0.12)
        big.move_to(DOWN * 6.25)
        hl = highlighter(big[1], 0.15)
        self.W(7.2)
        self.P(FadeIn(big, shift=UP * 0.2), rt=0.4)
        self.P(GrowFromEdge(hl, LEFT), rt=0.35)
        self.finish()


class GIChart(Base):
    DUR = 502 / 30

    def construct(self):
        kg, title = self.header("Glycemic index", "Jaggery vs Sugar")
        ax, chart = gi_axes()
        g = DashedVMobject(ax.plot(curve_fn(100), x_range=[0.5, 120], color=MUTED, stroke_width=4), num_dashes=46)
        glab = sans("Glucose = 100", 28, MUTED, MEDIUM).next_to(ax.c2p(70, 84), RIGHT, buff=0.15)
        self.P(FadeIn(kg), FadeIn(title), FadeIn(chart), FadeIn(g), FadeIn(glab), rt=0.35)
        j = ax.plot(curve_fn(85), x_range=[0.5, 120], color=JAG, stroke_width=9)
        s = ax.plot(curve_fn(65), x_range=[0.5, 120], color=SUG, stroke_width=9)
        jt = tag("Jaggery  ≈ 85", JAG).next_to(ax.c2p(40, 85 * 0.95), UP + LEFT * 0.6, buff=0.15)
        st = tag("Sugar  ≈ 65", SUG).move_to(ax.c2p(92, 50))
        self.W(0.4)
        self.P(Create(j), rt=1.1, rf=rate_functions.ease_in_out_sine)
        self.P(FadeIn(jt, shift=DOWN * 0.1), rt=0.35)
        self.W(4.3)
        self.P(Create(s), rt=1.1, rf=rate_functions.ease_in_out_sine)
        self.P(FadeIn(st, shift=DOWN * 0.1), rt=0.35)
        # bracket between peaks at 40 min
        x = 40
        p1, p2 = ax.c2p(x, 65 * 0.95), ax.c2p(x, 85 * 0.95)
        off = RIGHT * 0.45
        br = VGroup(Line(p1 + off * 0.4, p1 + off), Line(p1 + off, p2 + off), Line(p2 + off, p2 + off * 0.4)).set_color(RED).set_stroke(width=5)
        pct = tag("+30%", RED, size=44).next_to(br, RIGHT, buff=0.18)
        foot = fit(sans("85 vs 65  →  about 30% higher GI", 40, INK, SEMIBOLD)).move_to(DOWN * 6.35)
        self.W(9.2)
        self.P(Create(br), rt=0.4)
        self.P(FadeIn(pct, shift=LEFT * 0.15), FadeIn(foot, shift=UP * 0.15), rt=0.5)
        # rising race: dots along the first 40 minutes
        self.W(13.7)
        jr = ax.plot(curve_fn(85), x_range=[0.5, 40], stroke_width=0)
        sr = ax.plot(curve_fn(65), x_range=[0.5, 40], stroke_width=0)
        dj = Dot(jr.get_start(), radius=0.13, color=JAG).set_stroke(PAPER, 3)
        ds = Dot(sr.get_start(), radius=0.13, color=SUG).set_stroke(PAPER, 3)
        foot2 = fit(hand("jaggery spikes blood sugar higher & faster", 58), 8.0).move_to(DOWN * 6.35)
        self.add(dj, ds)
        self.P(MoveAlongPath(dj, jr), MoveAlongPath(ds, sr), FadeOut(foot), rt=1.5, rf=rate_functions.ease_in_out_sine)
        self.P(FadeIn(foot2, shift=UP * 0.15), rt=0.45)
        self.finish()


class Table(Base):
    DUR = 10.0

    def construct(self):
        kg, title = self.header("Nutrition · per 100 g", "Jaggery vs Sugar")
        self.P(FadeIn(kg, shift=DOWN * 0.15), FadeIn(title, shift=UP * 0.2), rt=0.5)
        X = [-4.1, 0.6, 3.35]
        top = 3.0
        head = VGroup(sans("Jaggery", 40, JAG, BOLD).move_to([X[1], top, 0]),
                      sans("Sugar", 40, SUG, BOLD).move_to([X[2], top, 0]))
        rule0 = Line([-4.1, top - 0.45, 0], [4.1, top - 0.45, 0], color=INK, stroke_width=4)
        data = [("Calories", "383 kcal", "387 kcal"), ("Glycemic index", "≈ 85", "≈ 65"),
                ("Iron", "2.6–11 mg", "≈ 0 mg"), ("Calcium", "40–100 mg", "≈ 1 mg")]
        rows = []
        for i, (a, b, c) in enumerate(data):
            y = top - 1.2 - i * 1.15
            r = VGroup(sans(a, 36, INK, MEDIUM).move_to([X[0], y, 0], aligned_edge=LEFT),
                       sans(b, 35, INK, BOLD).move_to([X[1], y, 0]),
                       sans(c, 35, INK, BOLD).move_to([X[2], y, 0]),
                       Line([-4.1, y - 0.55, 0], [4.1, y - 0.55, 0], color=RULE, stroke_width=2))
            rows.append(r)
        src = fit(sans("Approx. values · IFCT/NIN (India), USDA, international GI tables", 22, MUTED, MEDIUM)).move_to(DOWN * 6.9)
        self.P(FadeIn(head), Create(rule0), FadeIn(src), rt=0.4)
        for r in rows:
            self.P(FadeIn(r, shift=UP * 0.15), rt=0.3)
        hls = VGroup(highlighter(rows[2][1], 0.1), highlighter(rows[3][1], 0.1))
        self.W(2.6)
        self.P(*[GrowFromEdge(h, LEFT) for h in hls], rt=0.45)
        card_t = VGroup(sans("1 tsp of jaggery gives", 40, INK, MEDIUM),
                        fit(serif("under 5% of your daily iron", 62, RED), 7.4),
                        sans("You'd need to eat a lot of it to matter", 32, MUTED, MEDIUM)).arrange(DOWN, buff=0.22)
        card = RoundedRectangle(corner_radius=0.2, width=8.2, height=card_t.height + 0.8,
                                fill_color="#FBF8F2", fill_opacity=1, stroke_color=INK, stroke_width=3)
        cg = VGroup(card, card_t.move_to(card)).move_to(DOWN * 4.25)
        self.W(5.3)
        self.P(FadeIn(cg, shift=UP * 0.25), rt=0.5)
        self.finish()
