"""Scene 1: title and hook, three problems without a series solution.

Storyboard (each bullet is one click):
  0. Talk title. A row of eigenvalue dots crowds together into the title rule.
  1. A bounded rod: separation of variables gives modes and a discrete spectrum.
  2-4. Problems A, B, C appear one at a time, each with why it has no series.
  5. The common thread: the dots fill in, the sum becomes an integral.
  6. Roadmap of the talk.
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from scipy.special import erfc

sys.path.insert(0, str(Path(__file__).resolve().parent))

from manim import *  # noqa: E402,F403
from manim_slides import Slide  # noqa: E402

from style import (  # noqa: E402
    RES,
    live_in,
    live,
    ACCENT,
    BG,
    DIM,
    FG,
    HOT,
    K_COL,
    MUTED,
    PANEL,
    T_COL,
    X_COL,
    caption,
    clear,
    heat_color,
    heat_rgba,
)

ALPHA = PI / 3


def wedge_u(r, th, alpha=ALPHA, a=1.0):
    phi = np.pi * th / alpha
    with np.errstate(all="ignore"):
        inside = r < a
        rho = np.where(inside, (r / a) ** (np.pi / alpha), (a / r) ** (np.pi / alpha))
        S = np.arctan2(rho * np.sin(phi), 1 - rho * np.cos(phi))
        return np.where(inside, (alpha - th) / alpha - S / np.pi, S / np.pi)


def spectrum_dots(L, x0, x1, y, k_max, color=K_COL, r=0.05):
    """Dots at k_n = n pi / L on a segment [x0, x1] representing 0 < k < k_max."""
    g = VGroup()
    n_max = int(k_max * L / PI)
    for n in range(1, n_max + 1):
        k = n * PI / L
        g.add(Dot([x0 + (x1 - x0) * k / k_max, y, 0], radius=r, color=color))
    return g


class IntroScene(Slide):
    def construct(self):
        # ------------------------------------------------------------------
        # 0. Talk title
        # ------------------------------------------------------------------
        title = Tex(r"Integral Transforms as Spectral Expansions").scale(1.25).shift(UP * 1.5)
        sub = Tex(r"Fourier, Laplace, Hankel and Mellin transforms, derived from one idea", color=MUTED).scale(0.7)
        sub.next_to(title, DOWN, buff=0.35)
        rule_y = sub.get_bottom()[1] - 0.45
        x0, x1 = -5.5, 5.5
        L = ValueTracker(1.2)
        dots = always_redraw(lambda: spectrum_dots(L.get_value(), x0, x1, rule_y, 10.0,
                                                   r=0.06 if L.get_value() < 8 else 0.035))
        self.play(Write(title), run_time=1.6)
        self.play(FadeIn(sub, shift=0.2 * UP), run_time=0.8)
        self.add(dots)
        self.play(live_in(FadeIn, dots), run_time=0.5)
        self.play(L.animate.set_value(60), run_time=3.0, rate_func=rate_functions.ease_in_quad)
        rule = Line([x0, rule_y, 0], [x1, rule_y, 0], color=K_COL, stroke_width=4)
        self.play(FadeIn(rule), FadeOut(dots), run_time=0.4)
        self.remove(dots)
        team = VGroup(*[Tex(n_, color=FG).scale(0.6) for n_ in
                        ("Youssef Mohamed", "Omar Ihab", "Mohamed Tamer", "Mazen Adel", "Khaled Yasser")])
        team.arrange(RIGHT, buff=0.55)
        team.next_to(rule, DOWN, buff=0.8)
        inst = Tex(r"Instructor: Dr.\ Ahmed Ali", color=MUTED).scale(0.6).next_to(team, DOWN, buff=0.3)
        course = Tex(r"PDE \& Complex Analysis \quad$\cdot$\quad Zewail City \quad$\cdot$\quad Fall 2026",
                     color=MUTED).scale(0.55).next_to(inst, DOWN, buff=0.25)
        self.play(LaggedStart(FadeIn(team, shift=0.15 * UP), FadeIn(inst), FadeIn(course), lag_ratio=0.3),
                  run_time=1.2)
        self.next_slide(notes="Welcome. The dots crowding into a line is the whole talk in one picture.")

        # ------------------------------------------------------------------
        # 1. The bounded rod: a series
        # ------------------------------------------------------------------
        self.play(FadeOut(Group(*self.mobjects)), run_time=0.8)
        RX0, RX1, RY = -5.0, 1.0, 2.3
        rod_n = 240
        xs = np.linspace(0, 1, rod_n)
        prof = np.clip(np.sin(PI * xs) * 0.8 + 0.3 * np.sin(3 * PI * xs), 0, 1)
        rod_img = ImageMobject(heat_rgba(np.tile(prof, (10, 1))))
        rod_img.set_resampling_algorithm(RESAMPLING_ALGORITHMS["bilinear"])
        rod_img.stretch_to_fit_width(RX1 - RX0).stretch_to_fit_height(0.4).move_to([(RX0 + RX1) / 2, RY, 0])
        rod_box = Rectangle(width=RX1 - RX0, height=0.4, stroke_color=MUTED, stroke_width=2).move_to(rod_img)
        walls = VGroup(*[Line([x, RY - 0.4, 0], [x, RY + 0.4, 0], color=FG, stroke_width=5) for x in (RX0, RX1)])
        rod_l = VGroup(MathTex("0", color=MUTED).scale(0.6).next_to(walls[0], DOWN, buff=0.1),
                       MathTex("L", color=MUTED).scale(0.6).next_to(walls[1], DOWN, buff=0.1))
        self.play(FadeIn(rod_img), Create(rod_box), Create(walls), FadeIn(rod_l), run_time=1.0)
        modes = VGroup()
        mode_cols = [X_COL, ACCENT, T_COL]
        for i, n in enumerate((1, 2, 3)):
            yc = 0.9 - 1.15 * i
            ax_ = Line([RX0, yc, 0], [RX1, yc, 0], color=DIM, stroke_width=1.5)
            cur = FunctionGraph(lambda x, n=n: 0.42 * np.sin(n * PI * (x - RX0) / (RX1 - RX0)),
                                x_range=[RX0, RX1, 0.02], color=mode_cols[i], stroke_width=3.5).shift(UP * yc)
            lab = MathTex(rf"\sin\frac{{{n}\pi x}}{{L}}" if n > 1 else r"\sin\frac{\pi x}{L}",
                          color=mode_cols[i]).scale(0.55).next_to(ax_, LEFT, buff=0.25)
            modes.add(VGroup(ax_, cur, lab))
        k_ax = Arrow([2.4, -1.6, 0], [6.6, -1.6, 0], buff=0, color=MUTED, stroke_width=2, tip_length=0.15)
        k_lab = MathTex("k", color=K_COL).scale(0.7).next_to(k_ax, RIGHT, buff=0.1)
        kd = VGroup(*[Dot([2.4 + 1.1 * n, -1.6, 0], radius=0.08, color=K_COL) for n in (1, 2, 3)])
        kd_more = Tex(r"$\cdots$", color=K_COL).scale(0.6).next_to(kd, RIGHT, buff=0.15).shift(UP * 0.1)
        kd_l = Tex(r"$k_n = n\pi/L$: discrete", color=K_COL).scale(0.6).next_to(k_ax, UP, buff=0.4)
        links = VGroup(*[DashedLine(modes[i][1].get_right() + RIGHT * 0.1, kd[i].get_center(), color=DIM,
                                    stroke_width=1.5, dash_length=0.06) for i in range(3)])
        for m_ in modes:
            self.play(Create(m_[1]), FadeIn(m_[0]), FadeIn(m_[2]), run_time=0.6)
        self.play(GrowArrow(k_ax), FadeIn(k_lab), run_time=0.5)
        self.play(LaggedStart(*[Create(l_) for l_ in links], lag_ratio=0.2),
                  LaggedStart(*[GrowFromCenter(d) for d in kd], lag_ratio=0.2), FadeIn(kd_more), FadeIn(kd_l),
                  run_time=1.2)
        series = MathTex(r"u = \sum_n c_n(t)\,\sin\frac{n\pi x}{L}", color=FG).scale(0.8).move_to([4.5, 1.6, 0])
        self.play(Write(series), run_time=1.0)
        cap1 = caption(r"On a bounded rod, separation of variables gives a series.")
        self.play(FadeIn(cap1, shift=0.2 * UP))
        self.next_slide(notes="This is the course's bread and butter: two ends pick out a discrete set of modes.")

        # ------------------------------------------------------------------
        # 2-4. Three problems with no series
        # ------------------------------------------------------------------
        self.play(FadeOut(Group(*self.mobjects)), run_time=0.8)
        head = Tex(r"Three problems with no series solution").scale(0.9).to_edge(UP, buff=0.4)
        self.play(Write(head), run_time=0.9)
        CX = [-4.6, 0.0, 4.6]
        PY = 0.9  # centre of the picture row
        t = ValueTracker(0.002)

        def panel(cx, letter, color=FG):
            box = RoundedRectangle(corner_radius=0.15, width=4.25, height=5.6, stroke_color=DIM, stroke_width=1.5,
                                   fill_color=PANEL, fill_opacity=0.5).move_to([cx, -0.05, 0])
            tag = Tex(rf"Problem {letter}", color=K_COL).scale(0.6).next_to(box.get_top(), DOWN, buff=0.18)
            return VGroup(box, tag)

        # Problem A: semi-infinite rod
        pA = panel(CX[0], "A")
        AX0, AX1 = CX[0] - 1.75, CX[0] + 1.95
        xa = np.linspace(0, 1, int(300 * RES))
        fadeA = np.clip((1 - xa) / 0.25, 0, 1)

        def rodA_px():
            u = erfc(xa * 6.0 / (2 * np.sqrt(t.get_value())))
            return heat_rgba(np.tile(u, (8, 1)) ** 0.8, alpha=np.tile(fadeA, (8, 1)))

        rodA = ImageMobject(rodA_px())
        rodA.set_resampling_algorithm(RESAMPLING_ALGORITHMS["bilinear"])
        rodA.stretch_to_fit_width(AX1 - AX0).stretch_to_fit_height(0.45).move_to([(AX0 + AX1) / 2, PY, 0])
        live(rodA, lambda: rodA_px())
        endA = Rectangle(width=0.18, height=0.75, stroke_width=0, fill_color=heat_color(1.0), fill_opacity=1)
        endA.next_to(rodA, LEFT, buff=0)
        T0 = MathTex("T_0", color=HOT).scale(0.6).next_to(endA, UP, buff=0.12)
        infA = MathTex(r"\to\infty", color=MUTED).scale(0.6).next_to(rodA, DOWN, buff=0.15).align_to(rodA, RIGHT)
        eqA = MathTex(r"u_t = \kappa u_{xx},\ \ x > 0", color=FG).scale(0.6).move_to([CX[0], -0.9, 0])
        whyA = Tex(r"No second end:\\$\sin kx$ for \emph{every} $k>0$", color=HOT).scale(0.55)
        whyA.move_to([CX[0], -2.0, 0])

        # Problem B: infinite plate
        pB = panel(CX[1], "B")
        nB = int(200 * RES)
        g = np.linspace(-1, 1, nB)
        GX, GY = np.meshgrid(g, g)
        RB = np.hypot(GX, GY)
        fadeB = np.clip((1 - RB) / 0.2, 0, 1)

        def plate_px():
            s = 1 + 4 * t.get_value() * 3.0
            u = np.exp(-(RB * 6) ** 2 / s) / s
            return heat_rgba(np.clip(u, 0, 1) ** 0.55, alpha=fadeB)

        plate = ImageMobject(plate_px())
        plate.set_resampling_algorithm(RESAMPLING_ALGORITHMS["bilinear"])
        plate.height = 2.6
        plate.move_to([CX[1], PY, 0])
        live(plate, lambda: plate_px())
        eqB = MathTex(r"u_t = \kappa\Big(u_{rr} + \tfrac{1}{r}u_r\Big)", color=FG).scale(0.6).move_to([CX[1], -0.9, 0])
        whyB = Tex(r"$1/r$ blows up, $r\to\infty$:\\$J_0(kr)$ for every $k>0$", color=HOT).scale(0.55)
        whyB.move_to([CX[1], -2.0, 0])

        # Problem C: wedge
        pC = panel(CX[2], "C")
        VC = np.array([CX[2] - 1.4, PY - 1.05, 0])
        RC, AC = 2.75, 1.0
        nC = int(260 * RES)
        xs_ = np.linspace(0, RC, nC)
        ys_ = np.linspace(0, RC * np.sin(ALPHA), int(nC * np.sin(ALPHA)))
        XC, YC = np.meshgrid(xs_, ys_[::-1])
        rC, thC = np.hypot(XC, YC), np.arctan2(YC, XC)
        inC = ((thC <= ALPHA) & (rC <= RC)).astype(float)
        uC = np.clip(np.nan_to_num(wedge_u(rC / AC, thC)), 0, 1)
        wedge = ImageMobject(heat_rgba(uC ** 0.8, alpha=inC))
        wedge.set_resampling_algorithm(RESAMPLING_ALGORITHMS["bilinear"])
        wedge.width = RC
        wedge.move_to(VC, aligned_edge=DL)
        faces = VGroup(Line(VC, VC + RC * RIGHT, color=X_COL, stroke_width=3),
                       Line(VC, VC + RC * np.array([np.cos(ALPHA), np.sin(ALPHA), 0]), color=X_COL, stroke_width=3))
        hotC = Line(VC, VC + AC * RIGHT, color=HOT, stroke_width=6)
        eqC = MathTex(r"r^2u_{rr} + r\,u_r + u_{\theta\theta} = 0", color=FG).scale(0.6).move_to([CX[2], -0.9, 0])
        whyC = Tex(r"No length scale at all:\\$u(cr,\theta)$ is a solution too", color=HOT).scale(0.55)
        whyC.move_to([CX[2], -2.0, 0])

        self.play(FadeIn(pA), run_time=0.5)
        self.add(rodA)
        self.play(FadeIn(rodA), FadeIn(endA), FadeIn(T0), FadeIn(infA), Write(eqA), run_time=1.0)
        self.play(t.animate.set_value(0.25), run_time=2.5, rate_func=linear)
        self.play(FadeIn(whyA, shift=0.1 * UP), run_time=0.6)
        self.next_slide(notes="Problem A: heat flowing into a semi-infinite rod. The end is held at T0.")

        t.set_value(0.002)
        self.play(FadeIn(pB), run_time=0.5)
        self.add(plate)
        self.play(FadeIn(plate), Write(eqB), run_time=1.0)
        self.play(t.animate.set_value(0.25), run_time=2.5, rate_func=linear)
        self.play(FadeIn(whyB, shift=0.1 * UP), run_time=0.6)
        self.next_slide(notes="Problem B: a hot spot spreading on an infinite plate. The radial operator is singular twice.")

        self.play(FadeIn(pC), run_time=0.5)
        self.play(FadeIn(wedge), Create(faces), Create(hotC), Write(eqC), run_time=1.2)
        self.play(FadeIn(whyC, shift=0.1 * UP), run_time=0.6)
        self.next_slide(notes="Problem C: a potential in a wedge. Zoom in or out and it looks the same.")

        # ------------------------------------------------------------------
        # 5. The common thread
        # ------------------------------------------------------------------
        rodA.clear_updaters()
        plate.clear_updaters()
        panels = Group(pA, rodA, endA, T0, infA, eqA, whyA, pB, plate, eqB, whyB, pC, wedge, faces, hotC, eqC, whyC)
        self.play(FadeOut(head), panels.animate.scale(0.85).shift(UP * 0.75), run_time=0.8)
        k0, k1, ky = -4.5, 4.5, -3.0
        k_ax2 = Arrow([k0 - 0.2, ky, 0], [k1 + 0.4, ky, 0], buff=0, color=MUTED, stroke_width=2, tip_length=0.15)
        k_l2 = MathTex("k", color=K_COL).scale(0.65).next_to(k_ax2, RIGHT, buff=0.1)
        L2 = ValueTracker(1.5)
        dots2 = always_redraw(lambda: spectrum_dots(L2.get_value(), k0, k1, ky, 10.0,
                                                    r=0.07 if L2.get_value() < 8 else 0.035))
        sum_l = MathTex(r"\sum_n", color=K_COL).scale(0.7).next_to(k_ax2, LEFT, buff=0.3)
        self.play(GrowArrow(k_ax2), FadeIn(k_l2), FadeIn(sum_l), run_time=0.6)
        self.add(dots2)
        self.play(live_in(FadeIn, dots2), run_time=0.4)
        self.play(L2.animate.set_value(60), run_time=3.0, rate_func=rate_functions.ease_in_quad)
        cont = Line([k0, ky, 0], [k1, ky, 0], color=K_COL, stroke_width=6)
        int_l = MathTex(r"\int \dd k", color=K_COL).scale(0.7).move_to(sum_l)
        self.play(FadeIn(cont), FadeOut(dots2), ReplacementTransform(sum_l, int_l), run_time=0.6)
        self.remove(dots2)
        thread = Tex(r"Common thread: a \emph{continuous} spectrum. The sum becomes an integral.", color=K_COL)
        thread.scale(0.65).next_to(k_ax2, UP, buff=0.22)
        self.play(FadeIn(thread, shift=0.1 * UP), run_time=0.7)
        self.next_slide(notes="In each problem one variable runs over a domain where the operator has continuous spectrum.")

        # ------------------------------------------------------------------
        # 6. Roadmap
        # ------------------------------------------------------------------
        self.play(FadeOut(Group(*self.mobjects)), run_time=0.8)
        chips_txt = [("2", "change of basis"), ("3", "Fourier"), ("4", "Laplace"), ("5", "Hankel"), ("6", "Mellin"),
                     ("7", "one formula"), ("8", "Kontorovich--Lebedev"), ("9", "the charged disk")]

        def chip(n, name, color):
            disc = Circle(radius=0.2, fill_color=color, fill_opacity=1, stroke_width=0)
            num = MathTex(n, color=BG).scale(0.5).move_to(disc)
            lab = Tex(name, color=FG).scale(0.6).next_to(disc, RIGHT, buff=0.15)
            return VGroup(VGroup(disc, num), lab)

        row1 = VGroup(*[chip(n, s, K_COL) for n, s in chips_txt[1:5]]).arrange(RIGHT, buff=0.7)
        first = chip(*chips_txt[0], MUTED)
        mid = chip(*chips_txt[5], ACCENT)
        row3 = VGroup(*[chip(n, s, HOT) for n, s in chips_txt[6:]]).arrange(RIGHT, buff=0.9)
        col = VGroup(first, row1, mid, row3).arrange(DOWN, buff=0.85).shift(DOWN * 0.1)
        lbls = VGroup(
            Tex(r"the idea", color=MUTED).scale(0.5).next_to(first, RIGHT, buff=0.5),
            Tex(r"four transforms, four problems", color=MUTED).scale(0.5).next_to(row1, DOWN, buff=0.15),
            Tex(r"all of them at once", color=MUTED).scale(0.5).next_to(mid, RIGHT, buff=0.5),
            Tex(r"new transforms from the same recipe", color=MUTED).scale(0.5).next_to(row3, DOWN, buff=0.15),
        )
        arrows = VGroup(*[Arrow(a.get_bottom(), b.get_top(), buff=0.12, color=DIM, stroke_width=2.5,
                                tip_length=0.15) for a, b in [(first, row1), (row1, mid), (mid, row3)]])
        units = VGroup(*[VGroup(g_, l_) for g_, l_ in zip([first, row1, mid, row3], lbls)])
        for g_, l_ in units:
            l_.next_to(g_, DOWN, buff=0.15)
        units.arrange(DOWN, buff=0.55).shift(DOWN * 0.25)
        arrows = VGroup(*[Arrow(a.get_bottom(), b.get_top(), buff=0.08, color=DIM, stroke_width=2.5,
                                tip_length=0.13) for a, b in zip(units[:-1], units[1:])])
        rhead = Tex(r"The plan").scale(0.9).to_edge(UP, buff=0.5)
        self.play(Write(rhead), run_time=0.6)
        for grp, lab, arr in [(first, lbls[0], arrows[0]), (row1, lbls[1], arrows[1]), (mid, lbls[2], arrows[2]),
                              (row3, lbls[3], None)]:
            self.play(FadeIn(grp, lag_ratio=0.15, shift=0.1 * DOWN), FadeIn(lab), run_time=0.7)
            if arr is not None:
                self.play(GrowArrow(arr), run_time=0.3)
        cap2 = caption(r"Complex analysis runs through it all: every inversion is a contour integral.")
        self.play(FadeIn(cap2, shift=0.2 * UP))
        self.next_slide(notes="The plan of the talk.")
        self.play(FadeOut(Group(*self.mobjects)), run_time=0.8)
