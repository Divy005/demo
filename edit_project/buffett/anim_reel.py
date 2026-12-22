"""Buffett = ભંગારવાળો reel: 9:16 animation clips (same style as anim_b.py).
Render: ~/mvenv/bin/manim render -qh --fps 30 --resolution 1080,1920 --disable_caching --media_dir mm anim_reel.py R1Hook
Keep the top ~250px and bottom ~350px light (Reels UI)."""
from manim import *
import numpy as np

config.frame_width = 9
config.frame_height = 16
config.background_color = "#F6F4EE"

INK, GREY, FAINT = "#1A1A1A", "#8C8A85", "#DAD7CF"
CORAL, SKY, GREEN, PILL = "#EF7F6C", "#4FB3E8", "#4DB879", "#4A4A4A"
SANS, MONO, GU = "Inter Tight", "IBM Plex Mono", "Noto Sans Gujarati"
SAFE_TOP, SAFE_BOT = 6.0, -5.0  # y limits for content


def T(s, size=40, font=SANS, color=INK, weight=MEDIUM):
    return Text(s, font=font, font_size=size, color=color, weight=weight)


def G(s, size=40, color=INK, weight=MEDIUM):
    return Text(s, font=GU, font_size=size, color=color, weight=weight)


def pill(s, color=PILL, size=34, font=GU, txt="#FFFFFF"):
    t = Text(s, font=font, font_size=size, color=txt, weight=SEMIBOLD)
    r = RoundedRectangle(corner_radius=0.2, width=t.width + 0.6, height=t.height + 0.4,
                         fill_color=color, fill_opacity=1, stroke_width=0)
    return VGroup(r, t.move_to(r))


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


def src(s):
    return T("Source: " + s, 18, MONO, GREY, NORMAL).move_to([0, SAFE_BOT - 0.4, 0])


class Paper(Scene):
    def paper(self):
        self.add(grid_patch(5, 4, 0.4, UL * 8 + LEFT * 0.5 + RIGHT * 0.0 + LEFT * 4.0),
                 grid_patch(5, 4, 0.4, DR * 8 + RIGHT * 4.5 + DOWN * 0.0),
                 T("Educational only, not investment advice", 15, MONO, FAINT, NORMAL).move_to([0, SAFE_BOT - 0.9, 0]))


def cart():
    body = Polygon([-1.1, 0.2, 0], [1.1, 0.2, 0], [0.9, -0.7, 0], [-0.9, -0.7, 0],
                   fill_color=GREY, fill_opacity=1, stroke_width=0)
    w1 = Circle(0.25, fill_color=INK, fill_opacity=1, stroke_width=0).move_to([-0.55, -0.95, 0])
    w2 = w1.copy().move_to([0.55, -0.95, 0])
    handle = Line([1.1, 0.2, 0], [1.6, 0.8, 0], stroke_color=INK, stroke_width=6)
    junk = VGroup(Square(0.4, fill_color=CORAL, fill_opacity=1, stroke_width=0).move_to([-0.5, 0.45, 0]),
                  Circle(0.25, fill_color=SKY, fill_opacity=1, stroke_width=0).move_to([0.05, 0.45, 0]),
                  Rectangle(width=0.5, height=0.3, fill_color=GREEN, fill_opacity=1, stroke_width=0).move_to([0.55, 0.4, 0]))
    return VGroup(junk, body, w1, w2, handle)


def ledger():
    page = RoundedRectangle(corner_radius=0.1, width=2.4, height=2.0, fill_color="#FFFFFF", fill_opacity=1,
                            stroke_color=INK, stroke_width=3)
    lines = VGroup(*[Line([-0.9, y, 0], [0.9, y, 0], stroke_color=FAINT, stroke_width=4) for y in (0.55, 0.2, -0.15, -0.5)])
    dollar = T("$", 60, weight=SEMIBOLD, color=GREEN).move_to([0.75, -0.55, 0])
    return VGroup(page, lines, dollar)


def cigar():
    butt = RoundedRectangle(corner_radius=0.12, width=2.2, height=0.36, fill_color="#B98A5E", fill_opacity=1, stroke_width=0)
    band = Rectangle(width=0.25, height=0.36, fill_color=CORAL, fill_opacity=1, stroke_width=0).shift(LEFT * 0.6)
    ash = Rectangle(width=0.32, height=0.34, fill_color=GREY, fill_opacity=1, stroke_width=0).shift(RIGHT * 1.15)
    ember = Circle(0.13, fill_color="#F2994A", fill_opacity=1, stroke_width=0).shift(RIGHT * 1.36)
    smoke = VMobject(stroke_color=GREY, stroke_width=4).set_points_smoothly(
        [[1.4, 0.2, 0], [1.25, 0.7, 0], [1.55, 1.2, 0], [1.3, 1.7, 0]])
    return VGroup(butt, band, ash, ember, smoke)


