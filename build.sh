#!/usr/bin/env bash
# Render every scene and export the talk.
#
#   ./build.sh            preview quality (480p15) -> dist/preview.html
#   ./build.sh final      1080p60 -> dist/talk.html, dist/talk.pptx
#   ./build.sh 4k         2160p60 -> dist/talk.html, dist/talk.pptx
#   ./build.sh final s03  only re-render scenes whose file name contains "s03"
#
# Outputs (in dist/):
#   talk.html   self-contained reveal.js presentation: open in any browser,
#               works offline, arrow keys / clicker to advance
#   talk.pptx   PowerPoint fallback (one video per slide)
#
# Present natively instead (needs this Python env):
#   uv run manim-slides present <Scene1> <Scene2> ...
set -euo pipefail
cd "$(dirname "$0")"
export PYTHONWARNINGS=ignore

# Scenes in talk order: "file:ClassName". Add new scenes here.
SCENES=(
  "scenes/s01_intro.py:IntroScene"
  "scenes/s02_basis.py:BasisScene"
  "scenes/s03_fourier.py:FourierScene"
  "scenes/s04_laplace.py:LaplaceScene"
  "scenes/s05_hankel.py:HankelScene"
  "scenes/s06_mellin.py:MellinScene"
  "scenes/s07_general.py:GeneralScene"
  "scenes/s08_kontorovich.py:KontorovichScene"
  "scenes/s09_mehler.py:MehlerScene"
  "scenes/s10_close.py:CloseScene"
)

QUALITY="--quality=l"; OUT="preview"
case "${1:-}" in
  final) QUALITY="--quality=h"; OUT="talk" ;;
  4k)    QUALITY="--quality=k"; OUT="talk" ;;
esac
FILTER="${2:-}"

classes=()
for entry in "${SCENES[@]}"; do
  file="${entry%%:*}"; cls="${entry##*:}"
  classes+=("$cls")
  if [[ -n "$FILTER" && "$file" != *"$FILTER"* ]]; then continue; fi
  echo "==> rendering $cls ($QUALITY)"
  uv run manim-slides render "$QUALITY" "$file" "$cls"
done

mkdir -p dist
echo "==> exporting dist/$OUT.html"
uv run manim-slides convert "${classes[@]}" "dist/$OUT.html" --one-file --offline \
  -ccontrols=true -cprogress=true -cslide_number=false
if [[ "$OUT" == "talk" ]]; then
  echo "==> exporting dist/talk.pptx"
  uv run manim-slides convert "${classes[@]}" dist/talk.pptx
fi
echo "done: dist/$OUT.html"
