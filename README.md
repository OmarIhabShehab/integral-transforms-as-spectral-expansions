# Integral Transforms as Spectral Expansions: animated talk

A slide-by-slide animated talk, built with [Manim Community](https://www.manim.community/) and
[manim-slides](https://manim-slides.eertmans.be/).

**[Watch the talk online](https://youssefmohamedibrahim.github.io/integral-transforms-as-spectral-expansions/)** (→ / ← to move, `F` for fullscreen), or download the offline 4K files from the [latest release](https://github.com/YoussefMohamedIbrahim/integral-transforms-as-spectral-expansions/releases/latest).

## Setup (once)

```bash
uv sync                      # creates .venv with manim + manim-slides
```

You also need these installed on the system: a LaTeX distribution (with `dvisvgm`), `ffmpeg`, `cairo` and `pango`.

## Build

```bash
./build.sh                 # quick preview (480p15) -> dist/preview.html
./build.sh final           # 1080p60 -> dist/talk.html + dist/talk.pptx
./build.sh 4k              # 2160p60 -> dist/talk.html + dist/talk.pptx (slow)
./build.sh final s03       # re-render only scenes whose file name contains "s03"
```

This produces:

| File | Use |
|---|---|
| `dist/talk.html` | **Main presentation.** A single self-contained file that works offline in any browser (Windows too). Use → / ← or a clicker, and `F` for fullscreen. |
| `dist/talk.pptx` | Backup copy. Each slide holds one autoplaying video. |

To present natively from this environment instead (it adds pause and reverse keys):
`uv run manim-slides present FourierScene ...`

## Adding a scene

1. Copy `scenes/s03_fourier.py` as a template: `scenes/sNN_name.py`, with a class that subclasses `Slide`.
2. Import the shared look from `scenes/style.py` and **do not hard-code colours**:
   - `X_COL` (blue): physical space, x, f(x), u(x,t)
   - `K_COL` (yellow): spectral variables k, s, τ, transforms
   - `T_COL` (green): time
   - `HOT` (red): heat and boundary data · `CPLX` (teal): contours · `POLE` (orange): poles
   - `title_card`, `section_tag`, `caption`, `result_box`, `clear` keep every scene consistent.
3. Call `self.next_slide(notes="...")` after every idea. Each chunk between calls is one click;
   keep chunks short and make sure the frame you stop on reads well as a still.
4. Add `"scenes/sNN_name.py:ClassName"` to `SCENES` in `build.sh`, in talk order.

Preview a single scene quickly: `uv run manim -pql scenes/sNN_name.py ClassName`.

## Team portraits (closing slide)

`tools/lineart.py` turns the photos (`<Name>.jpeg`, cut out with rembg into
`.work/seg/`) into one closed line path per person, saved in
`scenes/assets/portraits.npz`. The scene only needs that file, so the photos are
not in this repository. Each portrait is
traced by a different machine in `scenes/portraits.py`.

