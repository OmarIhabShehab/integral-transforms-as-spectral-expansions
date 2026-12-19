"""Scene 3: the Fourier transform as a series whose spectrum fills in.

Storyboard (each bullet is one click):
  0. Title card.
  1. Finite rod [0, L] with data f(x).
  2. Eigenfunctions sin(n pi x / L) <-> dots k_n on the spectral axis.
  3. Bars of height F_L(k_n): the sine series is a Riemann sum.
  4. L grows: the dots crowd together, the bars thin out.
  5. Bars -> area under F_s(k); sum -> integral; boxed transform pair.
  6. Key property: d^2/dx^2 acts on sin(kx) as multiplication by -k^2.
  7-9. PDE -> one ODE per k -> solution -> erfc.
  10. Heat creeping into the semi-infinite rod.
  11. Self-similarity: curves at different t collapse onto one.
  12. Summary.
"""

from __future__ import annotations

import sys
from math import erfc
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))

from manim import *  # noqa: E402,F403
from manim_slides import Slide  # noqa: E402

from style import (  # noqa: E402
    live_in,
    BG,
    DIM,
    FG,
    HOT,
    K_COL,
    MUTED,
    T_COL,
    X_COL,
    caption,
    clear,
    heat_color,
    result_box,
    section_tag,
    title_card,
)

# --------------------------------------------------------------------------
# The example data f(x) = x e^{-x}
# --------------------------------------------------------------------------


def f(x):
    return x * np.exp(-x)


def F_L(k, L):
    """Exact finite-rod coefficient  int_0^L x e^{-x} sin(k x) dx."""
    a = 1.0 - 1j * k
    return np.imag((1.0 - np.exp(-a * L) * (1.0 + a * L)) / a**2)


def F_s(k):
    """Fourier sine transform of x e^{-x}."""
    return 2 * k / (1 + k**2) ** 2


def M(*parts, scale=1.0, cmap=None):
    """MathTex from pieces; pieces that match a key of cmap are coloured."""
    cmap = cmap or {}
    m = MathTex(*parts).scale(scale)
    for sub in m.submobjects:
        if sub.tex_string in cmap:
            sub.set_color(cmap[sub.tex_string])
    return m


C = {
    "x": X_COL,
    "k": K_COL,
    "k_n": K_COL,
    "k^2": K_COL,
    "-k^2": K_COL,
    r"\Delta k": K_COL,
    r"\dd k": K_COL,
    "F_L": K_COL,
    "F_s": K_COL,
    "f": X_COL,
    "t": T_COL,
    r"\sum_{n}": K_COL,
    r"\int_0^\infty": K_COL,
}


