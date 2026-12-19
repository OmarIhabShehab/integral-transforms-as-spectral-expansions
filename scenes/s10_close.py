"""Scene 10: conclusion.

Storyboard (each bullet is one click):
  0. Title card.
  1. Geometry -> operator -> transform, one row at a time.
  2. What complex analysis showed: poles give series, cuts give integrals.
  3. Every closed form checked numerically.
  4. Thank you.
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))

from manim import *  # noqa: E402,F403
from manim_slides import Slide  # noqa: E402

from portraits import FourierMachine, LaplaceMachine, MellinMachine, ToroidalMachine, XYMachine  # noqa: E402
from style import (  # noqa: E402
    ACCENT,
    BG,
    CPLX,
    DIM,
    FG,
    HOT,
    K_COL,
    MUTED,
    POLE,
    T_COL,
    X_COL,
    caption,
    clear,
    flow_tips,
    pole_mark,
    section_tag,
    title_card,
    zigzag,
)


class CloseScene(Slide):
    def construct(self):
        card = title_card(self, 10, "One idea, four operators", "conclusion")
        self.next_slide(notes="To conclude.")
        tag = section_tag(10, "Conclusion")
        self.play(FadeOut(card, shift=0.3 * UP), FadeIn(tag), run_time=0.8)

        # ------------------------------------------------------------------
        # 1. Geometry -> operator -> transform
        # ------------------------------------------------------------------
        heads = VGroup(*[Tex(t_, color=MUTED).scale(0.65) for t_ in ("geometry", "operator", "transform")])
        XS = [-4.2, 0.0, 4.2]
        for h, x in zip(heads, XS):
            h.move_to([x, 2.6, 0])
        rule = Line([-6.2, 2.25, 0], [6.2, 2.25, 0], color=DIM, stroke_width=1.5)
        rows_d = [
            (r"a half-line or a line", r"-\frac{\dd^2}{\dd x^2}", r"Fourier", K_COL),
            (r"radial symmetry", r"B_\nu", r"Hankel", K_COL),
            (r"no length scale", r"\Big(r\frac{\dd}{\dd r}\Big)^2", r"Mellin", K_COL),
            (r"an initial instant", r"\frac{\dd}{\dd t}", r"Laplace", K_COL),
            (r"any Sturm--Liouville form", r"L", r"the recipe (42)", HOT),
        ]
        rows = VGroup()
        for i, (g, o, t_, col) in enumerate(rows_d):
            y = 1.55 - 0.95 * i
            gm = Tex(g, color=X_COL if col == K_COL else HOT).scale(0.62).move_to([XS[0], y, 0])
            om = MathTex(o, color=FG).scale(0.62).move_to([XS[1], y, 0])
            tm = Tex(t_, color=col).scale(0.7).move_to([XS[2], y, 0])
            a1 = Arrow([XS[0] + 1.9, y, 0], [XS[1] - 0.9, y, 0], buff=0, color=DIM, stroke_width=2.5, tip_length=0.14)
            a2 = Arrow([XS[1] + 0.9, y, 0], [XS[2] - 1.3, y, 0], buff=0, color=DIM, stroke_width=2.5, tip_length=0.14)
            rows.add(VGroup(gm, a1, om, a2, tm))
        self.play(FadeIn(heads), Create(rule), run_time=0.7)
        for r_ in rows[:4]:
            self.play(LaggedStart(*[FadeIn(m, shift=0.15 * RIGHT) for m in r_], lag_ratio=0.15), run_time=0.9)
        sep = DashedLine([-6.2, rows[4].get_y() + 0.48, 0], [6.2, rows[4].get_y() + 0.48, 0], color=DIM,
                         stroke_width=1.5, dash_length=0.08)
        self.play(Create(sep), LaggedStart(*[FadeIn(m, shift=0.15 * RIGHT) for m in rows[4]], lag_ratio=0.15),
                  run_time=1.0)
        cap1 = caption(r"The geometry fixes the operator, and the operator fixes the transform.")
        self.play(FadeIn(cap1, shift=0.2 * UP))
        self.next_slide(notes="Each transform is the spectral expansion of an operator whose spectrum has become continuous. And for any operator in Sturm-Liouville form, the recipe builds the transform.")

        # ------------------------------------------------------------------
        # 2. What complex analysis showed
        # ------------------------------------------------------------------
        clear(self, tag)
        LC, RC = LEFT * 3.5 + UP * 0.4, RIGHT * 3.5 + UP * 0.4
        axl = VGroup(Line(LC + LEFT * 2.6, LC + RIGHT * 2.6, color=MUTED, stroke_width=2),
                     Line(LC + DOWN * 1.6, LC + UP * 1.6, color=MUTED, stroke_width=2).shift(RIGHT * 1.6))
        axr = VGroup(Line(RC + LEFT * 2.6, RC + RIGHT * 2.6, color=MUTED, stroke_width=2),
                     Line(RC + DOWN * 1.6, RC + UP * 1.6, color=MUTED, stroke_width=2).shift(RIGHT * 1.6))
        poles = VGroup(*[pole_mark(LC + RIGHT * (1.6 - 0.75 * k), size=0.1) for k in range(1, 5)])
        circles = VGroup(*[Circle(radius=0.22, color=CPLX, stroke_width=3).move_to(p) for p in poles])
        o_r = RC + RIGHT * 1.6
        cut = zigzag(o_r, o_r + LEFT * 3.9, color=HOT)
        # keyhole around the cut (the cut runs left from the origin o_r):
        # in along the upper lip, clockwise round the origin, out along the lower lip
        h, R_k, Lc = 0.2, 0.34, 3.9
        ph0 = np.arcsin(h / R_k)
        xj = -R_k * np.cos(ph0)
        th = np.linspace(PI - ph0, -(PI - ph0), 80)
        key_pts = ([o_r + RIGHT * x_ + UP * h for x_ in np.linspace(-Lc, xj, 40)]
                   + [o_r + R_k * np.array([np.cos(t_), np.sin(t_), 0]) for t_ in th[1:-1]]
                   + [o_r + RIGHT * x_ + DOWN * h for x_ in np.linspace(xj, -Lc, 40)])
        key = VMobject(stroke_color=CPLX, stroke_width=3).set_points_as_corners(key_pts)
        t_l = VGroup(Tex(r"poles of the solution", color=POLE).scale(0.65),
                     Tex(r"$=$ discrete eigenvalues $\Rightarrow$ a \textbf{series}", color=FG).scale(0.6))
        t_l.arrange(DOWN, buff=0.15).next_to(axl, DOWN, buff=0.5)
        t_r = VGroup(Tex(r"a branch cut", color=HOT).scale(0.65),
                     Tex(r"$=$ continuous spectrum $\Rightarrow$ an \textbf{integral}", color=FG).scale(0.6))
        t_r.arrange(DOWN, buff=0.15).next_to(axr, DOWN, buff=0.5)
        self.play(Create(axl), Create(axr), run_time=0.7)
        self.play(LaggedStart(*[FadeIn(p, scale=0.5) for p in poles], lag_ratio=0.15), run_time=0.8)
        self.play(LaggedStart(*[Create(c) for c in circles], lag_ratio=0.15), FadeIn(t_l, shift=0.1 * UP), run_time=1.2)
        self.play(Create(cut), run_time=0.8)
        self.play(Create(key), FadeIn(t_r, shift=0.1 * UP), run_time=1.2)
        phase = ValueTracker(0.0)
        tips = always_redraw(lambda: flow_tips(key, phase.get_value(), n=5, color=CPLX, size=0.11))
        self.add(tips)
        both = Tex(r"Mellin had both at once: poles at the corner exponents, and a strip.", color=MUTED).scale(0.6)
        both.to_edge(DOWN, buff=0.9)
        cap2 = caption(r"Every inversion was a contour integral.")
        self.play(FadeIn(both), FadeIn(cap2, shift=0.2 * UP), run_time=0.7)
        self.next_slide(loop=True, notes="Complex analysis made the inversions possible and showed the structure: poles are eigenvalues, cuts are continuous spectrum.")
        self.play(phase.animate.set_value(1 / 5), run_time=2.0, rate_func=linear)
        self.next_slide(notes="And all of it was checked.")

        # ------------------------------------------------------------------
        # 3. Numerical checks
        # ------------------------------------------------------------------
        tips.clear_updaters()
        clear(self, tag)
        hdr = Tex(r"Every closed form, checked by an independent computation").scale(0.75).to_edge(UP, buff=0.8)
        checks = [
            (r"erfc, Problem A", r"Talbot inversion", -17, 4.3),
            (r"finite-rod series", r"Talbot inversion", -17, 5.4),
            (r"Gaussian radial flow", r"Hankel quadrature", -14, 1.9),
            (r"wedge solution", r"Mellin quadrature", -9, 8.1),
            (r"Kontorovich--Lebedev pair", r"forward and back", -21, 3.6),
            (r"charged disk", r"vs.\ classical closed form", -16, 2.0),
        ]
        tbl = VGroup()
        bars = VGroup()
        X0 = 0.9  # where the error bars start
        for i, (r_, m_, e, mant) in enumerate(checks):
            y = 1.7 - 0.72 * i
            a = Tex(r_, color=FG).scale(0.58).move_to([-5.0, y, 0])
            b = Tex(m_, color=MUTED).scale(0.55).move_to([-1.9, y, 0])
            val = MathTex(rf"{mant}\times10^{{{e}}}", color=K_COL).scale(0.6)
            length = (-e) / 21 * 3.8
            bar = Rectangle(width=length, height=0.28, stroke_width=0, fill_color=K_COL, fill_opacity=0.75)
            bar.move_to([X0 + length / 2, y, 0])
            val.next_to([X0 + length, y, 0], RIGHT, buff=0.15)
            tbl.add(VGroup(a, b))
            bars.add(VGroup(bar, val))
        axis_note = Tex(r"digits of agreement $\rightarrow$", color=MUTED).scale(0.5).move_to([X0 + 2.1, 2.35, 0])
        self.play(Write(hdr), FadeIn(axis_note), run_time=0.9)
        for row, bar in zip(tbl, bars):
            self.play(FadeIn(row, shift=0.1 * RIGHT), GrowFromEdge(bar[0], LEFT), FadeIn(bar[1]), run_time=0.55)
        cap3 = caption(r"Errors at the level of floating point: every sign and every constant confirmed.")
        self.play(FadeIn(cap3, shift=0.2 * UP))
        self.next_slide(notes="Section 10: every result was checked in Python with NumPy, SciPy and mpmath, by a method that does not use the formula being tested.")

        # ------------------------------------------------------------------
        # 4. Thank you
        # ------------------------------------------------------------------
        self.play(FadeOut(Group(*self.mobjects)), run_time=0.8)
        ty = Tex(r"Thank you").scale(1.3).move_to(UP * 3.35)
        q = Tex(r"Questions?", color=K_COL).scale(0.7).next_to(ty, DOWN, buff=0.22)
        x0, x1, ky = -5.0, 5.0, 2.3
        L = ValueTracker(1.0)

        def dots():
            g = VGroup()
            n_max = int(10 * L.get_value() / PI)
            for n in range(1, n_max + 1):
                g.add(Dot([x0 + (x1 - x0) * (n * PI / L.get_value()) / 10, ky, 0],
                          radius=0.06 if L.get_value() < 8 else 0.035, color=K_COL))
            return g

        ds = always_redraw(dots)
        self.play(Write(ty), run_time=1.2)
        self.play(FadeIn(q, shift=0.2 * UP), run_time=0.6)
        self.add(ds)
        self.play(L.animate.set_value(60), run_time=2.5, rate_func=rate_functions.ease_in_quad)
        line = Line([x0, ky, 0], [x1, ky, 0], color=K_COL, stroke_width=4)
        self.play(FadeIn(line), FadeOut(ds), run_time=0.6)
        self.remove(ds)

        # the team, each drawn by a different machine, each in their own colour
        PH, PY = 3.45, -0.3
        XS = [-5.68, -2.84, 0.0, 2.84, 5.68]
        kx = XS[4]
        members = [
            ("Youssef", "Youssef Mohamed", "202400956", FourierMachine, X_COL,
             r"Fourier", r"circles $e^{int}$", {}),
            ("Omar", "Omar Ihab", "202401437", ToroidalMachine, T_COL,
             r"Mehler--Fock", r"circles in toroidal coordinates", {}),
            ("Mohamed", "Mohamed Tamer", "202400792", MellinMachine, ACCENT,
             r"Mellin", r"circles in $\ln r$", {}),
            ("Mazen", "Mazen Adel", "202400692", LaplaceMachine, POLE,
             r"Laplace", r"$e^{st}$ with $\mathrm{Re}\,s \neq 0$: spirals", {}),
            ("Khaled", "Khaled Yasser", "202402584", XYMachine, K_COL,
             r"Fourier sine \& cosine", r"$x$ and $y$ drawn separately",
             dict(x_base=kx + 1j * (PY - PH / 2 + 0.15), y_base=(kx - 1.25) + 1j * PY)),
        ]
        machines, heads, labs = [], VGroup(), VGroup()
        for (key, full, sid, cls, col, tname, tdesc, kw), cx in zip(members, XS):
            m = cls(key, [cx, PY, 0], PH, col, col, **kw)
            machines.append(m)
            nm = VGroup(Tex(full, color=FG).scale(0.5), Tex(sid, color=MUTED).scale(0.4)).arrange(DOWN, buff=0.08)
            nm.move_to([cx, 1.78, 0])
            heads.add(nm)
            lb = VGroup(Tex(tname, color=col).scale(0.5), Tex(tdesc, color=MUTED).scale(0.42)).arrange(DOWN, buff=0.08)
            lb.move_to([cx, PY - PH / 2 - 0.55, 0])
            labs.add(lb)
        self.play(LaggedStart(*[FadeIn(h_, shift=0.1 * DOWN) for h_ in heads], lag_ratio=0.15),
                  LaggedStart(*[FadeIn(l_) for l_ in labs], lag_ratio=0.15), run_time=1.2)

        PERIOD = 16.0  # one full drawing at the steady speed
        FIRST = 8.0    # the first drawing: starts 3x faster, eases into the steady speed
        ph = ValueTracker(0.0)
        gop = ValueTracker(1.0)  # opacity of the circles

        def first_rate(s):  # u' = 1.5 - s: 3x speed at the start, steady speed (0.5 = FIRST/PERIOD) at the end
            return 1.5 * s - 0.5 * s * s

        partial = always_redraw(lambda: VGroup(*[m.curve_mobs(upto=ph.get_value() * m.M) for m in machines]))
        dyn_g = always_redraw(lambda: VGroup(*[m.dynamic(2 * PI * ph.get_value(), grow=True) for m in machines]))
        self.add(partial, dyn_g)
        self.play(ph.animate.set_value(1.0), run_time=FIRST, rate_func=first_rate)
        self.remove(partial, dyn_g)

        # second pass: the drawing keeps going while the circles fade away
        full_curves = VGroup(*[m.curve_mobs() for m in machines])
        ph.set_value(0.0)
        dyn = always_redraw(lambda: VGroup(*[m.dynamic(2 * PI * ph.get_value(), gear_op=gop.get_value())
                                             for m in machines]))
        self.add(full_curves, dyn)
        self.play(ph.animate.set_value(1.0), gop.animate.set_value(0.0), run_time=PERIOD, rate_func=linear)

        # the loop: pens and glowing trails only; one period, seamless
        ph.set_value(0.0)
        self.next_slide(loop=True, notes="Thank you. Questions. Each of us is drawn by a different transform.")
        # stop one frame short of a full period: the next loop's first frame is that state
        self.play(ph.animate.set_value(1.0 - 1.0 / (PERIOD * config.frame_rate)), run_time=PERIOD, rate_func=linear)
