"""Buffett 'One Puff' explainer: animation clips, 16:9, delimitation STYLE_GUIDE.
Render one scene:
  ~/mvenv/bin/manim render -q h --fps 30 --disable_caching --media_dir mm anim_b.py S1Berkshire
Colours: green = assets/value, coral = liabilities/risk, blue = market price, grey = past focus.
"""
from manim import *
import numpy as np

config.frame_width = 16
config.frame_height = 9
config.background_color = "#F6F4EE"

INK, GREY, FAINT = "#1A1A1A", "#8C8A85", "#DAD7CF"
CORAL, SKY, GREEN, PILL = "#EF7F6C", "#4FB3E8", "#4DB879", "#4A4A4A"
SANS, MONO, GU = "Inter Tight", "IBM Plex Mono", "Noto Sans Gujarati"


def T(s, size=40, font=SANS, color=INK, weight=MEDIUM):
    return Text(s, font=font, font_size=size, color=color, weight=weight)


def G(s, size=40, color=INK, weight=MEDIUM):
    return Text(s, font=GU, font_size=size, color=color, weight=weight)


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


def source(s):
    return T("Source: " + s, 20, MONO, GREY, NORMAL).to_corner(DL, buff=0.35)


def disclaimer():
    return T("Educational only, not investment advice", 16, MONO, FAINT, NORMAL).to_corner(DR, buff=0.3)


def pill(s, color=PILL, size=30, font=SANS, txt="#FFFFFF"):
    t = Text(s, font=font, font_size=size, color=txt, weight=SEMIBOLD)
    r = RoundedRectangle(corner_radius=0.18, width=t.width + 0.6, height=t.height + 0.36,
                         fill_color=color, fill_opacity=1, stroke_width=0)
    return VGroup(r, t.move_to(r))


class Paper(Scene):
    def paper(self):
        self.add(grid_patch(7, 4, 0.45, UL * 4.5 + LEFT * 3.5),
                 grid_patch(7, 4, 0.45, DR * 4.5 + RIGHT * 3.5),
                 disclaimer())

    def bar(self, h, color, w=1.2, base=-2.6):
        return Rectangle(width=w, height=max(h, 0.001), fill_color=color, fill_opacity=1,
                         stroke_width=0).move_to([0, base + h / 2, 0])


def mill():
    body = Rectangle(width=4.2, height=1.6, fill_color=INK, fill_opacity=1, stroke_width=0)
    teeth = VGroup(*[Polygon([x, 0.8, 0], [x + 0.7, 0.8, 0], [x + 0.7, 1.35, 0],
                             fill_color=INK, fill_opacity=1, stroke_width=0)
                     for x in np.arange(-2.1, 2.0, 0.7)])
    chim = Rectangle(width=0.35, height=1.6, fill_color=INK, fill_opacity=1, stroke_width=0).move_to([1.6, 1.6, 0])
    wins = VGroup(*[Square(0.32, fill_color="#F6F4EE", fill_opacity=1, stroke_width=0).move_to([x, -0.1, 0])
                    for x in np.arange(-1.6, 1.8, 0.55)])
    return VGroup(body, teeth, chim, wins)


def cigar():
    butt = RoundedRectangle(corner_radius=0.12, width=2.2, height=0.36, fill_color="#B98A5E",
                            fill_opacity=1, stroke_width=0)
    band = Rectangle(width=0.25, height=0.36, fill_color=CORAL, fill_opacity=1, stroke_width=0).shift(LEFT * 0.6)
    ash = Rectangle(width=0.32, height=0.34, fill_color=GREY, fill_opacity=1, stroke_width=0).shift(RIGHT * 1.15)
    ember = Circle(0.13, fill_color="#F2994A", fill_opacity=1, stroke_width=0).shift(RIGHT * 1.36)
    smoke = VMobject(stroke_color=GREY, stroke_width=3).set_points_smoothly(
        [[1.4, 0.2, 0], [1.25, 0.7, 0], [1.55, 1.2, 0], [1.3, 1.7, 0]])
    return VGroup(butt, band, ash, ember, smoke)


# ---------------------------------------------------------------- 0. Cold open
class S0Open(Paper):
    def construct(self):
        self.paper()
        yr = T("1962", 120, weight=SEMIBOLD).to_edge(UP, buff=0.7)
        m = mill().shift(DOWN * 0.4 + LEFT * 3)
        smoke = VMobject(stroke_color=GREY, stroke_width=5).set_points_smoothly(
            [[-1.4, 2.0, 0], [-1.6, 2.6, 0], [-1.2, 3.1, 0]])
        lbl = T("Berkshire Hathaway", 40, weight=SEMIBOLD).next_to(m, DOWN, buff=0.35)
        sub = G("ડૂબતી textile mill", 30, GREY).next_to(lbl, DOWN, buff=0.12)
        self.play(FadeIn(yr, shift=DOWN * 0.2), run_time=0.8)
        self.play(FadeIn(m, shift=UP * 0.3), Create(smoke), run_time=1.2)
        self.play(FadeIn(lbl), FadeIn(sub), run_time=0.8)
        self.play(FadeOut(smoke), m.animate.set_fill(GREY), run_time=1.5)
        tick = stat_block("$7.50", "share નો ભાવ", SKY).shift(RIGHT * 3.6 + DOWN * 0.2)
        self.play(FadeIn(tick, shift=LEFT * 0.4), run_time=0.8)
        self.wait(2.5)
        self.play(*[FadeOut(x) for x in (m, lbl, sub, tick)], run_time=0.6)
        f = T("FACTORY", 110, weight=SEMIBOLD, color=GREY)
        self.play(FadeIn(f), run_time=0.6)
        strike = Line(f.get_left() + LEFT * 0.2, f.get_right() + RIGHT * 0.2, stroke_color=CORAL, stroke_width=10)
        self.play(Create(strike), run_time=0.5)
        bs = T("BALANCE SHEET", 110, weight=SEMIBOLD).shift(DOWN * 1.6)
        self.play(VGroup(f, strike).animate.shift(UP * 0.6).set_opacity(0.4), Write(bs), run_time=1.2)
        self.wait(2)
        self.play(*[FadeOut(x) for x in (f, strike, bs, yr)], run_time=0.6)
        # roadmap
        names = ["Berkshire 1962", "Dempster 1961", "Sanborn 1958", "Catch", "Calculator"]
        xs = np.linspace(-6, 6, 5)
        line = Line([-6, 0, 0], [6, 0, 0], stroke_color=INK, stroke_width=3)
        nodes = VGroup(*[VGroup(Circle(0.22, stroke_color=INK, stroke_width=4, fill_color="#F6F4EE", fill_opacity=1),
                                Dot(radius=0.08, color=INK)).move_to([x, 0, 0]) for x in xs])
        labs = VGroup(*[T(n, 28, weight=SEMIBOLD).next_to(nodes[i], DOWN if i % 2 == 0 else UP, buff=0.35)
                        for i, n in enumerate(names)])
        title = G("આજે: One Puff model", 52, weight=SEMIBOLD).to_edge(UP, buff=0.9)
        self.play(FadeIn(title), Create(line), run_time=1)
        for n, l in zip(nodes, labs):
            self.play(GrowFromCenter(n), FadeIn(l, shift=UP * 0.1), run_time=0.45)
        self.wait(3)


