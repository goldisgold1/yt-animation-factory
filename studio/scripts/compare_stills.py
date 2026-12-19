"""Compare two folders of stills frame by frame, and/or tile stills into a contact sheet.

Usage (from the studio folder):
  python scripts/compare_stills.py <dirA> <dirB> [--sheet out.png]   mean abs difference per channel (0-255) per frame
  python scripts/compare_stills.py --sheet out.png <dir>              contact sheet of one folder

Made to prove DC-Episode (shot list) reproduces DC02-Pilot (hand-written code). Run it again after any change to
studio/src/spacerace_engine/shots/: every frame should stay under about 2.
"""
from __future__ import annotations

import argparse
import os
import sys

import numpy as np
from PIL import Image, ImageDraw


def pngs(d: str) -> list[str]:
    return sorted(f for f in os.listdir(d) if f.lower().endswith(".png") and f.startswith("f"))


def sheet(rows: list[list[Image.Image]], labels: list[str], out: str, w: int = 480) -> None:
    h = int(w * 9 / 16)
    cols = max(len(r) for r in rows)
    canvas = Image.new("RGB", (cols * w, len(rows) * (h + 22)), (20, 20, 20))
    dr = ImageDraw.Draw(canvas)
    for ri, row in enumerate(rows):
        for ci, im in enumerate(row):
            canvas.paste(im.convert("RGB").resize((w, h)), (ci * w, ri * (h + 22) + 22))
        dr.text((6, ri * (h + 22) + 4), labels[ri], fill=(230, 230, 60))
    canvas.save(out)
    print("sheet", out, canvas.size)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("dirs", nargs="+")
    ap.add_argument("--sheet", default="")
    a = ap.parse_args()
    if len(a.dirs) == 1:
        files = pngs(a.dirs[0])
        ims = [Image.open(os.path.join(a.dirs[0], f)) for f in files]
        rows = [ims[i:i + 4] for i in range(0, len(ims), 4)]
        sheet(rows, [" ".join(files[i:i + 4]) for i in range(0, len(files), 4)], a.sheet or "sheet.png")
        return 0
    da, db = a.dirs[:2]
    worst = 0.0
    rows, labels = [], []
    print(f"{'frame':>8} {'R':>7} {'G':>7} {'B':>7} {'mean':>7} {'max px':>7}")
    for f in pngs(da):
        pb = os.path.join(db, f)
        if not os.path.exists(pb):
            print(f"{f}: missing in {db}")
            continue
        ia, ib = Image.open(os.path.join(da, f)).convert("RGB"), Image.open(pb).convert("RGB")
        x, y = np.asarray(ia, dtype=np.int16), np.asarray(ib, dtype=np.int16)
        if x.shape != y.shape:
            print(f"{f}: size differs {x.shape} vs {y.shape}")
            continue
        d = np.abs(x - y)
        ch = d.reshape(-1, 3).mean(axis=0)
        worst = max(worst, float(ch.mean()))
        print(f"{f[1:6]:>8} {ch[0]:7.3f} {ch[1]:7.3f} {ch[2]:7.3f} {ch.mean():7.3f} {int(d.max()):7d}")
        rows.append([ia, ib])
        labels.append(f"{f}  A | B  mean abs diff {ch.mean():.3f}")
    print(f"worst mean abs diff: {worst:.3f}")
    if a.sheet and rows:
        pairs = [rows[i] + (rows[i + 1] if i + 1 < len(rows) else []) for i in range(0, len(rows), 2)]
        pl = [labels[i] + ("    " + labels[i + 1] if i + 1 < len(labels) else "") for i in range(0, len(labels), 2)]
        sheet(pairs, pl, a.sheet, w=360)
    return 0


if __name__ == "__main__":
    sys.exit(main())
