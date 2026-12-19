"""Scene 2: why an eigenbasis turns derivatives into multiplication.

Storyboard (each bullet is one click):
  0. Title card.
  1. u' = A u: points of the plane flow along curved, coupled paths.
  2. The eigenvectors of A.
  3. Turn the plane to the eigenbasis: each coordinate decays on its own.
  4. The same for u_t = kappa u_xx: sine coefficients decay independently.
  5. The three steps, transform -> solve -> invert, as a loop (loop).
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))

from manim import *  # noqa: E402,F403
from manim_slides import Slide  # noqa: E402

from style import (  # noqa: E402
    live_in,
    ACCENT,
    BG,
    CPLX,
    DIM,
    FG,
    HOT,
    K_COL,
    MUTED,
    PANEL,
    T_COL,
    X_COL,
    M,
    backdrop,
    caption,
    clear,
    flow_tips,
    result_box,
    section_tag,
    title_card,
)

A_MAT = np.array([[-1.25, 0.55], [0.55, -0.7]])
LAM, VEC = np.linalg.eigh(A_MAT)  # ascending: LAM[0] is the fast (more negative) one


def flow(u0, t):
    """exp(A t) u0 via the eigen-decomposition."""
    c = VEC.T @ u0
    return VEC @ (c * np.exp(LAM * t))


class BasisScene(Slide):
    def construct(self):
        card = title_card(self, 2, "Change of basis", "why an eigenbasis turns derivatives into multiplication")
        self.next_slide(notes="Section 2.2: the idea that drives the whole talk, in its simplest form.")
        tag = section_tag(2, "Change of basis")
        self.play(FadeOut(card, shift=0.3 * UP), FadeIn(tag), run_time=0.8)

        # ------------------------------------------------------------------
        # 1. A coupled linear system
        # ------------------------------------------------------------------
        O = LEFT * 2.9 + DOWN * 0.3
        U = 0.95
        plane = NumberPlane(x_range=[-4, 4, 1], y_range=[-3.4, 3.4, 1], x_length=8 * U, y_length=6.8 * U,
                            background_line_style={"stroke_color": DIM, "stroke_width": 1.2, "stroke_opacity": 0.8},
                            axis_config={"stroke_color": MUTED, "stroke_width": 2}).move_to(O)
        u1_l = MathTex("u_1", color=X_COL).scale(0.6).next_to(plane.x_axis.get_end(), DOWN, buff=0.12)
        u2_l = MathTex("u_2", color=X_COL).scale(0.6).next_to(plane.y_axis.get_end(), LEFT, buff=0.12)
        self.play(Create(plane), FadeIn(u1_l), FadeIn(u2_l), run_time=1.0)

        eqs = VGroup(
            M(r"\mathbf u' = A\mathbf u", scale=0.85),
            MathTex(r"u_1' &= -1.25\,u_1 + 0.55\,u_2\\ u_2' &= \phantom{-}0.55\,u_1 - 0.7\,u_2", color=FG).scale(0.7),
        ).arrange(DOWN, buff=0.4, aligned_edge=LEFT).move_to(RIGHT * 4.3 + UP * 1.6)
        coup = Tex(r"coupled: $u_1'$ depends on $u_2$", color=HOT).scale(0.6).next_to(eqs, DOWN, buff=0.35)
        self.play(Write(eqs), run_time=1.4)

        angles = np.linspace(0, TAU, 14, endpoint=False) + 0.1
        starts = [3.1 * np.array([np.cos(a), np.sin(a)]) for a in angles]
        T = ValueTracker(0.0)
        frame = VGroup()  # everything that rotates with the plane later

        def to_pt(v):
            return plane.c2p(v[0], v[1])

        def paths():
            g = VGroup()
            tt = np.linspace(0, max(T.get_value(), 1e-3), 60)
            for s in starts:
                pts = [to_pt(flow(s, t_)) for t_ in tt]
                g.add(VMobject(stroke_color=X_COL, stroke_width=2.2, stroke_opacity=0.7).set_points_smoothly(pts))
            return g

        def heads():
            return VGroup(*[Dot(to_pt(flow(s, T.get_value())), radius=0.06, color=FG) for s in starts])

        trails = always_redraw(paths)
        dots = always_redraw(heads)
        self.add(trails, dots)
        self.play(T.animate.set_value(6.0), FadeIn(coup), run_time=4.0, rate_func=linear)
        cap1 = backdrop(caption(r"Every point drifts in along a curved path: the coordinates are tangled."),
                        opacity=0.9).to_edge(DOWN, buff=0.25)
        self.play(FadeIn(cap1, shift=0.2 * UP))
        self.next_slide(notes="A coupled system. The rate of change of u1 depends on u2 and vice versa.")

        # ------------------------------------------------------------------
        # 2. The eigenvectors
        # ------------------------------------------------------------------
        e_lines = VGroup()
        e_labs = VGroup()
        cols = [HOT, K_COL]
        for i in range(2):
            v = VEC[:, i]
            e_lines.add(Line(to_pt(-3.8 * v), to_pt(3.8 * v), color=cols[i], stroke_width=4))
            lab = MathTex(rf"\mathbf v_{i + 1}", color=cols[i]).scale(0.65)
            lab.next_to(to_pt(3.6 * v), UR if v[1] * v[0] >= 0 else UL, buff=0.08)
            e_labs.add(lab)
        eig = MathTex(r"A\mathbf v_n = \lambda_n \mathbf v_n\\ \lambda_1 = %.2f,\ \ \lambda_2 = %.2f"
                      % (LAM[0], LAM[1]), color=FG).scale(0.65).next_to(coup, DOWN, buff=0.45)
        self.play(FadeOut(cap1), Create(e_lines), FadeIn(e_labs), run_time=1.2)
        self.play(Write(eig), run_time=1.0)
        cap2 = backdrop(caption(r"Two special directions: along them $A$ just stretches."),
                        opacity=0.9).to_edge(DOWN, buff=0.25)
        self.play(FadeIn(cap2, shift=0.2 * UP))
        self.next_slide(notes="The eigenvectors. Along these lines, A only multiplies by lambda.")

        # ------------------------------------------------------------------
        # 3. Rotate into the eigenbasis
        # ------------------------------------------------------------------
        self.remove(trails, dots)
        static_trails = paths()
        static_dots = heads()
        self.add(static_trails, static_dots)
        ang = np.arctan2(VEC[1, 0], VEC[0, 0])
        rot_grp = VGroup(plane, static_trails, static_dots, e_lines)
        self.play(FadeOut(cap2), FadeOut(u1_l), FadeOut(u2_l), FadeOut(e_labs), run_time=0.5)
        self.play(Rotate(rot_grp, angle=-ang, about_point=O), run_time=2.0)
        c1_l = MathTex("c_1", color=HOT).scale(0.65).next_to(O + RIGHT * 3.8 * U, DOWN, buff=0.12)
        c2_l = MathTex("c_2", color=K_COL).scale(0.65).next_to(O + UP * 3.2 * U, LEFT, buff=0.12)
        self.play(FadeIn(c1_l), FadeIn(c2_l), FadeOut(static_trails), FadeOut(static_dots), run_time=0.6)

        # one highlighted point and its coordinates in the eigenbasis
        c0 = np.array([2.9, 2.3])
        T2 = ValueTracker(0.0)

        def c_of(t_):
            return c0 * np.exp(LAM * t_)

        def ept(c):
            return O + U * (RIGHT * c[0] + UP * c[1])

        def probe():
            c = c_of(T2.get_value())
            p = ept(c)
            px, py = ept([c[0], 0]), ept([0, c[1]])
            trail = VMobject(stroke_color=FG, stroke_width=2.5).set_points_smoothly(
                [ept(c_of(s)) for s in np.linspace(0, max(T2.get_value(), 1e-3), 60)])
            return VGroup(
                trail,
                DashedLine(p, px, color=HOT, stroke_width=2, dash_length=0.07),
                DashedLine(p, py, color=K_COL, stroke_width=2, dash_length=0.07),
                Dot(px, color=HOT, radius=0.08), Dot(py, color=K_COL, radius=0.08), Dot(p, color=FG, radius=0.09),
            )

        pr = always_redraw(probe)
        sep = VGroup(
            M(r"c_1' = \lambda_1 c_1", scale=0.75).set_color(HOT),
            M(r"c_2' = \lambda_2 c_2", scale=0.75).set_color(K_COL),
        ).arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        sol = M(r"c_n(t) = c_n(0)\,e^{\lambda_n t}", scale=0.75)
        sep_g = VGroup(sep, sol).arrange(DOWN, buff=0.4, aligned_edge=LEFT).move_to(RIGHT * 4.3 + DOWN * 1.2)
        self.play(FadeOut(coup), FadeOut(eig), run_time=0.4)
        self.add(pr)
        self.play(live_in(FadeIn, pr), Write(sep), run_time=1.2)
        self.play(T2.animate.set_value(4.0), run_time=4.0, rate_func=linear)
        self.play(Write(sol), run_time=1.0)
        cap3 = backdrop(caption(r"In the eigenbasis nothing is mixed: each equation is solved in one line."),
                        opacity=0.9).to_edge(DOWN, buff=0.25)
        self.play(FadeIn(cap3, shift=0.2 * UP))
        self.next_slide(notes="The fast coordinate c1 dies quickly, c2 slowly, each on its own. All the difficulty has moved into the change of basis.")

        # ------------------------------------------------------------------
        # 4. The same for the heat equation
        # ------------------------------------------------------------------
        pr.clear_updaters()
        clear(self, tag)
        head = M(r"u_t = \kappa\,u_{xx}\ \text{on } [0, L]:\qquad", r"\partial_{xx}\sin\frac{n\pi x}{L} = -\Big(\frac{n\pi}{L}\Big)^2\sin\frac{n\pi x}{L}",
                 scale=0.72).to_edge(UP, buff=0.75)
        head[1].set_color(K_COL)
        self.play(Write(head), run_time=1.5)
        N = 40
        n_ = np.arange(1, N + 1)
        cn = 2 / (n_ * PI) * (np.cos(0.15 * n_ * PI) - np.cos(0.4 * n_ * PI))
        tau = ValueTracker(0.0006)  # starts a touch smoothed: no Gibbs ringing on the step
        ax = Axes(x_range=[0, 1, 0.5], y_range=[-0.25, 1.25, 0.5], x_length=5.6, y_length=3.0, tips=False,
                  axis_config={"color": MUTED, "stroke_width": 2, "include_ticks": False}).move_to(LEFT * 3.4 + DOWN * 0.95)
        x_l = MathTex("x", color=X_COL).scale(0.6).next_to(ax.x_axis.get_end(), RIGHT, buff=0.1)
        u_l = Tex(r"$u(x,t)$", color=X_COL).scale(0.6).next_to(ax, UP, buff=0.1)
        xs = np.linspace(0, 1, 400)
        S = np.sin(PI * np.outer(n_, xs))

        def u_curve():
            c = cn * np.exp(-(n_ * PI) ** 2 * tau.get_value())
            y = c @ S
            return VMobject(stroke_color=X_COL, stroke_width=4).set_points_smoothly(
                [ax.c2p(a, b) for a, b in zip(xs, y)])

        uc = always_redraw(u_curve)
        NB = 12
        bx = Axes(x_range=[0, NB + 1, 1], y_range=[-0.5, 0.7, 0.5], x_length=5.6, y_length=3.0, tips=False,
                  axis_config={"color": MUTED, "stroke_width": 2, "include_ticks": False}).move_to(RIGHT * 3.4 + DOWN * 0.95)
        n_l = MathTex("n", color=K_COL).scale(0.6).next_to(bx.x_axis.get_end(), RIGHT, buff=0.1)
        c_l = Tex(r"coefficients $c_n(t)$", color=K_COL).scale(0.6).next_to(bx, UP, buff=0.1)

        def bars():
            c = cn[:NB] * np.exp(-(n_[:NB] * PI) ** 2 * tau.get_value())
            g = VGroup()
            for i, v in enumerate(c):
                base = bx.c2p(i + 1, 0)
                top = bx.c2p(i + 1, v)
                h = top[1] - base[1]
                g.add(Rectangle(width=0.3, height=max(abs(h), 1e-3), stroke_width=0, fill_color=K_COL,
                                fill_opacity=0.85).move_to((base + top) / 2))
            return g

        bs = always_redraw(bars)
        link = Arrow(ax.get_right() + RIGHT * 0.05, bx.get_left() + LEFT * 0.05, buff=0.1, color=DIM, stroke_width=2.5,
                     tip_length=0.15)
        self.play(Create(ax), FadeIn(x_l), FadeIn(u_l), live_in(Create, uc), run_time=1.0)
        self.play(GrowArrow(link), Create(bx), FadeIn(n_l), FadeIn(c_l), live_in(FadeIn, bs, lag_ratio=0.1), run_time=1.2)
        rule = M(r"c_n' = -\kappa\Big(\frac{n\pi}{L}\Big)^2 c_n\quad\text{for each } n", scale=0.72)
        rule.next_to(head, DOWN, buff=0.35)
        self.play(Write(rule), run_time=1.0)
        self.play(tau.animate.set_value(0.04), run_time=4.5, rate_func=rate_functions.ease_out_sine)
        cap4 = caption(r"A derivative compares neighbours. In the eigenbasis it just multiplies.")
        self.play(FadeIn(cap4, shift=0.2 * UP))
        self.next_slide(notes="Separation of variables, seen as a change of basis. High modes die fast, so the profile smooths.")

        # ------------------------------------------------------------------
        # 5. The three steps
        # ------------------------------------------------------------------
        clear(self, tag)
        phys = VGroup(Tex(r"physical space", color=X_COL).scale(0.7), MathTex(r"u(x,t)", color=X_COL).scale(0.8))
        phys.arrange(DOWN, buff=0.25)
        spec = VGroup(Tex(r"spectral space", color=K_COL).scale(0.7),
                      MathTex(r"c_n(t)\ \ \text{or}\ \ U(k,t)", color=K_COL).scale(0.8),
                      Tex(r"2. Solve: the operator\\is now multiplication", color=FG).scale(0.55)).arrange(DOWN, buff=0.22)
        pb = RoundedRectangle(corner_radius=0.2, width=3.6, height=2.5, stroke_color=X_COL, stroke_width=2.5,
                              fill_color=PANEL, fill_opacity=1).move_to(LEFT * 3.6 + DOWN * 0.1)
        sb = pb.copy().set_stroke(K_COL).move_to(RIGHT * 3.6 + DOWN * 0.1)
        phys.move_to(pb)
        spec.move_to(sb)
        loop_path = RoundedRectangle(corner_radius=1.0, width=7.2, height=3.6).move_to(DOWN * 0.1)
        loop_path.set_stroke(DIM, 2.5)
        steps = VGroup(
            Tex(r"1. Transform: coefficients of the data", color=FG).scale(0.6).next_to(loop_path, UP, buff=0.2),
            Tex(r"3. Invert: sum the eigenfunctions back", color=FG).scale(0.6).next_to(loop_path, DOWN, buff=0.2),
        )
        ca = Tex(r"here lives complex analysis", color=CPLX).scale(0.55).next_to(steps[1], DOWN, buff=0.15)
        self.play(FadeIn(pb), FadeIn(phys), FadeIn(sb), FadeIn(spec), run_time=0.8)
        self.add(loop_path)
        self.bring_to_front(pb, sb, phys, spec)
        self.play(Create(loop_path), run_time=0.8)
        for s_ in steps:
            self.play(FadeIn(s_, shift=0.1 * UP), run_time=0.5)
        self.play(FadeIn(ca), run_time=0.5)
        phase = ValueTracker(0.0)
        NT = 6
        # clockwise from the top-left: physical -> spectral along the top
        path = loop_path.copy().reverse_points()
        tips = always_redraw(lambda: flow_tips(path, phase.get_value(), n=NT, color=K_COL, size=0.13))
        self.add(tips)
        self.bring_to_front(pb, sb, phys, spec)
        cap5 = caption(r"A transform is this change of basis when the eigenvalues fill a continuum.")
        self.play(FadeIn(cap5, shift=0.2 * UP), run_time=0.6)
        self.next_slide(loop=True, notes="Every section follows these three steps. The index n becomes a continuous k, and the sum an integral.")
        self.play(phase.animate.set_value(1 / NT), run_time=2.0, rate_func=linear)
        self.next_slide(notes="On to Fourier: what happens when the rod gets long.")
        tips.clear_updaters()
        self.play(FadeOut(Group(*self.mobjects)), run_time=0.8)