class R1Hook(Paper):  # 0–6 s
    def construct(self):
        self.paper()
        c = cart().scale(1.1).move_to([0, 3.0, 0])
        cl = G("ભંગારવાળો", 46, weight=SEMIBOLD).next_to(c, DOWN, buff=0.35)
        l = ledger().scale(1.1).move_to([0, -2.6, 0])
        ll = T("Warren Buffett", 44, weight=SEMIBOLD).next_to(l, DOWN, buff=0.35)
        eq = T("=", 140, weight=SEMIBOLD, color=GREY).move_to([-1.3, -0.1, 0])
        self.play(FadeIn(c, shift=RIGHT * 0.4), FadeIn(cl), run_time=0.6)
        self.play(FadeIn(l, shift=LEFT * 0.4), FadeIn(ll), run_time=0.6)
        self.play(GrowFromCenter(eq), run_time=0.4)
        same = pill("SAME?", CORAL, 60, SANS).rotate(-6 * DEGREES).move_to([1.5, -0.1, 0])
        self.play(FadeIn(same, scale=1.6), run_time=0.35)
        self.wait(3.5)


class R2Fridge(Paper):  # 6–18 s
    def construct(self):
        self.paper()
        h = G("ભંગારવાળો શું કરે?", 52, weight=SEMIBOLD).move_to([0, 5.3, 0])
        fr = VGroup(RoundedRectangle(corner_radius=0.15, width=2.2, height=3.6, fill_color="#FFFFFF", fill_opacity=1,
                                     stroke_color=INK, stroke_width=4),
                    Line([-1.1, 0.5, 0], [1.1, 0.5, 0], stroke_color=INK, stroke_width=4),
                    Line([0.75, 1.3, 0], [0.75, 0.8, 0], stroke_color=INK, stroke_width=6),
                    Line([0.75, 0.1, 0], [0.75, -0.6, 0], stroke_color=INK, stroke_width=6)).move_to([0, 1.8, 0])
        tag = pill("₹500", SKY, 48, SANS).next_to(fr, RIGHT, buff=0.3).shift(UP * 1.0)
        self.play(FadeIn(h), run_time=0.5)
        self.play(FadeIn(fr, shift=UP * 0.3), run_time=0.6)
        self.play(FadeIn(tag, scale=1.3), run_time=0.4)
        self.wait(2.2)
        parts = [("Copper", "#C77D3A"), ("લોખંડ", GREY), ("Plastic", SKY)]
        blocks = VGroup()
        for name, col in parts:
            b = RoundedRectangle(corner_radius=0.12, width=2.3, height=1.0, fill_color=col, fill_opacity=1, stroke_width=0)
            t = (G(name, 34, "#FFFFFF", SEMIBOLD) if name == "લોખંડ" else T(name, 34, color="#FFFFFF", weight=SEMIBOLD)).move_to(b)
            blocks.add(VGroup(b, t))
        blocks.arrange(RIGHT, buff=0.25).move_to([0, -1.6, 0])
        self.play(fr.animate.set_opacity(0.25), tag.animate.set_opacity(0.4),
                  LaggedStart(*[FadeIn(b, shift=DOWN * 0.6) for b in blocks], lag_ratio=0.3), run_time=1.4)
        self.wait(1.2)
        tot = VGroup(T("=", 60, color=GREY), T("₹800", 110, weight=SEMIBOLD, color=GREEN)).arrange(RIGHT, buff=0.3).move_to([0, -3.4, 0])
        self.play(FadeIn(tot, shift=UP * 0.2), run_time=0.6)
        note = T("ઉદાહરણ", 20, MONO, GREY, NORMAL)
        note = G("ઉદાહરણ", 22, GREY).next_to(tot, DOWN, buff=0.2)
        self.add(note)
        self.wait(1.5)
        msg = pill("fridge નહીં, અંદરનો માલ જુએ", PILL, 38).move_to([0, 4.2, 0])
        self.play(FadeIn(msg, shift=DOWN * 0.2), run_time=0.6)
        self.wait(3.5)