def stat_block(num, unit, color=INK, size=110):
    n = T(num, size, weight=SEMIBOLD, color=color)
    u = G(unit, size * 0.3, color=GREY)
    u.next_to(n, DOWN, buff=0.1, aligned_edge=LEFT)
    return VGroup(n, u)


# ---------------------------------------------------------------- 1. Berkshire maths
class S1Berkshire(Paper):
    def construct(self):
        self.paper()
        src = source("Buffett, 2014 shareholder letter")
        self.add(src)
        h = T("Berkshire Hathaway, Dec 1962", 34, MONO, GREY, NORMAL).to_edge(UP, buff=0.5)
        self.play(FadeIn(h), run_time=0.6)
        # market cap
        eq = VGroup(T("1,583,680", 64, weight=SEMIBOLD), G("shares", 32, GREY), T("×", 56, color=GREY),
                    T("$7.50", 64, weight=SEMIBOLD, color=SKY), T("=", 56, color=GREY),
                    T("≈ $11.9M", 72, weight=SEMIBOLD, color=SKY)).arrange(RIGHT, buff=0.35)
        for part in eq:
            self.play(FadeIn(part, shift=UP * 0.15), run_time=0.45)
        cap = G("બજાર ની નજરે આખી company ની કિંમત", 30, SKY).next_to(eq, DOWN, buff=0.4)
        self.play(FadeIn(cap), run_time=0.6)
        self.wait(2.5)
        self.play(VGroup(eq, cap).animate.scale(0.55).to_corner(UL, buff=0.9).shift(DOWN * 0.5).set_opacity(0.5),
                  run_time=0.8)
        # working capital build
        base = -2.9
        x0 = -1.5
        u = 0.13  # height per $1M
        blocks = [("Cash", 2.0, GREEN), ("કાપડ (માલ)", 2.0, GREEN), ("ઉઘરાણી", 1.4, GREEN)]
        # proportions illustrative inside a verified total; label as representational
        stack = VGroup()
        y = base
        scale = 27.8 / sum(b[1] for b in blocks)
        for name, w, c in blocks:
            hh = w * scale * u
            r = Rectangle(width=1.8, height=hh, fill_color=c, fill_opacity=0.85 if name != "Cash" else 1,
                          stroke_color="#F6F4EE", stroke_width=3).move_to([x0, y + hh / 2, 0])
            lab = G(name, 26).next_to(r, LEFT, buff=0.25)
            stack.add(VGroup(r, lab))
            y += hh
            self.play(GrowFromEdge(r, DOWN), FadeIn(lab), run_time=0.6)
        top = y
        brace_a = BraceBetweenPoints([x0 + 1.0, base, 0], [x0 + 1.0, top, 0], direction=RIGHT, color=GREEN)
        ta = G("સહેલા પૈસા", 26, GREEN).next_to(brace_a, RIGHT, buff=0.15)
        self.play(Create(brace_a), FadeIn(ta), run_time=0.6)
        self.wait(1)
        debt_h = 11.6 * u
        debt = Rectangle(width=1.8, height=debt_h, fill_color=CORAL, fill_opacity=1, stroke_width=0)
        debt.move_to([x0 + 3.2, top - debt_h / 2, 0])
        dl = G("− દેવું (loan + bills)", 26, CORAL).next_to(debt, RIGHT, buff=0.25)
        self.play(FadeIn(debt, shift=DOWN * 0.3), FadeIn(dl), run_time=0.7)
        self.play(debt.animate.move_to([x0, top - debt_h / 2, 0]), FadeOut(brace_a), FadeOut(ta),
                  *[g[1].animate.set_color(GREY) for g in stack], run_time=1)
        wc_top = top - debt_h
        brace = BraceBetweenPoints([x0 + 1.0, base, 0], [x0 + 1.0, wc_top, 0], direction=RIGHT, color=INK)
        wc = VGroup(T("$10.25", 72, weight=SEMIBOLD, color=GREEN), G("share દીઠ working capital ≈ $16.2M", 26)
                    ).arrange(DOWN, aligned_edge=LEFT, buff=0.1).next_to(brace, RIGHT, buff=0.3)
        self.play(Create(brace), FadeIn(wc, shift=LEFT * 0.2), FadeOut(dl), run_time=0.8)
        note = T("*Representational split; totals from the letter", 16, MONO, GREY, NORMAL).next_to(src, UP, aligned_edge=LEFT)
        self.add(note)
        self.wait(4)
        self.play(*[FadeOut(m) for m in (stack, debt, brace, wc, note, eq, cap)], run_time=0.7)
        # three bars
        vals = [(7.50, "$7.50", "Share નો ભાવ", SKY), (10.25, "$10.25", "Working capital", GREEN),
                (20.20, "$20.20", "Book value", GREY)]
        bars = VGroup()
        for i, (v, s, l, c) in enumerate(vals):
            b = self.bar(v * 0.19, c, w=1.8).shift(RIGHT * (i - 1) * 3.2)
            n = T(s, 54, weight=SEMIBOLD, color=c if c != GREY else INK).next_to(b, UP, buff=0.2)
            lb = G(l, 26).next_to(b, DOWN, buff=0.25)
            bars.add(VGroup(b, n, lb))
        for b in bars:
            self.play(GrowFromEdge(b[0], DOWN), FadeIn(b[1]), FadeIn(b[2]), run_time=0.8)
        gap = BraceBetweenPoints(bars[0][0].get_top() + RIGHT * 1.0, [bars[0][0].get_right()[0] + 0.1, bars[1][0].get_top()[1], 0],
                                 direction=RIGHT, color=GREEN)
        self.wait(2)
        msg = pill("કાલે બંધ થાય તોય share દીઠ $10.25 મળે", PILL, 34, GU).to_edge(UP, buff=0.5)
        self.play(FadeIn(msg, shift=DOWN * 0.2), FadeOut(h), run_time=0.8)
        self.wait(3.5)
        self.play(FadeOut(bars), FadeOut(msg), run_time=0.6)
        # two roads
        o = Dot([-0, -2.6, 0], radius=0.12, color=INK)
        r1 = Arrow([0, -2.5, 0], [-4, 1.2, 0], stroke_color=SKY, stroke_width=8, buff=0)
        r2 = Arrow([0, -2.5, 0], [4, 1.2, 0], stroke_color=GREEN, stroke_width=8, buff=0)
        l1 = VGroup(T("①", 48, weight=SEMIBOLD, color=SKY), G("બજાર સમજે, ભાવ વધે", 32), G("→ વેચો", 32, GREY)
                    ).arrange(DOWN, buff=0.12).next_to(r1.get_end(), UP, buff=0.25)
        l2 = VGroup(T("②", 48, weight=SEMIBOLD, color=GREEN), G("Control લો, માલ વેચો", 32), G("→ cash ઘરે", 32, GREY)
                    ).arrange(DOWN, buff=0.12).next_to(r2.get_end(), UP, buff=0.25)
        self.play(GrowFromCenter(o), run_time=0.3)
        self.play(GrowArrow(r1), FadeIn(l1), run_time=0.9)
        self.wait(1.5)
        self.play(GrowArrow(r2), FadeIn(l2), run_time=0.9)
        both = pill("બંને રસ્તે નફો = One Puff model", PILL, 34, GU).to_edge(UP, buff=0.5)
        self.play(FadeIn(both, shift=DOWN * 0.2), run_time=0.8)
        self.wait(3)


