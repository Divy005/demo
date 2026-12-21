"""Delimitation video: explainer scenes, timed to the recording (cue times in seconds from scene start).
Style: STYLE_GUIDE.md (cream paper, unit dots, hemicycle, ring-node timeline, mono source lines).
Render one scene:
  ~/mvenv/bin/manim render -q h --resolution 1080,1920 --fps 30 --disable_caching --media_dir mm anim_v.py Rooms
Maps: data/shapes.json (datameet state outlines; Gujarat 2008 parliamentary-constituency boundaries).
"""
from manim import *
import numpy as np, json, os

config.frame_height = 16
config.frame_width = 9
config.background_color = "#F6F4EE"

INK, GREY, FAINT, PALE = "#1A1A1A", "#8C8A85", "#DAD7CF", "#E9E6DE"
CORAL, SKY, GREEN, PILL = "#EF7F6C", "#4FB3E8", "#4DB879", "#4A4A4A"
SANS, MONO, GU = "Inter Tight", "IBM Plex Mono", "Noto Sans Gujarati"
HERE = os.path.dirname(os.path.abspath(__file__))
SHAPES = json.load(open(os.path.join(HERE, "data", "shapes.json")))


def T(s, size=40, font=SANS, color=INK, weight=MEDIUM):
    return Text(s, font=font, font_size=size, color=color, weight=weight)


def G(s, size=34, color=INK, weight=MEDIUM):
    return T(s, size, GU, color, weight)


def grid_patch(cols, rows, step, corner):
    g = VGroup()
    for i in range(cols + 1):
        g.add(Line([i * step, 0, 0], [i * step, rows * step, 0]))
    for j in range(rows + 1):
        g.add(Line([0, j * step, 0], [cols * step, j * step, 0]))
    g.set_stroke(FAINT, 1.2)
    return g.move_to(corner, aligned_edge=corner)


