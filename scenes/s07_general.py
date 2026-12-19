"""Scene 7: the general picture, one formula for every transform.

Storyboard (each bullet is one click):
  0. Title card.
  1. The common reason: <Lf, phi> = <f, L phi> = lambda T[f]. Table 2.
  2. Green's function: phi from the left, psi from the right, glued at xi.
  3. The lambda-plane and the big circle C: f = -(1/2 pi i) closed integral of R f (looping flow).
  4. Bounded interval: C shrinks onto the poles -> eigenfunction series.
  5. Unbounded interval: C shrinks onto a keyhole round the cut -> jump -> transform.
  6. The general expansion formula (42).
  7. Table 3: every transform from the same formula.
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))

from manim import *  # noqa: E402,F403
from manim_slides import Slide  # noqa: E402

from style import (  # noqa: E402
    RES,
    live_in,
    live,
    ACCENT,
    BG,
    CPLX,
    DIM,
    FG,
    HOT,
    K_COL,
    MUTED,
    POLE,
    X_COL,
    M,
    backdrop,
    caption,
    clear,
    domain_rgba,
    flow_tips,
    pole_mark,
    result_box,
    section_tag,
    title_card,
    zigzag,
)

C = {r"\lambda": K_COL, "f": X_COL, r"\varphi": X_COL, r"\psi": ACCENT, "G": HOT, "x": X_COL, r"\xi": X_COL}

# lambda-plane geometry
XMIN, XMAX = -14.0, 42.0
UNIT = config.frame_width / (XMAX - XMIN)
YMAX = config.frame_height / UNIT / 2
CENTER_C = 14.0
R_C = 23.0
POLES = [n * n for n in range(1, 7)]  # lambda_n = n^2 on (0, pi)
X0, XI0, LL = 1.0, 2.0, np.pi          # the point (x, xi) at which G is coloured
N_PTS = 400
DC_OPACITY = 0.6

W, H = int(448 * RES), int(252 * RES)
_re = XMIN + (np.arange(W) + 0.5) / W * (XMAX - XMIN)
_im = YMAX - (np.arange(H) + 0.5) / H * (2 * YMAX)
LAM = _re[None, :] + 1j * _im[:, None]


def G_bounded(lam):
    with np.errstate(all="ignore"):
        q = np.sqrt(lam)
        return np.sin(q * X0) * np.sin(q * (LL - XI0)) / (q * np.sin(q * LL))


def G_half_line(lam):
    """Fourier-sine Green's function, branch Im sqrt(lambda) > 0 (cut on lambda >= 0)."""
    with np.errstate(all="ignore"):
        q = 1j * np.sqrt(-lam)
        return np.sin(q * X0) * np.exp(1j * q * XI0) / q


