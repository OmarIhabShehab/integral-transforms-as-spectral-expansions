"""Check every closed-form result of the report against an independent calculation.

    pip install mpmath numpy scipy
    python verify.py

Each check gets the same number by two routes that share no formula. The first
six are the checks of Section 10 in the report. The last three are extra:
the wedge with absorption (Problem D) against a finite-difference solution, and
the two engineering results of Problem E.
"""

from concurrent.futures import ProcessPoolExecutor
from math import pi
from time import perf_counter

import mpmath as mp


def rod():
    """Result 3.1, T0 erfc(x / 2 sqrt(kt)), against Talbot inversion of its Laplace transform."""
    worst = 0
    for x in (0.25, 0.5, 1.0, 2.0):
        for t in (0.05, 0.2, 1.0, 5.0):
            numeric = mp.invertlaplace(lambda s: mp.exp(-x * mp.sqrt(s)) / s, t, method="talbot")
            worst = max(worst, abs(numeric - mp.erfc(x / (2 * mp.sqrt(t)))))
    return worst


def finite_rod():
    """Result 4.1, the residue series on [0, 1], against Talbot inversion."""
    worst = 0
    for x in (0.25, 0.5, 0.75):
        for t in (0.05, 0.2, 1.0):
            transformed = lambda s: mp.sinh(mp.sqrt(s) * (1 - x)) / mp.sinh(mp.sqrt(s)) / s
            numeric = mp.invertlaplace(transformed, t, method="talbot")
            modes = mp.nsum(lambda n: mp.sin(n * mp.pi * x) / n * mp.exp(-((n * mp.pi) ** 2) * t), [1, 60])
            worst = max(worst, abs(numeric - (1 - x - 2 / mp.pi * modes)))
    return worst


def gaussian_plate():
    """Result 5.2, a Gaussian hot spot, against quadrature of the Hankel inversion integral."""
    worst = 0
    for r in (0.0, 0.5, 1.0, 2.0):
        for t in (0.1, 0.5, 2.0):
            integrand = lambda k: mp.exp(-k * k / 4) / 2 * mp.exp(-k * k * t) * mp.besselj(0, k * r) * k
            numeric = mp.quad(integrand, mp.linspace(0, 24, 13))
            worst = max(worst, abs(numeric - mp.exp(-r * r / (1 + 4 * t)) / (1 + 4 * t)))
    return worst


def wedge():
    """Result 6.1, step data on a 60 degree wedge, against quadrature of the Mellin inversion."""
    alpha, worst = mp.pi / 3, 0
    c = mp.pi / (2 * alpha)
    for r in (0.3, 0.8, 1.5, 3.0):
        for theta in (alpha / 4, alpha / 2, 3 * alpha / 4):
            integrand = lambda w: mp.re(
                mp.power(r, -mp.mpc(c, w)) * mp.sin(mp.mpc(c, w) * (alpha - theta))
                / (mp.mpc(c, w) * mp.sin(mp.mpc(c, w) * alpha))
            )
            numeric = mp.quad(integrand, mp.linspace(0, 120, 41)) / mp.pi
            q = mp.mpf(min(r, 1 / r)) ** (mp.pi / alpha)
            angle = mp.pi * theta / alpha
            total = mp.atan2(q * mp.sin(angle), 1 - q * mp.cos(angle)) / mp.pi
            worst = max(worst, abs(numeric - ((alpha - theta) / alpha - total if r < 1 else total)))
    return worst


def kontorovich_lebedev():
    """Equation (44): transform rho exp(-rho) forward, then back."""
    f = lambda rho: rho * mp.exp(-rho)
    worst = 0
    for tau in (0.5, 1.0, 2.0):
        # rho = exp(x) turns the oscillation near zero into a plain wave
        forward = mp.quad(lambda x: f(mp.exp(x)) * mp.besselk(1j * tau, mp.exp(x)), mp.linspace(-45, 4, 26))
        worst = max(worst, abs(forward - mp.pi * tau / mp.sinh(mp.pi * tau)))
    for rho in (0.5, 1.0, 2.0):
        back = mp.quad(lambda tau: 2 / mp.pi * tau**2 * mp.re(mp.besselk(1j * tau, rho)), mp.linspace(0, 40, 17))
        worst = max(worst, abs(back - f(rho)))
    return worst


def disk_potential(rho, z):
    """Result 9.2 for a = V0 = 1, by quadrature in toroidal coordinates."""
    w = mp.log((mp.mpc(z, rho) / 1j + 1) / (mp.mpc(z, rho) / 1j - 1))  # inverse of z + i rho = i coth(w / 2)
    eta, theta = abs(mp.re(w)), mp.im(w)
    integrand = lambda tau: (
        mp.cosh(tau * theta) / mp.cosh(mp.pi * tau) ** 2 * mp.re(mp.legenp(-0.5 + 1j * tau, 0, mp.cosh(eta), type=3))
    )
    return mp.sqrt(2 * (mp.cosh(eta) - mp.cos(theta))) * mp.quad(integrand, mp.linspace(0, 16, 9))