# ---------------------------------------------------------------- 2. Cigar butt + Graham
class S2Graham(Paper):
    def construct(self):
        self.paper()
        road = Line([-8, -1.2, 0], [8, -1.2, 0], stroke_color=FAINT, stroke_width=6)
        c = cigar().scale(1.4).shift(DOWN * 0.7)
        self.play(Create(road), FadeIn(c, shift=DOWN * 0.3), run_time=1)
        self.play(c[3].animate.scale(1.5).set_color("#F28C28"), rate_func=there_and_back, run_time=1.2)
        t = G("છેલ્લો કશ = મફત", 60, weight=SEMIBOLD).to_edge(UP, buff=1.2)
        self.play(FadeIn(t, shift=DOWN * 0.2), run_time=0.7)
        tag = T('"cigar butt" investing', 34, MONO, GREY, NORMAL).next_to(t, DOWN, buff=0.3)
        self.play(FadeIn(tag), run_time=0.5)
        self.wait(3.5)
        self.play(*[FadeOut(x) for x in (road, c, t, tag)], run_time=0.6)
        # Graham rule
        who = VGroup(T("Benjamin Graham", 44, weight=SEMIBOLD), G("Buffett ના ગુરુ", 28, GREY)).arrange(DOWN, buff=0.1)
        who.to_edge(UP, buff=0.6)
        self.play(FadeIn(who), run_time=0.6)
        f1 = VGroup(T("Net-net", 54, weight=SEMIBOLD), T("=", 50, color=GREY), G("Current assets", 40, color=GREEN),
                    T("−", 50, color=GREY), G("બધું દેવું", 40, color=CORAL)).arrange(RIGHT, buff=0.3).shift(UP * 0.6)
        self.play(LaggedStart(*[FadeIn(p, shift=UP * 0.15) for p in f1], lag_ratio=0.25), run_time=1.5)
        f2 = VGroup(G("ખરીદો ફક્ત જો ભાવ <", 44), T("⅔", 64, weight=SEMIBOLD, color=GREEN), G("× net-net", 44)
                    ).arrange(RIGHT, buff=0.25).next_to(f1, DOWN, buff=0.7)
        self.play(FadeIn(f2, shift=UP * 0.15), run_time=0.8)
        self.wait(3)
        self.play(VGroup(f1, f2).animate.scale(0.6).to_edge(UP, buff=1.9).set_opacity(0.45), FadeOut(who), run_time=0.8)
        chk = VGroup(T("⅔ × $10.25 = $6.83", 64, weight=SEMIBOLD, color=GREEN),
                     VGroup(G("Berkshire નો ભાવ:", 44), T("$7.50", 64, weight=SEMIBOLD, color=SKY)).arrange(RIGHT, buff=0.3)
                     ).arrange(DOWN, buff=0.5).shift(DOWN * 0.8)
        self.play(FadeIn(chk[0]), run_time=0.7)
        self.play(FadeIn(chk[1]), run_time=0.7)
        miss = pill("Test માં થોડું ચૂકી ગયું", CORAL, 32, GU).next_to(chk, DOWN, buff=0.5)
        self.play(FadeIn(miss, scale=0.9), run_time=0.6)
        note = G("યાદ રાખજો…", 30, GREY).next_to(miss, RIGHT, buff=0.4)
        self.play(FadeIn(note), run_time=0.5)
        self.wait(3)