class FourierScene(Slide):
    def construct(self):
        # ------------------------------------------------------------------
        # 0. Title
        # ------------------------------------------------------------------
        card = title_card(
            self,
            3,
            "The Fourier transform",
            "a series whose spectrum fills in",
        )
        self.next_slide(notes="Section 3: Fourier. The idea is to watch a sine series turn into an integral.")
        tag = section_tag(3, "Fourier")
        self.play(FadeOut(card, shift=0.3 * UP), FadeIn(tag), run_time=0.8)

        # ------------------------------------------------------------------
        # 1. Two panels: physical space (top) and spectrum (bottom)
        # ------------------------------------------------------------------
        L = ValueTracker(4.0)
        grow = ValueTracker(0.0)

        X_MAX, K_MAX = 10.0, 6.0
        axis_style = {"color": MUTED, "stroke_width": 2, "include_ticks": False}

        x_ax = Axes(
            x_range=[0, X_MAX, 1],
            y_range=[-0.45, 0.45, 0.2],
            x_length=7.3,
            y_length=2.0,
            tips=False,
            x_axis_config=axis_style,
            y_axis_config={"stroke_width": 0, "include_ticks": False},
        ).move_to(LEFT * 3.1 + UP * 1.75)
        k_ax = Axes(
            x_range=[0, K_MAX, 1],
            y_range=[0, 0.75, 0.25],
            x_length=7.3,
            y_length=2.1,
            tips=False,
            x_axis_config={**axis_style, "include_ticks": True, "tick_size": 0.05},
            y_axis_config={**axis_style, "stroke_opacity": 0.6},
        ).move_to(LEFT * 3.1 + DOWN * 1.2)

        x_lab = MathTex("x", color=X_COL).next_to(x_ax.x_axis.get_end(), RIGHT, buff=0.15)
        k_lab = MathTex("k", color=K_COL).next_to(k_ax.x_axis.get_end(), RIGHT, buff=0.15)
        x_title = Tex("physical space", color=MUTED).scale(0.5)
        x_title.next_to(x_ax, UP, buff=0.2).align_to(x_ax, RIGHT)
        k_title = Tex("spectrum", color=MUTED).scale(0.5)
        k_title.next_to(k_ax, UP, buff=0.12).align_to(k_ax, RIGHT)

        def wall(x_pos, label=None):
            base = x_ax.c2p(x_pos, 0)
            line = Line(base + 0.65 * DOWN, base + 0.65 * UP, color=FG, stroke_width=4)
            hatch = VGroup(
                *[
                    Line(ORIGIN, 0.16 * (RIGHT + DOWN) if x_pos > 0 else 0.16 * (LEFT + DOWN),
                         color=MUTED, stroke_width=2).shift(line.point_from_proportion(p))
                    for p in np.linspace(0.08, 1, 7)
                ]
            )
            g = VGroup(line, hatch)
            if label:
                g.add(MathTex(label, color=FG).scale(0.7).next_to(line, DOWN, buff=0.1))
            return g

        left_wall = wall(0)
        right_wall = always_redraw(
            lambda: wall(min(L.get_value(), X_MAX + 2), "L").set_opacity(
                float(np.clip((X_MAX + 0.3 - L.get_value()) / 0.6, 0, 1))
            )
        )

        f_curve = always_redraw(
            lambda: x_ax.plot(f, x_range=[0, min(L.get_value(), X_MAX), 0.02],
                              color=X_COL, stroke_width=4)
        )
        f_lab = MathTex("f(x)", color=X_COL).scale(0.7).move_to(x_ax.c2p(2.4, 0.38))

        self.play(Create(x_ax), Write(x_lab), FadeIn(x_title), run_time=1.0)
        self.play(FadeIn(left_wall), live_in(FadeIn, right_wall), run_time=0.6)
        self.play(live_in(Create, f_curve), Write(f_lab), run_time=1.2)
        cap = caption(r"A rod $[0, L]$, held at zero at both ends, with initial data $f(x)$.")
        self.play(FadeIn(cap, shift=0.2 * UP))

        self.next_slide(notes="Finite rod first, where we know separation of variables works.")

        # ------------------------------------------------------------------
        # 2. Eigenfunctions <-> eigenvalues
        # ------------------------------------------------------------------
        self.play(Create(k_ax), Write(k_lab), FadeIn(k_title), run_time=1.0)
        cap2 = caption(r"$-\dd^2/\dd x^2$ has eigenfunctions $\sin(k_n x)$ with $k_n = n\pi/L$.")
        self.play(FadeOut(cap, shift=0.2 * UP), FadeIn(cap2, shift=0.2 * UP))

        def mode(n, Lv=4.0):
            return x_ax.plot(
                lambda x: 0.33 * np.sin(n * np.pi * x / Lv),
                x_range=[0, Lv, 0.02],
                color=K_COL,
                stroke_width=3,
            )

        def k_dot(kv, r=0.065):
            return Dot(k_ax.c2p(kv, 0), radius=r, color=K_COL)

        current = None
        dots_intro = VGroup()
        dot_labels = VGroup()
        for n in range(1, 5):
            kn = n * np.pi / 4.0
            m = mode(n)
            d = k_dot(kn)
            lab = MathTex(f"k_{n}", color=K_COL).scale(0.6).next_to(d, DOWN, buff=0.15)
            if current is None:
                self.play(Create(m), run_time=0.9)
            else:
                self.play(ReplacementTransform(current, m), run_time=0.7)
            self.play(FadeIn(d, scale=2.5), FadeIn(lab, shift=0.1 * UP), run_time=0.5)
            current = m
            dots_intro.add(d)
            dot_labels.add(lab)

        self.play(FadeOut(current), run_time=0.5)

        def live_dots():
            Lv = L.get_value()
            ks = np.arange(1, int(K_MAX * Lv / np.pi) + 1) * np.pi / Lv
            r = float(np.clip(0.065 * (4.0 / Lv) ** 0.35, 0.03, 0.065))
            return VGroup(*[k_dot(kv, r) for kv in ks])

        dots = always_redraw(live_dots)
        self.add(dots)
        self.remove(*dots_intro)
        self.wait(0.3)

        # Readout of L and the spacing
        L_read = VGroup(
            MathTex("L ="),
            DecimalNumber(4.0, num_decimal_places=1),
        ).arrange(RIGHT, buff=0.15)
        dk_read = VGroup(
            MathTex(r"\Delta k", "=", r"\pi / L", "=").set_color_by_tex(r"\Delta k", K_COL),
            DecimalNumber(np.pi / 4, num_decimal_places=3, color=K_COL),
        ).arrange(RIGHT, buff=0.15)
        readout = VGroup(L_read, dk_read).arrange(DOWN, aligned_edge=LEFT, buff=0.25)
        readout.scale(0.75).move_to(RIGHT * 3.9 + UP * 2.5)
        L_read[1].add_updater(lambda m: m.set_value(L.get_value()))
        dk_read[1].add_updater(lambda m: m.set_value(np.pi / L.get_value()))

        brace = BraceBetweenPoints(k_ax.c2p(np.pi / 4, 0), k_ax.c2p(np.pi / 2, 0),
                                   direction=UP, color=K_COL, buff=0.1)
        brace_lab = MathTex(r"\Delta k", color=K_COL).scale(0.6).next_to(brace, UP, buff=0.08)
        self.play(GrowFromCenter(brace), FadeIn(brace_lab), FadeIn(readout), run_time=0.8)

        self.next_slide(notes="Each mode corresponds to one point on the spectrum, spaced pi over L apart.")

        # ------------------------------------------------------------------
        # 3. Bars: coefficients, and the series as a Riemann sum
        # ------------------------------------------------------------------
        def live_bars():
            Lv = L.get_value()
            dk = np.pi / Lv
            ks = np.arange(1, int(K_MAX * Lv / np.pi) + 1) * dk
            g = grow.get_value()
            bars = VGroup()
            sw = float(np.clip(1.6 * (4.0 / Lv) ** 0.5, 0.4, 1.6))
            for kv in ks:
                h = F_L(kv, Lv) * g
                p0 = k_ax.c2p(kv - dk, 0)
                p1 = k_ax.c2p(kv, h)
                rect = Rectangle(
                    width=max(p1[0] - p0[0], 1e-3),
                    height=max(abs(p1[1] - p0[1]), 1e-3),
                    fill_color=K_COL,
                    fill_opacity=0.35,
                    stroke_color=K_COL,
                    stroke_width=sw,
                )
                rect.move_to(p0, aligned_edge=DL if h >= 0 else UL)
                bars.add(rect)
            return bars

        bars = always_redraw(live_bars)

        coef = M(r"F_L", "(", "k_n", ")", "=", r"\int_0^L", "f", r"(\xi)\,\sin(", "k_n",
                 r"\xi)\,\dd\xi", scale=0.72, cmap=C)
        coef.move_to(RIGHT * 3.9 + UP * 1.1)
        coef_note = Tex("bar height: how much of mode $n$ is in $f$", color=MUTED).scale(0.5)
        coef_note.next_to(coef, DOWN, buff=0.18)

        self.play(FadeOut(dot_labels), FadeOut(brace), FadeOut(brace_lab), run_time=0.4)
        self.add(bars, dots)
        self.play(grow.animate.set_value(1.0), Write(coef), run_time=1.6)
        self.play(FadeIn(coef_note))

        series = M("f", "(", "x", ")", "=", r"\frac{2}{\pi}", r"\sum_{n}", "F_L", "(", "k_n",
                   r")\,\sin(", "k_n", "x", r")\,", r"\Delta k", scale=0.75, cmap=C)
        series.move_to(RIGHT * 3.9 + DOWN * 0.55)
        cap3 = caption(r"Sine series $=$ a Riemann sum: bar heights times widths $\Delta k$.")
        self.play(Write(series), FadeOut(cap2, shift=0.2 * UP), FadeIn(cap3, shift=0.2 * UP),
                  run_time=1.4)
        dk_part = series[-1]
        self.play(Indicate(dk_part, color=K_COL, scale_factor=1.3), run_time=1.0)

        self.next_slide(notes="Rewrite the series with Delta k. Now it is literally a Riemann sum.")

        # ------------------------------------------------------------------
        # 4. Let L grow
        # ------------------------------------------------------------------
        cap4 = caption(r"Let the rod grow: $L \to \infty$, so $\Delta k \to 0$.")
        self.play(FadeOut(cap3, shift=0.2 * UP), FadeIn(cap4, shift=0.2 * UP), run_time=0.6)

        logL = ValueTracker(np.log(4.0))
        L.add_updater(lambda m: m.set_value(np.exp(logL.get_value())))
        self.add(L)
        self.play(logL.animate.set_value(np.log(60.0)), run_time=7, rate_func=smooth)
        L.clear_updaters()
        self.wait(0.3)

        self.next_slide(notes="The eigenvalues crowd together until they fill the whole half-line k > 0.")

        # ------------------------------------------------------------------
        # 5. Bars -> area; sum -> integral
        # ------------------------------------------------------------------
        Fs_curve = k_ax.plot(F_s, x_range=[0.001, K_MAX, 0.01], color=K_COL, stroke_width=4)
        area = k_ax.get_area(Fs_curve, x_range=[0, K_MAX], color=K_COL, opacity=0.35)
        area.set_stroke(width=0)
        Fs_lab = MathTex("F_s(k)", color=K_COL).scale(0.7).move_to(k_ax.c2p(1.7, 0.66))

        self.play(Create(Fs_curve), Write(Fs_lab), run_time=1.4)
        frozen = live_bars()
        self.remove(bars)
        self.add(frozen)
        self.play(FadeOut(frozen), FadeIn(area), FadeOut(dots), run_time=1.0)

        integral = M("f", "(", "x", ")", "=", r"\frac{2}{\pi}", r"\int_0^\infty", "F_s", "(", "k",
                     r")\,\sin(", "k", "x", r")\,", r"\dd k", scale=0.75, cmap=C)
        integral.move_to(series)
        cap5 = caption(r"The points $k_n$ fill the half-line. The sum becomes an integral.")
        self.play(
            ReplacementTransform(series, integral),
            FadeOut(cap4, shift=0.2 * UP), FadeIn(cap5, shift=0.2 * UP),
            run_time=1.6,
        )

        forward = M("F_s", "(", "k", ")", "=", r"\int_0^\infty", "f", r"(x)\,\sin(", "k",
                    r"x)\,\dd x", scale=0.75, cmap=C)
        forward.move_to(coef)
        self.play(
            FadeOut(coef_note),
            FadeOut(readout),
            ReplacementTransform(coef, forward),
            run_time=1.4,
        )
        pair = VGroup(forward, integral)
        self.play(pair.animate.arrange(DOWN, buff=0.45).move_to(RIGHT * 3.9 + UP * 0.7),
                  run_time=0.8)
        box = result_box(pair, label="Fourier sine transform")
        self.play(Create(box[0]), FadeIn(box[1]), run_time=1.0)
        note = Tex(r"Nothing new assumed:\\ it is the sine series as $\Delta k \to 0$.",
                   color=MUTED).scale(0.55).next_to(box, DOWN, buff=0.35)
        self.play(FadeIn(note, shift=0.1 * UP))

        self.next_slide(notes="That's the Fourier sine transform pair. It is the sine series in a limit, nothing more.")

        # ------------------------------------------------------------------
        # 6. Why it helps: d^2/dx^2 is multiplication by -k^2
        # ------------------------------------------------------------------
        clear(self, tag)

        eig = M(r"\frac{\dd^2}{\dd x^2}", r"\sin(", "k", "x", ")", "=", "-k^2", r"\sin(", "k",
                "x", ")", scale=1.0, cmap=C)
        eig.to_edge(UP, buff=0.9)
        self.play(Write(eig), run_time=1.2)

        mini = Axes(x_range=[0, 9, 1], y_range=[-2.5, 2.5, 1], x_length=9, y_length=3.2,
                    tips=False, x_axis_config=axis_style,
                    y_axis_config={"stroke_width": 0, "include_ticks": False}).shift(DOWN * 0.4)
        kk = 1.5
        s_curve = mini.plot(lambda x: np.sin(kk * x), x_range=[0, 9, 0.02], color=X_COL, stroke_width=4)
        d_curve = mini.plot(lambda x: -kk**2 * np.sin(kk * x), x_range=[0, 9, 0.02], color=K_COL,
                            stroke_width=4)
        s_lab = MathTex(r"\sin(kx)", color=X_COL).scale(0.7).next_to(mini, RIGHT, buff=0.2).shift(UP * 0.4)
        d_lab = MathTex(r"-k^2\sin(kx)", color=K_COL).scale(0.7).move_to(s_lab, aligned_edge=LEFT)
        self.play(Create(mini), Create(s_curve), FadeIn(s_lab), run_time=1.2)
        self.play(ReplacementTransform(s_curve, d_curve), ReplacementTransform(s_lab, d_lab),
                  run_time=1.6)
        cap6 = caption(r"Differentiating keeps the shape of $\sin(kx)$ and only rescales it by $-k^2$.")
        self.play(FadeIn(cap6, shift=0.2 * UP))

        self.next_slide(notes="This is the reason transforms work: the kernel is an eigenfunction.")

        # ------------------------------------------------------------------
        # 7-9. Solve Problem A: transform, solve, invert
        # ------------------------------------------------------------------
        self.play(FadeOut(mini), FadeOut(d_curve), FadeOut(d_lab), FadeOut(cap6),
                  eig.animate.scale(0.7).to_edge(UP, buff=0.35).to_edge(RIGHT, buff=0.5),
                  run_time=0.9)

        prob = Tex(r"Problem A: $u_t = \kappa u_{xx}$,\; $x>0$,\; $u(0,t) = T_0$,\; $u(x,0)=0$",
                   color=FG).scale(0.75).next_to(eig, DOWN, buff=0.55).set_x(0)
        self.play(FadeIn(prob, shift=0.1 * DOWN), run_time=0.8)

        steps = VGroup(
            Tex("transform", color=MUTED), Tex("solve", color=MUTED), Tex("invert", color=MUTED)
        ).scale(0.6)

        row1 = M("U_t", "=", r"\kappa\big(", "k", r"T_0", "-", "k^2", r"U\big)", r",\qquad",
                 r"U(", "k", r",0) = 0", scale=0.85, cmap=C)
        row2 = M(r"U(", "k", ",", "t", r")", "=", r"\frac{T_0}{k}", r"\Big(1 - \ee^{-\kappa", "k^2",
                 "t", r"}\Big)", scale=0.85, cmap=C)
        row2[6].set_color(FG)
        row3 = M(r"u(", "x", ",", "t", ")", "=", r"T_0\,\operatorname{erfc}\!\left(",
                 r"\frac{x}{2\sqrt{\kappa t}}", r"\right)", scale=0.95, cmap=C)
        rows = VGroup(row1, row2, row3).arrange(DOWN, buff=0.6).next_to(prob, DOWN, buff=0.7)
        rows.shift(RIGHT * 0.9)
        for s_, r_ in zip(steps, rows):
            s_.next_to(rows, LEFT, buff=0.9).set_y(r_.get_y())

        self.play(FadeIn(steps[0]), Write(row1), run_time=1.3)
        cap7 = caption(r"Each $k$ gets its own ODE in $t$. No two values of $k$ talk to each other.")
        self.play(FadeIn(cap7, shift=0.2 * UP))
        self.next_slide(notes="Transform in x. The PDE becomes a separate ODE for each k.")

        self.play(FadeIn(steps[1]), Write(row2), run_time=1.3)
        self.next_slide(notes="Solve it in one line.")

        self.play(FadeIn(steps[2]), Write(row3), FadeOut(cap7), run_time=1.5)
        b3 = result_box(row3, color=HOT, buff=0.22)
        cap8 = caption(r"The inversion is a Gaussian integral with no elementary antiderivative.")
        self.play(Create(b3[0]), FadeIn(cap8, shift=0.2 * UP), run_time=1.0)

        self.next_slide(notes="Inversion gives the complementary error function, the first special function in the report.")

        # ------------------------------------------------------------------
        # 10. Heat creeping into the rod
        # ------------------------------------------------------------------
        clear(self, tag)

        t = ValueTracker(0.001)
        U_X = 8.0
        u_ax = Axes(x_range=[0, U_X, 1], y_range=[0, 1.1, 0.5], x_length=10.5, y_length=3.6,
                    tips=False, x_axis_config=axis_style,
                    y_axis_config={**axis_style, "stroke_opacity": 0.6}).shift(UP * 0.55 + RIGHT * 0.4)
        ux_lab = MathTex("x", color=X_COL).next_to(u_ax.x_axis.get_end(), RIGHT, buff=0.15)
        uy_lab = MathTex(r"u / T_0", color=FG).scale(0.65).next_to(u_ax.y_axis.get_end(), UP, buff=0.15)

        def u(x, tv):
            return erfc(x / (2 * np.sqrt(tv)))

        u_curve = always_redraw(
            lambda: u_ax.plot(lambda x: u(x, t.get_value()), x_range=[0, U_X, 0.02],
                              color=HOT, stroke_width=4)
        )

        rod_y = -2.15
        n_seg = 160
        x0, x1 = u_ax.c2p(0, 0)[0], u_ax.c2p(U_X, 0)[0]
        seg_w = (x1 - x0) / n_seg

        def rod():
            tv = t.get_value()
            g = VGroup()
            for i in range(n_seg):
                xm = (i + 0.5) / n_seg * U_X
                g.add(Rectangle(width=seg_w * 1.02, height=0.42, stroke_width=0,
                                fill_color=heat_color(u(xm, tv)), fill_opacity=1)
                      .move_to([x0 + (i + 0.5) * seg_w, rod_y, 0]))
            return g

        rod_mob = always_redraw(rod)
        rod_frame = Rectangle(width=x1 - x0, height=0.42, stroke_color=MUTED, stroke_width=1.5)
        rod_frame.move_to([(x0 + x1) / 2, rod_y, 0])
        src = Square(0.62, fill_color=heat_color(1.0), fill_opacity=1, stroke_width=0)
        src.next_to(rod_frame, LEFT, buff=0)
        src_lab = MathTex("T_0", color=BG).scale(0.65).move_to(src)
        dots_end = MathTex(r"\cdots", color=MUTED).next_to(rod_frame, RIGHT, buff=0.2)

        marker = always_redraw(lambda: DashedLine(
            u_ax.c2p(2 * np.sqrt(t.get_value()), 0), u_ax.c2p(2 * np.sqrt(t.get_value()), 1.05),
            color=T_COL, stroke_width=2, dash_length=0.08))
        marker_lab = always_redraw(lambda: MathTex(r"2\sqrt{\kappa t}", color=T_COL).scale(0.6)
                                   .next_to(u_ax.c2p(2 * np.sqrt(t.get_value()), 1.05), UP, buff=0.08))

        t_read = VGroup(MathTex(r"\kappa t =", color=FG),
                        DecimalNumber(0.0, num_decimal_places=2, color=T_COL)).arrange(RIGHT, buff=0.15)
        t_read.scale(0.75).to_corner(UR, buff=0.5)
        t_read[1].add_updater(lambda m: m.set_value(t.get_value()))

        self.play(Create(u_ax), FadeIn(ux_lab), FadeIn(uy_lab), FadeIn(rod_frame), live_in(FadeIn, rod_mob),
                  FadeIn(src), FadeIn(src_lab), FadeIn(dots_end), FadeIn(t_read), run_time=1.0)
        self.add(u_curve, marker, marker_lab)
        cap9 = caption(r"Heat creeps in from the hot end. It has reached a distance of order $\sqrt{\kappa t}$.")
        self.play(FadeIn(cap9, shift=0.2 * UP), run_time=0.5)
        self.play(t.animate.set_value(4.0), run_time=7, rate_func=lambda a: a**2)
        self.wait(0.3)

        self.next_slide(notes="Watch the profile spread: the front moves like the square root of time.")

        # ------------------------------------------------------------------
        # 11. Self-similarity: every curve is the same curve
        # ------------------------------------------------------------------
        times = [0.25, 1.0, 4.0]
        cols = [interpolate_color(HOT, K_COL, a) for a in (0.0, 0.5, 1.0)]
        collapse = ValueTracker(0.0)

        def ghost(tv, col):
            def make():
                s = collapse.get_value()
                xs = np.linspace(0, U_X * max(1.0, np.sqrt(tv)), 400)
                disp = (1 - s) * xs + s * xs / np.sqrt(tv)
                keep = disp <= U_X
                pts = [u_ax.c2p(d, u(x, tv)) for d, x in zip(disp[keep], xs[keep])]
                return VMobject(stroke_color=col, stroke_width=4).set_points_smoothly(pts)
            return always_redraw(make)

        ghosts = [ghost(tv, c) for tv, c in zip(times, cols)]
        g_labs = VGroup(*[
            MathTex(rf"\kappa t = {lab}", color=c).scale(0.6)
            for lab, c in zip([r"\tfrac14", "1", "4"], cols)
        ]).arrange(DOWN, aligned_edge=LEFT, buff=0.15).to_corner(UR, buff=0.5).shift(DOWN * 0.9)

        self.play(FadeOut(u_curve), FadeOut(marker), FadeOut(marker_lab), FadeOut(t_read),
                  FadeOut(rod_mob), FadeOut(rod_frame), FadeOut(src), FadeOut(src_lab),
                  FadeOut(dots_end), FadeOut(cap9), run_time=0.8)
        for gm, gl in zip(ghosts, g_labs):
            self.play(Create(gm), FadeIn(gl), run_time=0.7)

        new_xlab = MathTex(r"x / \sqrt{\kappa t}", color=X_COL).scale(0.8)
        new_xlab.next_to(u_ax.x_axis.get_end(), RIGHT, buff=0.15)
        cap10 = caption(r"Rescale $x$ by $\sqrt{\kappa t}$\dots")
        self.play(FadeIn(cap10, shift=0.2 * UP))
        self.next_slide(notes="Three snapshots. Now rescale the horizontal axis by the diffusion length.")

        self.play(collapse.animate.set_value(1.0), ReplacementTransform(ux_lab, new_xlab),
                  run_time=2.5, rate_func=smooth)
        cap11 = caption(r"\dots and every snapshot is the same curve: the rod has no length of its own.")
        self.play(FadeOut(cap10, shift=0.2 * UP), FadeIn(cap11, shift=0.2 * UP))

        self.next_slide(notes="Only one length scale exists: sqrt(kappa t). This foreshadows the Mellin section.")

        # ------------------------------------------------------------------
        # 12. Summary
        # ------------------------------------------------------------------
        clear(self, tag)
        lines = VGroup(
            Tex(r"Spectrum fills in:\quad $\displaystyle\sum_n \cdots \Delta k \;\longrightarrow\; "
                r"\int_0^\infty \cdots \dd k$"),
            Tex(r"Kernel is an eigenfunction:\quad $\partial_{xx} \;\longrightarrow\; -k^2$"),
            Tex(r"Recipe:\quad transform \;$\to$\; solve an ODE \;$\to$\; invert"),
        ).scale(0.8).arrange(DOWN, aligned_edge=LEFT, buff=0.5)
        for ln in lines:
            self.play(FadeIn(ln, shift=0.15 * RIGHT), run_time=0.7)
        box = result_box(lines, color=K_COL, buff=0.45)
        self.play(Create(box[0]), run_time=0.8)
        teaser = Tex(r"Here the inversion was easy: no poles, no branch cuts.\\"
                     r"Next, the Laplace transform, where the complex plane does the work.",
                     color=MUTED).scale(0.6).next_to(box, DOWN, buff=0.5)
        self.play(FadeIn(teaser, shift=0.1 * UP))
        self.next_slide(notes="Summary, then hand over to Laplace.")
        self.play(FadeOut(VGroup(lines, box, teaser, tag)), run_time=0.8)
