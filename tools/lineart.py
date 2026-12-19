"""Turn the team photos into single-path line art for the closing slide.

Run once (needs the masks made by rembg in .work/seg):
    uv run python tools/lineart.py
Writes scenes/assets/portraits.npz: for each member a closed path of points
(normalised to unit height) and a flag per point, 1 = a real stroke,
0 = a connecting jump that the scene draws faintly.
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage as ndi

ROOT = Path(__file__).resolve().parents[1]
SEG = ROOT / ".work" / "seg"
OUT = ROOT / "scenes" / "assets"
NAMES = ["Youssef", "Omar", "Mohamed", "Mazen", "Khaled"]

# per-member tuning: edge sensitivity (percentile of gradient inside the
# person) and the total length budget of inner strokes (in crop heights)
TUNE = {
    "Youssef": dict(pct=86, budget=7.0, sigma=2.6),
    "Omar": dict(pct=86, budget=7.0, sigma=2.6),
    "Mohamed": dict(pct=88, budget=7.0, sigma=2.8),
    "Mazen": dict(pct=86, budget=7.0, sigma=2.6),
    "Khaled": dict(pct=86, budget=7.0, sigma=2.6),
}
CROP_H = 960  # working resolution of the crop (pixels)


# ---------------------------------------------------------------------------
# cropping: head and shoulders, like a portrait bust
# ---------------------------------------------------------------------------
def bust_crop(mask: np.ndarray):
    rows = np.where(mask.any(axis=1))[0]
    top = rows[0]
    w = mask.sum(axis=1).astype(float)
    w = ndi.uniform_filter1d(w, 9)
    span = len(mask) - top
    neck = None
    for y in range(top + 20, top + int(0.6 * span)):
        head_w = w[top:y].max()
        ahead = min(len(w) - 1, y + int(0.35 * (y - top)))
        if (w[y] <= w[y - 3:y + 4].min() + 1e-6 and w[y] < 0.85 * head_w and w[ahead] > 1.4 * head_w):
            neck = y
            break
    if neck is None:
        neck = top + int(0.25 * span)
    Hh = max(neck - top, 1)
    y0 = int(max(0, top - 0.22 * Hh))
    y1 = int(min(len(mask), neck + 1.45 * Hh))
    cols = np.where(mask[top:top + int(0.7 * (neck - top))].any(axis=0))[0]
    cx = int((cols[0] + cols[-1]) / 2)
    width = int(0.82 * (y1 - y0))
    x0 = max(0, cx - width // 2)
    x1 = min(mask.shape[1], x0 + width)
    x0 = max(0, x1 - width)
    return y0, y1, x0, x1, (neck - y0) / (y1 - y0)


# ---------------------------------------------------------------------------
# edges and chains
# ---------------------------------------------------------------------------
def canny(gray, sigma, inside, pct):
    g = ndi.gaussian_filter(gray, sigma)
    gx, gy = ndi.sobel(g, 1), ndi.sobel(g, 0)
    mag = np.hypot(gx, gy)
    ang = (np.rad2deg(np.arctan2(gy, gx)) + 180) % 180
    q = np.zeros_like(mag, dtype=bool)
    H, W = mag.shape
    m = mag[1:-1, 1:-1]
    a = ang[1:-1, 1:-1]
    nb = {
        0: (mag[1:-1, 2:], mag[1:-1, :-2]),
        45: (mag[2:, 2:], mag[:-2, :-2]),
        90: (mag[2:, 1:-1], mag[:-2, 1:-1]),
        135: (mag[2:, :-2], mag[:-2, 2:]),
    }
    d = np.select([(a < 22.5) | (a >= 157.5), a < 67.5, a < 112.5], [0, 45, 90], 135)
    keep = np.zeros_like(m, dtype=bool)
    for k, (p1, p2) in nb.items():
        sel = d == k
        keep |= sel & (m >= p1) & (m >= p2)
    q[1:-1, 1:-1] = keep
    hi = np.percentile(mag[inside], pct)
    lo = 0.45 * hi
    strong = q & (mag >= hi) & inside
    weak = q & (mag >= lo) & inside
    lab, n = ndi.label(weak, structure=np.ones((3, 3)))
    good = np.unique(lab[strong])
    good = good[good > 0]
    return np.isin(lab, good)


def trace_chains(edge):
    """Walk 8-connected edge pixels into polylines (list of (N,2) arrays, (row, col))."""
    pix = set(zip(*np.nonzero(edge)))
    nbrs = [(-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0), (1, 1)]

    def neighbours(p):
        return [(p[0] + a, p[1] + b) for a, b in nbrs if (p[0] + a, p[1] + b) in pix]

    chains = []
    # start from endpoints first, then whatever is left (closed loops)
    order = sorted(pix, key=lambda p: len(neighbours(p)))
    seen = set()
    for s in order:
        if s in seen:
            continue
        chain = [s]
        seen.add(s)
        cur = s
        while True:
            nx = [p for p in neighbours(cur) if p not in seen]
            if not nx:
                break
            # prefer 4-neighbours to keep the walk thin
            nx.sort(key=lambda p: abs(p[0] - cur[0]) + abs(p[1] - cur[1]))
            cur = nx[0]
            seen.add(cur)
            chain.append(cur)
        if len(chain) > 1:
            chains.append(np.array(chain, dtype=float))
    return chains


def smooth(c, k=5):
    if len(c) < 2 * k + 1:
        return c
    pad = np.vstack([np.repeat(c[:1], k, 0), c, np.repeat(c[-1:], k, 0)])
    ker = np.ones(2 * k + 1) / (2 * k + 1)
    return np.column_stack([np.convolve(pad[:, i], ker, mode="valid") for i in range(2)])


def length(c):
    return float(np.linalg.norm(np.diff(c, axis=0), axis=1).sum()) if len(c) > 1 else 0.0


def red_strokes(img, inside, min_area=0.0015, min_len=0.05):
    """Smooth outlines of strongly red regions (a printed logo, red piping)."""
    r, g, b = img[..., 0], img[..., 1], img[..., 2]
    red = ndi.gaussian_filter(r - 0.5 * (g + b), 2.0)
    m = (red > 0.18) & inside
    m = ndi.binary_opening(ndi.binary_closing(m, iterations=3), iterations=2)
    lab, n = ndi.label(m)
    out = []
    for i in range(1, n + 1):
        reg = lab == i
        if reg.sum() < min_area * reg.size:
            continue
        border = reg & ~ndi.binary_erosion(reg)
        for c in trace_chains(border):
            c = smooth(smooth(c, 4), 4)
            if length(c) > min_len * reg.shape[0]:
                out.append(c)
    return out


def outline(mask):
    """Boundary of the mask as one ordered polyline, starting at the bottom left."""
    m = ndi.binary_fill_holes(mask)
    lab, n = ndi.label(m)
    if n > 1:
        sizes = ndi.sum(m, lab, range(1, n + 1))
        m = lab == (1 + int(np.argmax(sizes)))
    border = m & ~ndi.binary_erosion(m)
    # drop the frame edges: the bust is open at the bottom and sides of the crop
    border[-2:, :] = False
    border[:, :2] = False
    border[:, -2:] = False
    chains = trace_chains(border)
    chains.sort(key=len, reverse=True)
    return chains[0]


# ---------------------------------------------------------------------------
# one path through all strokes
# ---------------------------------------------------------------------------
def order_strokes(first, strokes):
    path = [first]
    flags = [np.ones(len(first))]
    rest = list(strokes)
    cur = first[-1]
    while rest:
        best, bi, rev = None, -1, False
        for i, s in enumerate(rest):
            d0 = np.sum((s[0] - cur) ** 2)
            d1 = np.sum((s[-1] - cur) ** 2)
            if best is None or min(d0, d1) < best:
                best, bi, rev = min(d0, d1), i, d1 < d0
        s = rest.pop(bi)
        if rev:
            s = s[::-1]
        jump = np.linspace(cur, s[0], max(2, int(np.sqrt(best) / 3)))[1:-1]
        if len(jump):
            path.append(jump)
            flags.append(np.zeros(len(jump)))
        path.append(s)
        flags.append(np.ones(len(s)))
        cur = s[-1]
    # close the loop back to the start
    jump = np.linspace(cur, first[0], max(2, int(np.linalg.norm(cur - first[0]) / 3)))[1:-1]
    if len(jump):
        path.append(jump)
        flags.append(np.zeros(len(jump)))
    return np.vstack(path), np.concatenate(flags)


def resample(path, flags, n):
    seg = np.linalg.norm(np.diff(path, axis=0), axis=1)
    s = np.concatenate([[0], np.cumsum(seg)])
    t = np.linspace(0, s[-1], n, endpoint=False)
    x = np.interp(t, s, path[:, 0])
    y = np.interp(t, s, path[:, 1])
    f = np.interp(t, s, flags) > 0.5
    return np.column_stack([x, y]), f


def process(name, n_out=8192):
    tune = TUNE[name]
    img = np.asarray(Image.open(SEG / f"{name}.png").convert("RGB")).astype(float) / 255
    mask = np.asarray(Image.open(SEG / f"{name}_mask.png").convert("L")).astype(float) / 255 > 0.5
    y0, y1, x0, x1, neck_frac = bust_crop(mask)
    img, mask = img[y0:y1, x0:x1], mask[y0:y1, x0:x1]
    sc = CROP_H / img.shape[0]
    img = ndi.zoom(img, (sc, sc, 1), order=1)
    mask = ndi.zoom(mask.astype(float), sc, order=1) > 0.5
    gray = img @ np.array([0.299, 0.587, 0.114])
    # inner edges only well inside the silhouette, so they do not double it
    inside = ndi.binary_erosion(mask, iterations=9)
    neck = int(neck_frac * CROP_H) + 10
    head = inside.copy()
    head[neck:] = False
    body = inside & ~head
    kept = []
    # the face gets finer edges and no length budget; the clothes a coarser one
    for region, sigma, pct, min_len, budget in (
        (head, tune["sigma"] - 0.8, tune["pct"] - 8, 0.012, 99.0),
        (body, tune["sigma"], tune["pct"], 0.03, tune["budget"]),
    ):
        edge = canny(gray, sigma, region, pct)
        chains = [smooth(c) for c in trace_chains(edge)]
        chains = [c for c in chains if length(c) > min_len * CROP_H]
        chains.sort(key=length, reverse=True)
        tot = 0.0
        for c in chains:
            if tot > budget * CROP_H:
                break
            kept.append(c)
            tot += length(c)
    if tune.get("red"):
        kept += red_strokes(img, body)
    out = smooth(outline(mask), 4)
    path, flags = order_strokes(out, kept)
    pts, f = resample(path, flags, n_out)
    # (row, col) pixels -> (x, y) with unit height, centred, y up
    H, W = mask.shape
    xy = np.column_stack([(pts[:, 1] - W / 2) / H, (H / 2 - pts[:, 0]) / H])
    return xy, f, W / H, len(kept)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    data = {}
    for name in NAMES:
        xy, f, aspect, n = process(name)
        data[f"{name}_xy"] = xy
        data[f"{name}_flag"] = f
        data[f"{name}_aspect"] = np.array(aspect)
        print(f"{name}: {n} inner strokes, {f.mean():.0%} of the path is drawn")
    np.savez_compressed(OUT / "portraits.npz", **data)
    if "--preview" in sys.argv:
        preview(data)


def preview(data):
    from PIL import ImageDraw

    tiles = []
    for name in NAMES:
        xy, f = data[f"{name}_xy"], data[f"{name}_flag"]
        S = 700
        im = Image.new("RGB", (int(S * 0.9), S), (14, 17, 23))
        dr = ImageDraw.Draw(im)
        P = np.column_stack([xy[:, 0] * S + im.width / 2, S / 2 - xy[:, 1] * S])
        for i in range(len(P) - 1):
            col = (244, 211, 94) if f[i] and f[i + 1] else (60, 64, 72)
            dr.line([tuple(P[i]), tuple(P[i + 1])], fill=col, width=2)
        tiles.append(im)
    W = sum(t.width for t in tiles)
    sheet = Image.new("RGB", (W, tiles[0].height))
    x = 0
    for t in tiles:
        sheet.paste(t, (x, 0))
        x += t.width
    sheet.save(ROOT / ".work" / "lineart_preview.png")


if __name__ == "__main__":
    main()