# ---------------------------------------------------------------- 3. Dempster table
class S3Dempster(Paper):
    def construct(self):
        self.paper()
        self.add(source("Buffett Partnership letter, 18 Jan 1963"))
        h = VGroup(T("Dempster Mill, 1961", 46, weight=SEMIBOLD), G("windmill + pump • વેચાણ $9M • નફો ≈ 0", 26, GREY)
                   ).arrange(DOWN, aligned_edge=LEFT, buff=0.1).to_corner(UL, buff=0.6)
        self.play(FadeIn(h), run_time=0.7)
        book = stat_block("$75", "ચોપડા ની book value / share", INK, 90).shift(LEFT * 3.5 + DOWN * 0.3)
        cost = stat_block("$28", "Buffett ની સરેરાશ કિંમત", SKY, 90).shift(RIGHT * 2.5 + DOWN * 0.3)
        self.play(FadeIn(book, shift=UP * 0.2), run_time=0.7)
        self.play(FadeIn(cost, shift=UP * 0.2), run_time=0.7)
        q = G("28 માં 75 ની વસ્તુ?  Buffett: “ચોપડા પર ભરોસો નહીં”", 32, weight=SEMIBOLD).to_edge(DOWN, buff=1.4)
        self.play(FadeIn(q), run_time=0.7)
        self.wait(3)
        self.play(FadeOut(book), FadeOut(cost), FadeOut(q), run_time=0.6)
        # table
        cols_x = [-4.6, 0.0, 2.6, 5.4]
        hdr = VGroup(G("વસ્તુ", 28, GREY), T("Book", 28, MONO, GREY, NORMAL), T("%", 28, MONO, GREY, NORMAL),
                     G("Buffett ની કિંમત", 28, GREY))
        y0 = 2.0
        for m, x in zip(hdr, cols_x):
            m.move_to([x, y0, 0])
        hdr[0].move_to([-6.4, y0, 0], aligned_edge=LEFT)
        rule = Line([-6.6, y0 - 0.32, 0], [6.8, y0 - 0.32, 0], stroke_color=INK, stroke_width=2)
        self.play(FadeIn(hdr), Create(rule), run_time=0.6)
        rows = [("Cash", "$166K", "100%", "$166K"), ("ઉઘરાણી", "$1,040K", "85%", "$884K"),
                ("Godown નો માલ", "$4,203K", "60%", "$2,522K"), ("Advance ખર્ચ", "$82K", "25%", "$21K"),
                ("Current assets", "$5,491K", "", "$3,593K"),
                ("Life ins. cash value", "$45K", "100%", "$45K"), ("Factory + machines", "$1,383K", "હરાજી", "$800K"),
                ("Total assets", "$6,919K", "", "$4,438K"), ("− બધું દેવું", "", "", "−$2,318K")]
        y = y0 - 0.75
        table = VGroup(hdr, rule)
        for i, (a, b, c, d) in enumerate(rows):
            total = a in ("Current assets", "Total assets")
            w = SEMIBOLD if total else MEDIUM
            pct_col = CORAL if c not in ("100%", "") else GREY
            cells = VGroup(G(a, 28, weight=w) if any(ord(ch) > 2000 for ch in a) else T(a, 28, weight=w),
                           T(b, 28, MONO, GREY, NORMAL),
                           G(c, 28, pct_col) if c == "હરાજી" else T(c, 28, MONO, pct_col, SEMIBOLD),
                           T(d, 30, weight=SEMIBOLD, color=CORAL if d.startswith("−") else (GREEN if total else INK)))
            for m, x in zip(cells, cols_x):
                m.move_to([x, y, 0])
            cells[0].move_to([-6.4, y, 0], aligned_edge=LEFT)
            if total:
                ln = Line([-6.6, y + 0.27, 0], [6.8, y + 0.27, 0], stroke_color=FAINT, stroke_width=2)
                cells.add(ln)
            table.add(cells)
            self.play(FadeIn(cells, shift=UP * 0.1), run_time=0.5)
            self.wait(1.6 if c in ("85%", "60%", "હરાજી") else 0.6)
            y -= 0.5
        res_line = Line([-6.6, y + 0.2, 0], [6.8, y + 0.2, 0], stroke_color=INK, stroke_width=3)
        res = VGroup(G("બચ્યા (net)", 32, weight=SEMIBOLD), T("$2,120K ÷ 60,146 shares =", 28, MONO, GREY, NORMAL),
                     T("$35.25", 46, weight=SEMIBOLD, color=GREEN))
        res[0].move_to([-6.4, y - 0.2, 0], aligned_edge=LEFT); res[1].move_to([1.3, y - 0.2, 0]); res[2].move_to([cols_x[3], y - 0.2, 0])
        self.play(Create(res_line), FadeIn(res), run_time=0.8)
        self.play(Indicate(res[2], color=GREEN, scale_factor=1.15), run_time=1)
        self.wait(3)
        self.play(FadeOut(table), FadeOut(res), FadeOut(res_line), run_time=0.7)
        # three bars
        vals = [(75, "$75", "ચોપડો કહે", GREY), (35.25, "$35.25", "ખરાબ હિસાબે પણ", GREEN), (28, "$28", "Buffett એ ચૂકવ્યા", SKY)]
        bars = VGroup()
        for i, (v, s, l, c) in enumerate(vals):
            b = self.bar(v * 0.05, c, w=2.0).shift(RIGHT * (i - 1) * 3.4)
            n = T(s, 54, weight=SEMIBOLD, color=INK if c == GREY else c).next_to(b, UP, buff=0.2)
            lb = G(l, 28).next_to(b, DOWN, buff=0.25)
            bars.add(VGroup(b, n, lb))
        for b in bars:
            self.play(GrowFromEdge(b[0], DOWN), FadeIn(b[1]), FadeIn(b[2]), run_time=0.7)
        self.play(bars[0].animate.set_opacity(0.35), run_time=0.6)
        x = Line(bars[0][1].get_left(), bars[0][1].get_right(), stroke_color=CORAL, stroke_width=6)
        self.play(Create(x), run_time=0.4)
        msg = pill("ખરાબ માં ખરાબ હિસાબે પણ નફો", PILL, 34, GU).to_corner(UR, buff=0.7)
        self.play(FadeIn(msg, shift=RIGHT * 0.2), run_time=0.7)
        self.wait(4)