class R3Berkshire(Paper):  # 18–36 s
    def construct(self):
        self.paper()
        self.add(src("Buffett, 2014 shareholder letter"))
        h = VGroup(T("Warren Buffett", 48, weight=SEMIBOLD), G("company નહીં, balance sheet જોતા", 32, GREY)
                   ).arrange(DOWN, buff=0.12).move_to([0, 5.2, 0])
        self.play(FadeIn(h), run_time=0.6)
        rows = [("Cash", GREEN, "+"), ("માલ", GREEN, "+"), ("ઉઘરાણી", GREEN, "+"), ("બધું દેવું", CORAL, "−")]
        grp = VGroup()
        for name, col, sign in rows:
            r = VGroup(T(sign, 54, weight=SEMIBOLD, color=col), G(name, 46, col, SEMIBOLD)).arrange(RIGHT, buff=0.35)
            grp.add(r)
        grp.arrange(DOWN, aligned_edge=LEFT, buff=0.3).move_to([0, 2.4, 0])
        for r in grp:
            self.play(FadeIn(r, shift=RIGHT * 0.2), run_time=0.45)
            self.wait(0.7)
        line = Line([-2.2, 0.55, 0], [2.2, 0.55, 0], stroke_color=INK, stroke_width=4)
        res = G("અંદરનો માલ (share દીઠ)", 34, weight=SEMIBOLD).move_to([0, 0.05, 0])
        self.play(Create(line), FadeIn(res), run_time=0.6)
        rule = pill("અંદરનો માલ > share ભાવ  →  ખરીદો", PILL, 34).move_to([0, -0.9, 0])
        self.play(FadeIn(rule, shift=UP * 0.2), run_time=0.6)
        self.wait(3)
        self.play(FadeOut(grp), FadeOut(line), FadeOut(res), rule.animate.scale(0.8).move_to([0, 3.4, 0]), run_time=0.7)
        yr = T("Berkshire Hathaway, 1962", 30, MONO, GREY, NORMAL).move_to([0, 2.5, 0])
        self.play(FadeIn(yr), run_time=0.4)
        base = -4.0
        def bar(v, col, x, num, lab):
            b = Rectangle(width=2.2, height=v * 0.38, fill_color=col, fill_opacity=1, stroke_width=0).move_to([x, base + v * 0.19, 0])
            n = T(num, 78, weight=SEMIBOLD, color=col).next_to(b, UP, buff=0.2)
            l = G(lab, 32).next_to(b, DOWN, buff=0.2)
            return VGroup(b, n, l)
        b1 = bar(7.50, SKY, -1.8, "$7.50", "share નો ભાવ")
        b2 = bar(10.25, GREEN, 1.8, "$10.25", "અંદરનો માલ")
        self.play(GrowFromEdge(b1[0], DOWN), FadeIn(b1[1]), FadeIn(b1[2]), run_time=0.7)
        self.wait(0.8)
        self.play(GrowFromEdge(b2[0], DOWN), FadeIn(b2[1]), FadeIn(b2[2]), run_time=0.7)
        gap = DashedLine([-2.9, base + 7.5 * 0.38, 0], [2.9, base + 7.5 * 0.38, 0], stroke_color=SKY, stroke_width=4)
        extra = G("+37%", 40, "#FFFFFF", SEMIBOLD).move_to(b2[0].get_top() + DOWN * 0.55)
        self.play(Create(gap), FadeIn(extra), run_time=0.6)
        self.wait(4)


