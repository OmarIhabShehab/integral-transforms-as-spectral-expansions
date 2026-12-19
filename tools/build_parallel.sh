#!/usr/bin/env bash
# Render several scenes at once, then export the talk.
#
#   JOBS=2 tools/build_parallel.sh 4k      (or: final)
#   SKIP="CloseScene" WAIT_LOG=old.log JOBS=3 tools/build_parallel.sh 4k
#                                          (resume next to a scene already rendering)
#
# Heaviest scenes start first. Each scene writes its own files, so
# parallel renders do not collide. While it runs, `kill -USR1 <xargs pid>`
# adds one more parallel job (GNU xargs).
set -euo pipefail
cd "$(dirname "$0")/.."
export PYTHONWARNINGS=ignore
JOBS="${JOBS:-2}"
case "${1:-4k}" in
  final) QUALITY="--quality=h" ;;
  4k)    QUALITY="--quality=k" ;;
  *)     echo "usage: $0 [final|4k]"; exit 2 ;;
esac
export QUALITY
mkdir -p .work/logs dist

# heaviest first
ORDER=(
  "scenes/s10_close.py:CloseScene"
  "scenes/s09_mehler.py:MehlerScene"
  "scenes/s06_mellin.py:MellinScene"
  "scenes/s04_laplace.py:LaplaceScene"
  "scenes/s07_general.py:GeneralScene"
  "scenes/s05_hankel.py:HankelScene"
  "scenes/s08_kontorovich.py:KontorovichScene"
  "scenes/s03_fourier.py:FourierScene"
  "scenes/s02_basis.py:BasisScene"
  "scenes/s01_intro.py:IntroScene"
)
# talk order, for the export
TALK=(IntroScene BasisScene FourierScene LaplaceScene HankelScene MellinScene GeneralScene
      KontorovichScene MehlerScene CloseScene)

render_one() {
  local file="${1%%:*}" cls="${1##*:}"
  echo "$(date +%T) start $cls"
  if uv run manim-slides render "$QUALITY" "$file" "$cls" > ".work/logs/$cls.log" 2>&1; then
    echo "$(date +%T) done  $cls"
  else
    echo "$(date +%T) FAIL  $cls (see .work/logs/$cls.log)"; return 1
  fi
}
export -f render_one

# SKIP: scenes already rendering elsewhere (their "done/FAIL" line goes to
# WAIT_LOG); they are not started again, but the export waits for them.
SKIP="${SKIP:-}"
todo=()
for e in "${ORDER[@]}"; do
  [[ " $SKIP " == *" ${e##*:} "* ]] || todo+=("$e")
done
printf '%s\n' "${todo[@]}" | xargs -P "$JOBS" -I{} bash -c 'render_one "$@"' _ {}

for cls in $SKIP; do
  echo "$(date +%T) waiting for $cls"
  until grep -qE "(done |FAIL ) $cls" "${WAIT_LOG:?}"; do sleep 20; done
  if grep -q "FAIL  $cls" "$WAIT_LOG"; then echo "$(date +%T) FAIL  $cls"; exit 1; fi
  echo "$(date +%T) done  $cls"
done

echo "$(date +%T) exporting dist/talk.html"
uv run manim-slides convert "${TALK[@]}" dist/talk.html --one-file --offline \
  -ccontrols=true -cprogress=true -cslide_number=false
echo "$(date +%T) exporting dist/talk.pptx"
uv run manim-slides convert "${TALK[@]}" dist/talk.pptx
echo "$(date +%T) all done"