# ---------------------------------------------------------------- 4. Harry Bottle turnaround
class S4Bottle(Paper):
    def construct(self):
        self.paper()
        ice = RoundedRectangle(corner_radius=0.2, width=3.2, height=2.2, fill_color=GREEN, fill_opacity=0.9,
                               stroke_width=0).shift(LEFT * 3 + DOWN * 0.3)
        il = T("$35.25", 56, weight=SEMIBOLD, color="#FFFFFF").move_to(ice)
        sun = VGroup(Circle(0.6, fill_color=CORAL, fill_opacity=1, stroke_width=0),
                     G("ખોટ + ખર્ચ", 26, CORAL)).arrange(DOWN, buff=0.2).shift(RIGHT * 3 + UP * 1.5)
        self.play(FadeIn(ice), FadeIn(il), FadeIn(sun), run_time=0.8)
        self.play(ice.animate.stretch(0.45, 1, about_edge=DOWN).set_fill(opacity=0.5),
                  il.animate.shift(DOWN * 0.6).scale(0.8), run_time=3)
        t = G("કશ જાતે નથી આવતો", 54, weight=SEMIBOLD).to_edge(UP, buff=0.8)
        self.play(FadeIn(t), run_time=0.6)
        self.wait(2.5)
        self.play(*[FadeOut(x) for x in (ice, il, sun, t)], run_time=0.6)
        # timeline
        line = Line([-6, 0.5, 0], [6, 0.5, 0], stroke_color=INK, stroke_width=3)
        pts = [(-5.4, "Aug 1961", "Control"), (-1.9, "+6 મહિના", "જૂનું management: 0"),
               (1.7, "17 Apr 1962", "Harry Bottle"), (5.2, "23 Apr 1962", "President")]
        self.play(Create(line), run_time=0.8)
        for x, a, b in pts:
            n = VGroup(Circle(0.2, stroke_color=INK, stroke_width=4, fill_color="#F6F4EE", fill_opacity=1),
                       Dot(radius=0.07, color=INK)).move_to([x, 0.5, 0])
            la = T(a, 26, MONO, GREY, NORMAL).next_to(n, UP, buff=0.3)
            lb = G(b, 26).next_to(n, DOWN, buff=0.3)
            self.play(GrowFromCenter(n), FadeIn(la), FadeIn(lb), run_time=0.6)
            self.wait(0.9)
        self.wait(1.5)
        self.play(*[FadeOut(m) for m in self.mobjects if m not in self.mobjects[:3]], run_time=0.6)
        self.add(source("Buffett Partnership letter, 18 Jan 1963"))
        # before / after
        hdr = VGroup(T("", 28), T("Nov 1961", 32, MONO, GREY, NORMAL), T("Dec 1962", 32, MONO, INK, SEMIBOLD))
        xs = [-3.8, 1.2, 4.6]
        rows = [("Godown નો માલ", "$4.2M", "$1.6M", GREEN), ("Cash + investments", "$0.17M", "≈$0.9M", GREEN),
                ("દેવું", "$2.3M", "$0.35M", GREEN), ("Value / share", "$35", "$51.26", GREEN)]
        y = 2.4
        for m, x in zip(hdr, xs):
            m.move_to([x, y, 0])
        self.play(FadeIn(hdr), run_time=0.5)
        y -= 1.0
        for a, b, c, col in rows:
            last = a.startswith("Value")
            ra = (G(a, 34, weight=SEMIBOLD if last else MEDIUM) if any(ord(ch) > 2000 for ch in a)
                  else T(a, 34, weight=SEMIBOLD if last else MEDIUM)).move_to([xs[0], y, 0])
            rb = T(b, 38, weight=MEDIUM, color=GREY).move_to([xs[1], y, 0])
            arrow = Arrow([xs[1] + 0.95, y, 0], [xs[2] - 1.25, y, 0], stroke_color=FAINT, stroke_width=4, buff=0,
                          max_tip_length_to_length_ratio=0.35)
            rc = T(c, 44 if last else 38, weight=SEMIBOLD, color=col).move_to([xs[2], y, 0])
            if last:
                self.play(Create(Line([-6, y + 0.5, 0], [6.4, y + 0.5, 0], stroke_color=INK, stroke_width=2)), run_time=0.3)
            self.play(FadeIn(ra), FadeIn(rb), run_time=0.4)
            self.play(GrowArrow(arrow), FadeIn(rc, shift=LEFT * 0.2), run_time=0.6)
            self.wait(1.4)
            y -= 1.0
        cut = G("Break-even લગભગ અડધું", 30, GREY).to_edge(DOWN, buff=1.0)
        self.play(FadeIn(cut), run_time=0.5)
        self.wait(2)
        rule = pill("Trigger જોઈએ: control • manager • વેચાણ", PILL, 32, GU).to_edge(DOWN, buff=1.0)
        self.play(FadeOut(cut), FadeIn(rule, shift=UP * 0.2), run_time=0.7)
        self.wait(3.5)