class R4Dempster(Paper):  # 36–52 s
    def construct(self):
        self.paper()
        self.add(src("Buffett Partnership letter, 18 Jan 1963"))
        h = VGroup(G("અસલી કમાલ: પૈસા કાઢવા", 50, weight=SEMIBOLD), T("Dempster Mill, 1962", 30, MONO, GREY, NORMAL)
                   ).arrange(DOWN, buff=0.15).move_to([0, 5.2, 0])
        self.play(FadeIn(h), run_time=0.6)
        # godown boxes shrinking into cash
        boxes = VGroup(*[Square(0.55, fill_color="#B98A5E", fill_opacity=1, stroke_color="#F6F4EE", stroke_width=3)
                         for _ in range(21)]).arrange_in_grid(3, 7, buff=0.05).move_to([0, 2.6, 0])
        bl = VGroup(G("Godown નો માલ", 34), T("$4.2M", 60, weight=SEMIBOLD)).arrange(RIGHT, buff=0.3).next_to(boxes, DOWN, buff=0.3)
        self.play(LaggedStart(*[FadeIn(b, scale=0.6) for b in boxes], lag_ratio=0.03), FadeIn(bl), run_time=1.2)
        self.wait(1.5)
        gone = boxes[8:]
        cash = VGroup(*[Rectangle(width=0.9, height=0.22, fill_color=GREEN, fill_opacity=1, stroke_color="#F6F4EE",
                                  stroke_width=2) for _ in range(8)]).arrange(UP, buff=0).move_to([2.9, 2.6, 0])
        new_bl = VGroup(G("Godown નો માલ", 34), T("$1.6M", 60, weight=SEMIBOLD, color=GREEN)).arrange(RIGHT, buff=0.3).move_to(bl)
        self.play(*[b.animate.move_to(cash.get_center()).scale(0.1).set_opacity(0) for b in gone],
                  LaggedStart(*[FadeIn(c, shift=UP * 0.2) for c in cash], lag_ratio=0.1),
                  Transform(bl, new_bl), run_time=1.8)
        self.play(boxes[:8].animate.move_to([-1.2, 2.6, 0]), run_time=0.5)
        cl = G("cash", 34, GREEN, SEMIBOLD).next_to(cash, UP, buff=0.2)
        self.play(FadeIn(cl), run_time=0.4)
        self.wait(2)
        # value counter
        vt = ValueTracker(35.0)
        num = always_redraw(lambda: T(f"${vt.get_value():.2f}" if vt.get_value() > 50 else f"${vt.get_value():.0f}", 140,
                                      weight=SEMIBOLD, color=GREEN if vt.get_value() > 36 else INK).move_to([0, -2.0, 0]))
        lab = G("share દીઠ value", 34, GREY).move_to([0, -3.3, 0])
        self.play(FadeIn(num), FadeIn(lab), run_time=0.5)
        self.wait(0.6)
        self.play(vt.animate.set_value(51.26), run_time=2.0, rate_func=smooth)
        yr = pill("1 વર્ષમાં", PILL, 34).move_to([0, -0.6, 0])
        self.play(FadeIn(yr, shift=DOWN * 0.2), run_time=0.5)
        self.wait(4)


class R5Cigar(Paper):  # 52–64 s
    def construct(self):
        self.paper()
        road = Line([-5, -0.6, 0], [5, -0.6, 0], stroke_color=FAINT, stroke_width=8)
        c = cigar().scale(1.5).move_to([0, -0.2, 0])
        self.play(Create(road), FadeIn(c, shift=DOWN * 0.4), run_time=0.9)
        name = VGroup(T("CIGAR BUTT", 96, weight=SEMIBOLD), T("MODEL", 60, weight=SEMIBOLD, color=GREY)
                      ).arrange(DOWN, buff=0.1).move_to([0, 3.6, 0])
        self.play(FadeIn(name, shift=DOWN * 0.2), run_time=0.7)
        self.wait(1.5)
        for _ in range(2):
            self.play(c[3].animate.scale(1.6).set_color("#F28C28"), rate_func=there_and_back, run_time=1.0)
        free = pill("છેલ્લો કશ = મફત", GREEN, 46).move_to([0, -2.4, 0])
        self.play(FadeIn(free, scale=0.9), run_time=0.6)
        ppl = G("લોકો: નકામું  •  Buffett: મફત value", 32, GREY).move_to([0, -3.6, 0])
        self.play(FadeIn(ppl), run_time=0.5)
        self.wait(4.5)


class R6CTA(Paper):  # 64–72 s
    def construct(self):
        self.paper()
        mem = G("બહાર નહીં,", 84, weight=SEMIBOLD)
        mem2 = G("અંદર જુઓ", 96, GREEN, SEMIBOLD)
        grp = VGroup(mem, mem2).arrange(DOWN, buff=0.25).move_to([0, 2.4, 0])
        ul = Line(mem2.get_corner(DL) + DOWN * 0.15, mem2.get_corner(DR) + DOWN * 0.15, stroke_color=GREEN, stroke_width=10)
        self.play(FadeIn(mem, shift=UP * 0.2), run_time=0.5)
        self.play(FadeIn(mem2, shift=UP * 0.2), Create(ul), run_time=0.7)
        q = G("ભંગાર માં ખજાનો વાળો ધંધો?", 40, weight=SEMIBOLD).move_to([0, -1.0, 0])
        chip = pill("Comment માં કહો 👇".replace(" 👇", ""), PILL, 40).move_to([0, -2.2, 0])
        self.play(FadeIn(q), run_time=0.5)
        self.play(FadeIn(chip, shift=UP * 0.2), run_time=0.5)
        self.wait(5)