def people(n, cols=10, step=0.17, r=0.055, color=INK):
    g = VGroup(*[Dot(radius=r, color=color) for _ in range(n)])
    for i, d in enumerate(g):
        d.move_to([(i % cols) * step, -(i // cols) * step, 0])
    return g


def pill(s, size=28, fill=PILL, color=WHITE):
    t = G(s, size, color, SEMIBOLD)
    b = RoundedRectangle(corner_radius=0.22, width=t.width + 0.6, height=t.height + 0.42, fill_color=fill, fill_opacity=1, stroke_width=0)
    return VGroup(b, t.move_to(b))


def hemicycle(n, r0, r1, dot, rows=9, highlight=None, hl_color=CORAL):
    """Seat rings around a speaker block. highlight=(start_frac, count): a contiguous wedge of seats, by angle."""
    radii = np.linspace(r0, r1, rows)
    counts = np.floor(radii / radii.sum() * n).astype(int)
    counts[-1] += n - counts.sum()
    pos = []
    for r, c in zip(radii, counts):
        for k in range(c):
            a = PI * (k + 0.5) / c
            pos.append((a, r))
    pos.sort(key=lambda p: (p[0], p[1]))  # order by angle so a "wedge" = a run of seats
    seats = VGroup()
    for a, r in pos:
        seats.add(Circle(dot, stroke_color=INK, stroke_width=1.1, fill_color=INK, fill_opacity=0.08).move_to([-r * np.cos(a), r * np.sin(a), 0]))
    if highlight:
        s0 = int(highlight[0] * n)
        for s in seats[s0:s0 + highlight[1]]:
            s.set_fill(hl_color, 1).set_stroke(hl_color)
    spk = RoundedRectangle(corner_radius=0.12, width=0.45 * r1 / 1.5, height=0.34 * r1 / 1.5, fill_color=INK, fill_opacity=1, stroke_width=0)
    spk.move_to([0, 0.12 * r1 / 1.5, 0])
    return VGroup(seats, spk)


def lock_icon(color=CORAL, s=1.0):
    body = RoundedRectangle(corner_radius=0.08 * s, width=0.62 * s, height=0.5 * s, fill_color=color, fill_opacity=1, stroke_width=0)
    shackle = Arc(radius=0.2 * s, start_angle=0, angle=PI, stroke_color=color, stroke_width=9 * s)
    shackle.next_to(body, UP, buff=-0.02 * s)
    legs = VGroup(Line(shackle.get_start(), shackle.get_start() + DOWN * 0.08 * s), Line(shackle.get_end(), shackle.get_end() + DOWN * 0.08 * s))
    legs.set_stroke(color, 9 * s)
    hole = Dot(body.get_center() + UP * 0.03 * s, radius=0.06 * s, color="#F6F4EE")
    return VGroup(shackle, legs, body, hole)


def node(x, y):
    return VGroup(Circle(0.17, stroke_color=INK, stroke_width=3), Dot(radius=0.1, color=INK)).move_to([x, y, 0])


def proj(lon, lat, lat0):
    return np.array([lon * np.cos(np.radians(lat0)), lat, 0.0])


def shape(rings, lat0, fill=PALE, stroke=WHITE, sw=1.2):
    g = VGroup()
    for ring in rings:
        pts = [proj(x, y, lat0) for x, y in ring]
        g.add(Polygon(*pts, fill_color=fill, fill_opacity=1, stroke_color=stroke, stroke_width=sw))
    return g


def fit(m, w, h, center):
    m.scale(min(w / m.width, h / m.height))
    return m.move_to(center)


class Base(Scene):
    def at(self, t):
        d = t - self.renderer.time
        if d > 1 / 30:
            self.wait(d)

    def paper(self, src=None):
        self.add(grid_patch(5, 4, 0.9, UR * [4.5, 8, 0]), grid_patch(4, 4, 0.9, DL * [4.5, 8, 0]))
        if src:
            s = T(src, 21, MONO, GREY, NORMAL).to_corner(DL, buff=0.45).shift(UP * 2.3)
            self.add(s)
            return s


# ---------------------------------------------------------------------------------------------- 1
class Rooms(Base):
    """17.9-43.0 s. Room A: 10 people, 1 leader -> 10%. Room B: 100 people, 1 leader -> 1%. 10 of B = 1 of A."""
    C = dict(a=1.7, b=5.9, pa=9.9, pb=14.3, eq=18.6, end=25.1)

    def room(self, y, h, title):
        card = RoundedRectangle(corner_radius=0.25, width=8.2, height=h, stroke_color=INK, stroke_width=2).move_to([0, y, 0])
        lab = T(title, 26, MONO, GREY, NORMAL).move_to(card.get_corner(UL) + [0.25, -0.35, 0], aligned_edge=UL)
        return card, lab

    def leader(self, x, y):
        d = VGroup(Circle(0.2, stroke_color=INK, stroke_width=3), Dot(radius=0.12, color=INK)).move_to([x, y, 0])
        lab = T("1 leader", 22, MONO, GREY, NORMAL).next_to(d, DOWN, buff=0.15)
        return d, lab

    def stat(self, num, x, y, color):
        n = T(num, 84, weight=SEMIBOLD, color=color)
        u = G("1 vote ની value", 22, GREY, NORMAL).next_to(n, DOWN, buff=0.05, aligned_edge=RIGHT)
        return VGroup(n, u).move_to([x, y, 0], aligned_edge=UR)

    def construct(self):
        C = self.C
        self.paper()
        cA, lA = self.room(4.0, 2.6, "ROOM A · 10 લોકો")
        cB, lB = self.room(0.0, 4.4, "ROOM B · 100 લોકો")
        lA2 = G("ROOM A · 10 લોકો", 24, GREY, NORMAL).move_to(lA, aligned_edge=LEFT)
        lB2 = G("ROOM B · 100 લોકો", 24, GREY, NORMAL).move_to(lB, aligned_edge=LEFT)
        self.play(Create(cA), Create(cB), FadeIn(lA2), FadeIn(lB2), run_time=0.8)

        self.at(C["a"])
        pa = people(10, cols=10, step=0.42, r=0.11).move_to([-1.35, 3.45, 0])
        ldA, llA = self.leader(2.75, 3.55)
        arA = Arrow(pa.get_right() + RIGHT * 0.1, ldA.get_left() + LEFT * 0.05, buff=0.05, stroke_width=3, color=GREY, max_tip_length_to_length_ratio=0.12)
        self.play(LaggedStart(*[FadeIn(d, scale=0.3) for d in pa], lag_ratio=0.08), run_time=0.9)
        self.play(GrowArrow(arA), FadeIn(ldA, scale=0.5), FadeIn(llA), run_time=0.6)

        self.at(C["b"])
        pb = people(100, cols=10, step=0.29, r=0.075).move_to([-2.05, -0.45, 0])
        ldB, llB = self.leader(2.75, -0.35)
        arB = Arrow(pb.get_right() + RIGHT * 0.1, ldB.get_left() + LEFT * 0.05, buff=0.05, stroke_width=3, color=GREY, max_tip_length_to_length_ratio=0.08)
        self.play(LaggedStart(*[FadeIn(d, scale=0.3) for d in pb], lag_ratio=0.012), run_time=1.3)
        self.play(GrowArrow(arB), FadeIn(ldB, scale=0.5), FadeIn(llB), run_time=0.6)

        self.at(C["pa"])
        sA = self.stat("10%", 3.85, 5.05, CORAL)
        self.play(pa.animate.set_color(CORAL), FadeIn(sA, shift=DOWN * 0.15), run_time=0.6)

        self.at(C["pb"])
        sB = self.stat("1%", 3.85, 1.95, SKY)
        self.play(pb.animate.set_color(SKY), FadeIn(sB, shift=DOWN * 0.15), run_time=0.6)

        self.at(C["eq"])
        ten = pb[:10]
        rest = VGroup(cA, cB, lA2, lB2, pa[1:], pb[10:], ldA, llA, ldB, llB, arA, arB, sA, sB)
        one = pa[0]
        self.play(rest.animate.set_opacity(0.18), run_time=0.5)
        row = VGroup(*[Dot(radius=0.12) for _ in range(10)]).arrange(RIGHT, buff=0.16).move_to([-1.15, -3.7, 0])
        eq = T("=", 80, weight=SEMIBOLD).move_to([2.25, -3.7, 0])
        tgt = Dot(radius=0.3).move_to([3.4, -3.7, 0])
        self.play(*[ten[i].animate.move_to(row[i]).scale(0.12 / 0.075) for i in range(10)],
                  one.animate.move_to(tgt).scale(0.3 / 0.11), FadeIn(eq), run_time=1.0)
        capL = G("Room B ના 10 લોકો", 26, SKY, SEMIBOLD).next_to(row, DOWN, buff=0.3)
        capR = G("Room A નો 1", 26, CORAL, SEMIBOLD).next_to(tgt, DOWN, buff=0.3)
        self.play(FadeIn(capL, shift=UP * 0.1), FadeIn(capR, shift=UP * 0.1), run_time=0.5)
        self.at(C["end"])


# ---------------------------------------------------------------------------------------------- 2
class India(Base):
    """43.0-60.2 s. 2011 census: 1 MP = ~25 lakh (UP) vs ~17 lakh (Kerala). In Parliament both = 1 vote."""
    C = dict(src=2.0, up=4.0, ke=9.1, parl=13.1, end=17.2)

    def construct(self):
        C = self.C
        src = self.paper("Source: Census of India 2011")
        src.set_opacity(0)
        lat0 = 22
        states = {k: shape(v, lat0) for k, v in SHAPES["states"].items()}
        india = VGroup(*states.values())
        fit(india, 6.6, 5.6, [0.3, 3.1, 0])
        self.play(LaggedStart(*[FadeIn(s) for s in india], lag_ratio=0.02), run_time=1.2)
        self.at(C["src"])
        yr = T("2011 Census", 30, MONO, INK, MEDIUM).move_to([2.6, 5.6, 0])  # clear of the corner logo
        self.play(FadeIn(yr), src.animate.set_opacity(1), run_time=0.5)

        def column(x, n, num, name, color):
            g = people(n, cols=5, step=0.36, r=0.12, color=color).move_to([x, 0, 0]).align_to([0, -3.0, 0], DOWN)
            hd = G("1 MP =", 30, GREY, NORMAL)
            st = T(num, 100, weight=SEMIBOLD, color=color)
            un = G("લાખ લોકો", 32, color, MEDIUM)
            nm = T(name, 28, MONO, color, MEDIUM)
            lab = VGroup(nm, hd, VGroup(st, un).arrange(RIGHT, buff=0.12, aligned_edge=DOWN)).arrange(DOWN, buff=0.1, aligned_edge=LEFT)
            lab.next_to(g, UP, buff=0.3).align_to(g, LEFT)
            return g, lab

        self.at(C["up"])
        up = states["Uttar Pradesh"]
        gU, lU = column(-2.15, 25, "25", "UTTAR PRADESH", SKY)
        self.play(up.animate.set_fill(SKY), FadeIn(lU, shift=DOWN * 0.15), run_time=0.6)
        self.play(LaggedStart(*[FadeIn(d, scale=0.3) for d in gU], lag_ratio=0.05), run_time=1.1)
        key = VGroup(Dot(radius=0.07, color=INK), T("= 1 લાખ લોકો", 20, GU, GREY, NORMAL)).arrange(RIGHT, buff=0.12)
        key.next_to(src, UP, buff=0.18, aligned_edge=LEFT)
        self.play(FadeIn(key), run_time=0.3)

        self.at(C["ke"])
        ke = states["Kerala"]
        gK, lK = column(1.75, 17, "17", "KERALA", CORAL)
        self.play(ke.animate.set_fill(CORAL), FadeIn(lK, shift=DOWN * 0.15), run_time=0.6)
        self.play(LaggedStart(*[FadeIn(d, scale=0.3) for d in gK], lag_ratio=0.06), run_time=0.9)

        self.at(C["parl"])
        vU = pill("1 vote", 34, SKY).next_to(gU, DOWN, buff=0.4)
        vK = pill("1 vote", 34, CORAL).next_to(gK, DOWN, buff=0.4).align_to(vU, DOWN)
        vK.set_x(gK.get_x())
        vU.set_x(gU.get_x())
        eq = T("=", 60, weight=SEMIBOLD).move_to((vU.get_center() + vK.get_center()) / 2)
        hd = G("Parliament માં", 28, INK, SEMIBOLD).next_to(VGroup(vU, vK), DOWN, buff=0.25)
        self.play(india.animate.set_opacity(0.35), FadeIn(vU, shift=UP * 0.2), FadeIn(vK, shift=UP * 0.2), FadeIn(eq), FadeIn(hd), run_time=0.7)
        self.at(C["end"])


# ---------------------------------------------------------------------------------------------- 3
def gujarat(w=7.6, h=6.2, center=(0, 0.9, 0)):
    lat0 = 22.5
    st = shape(SHAPES["states"]["Gujarat"], lat0, fill=PALE, stroke=INK, sw=2.2)
    pcs = VGroup(*[shape(p, lat0, fill=PALE, stroke=GREY, sw=1.3) for p in SHAPES["pc"]["Gujarat"]])
    pcs.set_fill(opacity=0)
    both = VGroup(st, pcs)
    fit(both, w, h, center)
    return st, pcs


class Delim(Base):
    """68.6-78.3 s. Delimitation = redraw constituency boundaries by population, so each MP ~ same number of people."""
    C = dict(lines=1.7, redraw=4.2, same=6.6, end=9.7)

    def construct(self):
        C = self.C
        self.paper("Map: Gujarat, 26 constituencies (2008)")
        tt = T("Delimitation", 72, weight=SEMIBOLD).move_to([0, 5.35, 0])
        st, pcs = gujarat()
        self.play(FadeIn(tt, shift=DOWN * 0.15), DrawBorderThenFill(st), run_time=1.0)

        self.at(C["lines"])
        sub = G("= population પ્રમાણે boundary ફરીથી draw", 30, GREY, NORMAL).next_to(tt, DOWN, buff=0.2)
        self.play(FadeIn(sub), Create(pcs, lag_ratio=0.05), run_time=1.6)

        self.at(C["redraw"])
        new = pcs.copy().set_stroke(CORAL, 2.4)
        self.play(pcs.animate.set_stroke(FAINT), run_time=0.4)
        self.play(Create(new, lag_ratio=0.04), run_time=1.4)

        self.at(C["same"])
        dots = VGroup(*[Dot(p.get_center(), radius=0.07, color=INK) for p in pcs])
        msg = pill("દરેક MP ≈ same number of લોકો", 28).move_to([0, -3.6, 0])
        self.play(LaggedStart(*[FadeIn(d, scale=0.3) for d in dots], lag_ratio=0.03), FadeIn(msg, shift=UP * 0.15), run_time=0.9)
        self.at(C["end"])


class Within(Base):
    """115.6-123.0 s. The new law redraws boundaries inside each State -> vote value ~ same within the State."""
    C = dict(lines=1.0, eq=3.4, end=7.4)

    def construct(self):
        C = self.C
        self.paper("*Representational")
        tt = G("State ની અંદર", 60, INK, SEMIBOLD).move_to([0, 5.35, 0])
        st, pcs = gujarat()
        pcs.set_stroke(FAINT)
        self.add(st, pcs)
        self.play(FadeIn(tt, shift=DOWN * 0.15), run_time=0.5)
        self.at(C["lines"])
        new = pcs.copy().set_stroke(CORAL, 2.4)
        self.play(Create(new, lag_ratio=0.04), run_time=1.6)
        self.at(C["eq"])
        msg = pill("vote ની value ≈ same", 34).move_to([0, -3.6, 0])
        self.play(FadeIn(msg, shift=UP * 0.15), Indicate(new, color=CORAL, scale_factor=1.0), run_time=0.8)
        self.at(C["end"])


# ---------------------------------------------------------------------------------------------- 4
class History(Base):
    """78.3-93.2 s. 1971: 55 crore, 543 seats -> 1976 freeze -> today ~140 crore (2.5x), still 543."""
    C = dict(lock=1.0, why=4.5, today=8.0, still=11.5, end=14.9)

    def construct(self):
        C = self.C
        self.paper("Source: PIB FAQ (Dec 2026) · Census of India")
        yl, x71, x76, x26 = 0.2, -2.75, -0.1, 2.65
        COLS, STEP = 8, 0.2

        def grid(n, x, color):
            g = people(n, cols=COLS, step=STEP, r=0.068, color=color)
            return g.move_to([x, 0, 0]).align_to([0, yl + 0.45, 0], DOWN)

        def label(num, g, color):
            n = T(num, 80, weight=SEMIBOLD, color=color)
            u = G("કરોડ લોકો", 26, color, MEDIUM).next_to(n, DOWN, buff=0.05, aligned_edge=LEFT)
            return VGroup(n, u).next_to(g, UP, buff=0.25).set_x(g.get_x())

        n71 = node(x71, yl)
        y71 = T("1971", 52, weight=SEMIBOLD).next_to(n71, DOWN, buff=0.25)
        p71 = grid(55, x71, INK)
        l71 = label("55", p71, INK)
        seats = hemicycle(543, 0.6, 2.0, 0.026)
        house = seats.move_to([1.0, -2.9, 0])
        sl = VGroup(T("543", 92, weight=SEMIBOLD), G("લોકસભા seats", 26, INK, NORMAL)).arrange(DOWN, buff=0.03, aligned_edge=LEFT)
        sl.next_to(house, LEFT, buff=0.3).align_to(house, UP)
        self.play(GrowFromCenter(n71), FadeIn(y71), LaggedStart(*[FadeIn(d, scale=0.3) for d in p71], lag_ratio=0.01), FadeIn(l71),
                  FadeIn(house[1]), LaggedStart(*[FadeIn(s) for s in house[0]], lag_ratio=0.001), FadeIn(sl), run_time=1.0)

        self.at(C["lock"])
        l1 = Line(n71.get_right(), [x76 - 0.17, yl, 0], color=INK, stroke_width=3)
        n76 = node(x76, yl)
        y76 = T("1976", 52, weight=SEMIBOLD).next_to(n76, DOWN, buff=0.25)
        lk = lock_icon(CORAL, 1.3).move_to([x76, yl + 1.2, 0])
        fz = T("FREEZE", 30, MONO, CORAL, SEMIBOLD).next_to(lk, UP, buff=0.15)
        self.play(Create(l1), run_time=0.5)
        self.play(GrowFromCenter(n76), FadeIn(y76), FadeIn(lk, shift=DOWN * 0.3), FadeIn(fz), run_time=0.6)
        am = T("42nd Amendment", 20, MONO, GREY, NORMAL).next_to(y76, DOWN, buff=0.1)
        self.play(FadeIn(am), run_time=0.3)

        self.at(C["why"])
        why = pill("population control કરનાર states ને નુકસાન ન થાય", 26).move_to([0, 5.45, 0])
        self.play(FadeIn(why, shift=DOWN * 0.15), run_time=0.5)

        self.at(C["today"])
        l2 = Line(n76.get_right(), [x26 - 0.17, yl, 0], color=INK, stroke_width=3)
        n26 = node(x26, yl)
        y26 = G("આજે", 48, INK, SEMIBOLD).next_to(n26, DOWN, buff=0.25)
        self.play(FadeOut(why), p71.animate.set_color(FAINT), l71.animate.set_color(GREY), Create(l2), run_time=0.6)
        self.play(GrowFromCenter(n26), FadeIn(y26), run_time=0.3)
        p26 = grid(140, x26, CORAL)
        l26 = label("~140", p26, CORAL)
        x25 = T("2.5x", 40, weight=SEMIBOLD, color=CORAL).next_to(l26, LEFT, buff=0.25).align_to(l26, UP)
        self.play(LaggedStart(*[FadeIn(d, scale=0.3) for d in p26], lag_ratio=0.008), FadeIn(l26), run_time=1.3)
        self.play(FadeIn(x25, shift=RIGHT * 0.1), run_time=0.3)

        self.at(C["still"])
        same = G("હજી પણ", 32, CORAL, SEMIBOLD).next_to(sl, UP, buff=0.12, aligned_edge=LEFT)
        ul = Line(sl[0].get_corner(DL) + DOWN * 0.06, sl[0].get_corner(DR) + DOWN * 0.06, color=CORAL, stroke_width=7)
        self.play(FadeIn(same, shift=DOWN * 0.1), Create(ul), run_time=0.6)
        self.at(C["end"])


# ---------------------------------------------------------------------------------------------- 5
class NewLaw(Base):
    """95.5-115.6 s. (1) every State +50% seats, share unchanged (Gujarat 26 -> 39); (2) one-third seats for women;
    (3) State seat numbers locked till 2051."""
    C = dict(grow=2.0, share=4.0, women=9.5, lock=15.6, end=20.1)

    def counter(self, k):
        g = VGroup()
        for i in range(3):
            c = Circle(0.3, stroke_color=INK if i == k else FAINT, stroke_width=3)
            if i == k:
                c.set_fill(INK, 1)
            n = T(str(i + 1), 28, weight=SEMIBOLD, color=WHITE if i == k else GREY).move_to(c)
            g.add(VGroup(c, n))
        return g.arrange(RIGHT, buff=0.2).move_to([-1.6, 5.4, 0])  # clear of the corner logo

    def construct(self):
        C = self.C
        self.paper("Source: PIB FAQ, PRS · *Representational")
        cnt = self.counter(0)
        t1 = G("દરેક state ની seats", 40, INK, SEMIBOLD).move_to([0, 4.35, 0])
        p50 = T("+50%", 56, weight=SEMIBOLD, color=GREEN).next_to(t1, DOWN, buff=0.12)
        # Gujarat as a wedge: same fraction of the house before and after (26/543 ~ 39/815)
        h1 = hemicycle(543, 0.55, 1.75, 0.032, rows=8, highlight=(0.62, 26)).move_to([-1.2, 1.3, 0])
        self.play(FadeIn(cnt), FadeIn(t1, shift=DOWN * 0.1), FadeIn(p50), FadeIn(h1[1]),
                  LaggedStart(*[FadeIn(s) for s in h1[0]], lag_ratio=0.001), run_time=1.0)
        g26 = VGroup(T("26", 72, weight=SEMIBOLD, color=CORAL), T("GUJARAT", 22, MONO, CORAL, MEDIUM)).arrange(DOWN, buff=0.04)
        g26.next_to(h1, RIGHT, buff=0.45)
        self.play(FadeIn(g26), run_time=0.4)

        self.at(C["grow"])
        h2 = hemicycle(815, 0.65, 2.6, 0.034, rows=10, highlight=(0.62, 39)).move_to([-0.8, -2.05, 0])
        arr = Arrow([2.6, 0.5, 0], [2.6, -1.4, 0], color=GREEN, stroke_width=5, buff=0)
        g39 = VGroup(T("39", 72, weight=SEMIBOLD, color=CORAL), T("GUJARAT", 22, MONO, CORAL, MEDIUM)).arrange(DOWN, buff=0.04)
        g39.next_to(h2, RIGHT, buff=0.25).shift(UP * 0.2)
        self.play(GrowArrow(arr), FadeIn(h2[1]), LaggedStart(*[FadeIn(s) for s in h2[0]], lag_ratio=0.0008), run_time=1.2)
        self.play(FadeIn(g39, shift=LEFT * 0.1), run_time=0.4)

        self.at(C["share"])
        sh = pill("દરેક state નો power same", 30).move_to([0, -4.45, 0])
        self.play(FadeIn(sh, shift=UP * 0.15), run_time=0.5)

        self.at(C["women"])
        keep = VGroup(t1, p50, h1, g26, arr, g39, sh)
        self.play(FadeOut(keep), h2.animate.move_to([0, 0.9, 0]).scale(1.3), FadeOut(cnt), run_time=0.7)
        cnt2 = self.counter(1)
        t2 = VGroup(G("Lok Sabha + Assemblies", 34, INK, SEMIBOLD), G("women માટે reserved", 34, INK, SEMIBOLD)).arrange(DOWN, buff=0.1).move_to([0, 4.3, 0])
        seats = h2[0]
        seats.set_fill(opacity=0).set_stroke(INK)
        w = [s for i, s in enumerate(seats) if i % 3 == 0]
        big = T("33%", 110, weight=SEMIBOLD, color=GREEN).move_to([0, -2.6, 0])
        self.play(FadeIn(cnt2), FadeIn(t2, shift=DOWN * 0.1), run_time=0.5)
        self.play(LaggedStart(*[s.animate.set_fill(GREEN, 1).set_stroke(GREEN) for s in w], lag_ratio=0.002), FadeIn(big, shift=UP * 0.2), run_time=1.2)

        self.at(C["lock"])
        self.play(FadeOut(VGroup(h2, t2, big, cnt2)), run_time=0.5)
        cnt3 = self.counter(2)
        t3 = G("દરેક state ની seats", 40, INK, SEMIBOLD).move_to([0, 4.3, 0])
        yl = -0.2
        a, b = node(-2.6, yl), node(2.6, yl)
        ln = Line(a.get_right(), b.get_left(), color=INK, stroke_width=3)
        ya = T("2026", 52, weight=SEMIBOLD).next_to(a, DOWN, buff=0.25)
        yb = T("2051", 52, weight=SEMIBOLD, color=CORAL).next_to(b, DOWN, buff=0.25)
        lk = lock_icon(CORAL, 1.6).move_to([0, yl + 1.4, 0])
        tag = G("lock", 34, CORAL, SEMIBOLD).next_to(lk, UP, buff=0.15)
        self.play(FadeIn(cnt3), FadeIn(t3), GrowFromCenter(a), FadeIn(ya), run_time=0.5)
        self.play(Create(ln), GrowFromCenter(b), FadeIn(yb), run_time=0.8)
        self.play(FadeIn(lk, shift=DOWN * 0.3), FadeIn(tag), run_time=0.5)
        self.at(C["end"])
