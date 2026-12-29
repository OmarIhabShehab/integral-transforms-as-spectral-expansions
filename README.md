# Integral Transforms as Spectral Expansions

The Fourier, Laplace, Hankel and Mellin transforms are usually taught as separate tools, each with its own table. This project derives them from one idea: a transform is an eigenfunction series whose eigenvalues have crowded into a continuum. The same formula then builds two less common transforms, and one of them gives the capacitance of a charged disk.

<p align="center"><a href="https://omarihabshehab.github.io/integral-transforms-as-spectral-expansions/#4"><img src="docs/poles.gif" width="840" alt="Animation of the complex s-plane, coloured by phase. As the rod gets longer, the poles of the solution crowd along the negative axis and merge into a branch cut, and the integration contour wraps around it."></a></p>

<p align="center"><sub>The Laplace transform of the temperature in a rod of length L. Each pole is one term of the series. As L grows they merge into a branch cut, and the series becomes an integral.</sub></p>

**[Watch the talk](https://omarihabshehab.github.io/integral-transforms-as-spectral-expansions/)** &nbsp;·&nbsp; **[Move the poles yourself](https://omarihabshehab.github.io/integral-transforms-as-spectral-expansions/#rod)** &nbsp;·&nbsp; **[Report, 42 pages](Integral%20Transforms%20as%20Spectral%20Expansions.pdf)**

## One formula

Take a Sturm–Liouville operator $L$ with weight $w$, and let $G$ be the Green's function of $L - \lambda$. Then, for any suitable $f$,

```math
\begin{aligned}
f(x) = {} & \frac{1}{2\pi i}\int_{\text{spectrum}}\int_a^b \big[G(x,\xi;\lambda+i0) - G(x,\xi;\lambda-i0)\big]\,f(\xi)\,w(\xi)\,d\xi\,d\lambda
\\ & + \sum_{\text{poles}} (\text{eigenfunction terms}).
\end{aligned}
```

A bounded domain leaves only poles, and this is the usual series. An unbounded or singular one leaves a branch cut, and the jump of $G$ across it is the transform. The geometry of a problem picks the operator, and the operator picks the transform:

| Geometry | Transform | Problem solved with it | In the talk |
|---|---|---|---|
| A line or a half-line | Fourier | Heat entering a semi-infinite rod | [Part 3](https://omarihabshehab.github.io/integral-transforms-as-spectral-expansions/#3) |
| An initial instant | Laplace | The same rod, solved by a contour integral | [Part 4](https://omarihabshehab.github.io/integral-transforms-as-spectral-expansions/#4) |
| Radial symmetry | Hankel | A hot spot spreading on a plate | [Part 5](https://omarihabshehab.github.io/integral-transforms-as-spectral-expansions/#5) |
| No length scale | Mellin | The potential in a wedge | [Part 6](https://omarihabshehab.github.io/integral-transforms-as-spectral-expansions/#6) |
| A wedge with absorption | Kontorovich–Lebedev | Steady diffusion that none of the four can solve | [Part 8](https://omarihabshehab.github.io/integral-transforms-as-spectral-expansions/#8) |
| A disk, in toroidal coordinates | Mehler–Fock | The potential of a charged disk | [Part 9](https://omarihabshehab.github.io/integral-transforms-as-spectral-expansions/#9) |

Laplace is the odd one out. It does not come from a spatial operator; it is the tool that shows where the spectrum of one lies.

## What the charged disk gives

<p align="center"><img src="docs/disk.jpg" width="840" alt="Potential around a charged disk seen from the side, brightest at the disk, with white equipotentials and field lines that crowd at the rim."></p>

- **Capacitance: C = 8ε₀a.** A disk of radius 5 cm holds 3.5 pF, which is 64% of a sphere with the same radius.
- **Contact resistance: R = 1/(4σa).** Current squeezing into a copper spot of radius 20 µm meets 0.21 mΩ on each side, even if the metal is perfectly clean.

## Checks

`verify.py` calculates each result again by a method that does not use the formula being tested. The first six are the checks in the report, written again from scratch. The last three are new here.

| Result | Compared with | Largest error |
|---|---|---|
| Semi-infinite rod (Result 3.1) | Numerical inversion of its Laplace transform | 3.5 × 10⁻²² |
| Finite rod (Result 4.1) | Numerical inversion of its Laplace transform | 5.5 × 10⁻²² |
| Hot spot on a plate (Result 5.2) | Direct integration of the Hankel integral | 5.7 × 10⁻¹⁷ |
| Wedge (Result 6.1) | Direct integration of the Mellin integral | 2.9 × 10⁻¹⁶ |
| Kontorovich–Lebedev pair (equation 44) | Forward transform, then back | 3.7 × 10⁻²⁰ |
| Charged disk (Result 9.2) | The classical closed form | 1.0 × 10⁻¹⁸ |
| Wedge with absorption (Result 8.1) | A finite-difference solution of the equation | 2.5 × 10⁻⁹ |
| Capacitance of the disk | The far field of Result 9.2 | 4.3 × 10⁻¹³ |
| Contact resistance | The current through a half sphere around the contact | 2.2 × 10⁻¹⁵ |

The finite-difference error is the error of the grid. The others depend on where each integral was cut off and on the 20 digits used. Table 5 of the report calls the hot spot Result 5.1, but it is Result 5.2.

```bash
pip install mpmath numpy scipy
python verify.py        # about 20 seconds
```

## Build the talk

The talk is made with [Manim Community](https://www.manim.community/) and [manim-slides](https://manim-slides.eertmans.be/). You need [uv](https://docs.astral.sh/uv/), a LaTeX distribution with `dvisvgm`, `ffmpeg`, `cairo` and `pango`.

```bash
uv sync                    # create .venv with manim and manim-slides
./build.sh                 # quick preview, 480p15, to dist/preview.html
./build.sh final           # 1080p60, to dist/talk.html and dist/talk.pptx
./build.sh 4k              # 2160p60, slow
./build.sh final s03       # render only the scenes whose file name contains "s03"
```

To open the website on your own machine, open `site/index.html` in a browser. The videos there are the rendered talk at 1080p. The 4K files are in [Youssef Mohamed's release](https://github.com/YoussefMohamedIbrahim/integral-transforms-as-spectral-expansions/releases/latest).

To add a scene, copy `scenes/s03_fourier.py`, take the colours from `scenes/style.py`, call `self.next_slide(notes="...")` after every idea, and add the class to `SCENES` in `build.sh`.

## Files

| Path | Contents |
|---|---|
| `Integral Transforms as Spectral Expansions.pdf` | The report, with every derivation and proof |
| `verify.py` | The nine checks above |
| `scenes/` | The talk, one file for each part, with the shared style |
| `scenes/wedge_fd.py` | The finite-difference solver behind the wedge pictures |
| `scenes/portraits.py` | The closing slide, where a different transform draws each of us |
| `site/` | The website: the player, the videos and the interactive rod |
| `tools/` | Rendering several scenes at once, review sheets and motion checks |

## Team

Partial Differential Equations and Complex Analysis, Zewail City, Fall 2026. Instructor: Dr Ahmed Ali.

Youssef Mohamed, Omar Ihab, [Mohamed Tamer](https://github.com/MohamedO6), Mazen Adel and Khaled Yasser.

Youssef Mohamed first published the project at [YoussefMohamedIbrahim/integral-transforms-as-spectral-expansions](https://github.com/YoussefMohamedIbrahim/integral-transforms-as-spectral-expansions). This repository starts from that one and adds `verify.py` and the website in `site/`.