def disk():
    """Result 9.2 against the classical closed form for a charged disk."""
    worst = 0
    for rho, z in ((0.5, 0.5), (1.5, 0.3), (0.2, 1.5), (2.0, 1.0), (1.0, 0.7)):
        classical = 2 / mp.pi * mp.asin(2 / (mp.hypot(rho + 1, z) + mp.hypot(rho - 1, z)))
        worst = max(worst, abs(disk_potential(rho, z) - classical))
    return worst


def absorbing_wedge():
    """Result 8.1 with u = r exp(-r) on the lower face, against finite differences."""
    import numpy as np
    from scipy.sparse import diags, eye, kron
    from scipy.sparse.linalg import spsolve

    alpha, points = pi / 3, ((0.5, 0.25), (1.0, 0.5), (2.0, 0.25), (3.0, 0.5))
    mp.mp.dps = 15
    series = []
    for r, part in points:
        theta = part * alpha
        integrand = lambda tau: (
            2 / mp.pi * tau**2 * mp.sinh(tau * (alpha - theta)) / mp.sinh(tau * alpha) * mp.re(mp.besselk(1j * tau, r))
        )
        series.append(float(mp.quad(integrand, mp.linspace(1e-9, 25, 11))))

    def grid(m):  # u_ss + u_tt - exp(2s) u = 0 with s = ln r, second order
        s0, s1 = np.log(1e-4), np.log(20.0)
        n = 6 * m
        s, h, k = np.linspace(s0, s1, n + 1), (s1 - s0) / n, alpha / m
        second = lambda size: diags([1, -2, 1], [-1, 0, 1], shape=(size, size))
        matrix = kron(second(n - 1) / h**2 - diags(np.exp(2 * s[1:-1])), eye(m - 1)) + kron(eye(n - 1), second(m - 1) / k**2)
        rhs, face = np.zeros((n - 1, m - 1)), np.exp(s) * np.exp(-np.exp(s))
        rhs[:, 0] -= face[1:-1] / k**2
        u = np.zeros((n + 1, m + 1))
        u[:, 0], u[1:-1, 1:-1] = face, spsolve(matrix.tocsc(), rhs.ravel()).reshape(n - 1, m - 1)
        from scipy.interpolate import RectBivariateSpline

        spline = RectBivariateSpline(s, np.linspace(0, alpha, m + 1), u)
        return np.array([spline(np.log(r), part * alpha)[0, 0] for r, part in points])

    coarse, fine = grid(48), grid(96)
    return float(np.max(np.abs((4 * fine - coarse) / 3 - series)))  # Richardson extrapolation


def capacitance():
    """C = 8 eps0 a, from the far field of Result 9.2: u R / (a V0) must tend to 2 / pi."""
    r1, r2 = 400, 800
    value = lambda r: disk_potential(r * mp.sin(1), r * mp.cos(1)) * r
    return abs((4 * value(r2) - value(r1)) / 3 - 2 / mp.pi)  # the next term falls as 1 / R^2


def contact():
    """R = 1 / (4 sigma a), from the current of Result 9.2 through a half sphere around the contact."""
    from numpy.polynomial.legendre import leggauss

    r, h, current = 4, mp.mpf("0.01"), 0
    for node, weight in zip(*leggauss(12)):
        c = (1 + mp.mpf(node)) / 2  # cosine of the angle from the axis, 0 to 1
        at = lambda k: disk_potential((r + k * h) * mp.sqrt(1 - c * c), (r + k * h) * c)
        slope = (45 * (at(1) - at(-1)) - 9 * (at(2) - at(-2)) + at(3) - at(-3)) / (60 * h)
        current -= slope * 2 * mp.pi * r**2 * weight / 2
    return abs(1 / current - mp.mpf(1) / 4)


CHECKS = (
    ("Semi-infinite rod, Result 3.1", "Laplace inversion", rod),
    ("Finite rod, Result 4.1", "Laplace inversion", finite_rod),
    ("Gaussian on a plate, Result 5.2", "Hankel integral", gaussian_plate),
    ("Wedge, Result 6.1", "Mellin integral", wedge),
    ("Kontorovich-Lebedev pair, eq. (44)", "forward and back", kontorovich_lebedev),
    ("Charged disk, Result 9.2", "classical formula", disk),
    ("Wedge with absorption, Result 8.1", "finite differences", absorbing_wedge),
    ("Capacitance, 8 eps0 a", "far field", capacitance),
    ("Contact resistance, 1 / (4 sigma a)", "current integral", contact),
)
LIMIT = {absorbing_wedge: 1e-5, wedge: 1e-10}


def run(index):
    mp.mp.dps = 20
    start = perf_counter()
    return float(CHECKS[index][2]()), perf_counter() - start


def main():
    failed = 0
    with ProcessPoolExecutor(min(len(CHECKS), 6)) as pool:
        for (name, method, check), (error, seconds) in zip(CHECKS, pool.map(run, range(len(CHECKS)))):
            ok = error < LIMIT.get(check, 1e-12)
            failed += not ok
            print(f"{'ok  ' if ok else 'FAIL'}  {name:<37}{method:<20}largest error {error:.1e}   {seconds:4.1f} s", flush=True)
    raise SystemExit(1 if failed else 0)


if __name__ == "__main__":
    main()
