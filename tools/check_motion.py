"""Find abrupt jumps in the rendered slides.

    uv run python tools/check_motion.py [Scene ...]

For every slide video, decodes all frames at a small size and measures the
mean absolute change between consecutive frames. Reports
  * jumps inside a slide (a frame that changes far more than its neighbours),
  * cuts between slides (the first frame of slide i+1 differs from the last
    frame of slide i), which show up as a visible jump when presenting.
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
W, H = 192, 108
ALL = ["IntroScene", "BasisScene", "FourierScene", "LaplaceScene", "HankelScene", "MellinScene", "GeneralScene",
       "KontorovichScene", "MehlerScene", "CloseScene"]


def frames(path):
    raw = subprocess.check_output(["ffmpeg", "-v", "error", "-i", str(path), "-vf", f"scale={W}:{H}",
                                   "-f", "rawvideo", "-pix_fmt", "gray", "-"])
    return np.frombuffer(raw, np.uint8).reshape(-1, H, W).astype(np.float32)


def main():
    scenes = sys.argv[1:] or ALL
    for sc in scenes:
        d = json.load(open(ROOT / "slides" / f"{sc}.json"))
        prev_last = None
        for i, s in enumerate(d["slides"]):
            f = frames(ROOT / s["file"])
            if len(f) == 0:
                print(f"{sc} slide {i}: EMPTY")
                continue
            if prev_last is not None:
                cut = np.abs(f[0] - prev_last).mean()
                if cut > 1.0:
                    print(f"{sc} slide {i - 1}->{i}: CUT, mean change {cut:.2f}")
            if len(f) > 2:
                dif = np.abs(np.diff(f, axis=0)).mean(axis=(1, 2))
                med = np.median(dif) + 0.05
                for j in np.where((dif > 3.0) & (dif > 6 * med))[0]:
                    print(f"{sc} slide {i} frame {j}->{j + 1} of {len(f)}: jump {dif[j]:.2f} (median {med:.2f})")
            if s.get("loop"):
                lc = np.abs(f[0] - f[-1]).mean()
                if lc > 1.0:
                    print(f"{sc} slide {i}: LOOP not seamless, change {lc:.2f}")
            prev_last = f[-1]
        print(f"{sc}: checked {len(d['slides'])} slides")


if __name__ == "__main__":
    main()