class GeneralScene(Slide):
    def construct(self):
        # ------------------------------------------------------------------
        # 0. Title
        # ------------------------------------------------------------------
        card = title_card(self, 7, "One formula for every transform", "Green's functions and the residue theorem")
        self.next_slide(notes="Section 7: the general picture. Everything so far comes out of one contour integral.")
        tag = section_tag(7, "The general picture")
        self.play(FadeOut(card, shift=0.3 * UP), FadeIn(tag), run_time=0.8)

        # ------------------------------------------------------------------
        # 1. The common reason
        # ------------------------------------------------------------------
        chain = M(r"\mathcal{T}[L", "f", r"](", r"\lambda", ")", "=", r"\langle L", "f", r",\,", r"\varphi",
                  r"_\lambda\rangle", "=", r"\langle", "f", r",\, L", r"\varphi", r"_\lambda\rangle", "+",
                  r"\text{bdry}", "=", r"\lambda", r"\,\mathcal{T}[", "f", r"](", r"\lambda", ")", "+",
                  r"\text{bdry}", scale=0.8, cmap=C)
        chain.to_edge(UP, buff=0.9)
        self.play(Write(chain), run_time=2.0)
        cap1 = caption(r"Lagrange's identity moves $L$ onto the eigenfunction, where it becomes $\lambda$.")
        self.play(FadeIn(cap1, shift=0.2 * UP))

        rows = [
            ("Section", "Operator", "Kernel", "becomes"),
            (r"3\; Fourier sine", r"$\mathrm{d}^2/\mathrm{d}x^2$", r"$\sin kx$", r"$\times(-k^2)$, plus $kf(0)$"),
            (r"4\; Laplace", r"$\mathrm{d}/\mathrm{d}t$", r"$e^{-st}$", r"$\times s$, minus $f(0)$"),
            (r"5\; Hankel", r"$B_\nu$", r"$J_\nu(kr)$", r"$\times(-k^2)$"),
            (r"6\; Mellin", r"$(r\,\mathrm{d}/\mathrm{d}r)^2$", r"$r^{s-1}$", r"$\times s^2$"),
            (r"8\; Kontorovich--Lebedev", r"$-(\rho\,\mathrm{d}/\mathrm{d}\rho)^2+\rho^2$", r"$K_{i\tau}(\rho)$",
             r"$\times \tau^2$"),
            (r"9\; Mehler--Fock", r"$-\frac{\mathrm{d}}{\mathrm{d}x}(x^2-1)\frac{\mathrm{d}}{\mathrm{d}x}$",
             r"$P_{-\frac12+i\tau}(x)$", r"$\times(\tfrac14+\tau^2)$"),
        ]
        col_x = [-4.6, -1.3, 1.6, 4.4]
        table = VGroup()
        for i, row in enumerate(rows):
            y = 1.55 - 0.62 * i
            cells = VGroup()
            for j, (txt, x) in enumerate(zip(row, col_x)):
                col = MUTED if i == 0 else (K_COL if j == 3 else FG)
                if i >= 5:
                    col = interpolate_color(col, BG, 0.45)
                cells.add(Tex(txt, color=col).scale(0.55).move_to([x, y, 0]))
            table.add(cells)
        rule = Line(LEFT * 6.2, RIGHT * 6.2, color=DIM, stroke_width=2).move_to([0, 1.24, 0])
        self.play(FadeIn(table[0]), Create(rule), run_time=0.6)
        for row in table[1:]:
            self.play(LaggedStart(*[FadeIn(c, shift=0.1 * RIGHT) for c in row], lag_ratio=0.15), run_time=0.55)
        self.next_slide(notes="Every key property in sections 3 to 6 was this one argument. The last two rows are still to come.")

        # ------------------------------------------------------------------
        # 2. The Green's function of L - lambda
        # ------------------------------------------------------------------
        clear(self, tag)
        mu = 1.1
        ax = Axes(x_range=[0, LL, 1], y_range=[0, 1.15, 0.5], x_length=7.6, y_length=3.4, tips=False,
                  x_axis_config={"color": MUTED, "stroke_width": 2, "include_ticks": False},
                  y_axis_config={"stroke_width": 0, "include_ticks": False}).shift(DOWN * 0.6 + LEFT * 2.2)
        a_lab = MathTex("a", color=FG).scale(0.7).next_to(ax.c2p(0, 0), DOWN, buff=0.15)
        b_lab = MathTex("b", color=FG).scale(0.7).next_to(ax.c2p(LL, 0), DOWN, buff=0.15)
        norm = np.sinh(mu * LL)
        phi = lambda x: np.sinh(mu * x) / norm  # noqa: E731
        psi = lambda x: np.sinh(mu * (LL - x)) / norm  # noqa: E731
        phi_c = ax.plot(phi, x_range=[0, LL, 0.01], color=X_COL, stroke_width=3.5)
        psi_c = ax.plot(psi, x_range=[0, LL, 0.01], color=ACCENT, stroke_width=3.5)
        phi_l = MathTex(r"\varphi", r"\text{: satisfies the condition at } a", color=X_COL).scale(0.6)
        psi_l = MathTex(r"\psi", r"\text{: satisfies the condition at } b", color=ACCENT).scale(0.6)
        VGroup(phi_l, psi_l).arrange(DOWN, aligned_edge=LEFT, buff=0.2).to_corner(UL, buff=0.4).shift(DOWN * 0.6)

        self.play(Create(ax), FadeIn(a_lab), FadeIn(b_lab), run_time=0.8)
        self.play(Create(phi_c), FadeIn(phi_l), run_time=1.0)
        self.play(Create(psi_c), FadeIn(psi_l), run_time=1.0)

        xi = ValueTracker(1.1)
        def G_curve():
            xv = xi.get_value()
            sc = 0.9 / (phi(xv) * psi(xv))  # normalised so the kink always peaks at 0.9
            return ax.plot(lambda x: sc * phi(min(x, xv)) * psi(max(x, xv)), x_range=[0, LL, 0.005],
                           color=HOT, stroke_width=5)

        g_c = always_redraw(G_curve)
        xi_mark = always_redraw(lambda: VGroup(
            DashedLine(ax.c2p(xi.get_value(), 0), ax.c2p(xi.get_value(), 1.08), color=MUTED, stroke_width=1.5),
            MathTex(r"\xi", color=X_COL).scale(0.7).next_to(ax.c2p(xi.get_value(), 0), DOWN, buff=0.15)))
        g_def = M("G", r"(x,\xi;", r"\lambda", ")", "=", r"-\frac{", r"\varphi", r"(x_<)\,", r"\psi",
                  r"(x_>)}{pW(", r"\lambda", ")}", scale=0.8, cmap=C)
        g_def.to_corner(UR, buff=0.5).shift(DOWN * 0.5)
        cap2 = caption(r"Glue them at $\xi$: $\varphi$ to the left, $\psi$ to the right. That solves "
                       r"$(L-\lambda)u = f$.")
        self.play(phi_c.animate.set_stroke(opacity=0.3), psi_c.animate.set_stroke(opacity=0.3),
                  live_in(Create, g_c), live_in(FadeIn, xi_mark), Write(g_def), FadeIn(cap2, shift=0.2 * UP), run_time=1.4)
        self.play(xi.animate.set_value(2.3), run_time=2.0, rate_func=smooth)
        self.play(xi.animate.set_value(1.5), run_time=1.2, rate_func=smooth)
        eig_note = Tex(r"$pW(\lambda) = 0$ exactly when $\varphi$ and $\psi$\\"
                       r"are the same function: $\lambda$ is an\\eigenvalue, and $G$ has a pole.",
                       color=MUTED).scale(0.55)
        eig_note.next_to(g_def, DOWN, buff=0.4).to_edge(RIGHT, buff=0.5)
        self.play(FadeIn(eig_note, shift=0.1 * DOWN), run_time=0.8)
        self.next_slide(notes="phi satisfies the condition at a, psi the one at b. pW is constant by the Wronskian identity.")

        # ------------------------------------------------------------------
        # 3. The lambda-plane and the big circle
        # ------------------------------------------------------------------
        clear(self, tag)
        plane = NumberPlane(x_range=[XMIN, XMAX, 10], y_range=[-YMAX, YMAX, 10],
                            x_length=config.frame_width, y_length=config.frame_height,
                            background_line_style={"stroke_color": DIM, "stroke_width": 1, "stroke_opacity": 0.5},
                            axis_config={"stroke_color": MUTED, "stroke_width": 2, "include_ticks": False})
        re_lab = MathTex(r"\mathrm{Re}\,\lambda", color=MUTED).scale(0.6).next_to(plane.c2p(XMAX, 0), UL, buff=0.15)
        im_lab = MathTex(r"\mathrm{Im}\,\lambda", color=MUTED).scale(0.6).next_to(plane.c2p(0, YMAX), DR, buff=0.15)

        px_b = domain_rgba(G_bounded(LAM)).astype(float)
        px_h = domain_rgba(G_half_line(LAM)).astype(float)
        dc_a, dc_b = ValueTracker(0.0), ValueTracker(0.0)

        def dc_px():
            rgba = (1 - dc_b.get_value()) * px_b + dc_b.get_value() * px_h
            rgba[..., 3] *= dc_a.get_value() * DC_OPACITY
            return rgba.astype(np.uint8)

        dc = ImageMobject(dc_px())
        dc.set_resampling_algorithm(RESAMPLING_ALGORITHMS["bilinear"])
        dc.height = config.frame_height
        live(dc, lambda: dc_px())
        self.add(dc)
        self.bring_to_back(dc)
        self.play(Create(plane, lag_ratio=0.05), FadeIn(re_lab), FadeIn(im_lab), run_time=1.2)
        self.bring_to_front(tag)

        def circle_pts(r=R_C, cx=CENTER_C, start=0.0):
            angs = start + np.linspace(0, TAU, N_PTS)
            return [plane.c2p(cx + r * np.cos(a), r * np.sin(a)) for a in angs]

        contour = VMobject(stroke_color=CPLX, stroke_width=4.5).set_points_as_corners(circle_pts())
        c_lab = MathTex("C", color=CPLX).scale(0.8).move_to(plane.c2p(CENTER_C + 0.72 * R_C, 0.72 * R_C))
        phase = ValueTracker(0.0)
        N_TIPS = 7
        tips = always_redraw(lambda: flow_tips(contour, phase.get_value(), n=N_TIPS))
        res = backdrop(M("f", "=", r"-\frac{1}{2\pi\ii}\oint_C", "R", "(", r"\lambda", ")", "f", r"\,\dd",
                         r"\lambda", r",\qquad", "R", "(", r"\lambda", r")=(L-", r"\lambda", r")^{-1}",
                         scale=0.65, cmap=C))
        res.to_corner(UL, buff=0.35).shift(DOWN * 0.55)
        self.play(Create(contour), FadeIn(c_lab), FadeIn(res), run_time=1.3)
        self.add(tips)
        cap3 = backdrop(caption(r"Far from the axis $R(\lambda)f \approx -f/\lambda$, so a large circle "
                                r"gives back $f$."), stroke=False)
        self.play(FadeIn(cap3), run_time=0.6)
        self.next_slide(loop=True, notes="R is analytic off the real axis, so Cauchy lets us shrink C onto the spectrum.")
        self.play(phase.animate.set_value(1 / N_TIPS), run_time=2.0, rate_func=linear)
        self.next_slide()

        # ------------------------------------------------------------------
        # 4. Case 1: bounded interval -> poles -> series
        # ------------------------------------------------------------------
        b_tag = backdrop(Tex(r"bounded interval", color=POLE).scale(0.6), stroke=False, buff=0.1)
        b_tag.next_to(res, DOWN, buff=0.2, aligned_edge=LEFT)
        marks = VGroup(*[pole_mark(plane.c2p(p, 0), size=0.12) for p in POLES])
        m_labs = VGroup(*[MathTex(rf"\lambda_{n}", color=POLE).scale(0.5).next_to(plane.c2p(p, 0), DOWN,
                                                                                buff=0.25)
                          for n, p in enumerate(POLES, 1)])
        self.play(dc_a.animate.set_value(1.0), FadeIn(b_tag), FadeIn(marks), FadeIn(m_labs), run_time=1.3)

        # circle -> stadium around the poles -> pinched into small circles
        X_L, X_R, HH, EPS = POLES[0] - 2.2, POLES[-1] + 2.2, 2.8, 1.5

        def bounded_pts(mu_):
            n = N_PTS // 2
            xs = np.linspace(X_R, X_L, n)
            half = (X_R - X_L) / 2
            mid = (X_R + X_L) / 2
            u = np.clip((xs - mid) / half, -1, 1)
            stad = HH * np.sqrt(np.clip(1 - np.maximum(np.abs(u) * half - (half - HH), 0) ** 2 / HH**2, 0, 1))
            disc = np.max([np.sqrt(np.clip(EPS**2 - (xs - p) ** 2, 0, None)) for p in POLES], axis=0)
            y = (1 - mu_) * stad + mu_ * disc
            up = [plane.c2p(x, v) for x, v in zip(xs, y)]
            lo = [plane.c2p(x, -v) for x, v in zip(xs[::-1], y[::-1])]
            return up + lo

        stadium = VMobject().set_points_as_corners(bounded_pts(0.0))
        tips.clear_updaters()
        self.play(FadeOut(tips), contour.animate.become(
            VMobject(stroke_color=CPLX, stroke_width=4.5).set_points_as_corners(bounded_pts(0.0))),
            FadeOut(c_lab), FadeOut(cap3), run_time=2.0, rate_func=smooth)
        del stadium
        pinch = ValueTracker(0.0)
        contour.add_updater(lambda m: m.set_points_as_corners(bounded_pts(pinch.get_value())))
        self.play(pinch.animate.set_value(1.0), run_time=1.6, rate_func=smooth)
        contour.clear_updaters()
        small = VGroup(*[Circle(radius=EPS * UNIT, color=CPLX, stroke_width=4.5).move_to(plane.c2p(p, 0))
                         for p in POLES])
        self.remove(contour)
        self.add(small)
        series = backdrop(VGroup(
            M("f", "(x)", "=", r"\sum_n", r"\frac{\langle", "f", r",\,", r"\varphi", r"_n\rangle}{\|", r"\varphi",
              r"_n\|^2}\,", r"\varphi", r"_n(x)", scale=0.75, cmap=C),
            Tex(r"the eigenfunction expansion, derived without assuming completeness", color=MUTED).scale(0.5),
        ).arrange(DOWN, buff=0.15))
        series.to_edge(DOWN, buff=0.35)
        self.play(FadeIn(series, shift=0.1 * UP), *[Indicate(c, color=POLE, scale_factor=1.3) for c in small],
                  run_time=1.2)
        self.next_slide(notes="On a bounded interval G has only poles at the eigenvalues; the residues are the eigenfunction terms.")

        # ------------------------------------------------------------------
        # 5. Case 2: unbounded interval -> cut -> jump
        # ------------------------------------------------------------------
        h_tag = backdrop(Tex(r"unbounded interval", color=HOT).scale(0.6), stroke=False, buff=0.1)
        h_tag.move_to(b_tag, aligned_edge=LEFT)
        cut = zigzag(plane.c2p(0, 0), plane.c2p(XMAX + 1, 0), color=HOT, stroke_width=3.5)
        self.play(FadeOut(small), FadeOut(marks), FadeOut(m_labs), FadeOut(series), FadeOut(b_tag), FadeOut(re_lab),
                  FadeIn(h_tag), dc_b.animate.set_value(1.0), Create(cut), run_time=1.6)

        contour = VMobject(stroke_color=CPLX, stroke_width=4.5).set_points_as_corners(circle_pts())
        tips = always_redraw(lambda: flow_tips(contour, phase.get_value(), n=N_TIPS))
        self.play(Create(contour), run_time=1.0)
        self.add(tips)

        DEL, EPS2 = 0.9, 2.0
        n_out, n_lip, n_in = 200, 70, 60

        def keyhole_pts(Rc):
            th = np.arcsin(DEL / Rc)
            x_out = CENTER_C + np.sqrt(Rc**2 - DEL**2)
            # angle on the outer circle measured from its centre, so start just above the cut
            th_c = np.arcsin(DEL / Rc)
            outer = [plane.c2p(CENTER_C + Rc * np.cos(a), Rc * np.sin(a))
                     for a in np.linspace(th_c, TAU - th_c, n_out)]
            x_in = np.sqrt(EPS2**2 - DEL**2)
            lower = [plane.c2p(x, -DEL) for x in np.linspace(x_out, x_in, n_lip)]
            t0 = np.arcsin(DEL / EPS2)
            inner = [plane.c2p(EPS2 * np.cos(a), EPS2 * np.sin(a))
                     for a in np.linspace(TAU - t0, t0, n_in)]
            upper = [plane.c2p(x, DEL) for x in np.linspace(x_in, x_out, n_lip)]
            del th
            return outer + lower + inner + upper

        def circle_like_keyhole(Rc):
            th_c = np.arcsin(DEL / Rc)
            outer = [plane.c2p(CENTER_C + Rc * np.cos(a), Rc * np.sin(a))
                     for a in np.linspace(th_c, TAU - th_c, n_out)]
            rest = [plane.c2p(CENTER_C + Rc * np.cos(a), Rc * np.sin(a))
                    for a in np.linspace(-th_c, th_c, 2 * n_lip + n_in)]
            return outer + rest

        self.remove(tips)
        contour.set_points_as_corners(circle_like_keyhole(R_C))
        self.add(tips)
        cap4 = backdrop(caption(r"Now $\psi$ involves $\sqrt{\lambda}$: a branch cut. $C$ can only shrink onto "
                                r"its two lips."), stroke=False)
        self.play(FadeIn(cap4), run_time=0.5)
        self.play(contour.animate.set_points_as_corners(keyhole_pts(R_C)), run_time=2.2, rate_func=smooth)
        Rt = ValueTracker(R_C)
        contour.add_updater(lambda m: m.set_points_as_corners(keyhole_pts(Rt.get_value())))
        self.play(Rt.animate.set_value(140.0), run_time=2.0, rate_func=rate_functions.ease_in_quad)
        contour.clear_updaters()
        up_l = backdrop(MathTex(r"\lambda + \ii 0", color=FG).scale(0.55), stroke=False, buff=0.06)
        up_l.next_to(plane.c2p(24, DEL), UP, buff=0.12)
        lo_l = backdrop(MathTex(r"\lambda - \ii 0", color=FG).scale(0.55), stroke=False, buff=0.06)
        lo_l.next_to(plane.c2p(24, -DEL), DOWN, buff=0.12)
        self.play(FadeIn(up_l), FadeIn(lo_l), run_time=0.6)
        self.next_slide(loop=True, notes="Only the jump of G across the cut survives: G(lambda + i0) minus G(lambda - i0).")
        phase.set_value(0.0)
        self.play(phase.animate.set_value(1 / N_TIPS), run_time=2.4, rate_func=linear)
        self.next_slide()

        # ------------------------------------------------------------------
        # 6. The general expansion formula
        # ------------------------------------------------------------------
        tips.clear_updaters()
        clear(self, tag)
        gen = VGroup(
            M("f", "(x)", "=", r"\frac{1}{2\pi\ii}\int_{\text{spectrum}}\int_a^b\Big[", "G", r"(x,\xi;",
              r"\lambda", r"+\ii0)-", "G", r"(x,\xi;", r"\lambda", r"-\ii0)\Big]\,", "f", r"(\xi)\,w(\xi)\,\dd\xi\,\dd",
              r"\lambda", scale=0.75, cmap=C),
            M(r"+\sum_{\text{poles}}", r"(\text{eigenfunction terms})", scale=0.75),
        ).arrange(DOWN, aligned_edge=RIGHT, buff=0.3).move_to(UP * 0.9)
        gbox = result_box(gen, label="The general expansion formula", buff=0.35)
        self.play(Write(gen), run_time=2.4)
        self.play(Create(gbox[0]), FadeIn(gbox[1]), run_time=0.9)
        two = VGroup(
            Tex(r"Poles of $G$ $\;\to\;$ discrete eigenvalues $\;\to\;$ a series", color=POLE),
            Tex(r"Jump of $G$ across a cut $\;\to\;$ continuous spectrum $\;\to\;$ a transform", color=HOT),
        ).scale(0.7).arrange(DOWN, aligned_edge=LEFT, buff=0.3).next_to(gbox, DOWN, buff=0.7)
        for t_ in two:
            self.play(FadeIn(t_, shift=0.1 * RIGHT), run_time=0.7)
        self.next_slide(notes="This is the whole report in one line.")

        # ------------------------------------------------------------------
        # 7. Table 3: every transform from the same formula
        # ------------------------------------------------------------------
        clear(self, tag)
        hdr = ("Transform", r"$\varphi$", r"$\psi$", r"$pW$", r"$G_+-G_-$")
        data = [
            ("Fourier sine", r"$\frac{\sin(\sqrt\lambda x)}{\sqrt\lambda}$", r"$e^{i\sqrt\lambda x}$", "$-1$",
             r"$\frac{2i}{k}\sin kx\,\sin k\xi$"),
            ("Fourier", r"$e^{-i\sqrt\lambda x}$", r"$e^{i\sqrt\lambda x}$", r"$2i\sqrt\lambda$",
             r"$\frac{i}{k}\cos k(x-\xi)$"),
            ("Hankel", r"$J_\nu(\sqrt\lambda r)$", r"$H^{(1)}_\nu(\sqrt\lambda r)$", r"$\frac{2i}{\pi}$",
             r"$i\pi\,J_\nu(kr)J_\nu(kr')$"),
            ("Mellin", r"$r^{-i\sqrt\lambda}$", r"$r^{i\sqrt\lambda}$", r"$2i\sqrt\lambda$",
             r"$\frac{i}{\tau}\cos(\tau\ln\frac{r}{r'})$"),
            ("Kontorovich--Lebedev", r"$I_{-i\sqrt\lambda}(\rho)$", r"$K_{-i\sqrt\lambda}(\rho)$", "$-1$",
             r"$\frac{2i}{\pi}\sinh(\pi\tau)K_{i\tau}K_{i\tau}$"),
            ("Mehler--Fock", r"$P_\nu(x)$", r"$Q_\nu(x)$", "$-1$", r"$i\pi\tanh(\pi\tau)P\,P$"),
        ]
        cx = [-5.3, -2.6, -0.5, 1.3, 3.7]
        tab = VGroup()
        head = VGroup(*[Tex(h, color=MUTED).scale(0.6).move_to([x, 2.4, 0]) for h, x in zip(hdr, cx)])
        rule2 = Line(LEFT * 6.6, RIGHT * 6.6, color=DIM, stroke_width=2).move_to([0, 2.05, 0])
        for i, row in enumerate(data):
            y = 1.45 - 0.78 * i
            cols = [FG, X_COL, ACCENT, FG, HOT]
            r_ = VGroup(*[Tex(t_, color=c_).scale(0.55).move_to([x, y, 0]) for t_, x, c_ in zip(row, cx, cols)])
            tab.add(r_)
        self.play(FadeIn(head), Create(rule2), run_time=0.6)
        for r_ in tab[:4]:
            self.play(LaggedStart(*[FadeIn(c, shift=0.1 * RIGHT) for c in r_], lag_ratio=0.12), run_time=0.7)
        cap5 = caption(r"The four transforms of Sections 3--6, each read off the same formula.")
        self.play(FadeIn(cap5, shift=0.2 * UP))
        self.next_slide(notes="Same five steps each time: ODE, phi and psi, pW, jump, insert.")
        new_rows = VGroup(*tab[4:])
        brace = Brace(new_rows, RIGHT, color=K_COL)
        brace_t = Tex(r"new", color=K_COL).scale(0.6).next_to(brace, RIGHT, buff=0.1)
        cap6 = caption(r"\dots and a recipe that builds transforms no textbook table gave us.")
        self.play(FadeIn(new_rows, lag_ratio=0.1), GrowFromCenter(brace), FadeIn(brace_t),
                  FadeOut(cap5, shift=0.2 * UP), FadeIn(cap6, shift=0.2 * UP), run_time=1.2)
        self.next_slide(notes="Next: the payoff. We build the Kontorovich-Lebedev transform from scratch.")
        self.play(FadeOut(Group(*self.mobjects)), run_time=0.8)
