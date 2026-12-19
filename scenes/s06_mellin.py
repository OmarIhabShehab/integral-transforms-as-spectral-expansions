"""Scene 6: the Mellin transform, problems with no length scale.

Storyboard (each bullet is one click):
  0. Title card.
  1. Problem C: a wedge with step data. Zoom into the vertex: same picture.
  2. r = e^x turns dilations into translations: Mellin = Fourier in ln r.
  3. Mellin pair + key property; ODE in theta; U = F sin(s(a-th))/sin(s a).
  4. The s-plane: strip, inversion line, poles at m pi / alpha.
  5. r < a: close left -> series (36).
  6. r > a: close right -> series (37).
  7. The solution on the wedge.
  8. Corners: the pole nearest the strip sets |grad u| ~ r^{pi/alpha - 1}.
  9. Summary.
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
    M,
    backdrop,
    caption,
    clear,
    domain_rgba,
    flow_tips,
    heat_rgba,
    pole_mark,
    result_box,
    section_tag,
    title_card,
)

ALPHA = PI / 3
DC_OPACITY = 0.45

C = {
    "r": X_COL,
    "s": K_COL,
    "-s": K_COL,
    "s^2": K_COL,
    "x": X_COL,
    r"\theta": FG,
    "F": K_COL,
    "f": X_COL,
}


def wedge_u(r, th, alpha=ALPHA, a=1.0):
    """Closed form of (36)-(37): step data u = 1 on 0 < r < a of the lower face."""
    phi = np.pi * th / alpha
    with np.errstate(all="ignore"):
        inside = r < a
        rho = np.where(inside, (r / a) ** (np.pi / alpha), (a / r) ** (np.pi / alpha))
        S = np.arctan2(rho * np.sin(phi), 1 - rho * np.cos(phi))
        return np.where(inside, (alpha - th) / alpha - S / np.pi, S / np.pi)


class MellinScene(Slide):
    def construct(self):
        # ------------------------------------------------------------------
        # 0. Title
        # ------------------------------------------------------------------
        card = title_card(self, 6, "The Mellin transform", "problems with no length scale")
        self.next_slide(notes="Section 6: Mellin. A wedge has no built-in length, so neither Fourier nor Hankel fits.")
        tag = section_tag(6, "Mellin")
        self.play(FadeOut(card, shift=0.3 * UP), FadeIn(tag), run_time=0.8)

        # ------------------------------------------------------------------
        # 1. The wedge; zooming in changes nothing
        # ------------------------------------------------------------------
        V = LEFT * 5.6 + DOWN * 2.6       # vertex
        RD = 6.2                          # display length of the faces
        A_DISP = 2.2                      # display length of the hot segment (r = a)

        def wedge_geom(scale=1.0):
            lower = Line(V, V + RD * RIGHT, color=X_COL, stroke_width=4)
            upper = Line(V, V + RD * np.array([np.cos(ALPHA), np.sin(ALPHA), 0]), color=X_COL, stroke_width=4)
            fill = AnnularSector(inner_radius=0, outer_radius=RD, angle=ALPHA, start_angle=0,
                                 fill_color=DIM, fill_opacity=0.35, stroke_width=0).move_arc_center_to(V)
            hot = Line(V, V + min(A_DISP * scale, RD) * RIGHT, color=HOT, stroke_width=7)
            arcs = VGroup(*[
                DashedVMobject(Arc(radius=rr, start_angle=0, angle=ALPHA, arc_center=V, color=MUTED,
                                   stroke_width=1.5), num_dashes=max(int(rr * 6), 4))
                for rr in A_DISP * scale * 2.0 ** np.arange(-6, 4) if 0.15 < rr < RD
            ])
            return fill, lower, upper, hot, arcs

        zoom = ValueTracker(1.0)
        wedge = always_redraw(lambda: VGroup(*wedge_geom(zoom.get_value())))
        a_lab = always_redraw(lambda: MathTex("a", color=HOT).scale(0.7).next_to(
            V + min(A_DISP * zoom.get_value(), RD) * RIGHT, DOWN, buff=0.15).set_opacity(
            1.0 if A_DISP * zoom.get_value() < RD - 0.2 else 0.0))
        al_arc = Arc(radius=0.7, start_angle=0, angle=ALPHA, arc_center=V, color=FG, stroke_width=2)
        al_lab = MathTex(r"\alpha", color=FG).scale(0.7).move_to(V + 0.95 * np.array([np.cos(ALPHA / 2), np.sin(ALPHA / 2), 0]))
        vtx = Tex("vertex", color=MUTED).scale(0.5).next_to(V, LEFT, buff=0.15)

        eqs = VGroup(
            Tex("Problem C: a potential in a wedge", color=MUTED).scale(0.6),
            M("r", r"^2u_{", "r", "r}", "+", "r", r"\,u_{", "r", "}", r"+u_{\theta\theta} = 0", scale=0.8, cmap=C),
            VGroup(MathTex(r"u = 1", color=HOT), Tex(r" on $0<r<a$ of the lower face, $u=0$ elsewhere",
                                                     color=FG)).arrange(RIGHT, buff=0.15).scale(0.55),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.3).to_corner(UR, buff=0.5).shift(DOWN * 0.5)

        w0 = VGroup(*wedge_geom(1.0))  # static copy to draw in; the live version takes over after
        self.play(Create(w0), FadeIn(vtx), Create(al_arc), FadeIn(al_lab), run_time=1.4)
        self.remove(w0)
        self.add(wedge, a_lab)
        self.bring_to_front(al_arc, al_lab)
        self.play(FadeIn(eqs, shift=0.1 * LEFT), run_time=1.0)
        cap1 = caption(r"Zoom in by any factor $c$, i.e.\ $r \to cr$: the equation does not change.")
        self.play(FadeIn(cap1, shift=0.2 * UP))
        self.next_slide(notes="The only length is a, which comes from the data, not from the equation.")
        self.play(zoom.animate.set_value(4.0), run_time=3.0, rate_func=smooth)
        self.play(zoom.animate.set_value(1.0), run_time=1.5, rate_func=smooth)
        cap2 = caption(r"No built-in length, so no $\sin(kx)$ or $J_0(kr)$: we need eigenfunctions of scaling.")
        self.play(FadeOut(cap1, shift=0.2 * UP), FadeIn(cap2, shift=0.2 * UP))
        self.next_slide(notes="The dashed arcs map onto each other under zooming: the picture is self-similar.")

        # ------------------------------------------------------------------
        # 2. r = e^x: dilations become translations
        # ------------------------------------------------------------------
        clear(self, tag)
        eig = M(r"\Big(", "r", r"\frac{\dd}{\dd ", "r", r"}\Big)\,", "r", r"^{", "-s", "}", "=", "-s", r"\,", "r",
                "^{", "-s", "}", scale=0.9, cmap=C)
        eig.to_edge(UP, buff=0.9)
        self.play(Write(eig), run_time=1.2)

        vals = [1 / 8, 1 / 4, 1 / 2, 1, 2, 4, 8]
        labels = [r"\tfrac18", r"\tfrac14", r"\tfrac12", "1", "2", "4", "8"]
        lin = NumberLine(x_range=[0, 8.4, 1], length=11, include_ticks=False, color=MUTED).shift(UP * 0.4)
        logl = NumberLine(x_range=[-3.3, 3.3, 1], length=11, include_ticks=False, color=MUTED).shift(DOWN * 1.6)
        lin_lab = MathTex("r", color=X_COL).next_to(lin, RIGHT, buff=0.2)
        log_lab = MathTex(r"x = \ln r", color=X_COL).scale(0.8).next_to(logl, RIGHT, buff=0.2)

        def marks(line, fn):
            g = VGroup()
            for v, lab in zip(vals, labels):
                p = line.n2p(fn(v))
                g.add(VGroup(Dot(p, radius=0.07, color=K_COL),
                             MathTex(lab, color=FG).scale(0.55).next_to(p, DOWN, buff=0.18)))
            return g

        m_lin = marks(lin, lambda v: v)
        m_log = marks(logl, np.log2)
        self.play(Create(lin), FadeIn(lin_lab), FadeIn(m_lin), run_time=1.0)
        cap3 = caption(r"Doubling $r$ is a different jump every time on the $r$-axis\dots")
        self.play(FadeIn(cap3, shift=0.2 * UP))
        self.play(Create(logl), FadeIn(log_lab), TransformFromCopy(m_lin, m_log), run_time=1.6)
        cap4 = caption(r"\dots but the same shift on the $\ln r$ axis. Mellin is Fourier in the variable $\ln r$.")
        self.play(FadeOut(cap3, shift=0.2 * UP), FadeIn(cap4, shift=0.2 * UP))
        shift = 11 / 6.6  # one doubling on the log axis
        self.play(m_log.animate.shift(RIGHT * shift), run_time=1.0)
        self.play(m_log.animate.shift(LEFT * shift), run_time=0.7)
        self.next_slide(notes="Substitute r = e^x: r d/dr becomes d/dx, a dilation becomes a translation.")

        # ------------------------------------------------------------------
        # 3. Mellin pair, key property, ODE in theta
        # ------------------------------------------------------------------
        self.play(*[FadeOut(m) for m in (lin, logl, lin_lab, log_lab, m_lin, m_log, cap4)], run_time=0.7)
        pair = VGroup(
            M("F", "(", "s", ")", "=", r"\int_0^\infty", "f", "(", "r", r")\,", "r", "^{", "s", r"-1}\,\dd", "r",
              scale=0.75, cmap=C),
            M("f", "(", "r", ")", "=", r"\frac{1}{2\pi\ii}\int_{c-\ii\infty}^{c+\ii\infty}", "F", "(", "s",
              r")\,", "r", "^{", "-s", r"}\,\dd", "s", scale=0.75, cmap=C),
        ).arrange(RIGHT, buff=0.9).move_to(UP * 0.9)
        box = result_box(pair, label="Mellin transform", buff=0.25)
        self.play(Write(pair), run_time=1.5)
        self.play(Create(box[0]), FadeIn(box[1]), run_time=0.7)
        key = M(r"\mathcal{M}\Big[\Big(", "r", r"\frac{\dd}{\dd ", "r", r"}\Big)^2 f\Big]", "=", "s^2", r"F(", "s",
                ")", scale=0.8, cmap=C).next_to(box, DOWN, buff=0.6)
        self.play(Write(key), run_time=1.0)
        ode = M(r"U_{\theta\theta}", "+", "s^2", "U", "=", "0", r"\quad\Longrightarrow\quad",
                r"U(", "s", r",\theta)", "=", "F", "(", "s", ")", r"\,\frac{\sin(", "s", r"(\alpha-\theta))}{\sin(",
                "s", r"\alpha)}", scale=0.8, cmap=C).next_to(key, DOWN, buff=0.55)
        cap5 = caption(r"$r^2u_{rr} + r u_r = (r\partial_r)^2 u$, so the PDE becomes an ODE in $\theta$ for each $s$.")
        self.play(Write(ode), FadeIn(cap5, shift=0.2 * UP), run_time=1.6)
        self.next_slide(notes="Same mechanism as every section: the operator moves onto the kernel and becomes s squared.")

        # ------------------------------------------------------------------
        # 4. The s-plane: strip, inversion line, poles
        # ------------------------------------------------------------------
        clear(self, tag)
        XMIN, XMAX = -14.0, 14.0
        UNIT = config.frame_width / (XMAX - XMIN)
        YMAX = config.frame_height / UNIT / 2
        plane = NumberPlane(x_range=[XMIN, XMAX, 3], y_range=[-YMAX, YMAX, 3],
                            x_length=config.frame_width, y_length=config.frame_height,
                            background_line_style={"stroke_color": DIM, "stroke_width": 1, "stroke_opacity": 0.5},
                            axis_config={"stroke_color": MUTED, "stroke_width": 2, "include_ticks": False})
        re_lab = MathTex(r"\mathrm{Re}\,s", color=MUTED).scale(0.6).next_to(plane.c2p(XMAX, 0), UL, buff=0.15)
        P = 3.0  # pi / alpha
        CC = 1.5  # inversion abscissa, inside the strip

        W, H = int(448 * RES), int(252 * RES)
        re = XMIN + (np.arange(W) + 0.5) / W * (XMAX - XMIN)
        im = YMAX - (np.arange(H) + 0.5) / H * (2 * YMAX)
        S = re[None, :] + 1j * im[:, None]

        def U_s(r_over_a, th=ALPHA / 2):
            with np.errstate(all="ignore"):
                return (1 / r_over_a) ** S / S * np.sin(S * (ALPHA - th)) / np.sin(S * ALPHA)

        px_in = domain_rgba(U_s(0.5)).astype(float)
        px_out = domain_rgba(U_s(2.0)).astype(float)
        dc_a = ValueTracker(0.0)
        dc_b = ValueTracker(0.0)

        def dc_px():
            rgba = (1 - dc_b.get_value()) * px_in + dc_b.get_value() * px_out
            rgba[..., 3] *= dc_a.get_value() * DC_OPACITY
            return rgba.astype(np.uint8)

        dc = ImageMobject(dc_px())
        dc.set_resampling_algorithm(RESAMPLING_ALGORITHMS["bilinear"])
        dc.height = config.frame_height
        live(dc, lambda: dc_px())
        self.add(dc)
        self.bring_to_back(dc)
        self.play(Create(plane, lag_ratio=0.05), FadeIn(re_lab), run_time=1.2)
        self.bring_to_front(tag)

        strip = Rectangle(width=P * UNIT, height=config.frame_height, fill_color=CPLX, fill_opacity=0.14,
                          stroke_width=0).move_to(plane.c2p(P / 2, 0))
        strip_lab = backdrop(MathTex(r"0<\mathrm{Re}\,s<\pi/\alpha", color=CPLX).scale(0.55), stroke=False, buff=0.08)
        strip_lab.next_to(plane.c2p(P / 2, YMAX), DOWN, buff=0.5)
        line_pts = [plane.c2p(CC, y) for y in np.linspace(-YMAX - 1, YMAX + 1, 200)]
        brom = VMobject(stroke_color=CPLX, stroke_width=4.5).set_points_as_corners(line_pts)
        phase = ValueTracker(0.0)
        tips = always_redraw(lambda: flow_tips(brom, phase.get_value(), n=5))

        pole_s = [m * P for m in range(-4, 5)]
        poles = VGroup(*[pole_mark(plane.c2p(p, 0), size=0.12) for p in pole_s])
        p_labs = VGroup(*[
            MathTex(lab, color=POLE).scale(0.5).next_to(plane.c2p(m * P, 0), DOWN, buff=0.2)
            for m, lab in [(-2, r"-\tfrac{2\pi}{\alpha}"), (-1, r"-\tfrac{\pi}{\alpha}"), (0, "0"),
                           (1, r"\tfrac{\pi}{\alpha}"), (2, r"\tfrac{2\pi}{\alpha}")]
        ])
        integrand = backdrop(M(r"u(", "r", r",\theta) = \frac{1}{2\pi\ii}\int_{c-\ii\infty}^{c+\ii\infty}",
                               r"\frac{1}{", "s", r"}\Big(\frac{a}{", "r", r"}\Big)^{", "s", "}",
                               r"\frac{\sin(", "s", r"(\alpha-\theta))}{\sin(", "s", r"\alpha)}\,\dd", "s",
                               scale=0.62, cmap=C))
        integrand.to_corner(UL, buff=0.35).shift(DOWN * 0.55)

        self.play(FadeIn(strip), FadeIn(strip_lab), dc_a.animate.set_value(1.0), run_time=1.2)
        self.play(Create(brom), FadeIn(integrand), run_time=1.0)
        self.add(tips)
        self.play(LaggedStart(*[FadeIn(p, scale=2) for p in poles], lag_ratio=0.08), FadeIn(p_labs), run_time=1.2)
        cap6 = backdrop(caption(r"Only poles: $s=0$ from $F(s)=a^s/s$, and $s=m\pi/\alpha$ from "
                                r"$\sin(s\alpha)$."), stroke=False)
        self.play(FadeIn(cap6), run_time=0.6)
        self.next_slide(loop=True, notes="The transform converges in the strip; the inversion line sits inside it.")
        self.play(phase.animate.set_value(1 / 5), run_time=1.6, rate_func=linear)
        self.next_slide()

        # ------------------------------------------------------------------
        # 5. r < a: close to the left
        # ------------------------------------------------------------------
        R = ValueTracker(0.5)
        arc_l = always_redraw(lambda: Arc(radius=R.get_value() * UNIT, start_angle=PI / 2, angle=PI,
                                          arc_center=plane.c2p(CC, 0), color=CPLX, stroke_width=4))
        ser_in = M(r"u = \frac{\alpha-\theta}{\alpha}", r"-\frac{1}{\pi}\Big[",
                   r"\Big(\frac{r}{a}\Big)^{\pi/\alpha}\!\sin\frac{\pi\theta}{\alpha}",
                   r"+\frac12\Big(\frac{r}{a}\Big)^{2\pi/\alpha}\!\sin\frac{2\pi\theta}{\alpha}", r"+\cdots\Big]",
                   scale=0.62)
        ser_in_bd = backdrop(VGroup(Tex(r"$r<a$:", color=MUTED).scale(0.6), ser_in).arrange(RIGHT, buff=0.3))
        ser_in_bd.to_edge(DOWN, buff=1.25)
        cap7 = backdrop(caption(r"For $r<a$, $(a/r)^s$ decays to the left: close left and collect those poles."),
                        stroke=False)
        self.play(FadeOut(cap6), FadeIn(cap7), FadeIn(ser_in_bd[0]), FadeIn(ser_in_bd[1][0]), run_time=0.7)
        self.add(arc_l)
        for Rt, idx, pp in [(CC + 1.2, [0], 0.0), (CC + P + 1.2, [1, 2], -P), (CC + 2 * P + 1.2, [3], -2 * P)]:
            self.play(R.animate.set_value(Rt), run_time=1.0, rate_func=smooth)
            self.play(Flash(plane.c2p(pp, 0), color=POLE, line_length=0.18, flash_radius=0.3),
                      *[FadeIn(ser_in[i], shift=0.1 * UP) for i in idx], run_time=0.7)
        self.play(R.animate.set_value(40), FadeIn(ser_in[4]), run_time=1.0)
        self.next_slide(notes="Residue at 0 gives the constant term; residues at minus m pi over alpha give the series.")

        # ------------------------------------------------------------------
        # 6. r > a: close to the right
        # ------------------------------------------------------------------
        self.remove(arc_l)
        R2 = ValueTracker(0.5)
        arc_r = always_redraw(lambda: Arc(radius=R2.get_value() * UNIT, start_angle=-PI / 2, angle=PI,
                                          arc_center=plane.c2p(CC, 0), color=CPLX, stroke_width=4))
        ser_out = M(r"u = \frac{1}{\pi}\Big[", r"\Big(\frac{a}{r}\Big)^{\pi/\alpha}\!\sin\frac{\pi\theta}{\alpha}",
                    r"+\frac12\Big(\frac{a}{r}\Big)^{2\pi/\alpha}\!\sin\frac{2\pi\theta}{\alpha}", r"+\cdots\Big]",
                    scale=0.62)
        ser_out_bd = backdrop(VGroup(Tex(r"$r>a$:", color=MUTED).scale(0.6), ser_out).arrange(RIGHT, buff=0.3))
        ser_out_bd.to_edge(DOWN, buff=1.25)
        cap8 = backdrop(caption(r"For $r>a$ it decays to the right: close right, and only $m\pi/\alpha$ count."),
                        stroke=False)
        self.play(FadeOut(ser_in_bd), FadeOut(cap7), FadeIn(cap8), dc_b.animate.set_value(1.0),
                  FadeIn(ser_out_bd[0]), FadeIn(ser_out_bd[1][0]), run_time=1.0)
        self.add(arc_r)
        for Rt, idx, pp in [(P - CC + 1.2, [0, 1], P), (2 * P - CC + 1.2, [2], 2 * P)]:
            self.play(R2.animate.set_value(Rt), run_time=1.0, rate_func=smooth)
            self.play(Flash(plane.c2p(pp, 0), color=POLE, line_length=0.18, flash_radius=0.3),
                      *[FadeIn(ser_out[i], shift=0.1 * UP) for i in idx], run_time=0.7)
        self.play(R2.animate.set_value(40), FadeIn(ser_out[3]), run_time=1.0)
        self.next_slide(notes="Outside the step, only the poles to the right contribute. Both series sum to arctangents.")

        # ------------------------------------------------------------------
        # 7. The solution on the wedge
        # ------------------------------------------------------------------
        tips.clear_updaters()
        clear(self, tag)
        V2 = LEFT * 5.2 + DOWN * 2.75
        RD2, A2 = 7.0, 2.6
        n = int(520 * RES)
        xs = np.linspace(0, RD2, n)
        ys = np.linspace(0, RD2 * np.sin(ALPHA), int(n * np.sin(ALPHA)))
        X, Y = np.meshgrid(xs, ys[::-1])
        rr, th = np.hypot(X, Y), np.arctan2(Y, X)
        inside = (th <= ALPHA) & (rr <= RD2)
        u = np.where(inside, wedge_u(rr / A2, th), 0.0)
        sol = ImageMobject(heat_rgba(np.clip(u, 0, 1) ** 0.7, alpha=inside.astype(float)))
        sol.set_resampling_algorithm(RESAMPLING_ALGORITHMS["bilinear"])
        sol.width = RD2
        sol.move_to(V2, aligned_edge=DL)
        lower2 = Line(V2, V2 + RD2 * RIGHT, color=X_COL, stroke_width=4)
        upper2 = Line(V2, V2 + RD2 * np.array([np.cos(ALPHA), np.sin(ALPHA), 0]), color=X_COL, stroke_width=4)
        hot2 = Line(V2, V2 + A2 * RIGHT, color=HOT, stroke_width=7)
        closed = backdrop(VGroup(
            Tex(r"Both series sum in closed form:", color=MUTED).scale(0.55),
            MathTex(r"\sum_{m\ge1}\frac{\rho^m}{m}\sin m\varphi = \arctan\frac{\rho\sin\varphi}{1-\rho\cos\varphi}",
                    color=FG).scale(0.65),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.15))
        closed.to_corner(UR, buff=0.5).shift(DOWN * 0.4)
        self.play(FadeIn(sol), Create(lower2), Create(upper2), Create(hot2), run_time=1.4)
        self.play(FadeIn(closed), run_time=0.8)
        cap9 = caption(r"The potential for $\alpha = \pi/3$: $u=1$ on the hot segment, $0$ elsewhere.")
        self.play(FadeIn(cap9, shift=0.2 * UP))
        self.next_slide(notes="The two series match at r = a, where both equal one half minus theta over two alpha.")

        # ------------------------------------------------------------------
        # 8. What the poles say about corners
        # ------------------------------------------------------------------
        clear(self, tag)
        al = ValueTracker(PI / 3)
        V3 = LEFT * 2.9 + DOWN * 0.25
        RD3 = 2.85
        NPX = int(400 * RES)
        g = np.linspace(-RD3, RD3, NPX)
        GX, GY = np.meshgrid(g, -g)
        GR = np.hypot(GX, GY)
        GT = np.mod(np.arctan2(GY, GX), TAU)
        R_REF = 1.4  # display radius where the colour scale is anchored

        def field_px():
            a = al.get_value()
            p = PI / a - 1
            with np.errstate(all="ignore"):
                v = 0.45 * (np.maximum(GR, 1e-3) / R_REF) ** p
            v = np.tanh(v) / np.tanh(1.6)
            mask = ((GT <= a) & (GR <= RD3)).astype(float)
            edge = np.clip((RD3 - GR) / 0.05, 0, 1)
            return heat_rgba(np.clip(v, 0, 1), alpha=mask * edge)

        field = ImageMobject(field_px())
        field.set_resampling_algorithm(RESAMPLING_ALGORITHMS["bilinear"])
        field.width = 2 * RD3
        field.move_to(V3)
        live(field, lambda: field_px())

        def faces():
            a = al.get_value()
            return VGroup(
                Line(V3, V3 + RD3 * RIGHT, color=X_COL, stroke_width=4),
                Line(V3, V3 + RD3 * np.array([np.cos(a), np.sin(a), 0]), color=X_COL, stroke_width=4),
                Arc(radius=0.45, start_angle=0, angle=a, arc_center=V3, color=FG, stroke_width=2),
                Dot(V3, radius=0.05, color=FG),
            )

        face_mob = always_redraw(faces)
        f_title = Tex(r"field strength $|\nabla u|$ near the vertex", color=MUTED).scale(0.5)
        f_title.next_to(V3 + RD3 * UP, UP, buff=0.12)

        expo = VGroup(
            MathTex(r"|\nabla u| \sim r^{\pi/\alpha - 1}", color=FG).scale(0.85),
            VGroup(MathTex(r"\alpha =", color=FG), DecimalNumber(60, num_decimal_places=0, unit=r"^\circ",
                                                                 color=FG)).arrange(RIGHT, buff=0.15).scale(0.75),
            VGroup(MathTex(r"\pi/\alpha - 1 =", color=FG), DecimalNumber(2.0, num_decimal_places=2,
                                                                       include_sign=True)).arrange(RIGHT, buff=0.15)
            .scale(0.75),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.35).move_to(RIGHT * 3.6 + UP * 1.5)
        expo[1][1].add_updater(lambda m: m.set_value(np.degrees(al.get_value())))

        def upd_exp(m):
            v = PI / al.get_value() - 1
            m.set_value(v)
            m.set_color(T_COL if v >= 0 else HOT)

        expo[2][1].add_updater(upd_exp)

        def verdict_tex():
            a = al.get_value()
            if a < PI - 0.03:
                txt, col = r"convex corner: weak field", T_COL
            elif a < PI + 0.03:
                txt, col = r"straight edge: uniform field", MUTED
            else:
                txt, col = r"re-entrant corner: field blows up", HOT
            return Tex(txt, color=col).scale(0.65).next_to(expo, DOWN, buff=0.45).align_to(expo, LEFT)

        verdict = always_redraw(verdict_tex)
        lead = Tex(r"The pole nearest the strip,\\ $s=-\pi/\alpha$, sets\\"
                   r"$u \approx C\,r^{\pi/\alpha}\sin(\pi\theta/\alpha)$ near the vertex.",
                   color=MUTED, tex_environment="flushleft").scale(0.55)
        lead.next_to(expo, DOWN, buff=1.3).align_to(expo, LEFT)

        self.add(field)
        self.play(FadeIn(field), live_in(FadeIn, face_mob), FadeIn(f_title), FadeIn(expo), live_in(FadeIn, verdict),
                  FadeIn(lead), run_time=1.2)
        cap10 = caption(r"Open the wedge past $\pi$ and the field concentrates at the corner.")
        self.play(FadeIn(cap10, shift=0.2 * UP))
        self.next_slide(notes="Lightning rods, sharp electrodes, crack tips: all re-entrant corners.")
        self.play(al.animate.set_value(1.92 * PI), run_time=6.5, rate_func=smooth)
        self.next_slide(notes="At a slit, alpha = 2 pi, the gradient goes like r to the minus one half: the crack-tip singularity.")

        # ------------------------------------------------------------------
        # 9. Summary
        # ------------------------------------------------------------------
        clear(self, tag)
        lines = VGroup(
            Tex(r"Kernel $r^{-s}$ is an eigenfunction of scaling:\quad $(r\partial_r)^2 \;\longrightarrow\; s^2$"),
            Tex(r"Mellin $=$ Fourier in $\ln r$:\quad dilations become translations"),
            Tex(r"Both kinds of spectrum: $\theta$ discrete (poles), $r$ continuous (the transform)"),
        ).scale(0.75).arrange(DOWN, aligned_edge=LEFT, buff=0.5)
        for ln in lines:
            self.play(FadeIn(ln, shift=0.15 * RIGHT), run_time=0.7)
        sbox = result_box(lines, color=K_COL, buff=0.4)
        self.play(Create(sbox[0]), run_time=0.8)
        teaser = Tex(r"Four transforms, one pattern. Next: one formula that produces all of them.",
                     color=MUTED).scale(0.6).next_to(sbox, DOWN, buff=0.5)
        self.play(FadeIn(teaser, shift=0.1 * UP))
        self.next_slide(notes="Each variable gets its own operator. Next: the general picture.")
        self.play(FadeOut(Group(*self.mobjects)), run_time=0.8)