# ---------------------------------------------------------------- 5. Sanborn
class S5Sanborn(Paper):
    def construct(self):
        self.paper()
        self.add(source("Buffett Partnership letter, 1960"))
        h = VGroup(T("Sanborn Map", 46, weight=SEMIBOLD), G("insurance માટે શહેરોના નકશા", 26, GREY)
                   ).arrange(DOWN, aligned_edge=LEFT, buff=0.1).to_corner(UL, buff=0.6)
        self.play(FadeIn(h), run_time=0.6)
        base = -2.7
        u = 0.045

        def col(x, year, price, port):
            p = Rectangle(width=2.0, height=port * u, fill_color=GREEN, fill_opacity=1, stroke_width=0)
            p.move_to([x, base + port * u / 2, 0])
            pl = VGroup(T(f"${port}", 40, weight=SEMIBOLD, color="#FFFFFF"), G("portfolio", 22, "#FFFFFF")
                        ).arrange(DOWN, buff=0.05).move_to(p)
            yl = T(year, 40, MONO, INK, SEMIBOLD).next_to([x, base, 0], DOWN, buff=0.3)
            pr = DashedLine([x - 1.6, base + price * u, 0], [x + 1.6, base + price * u, 0], stroke_color=SKY,
                            stroke_width=5, dash_length=0.15)
            prl = VGroup(G("share ભાવ", 22, SKY), T(f"${price}", 40, weight=SEMIBOLD, color=SKY)
                         ).arrange(DOWN, buff=0.05).next_to(pr, RIGHT, buff=0.15)
            return p, pl, yl, pr, prl

        a = col(-3.5, "1938", 110, 20)
        b = col(3.0, "1958", 45, 65)
        self.play(FadeIn(a[2]), GrowFromEdge(a[0], DOWN), FadeIn(a[1]), run_time=0.8)
        self.play(Create(a[3]), FadeIn(a[4]), run_time=0.7)
        mapA = BraceBetweenPoints([-4.6, base + 20 * u, 0], [-4.6, base + 110 * u, 0], direction=LEFT, color=INK)
        mapAl = VGroup(G("નકશા નો ધંધો", 24), T("+$90", 44, weight=SEMIBOLD)).arrange(DOWN, buff=0.05).next_to(mapA, LEFT, buff=0.15)
        self.play(Create(mapA), FadeIn(mapAl), run_time=0.7)
        self.wait(2)
        self.play(VGroup(*a, mapA, mapAl).animate.set_opacity(0.3), run_time=0.5)
        self.play(FadeIn(b[2]), GrowFromEdge(b[0], DOWN), FadeIn(b[1]), run_time=0.8)
        self.play(Create(b[3]), FadeIn(b[4]), run_time=0.7)
        mapB = BraceBetweenPoints([1.9, base + 45 * u, 0], [1.9, base + 65 * u, 0], direction=LEFT, color=CORAL)
        mapBl = VGroup(G("નકશા નો ધંધો", 24, CORAL), T("−$20", 44, weight=SEMIBOLD, color=CORAL)
                       ).arrange(DOWN, buff=0.05).next_to(mapB, LEFT, buff=0.15)
        self.play(Create(mapB), FadeIn(mapBl), run_time=0.7)
        cap = pill("$1 ના 70 cent + ધંધો મફત", PILL, 34, GU).to_edge(UP, buff=0.6).shift(RIGHT * 2)
        self.play(FadeIn(cap, shift=DOWN * 0.2), run_time=0.7)
        self.wait(4)
        self.play(*[FadeOut(m) for m in (*a, *b, mapA, mapAl, mapB, mapBl, cap)], run_time=0.6)
        # board: 14 chairs, 9 insurance directors
        q = G("આવું કેમ?", 48, weight=SEMIBOLD).to_edge(UP, buff=1.2)
        self.play(FadeIn(q), run_time=0.5)
        table = RoundedRectangle(corner_radius=0.6, width=7, height=1.6, fill_color=FAINT, fill_opacity=1, stroke_width=0)
        chairs = VGroup()
        for i in range(7):
            for s in (1, -1):
                chairs.add(Circle(0.3, fill_color=GREY, fill_opacity=1, stroke_width=0).move_to([-3 + i, s * 1.25, 0]))
        VGroup(table, chairs).shift(UP * 0.3)
        self.play(FadeIn(table), LaggedStart(*[GrowFromCenter(c) for c in chairs], lag_ratio=0.05), run_time=1.2)
        ins = [chairs[i] for i in (0, 1, 2, 3, 4, 5, 6, 7, 8)]
        self.play(*[c.animate.set_fill(CORAL) for c in ins], run_time=0.8)
        lab = VGroup(G("14 માંથી 9 directors: insurance અધિકારીઓ", 30),
                     VGroup(G("એ 9 પાસે મળીને", 34), T("46", 72, weight=SEMIBOLD, color=CORAL),
                            G("shares", 34), T("/ 105,000", 34, MONO, GREY, NORMAL)).arrange(RIGHT, buff=0.25)
                     ).arrange(DOWN, buff=0.25).to_edge(DOWN, buff=0.9)
        self.play(FadeIn(lab[0]), run_time=0.6)
        self.play(FadeIn(lab[1], shift=UP * 0.2), run_time=0.7)
        self.wait(3.5)
        self.play(*[FadeOut(m) for m in (q, table, chairs, lab)], run_time=0.6)
        # Buffett's moves
        steps = [("①", "Partnership ના પૈસા નો ≈35%"), ("②", "15,000 shares નો block ખરીદ્યો"),
                 ("③", "Board પર બેઠા, વિરોધ થયો"), ("④", "72% shares ↔ portfolio securities")]
        grp = VGroup(*[VGroup(T(n, 44, weight=SEMIBOLD, color=GREEN if i == 3 else INK), G(s, 36)).arrange(RIGHT, buff=0.35)
                       for i, (n, s) in enumerate(steps)]).arrange(DOWN, aligned_edge=LEFT, buff=0.45).shift(DOWN * 0.2)
        for g in grp:
            self.play(FadeIn(g, shift=RIGHT * 0.2), run_time=0.6)
            self.wait(1.3)
        tax = G("+ $1M થી વધુ નો capital gains tax બચ્યો", 28, GREY).next_to(grp, DOWN, buff=0.4).align_to(grp, LEFT)
        self.play(FadeIn(tax), run_time=0.5)
        self.wait(3)


# ---------------------------------------------------------------- 6. Why he quit
class S6Quit(Paper):
    def construct(self):
        self.paper()
        t = G("Buffett એ કેમ છોડ્યું?", 54, weight=SEMIBOLD).to_edge(UP, buff=0.6)
        self.play(FadeIn(t), run_time=0.6)
        cards = []
        xs = [-5, 0, 5]
        # 1 Berkshire bleed
        b1 = VGroup(*[Rectangle(width=0.4, height=h, fill_color=CORAL, fill_opacity=1, stroke_width=0)
                      for h in (1.8, 1.5, 1.2, 0.9, 0.6)]).arrange(RIGHT, buff=0.12, aligned_edge=DOWN)
        c1 = VGroup(T("①", 48, weight=SEMIBOLD), b1, G("Berkshire: textile", 28), G("દર વર્ષે value ઓગળે", 26, GREY)
                    ).arrange(DOWN, buff=0.3)
        # 2 size
        small = VGroup(Rectangle(width=0.5, height=0.15, fill_color=GREEN, fill_opacity=1, stroke_width=0),
                       G("$1 લાખ ✓", 20, GREEN)).arrange(DOWN, buff=0.08)
        big = VGroup(VGroup(*[Rectangle(width=0.5, height=0.15, fill_color=GREEN, fill_opacity=1, stroke_color="#F6F4EE",
                                        stroke_width=2) for _ in range(9)]).arrange(UP, buff=0),
                     T("$1B ✗", 20, color=CORAL)).arrange(DOWN, buff=0.08)
        c2 = VGroup(T("②", 48, weight=SEMIBOLD), VGroup(small, big).arrange(RIGHT, buff=0.5, aligned_edge=DOWN),
                    G("Size: અબજો dollar", 28), G("નાના સોદા પૂરતા નહીં", 26, GREY)).arrange(DOWN, buff=0.3)
        # 3 Munger
        c3 = VGroup(T("③", 48, weight=SEMIBOLD), T("Charlie Munger", 34, weight=SEMIBOLD),
                    G("સારી company, વાજબી ભાવે", 28), G("દર વર્ષે કમાણી", 26, GREY)).arrange(DOWN, buff=0.3)
        for c, x in zip((c1, c2, c3), xs):
            c.move_to([x, 0.5, 0])
            self.play(FadeIn(c, shift=UP * 0.2), run_time=0.8)
            self.wait(4)
        quote = VGroup(T('"Time is the friend of the wonderful business,', 32, color=INK, weight=MEDIUM),
                       T('the enemy of the mediocre."', 32, color=INK, weight=MEDIUM),
                       T("Buffett, 1989 letter", 22, MONO, GREY, NORMAL)).arrange(DOWN, buff=0.12).to_edge(DOWN, buff=0.8)
        self.play(FadeIn(quote), run_time=0.8)
        self.wait(3)
        nxt = pill("See's + Coca-Cola: next video", SKY, 30).to_edge(DOWN, buff=1.0)
        self.play(FadeOut(quote), FadeIn(nxt), run_time=0.6)
        self.wait(2.5)


# ---------------------------------------------------------------- 7. Calculator
class S7Calc(Paper):
    def construct(self):
        self.paper()
        t = G("તમારો calculator: 4 step", 50, weight=SEMIBOLD).to_edge(UP, buff=0.6)
        self.play(FadeIn(t), run_time=0.6)
        items = [("Cash + FD", 1.00, GREEN), ("ઉઘરાણી", 0.85, GREEN), ("માલ", 0.60, GREEN)]
        rows = VGroup()
        y = 1.6
        for i, (name, pct, c) in enumerate(items):
            lab = VGroup(T(f"Step {i + 1}", 26, MONO, GREY, NORMAL), G(name, 36, weight=SEMIBOLD)).arrange(RIGHT, buff=0.3)
            lab.move_to([-4.2, y, 0], aligned_edge=LEFT).shift(LEFT * 1.6)
            track = RoundedRectangle(corner_radius=0.1, width=5, height=0.22, fill_color=FAINT, fill_opacity=1, stroke_width=0)
            track.move_to([1.6, y, 0])
            fill = RoundedRectangle(corner_radius=0.1, width=5 * pct, height=0.22, fill_color=c, fill_opacity=1, stroke_width=0)
            fill.move_to(track.get_left(), aligned_edge=LEFT)
            knob = Circle(0.2, fill_color="#FFFFFF", fill_opacity=1, stroke_color=INK, stroke_width=3).move_to(fill.get_right())
            val = T(f"{int(pct * 100)}%", 40, weight=SEMIBOLD, color=c).next_to(track, RIGHT, buff=0.4)
            r = VGroup(lab, track, fill, knob, val)
            rows.add(r)
            self.play(FadeIn(lab), FadeIn(track), run_time=0.4)
            k = ValueTracker(0.001)
            fill.add_updater(lambda m, k=k, pct=pct, track=track: m.become(
                RoundedRectangle(corner_radius=0.1, width=max(5 * k.get_value(), 0.01), height=0.22, fill_color=c,
                                 fill_opacity=1, stroke_width=0).move_to(track.get_left(), aligned_edge=LEFT)))
            knob.add_updater(lambda m, fill=fill: m.move_to(fill.get_right()))
            self.add(fill, knob)
            self.play(k.animate.set_value(pct), FadeIn(val), run_time=0.9)
            fill.clear_updaters(); knob.clear_updaters()
            self.wait(2.2)
            y -= 1.15
        step4 = VGroup(T("Step 4", 26, MONO, GREY, NORMAL), G("− બધું દેવું", 36, CORAL, SEMIBOLD)).arrange(RIGHT, buff=0.3)
        step4.move_to([-5.8, y, 0], aligned_edge=LEFT)
        self.play(FadeIn(step4), run_time=0.5)
        out = VGroup(G("Net-net value", 34, GREEN, SEMIBOLD), T("vs", 30, MONO, GREY, NORMAL), G("બજાર કિંમત", 34, SKY, SEMIBOLD)
                     ).arrange(RIGHT, buff=0.35).to_edge(DOWN, buff=0.9)
        box = SurroundingRectangle(out, buff=0.25, corner_radius=0.15, stroke_color=INK, stroke_width=2)
        self.play(FadeIn(out), Create(box), run_time=0.8)
        self.wait(3)
        self.play(*[FadeOut(m) for m in (rows, step4, out, box)], t.animate.become(
            G("ભારતમાં 3 ચેતવણી", 50, CORAL, SEMIBOLD).to_edge(UP, buff=0.6)), run_time=0.7)
        warns = [("Promoter", "પૈસા બહાર કાઢી લે"), ("કાગળ ની value", "ઉઘરાણી / માલ હકીકતમાં નથી"),
                 ("Trigger નથી", "તમારી પાસે control નથી")]
        cards = VGroup()
        for i, (a, b) in enumerate(warns):
            r = RoundedRectangle(corner_radius=0.2, width=4.4, height=2.6, stroke_color=CORAL, stroke_width=3,
                                 fill_color="#FFFFFF", fill_opacity=0.6)
            txt = VGroup(T(f"{i + 1}", 56, weight=SEMIBOLD, color=CORAL), G(a, 34, weight=SEMIBOLD), G(b, 24, GREY)
                         ).arrange(DOWN, buff=0.15).move_to(r)
            cards.add(VGroup(r, txt))
        cards.arrange(RIGHT, buff=0.4).shift(DOWN * 0.3)
        for c in cards:
            self.play(FadeIn(c, shift=UP * 0.2), run_time=0.6)
            self.wait(2.5)
        self.wait(1.5)


# ---------------------------------------------------------------- 8. Close
class S8Close(Paper):
    def construct(self):
        self.paper()
        q = VGroup(T('"Never count on making a good sale.', 40, weight=MEDIUM),
                   T('Have the purchase price be so attractive', 40, weight=MEDIUM),
                   T('that even a mediocre sale gives good results."', 40, weight=MEDIUM),
                   T("Warren Buffett, partnership letter, 1963", 24, MONO, GREY, NORMAL)).arrange(DOWN, buff=0.18)
        bar = Line(q.get_corner(UL) + LEFT * 0.4, q.get_corner(DL) + LEFT * 0.4, stroke_color=CORAL, stroke_width=8)
        self.play(Create(bar), FadeIn(q, shift=RIGHT * 0.2), run_time=1.2)
        self.wait(6)
        self.play(FadeOut(q), FadeOut(bar), run_time=0.6)
        mem = G("સસ્તું ખરીદો, value જાતે કાઢો", 72, weight=SEMIBOLD)
        ul = Line(mem.get_corner(DL) + DOWN * 0.15, mem.get_corner(DR) + DOWN * 0.15, stroke_color=GREEN, stroke_width=8)
        self.play(FadeIn(mem, shift=UP * 0.2), run_time=0.8)
        self.play(Create(ul), run_time=0.6)
        self.wait(3)
        self.play(VGroup(mem, ul).animate.shift(UP * 1.2).scale(0.7), run_time=0.7)
        rip = VGroup(T("Warren Buffett", 40, weight=SEMIBOLD, color=GREY), T("1930 – 2026", 30, MONO, GREY, NORMAL)
                     ).arrange(DOWN, buff=0.1).shift(DOWN * 0.5)
        self.play(FadeIn(rip), run_time=1.2)
        self.wait(2.5)
        chips = VGroup(pill("હા", GREEN, 40, GU), pill("ના", CORAL, 40, GU)).arrange(RIGHT, buff=0.6).shift(DOWN * 2.4)
        ask = G("આજે ભારતમાં cigar butt companies મળે?", 32).next_to(chips, UP, buff=0.3)
        self.play(FadeOut(rip), FadeIn(ask), FadeIn(chips, shift=UP * 0.2), run_time=0.8)
        self.wait(4)
