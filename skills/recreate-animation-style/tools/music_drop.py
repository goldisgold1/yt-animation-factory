"""Find a music bed's drop: the moment its bass and pulse come in (the biggest sustained step up in the band
below 200 Hz). Also scores 45 s windows that open soft and gain a steady pulse later, like a reference hook bed.

Why (DC-02 hook, 2026-12-17): starting an excerpt at or after its drop left the whole hook "flat" to blind
judges. Space Race's bass hit lands about 19 s into its hook; landing our bed's drop on a sentence start about
17 to 20 s in (see music_align.py) moved the median score from 3 to 4.

Usage: music_drop.py TRACK [TRACK ...] [--from 0] [--to 120] [--table]
"""
from __future__ import annotations

import argparse
import os

import numpy as np

import audio_common as ac

SR = 11025


def per_second(x: np.ndarray, sr: int = SR) -> np.ndarray:
    n = len(x) // sr
    return np.array([ac.db(x[i * sr:(i + 1) * sr]) for i in range(n)])


def find_drop(bass_db_quarters: np.ndarray, lo_q: int, hi_q: int, span_q: int = 8,
              full_db_quarters: np.ndarray | None = None, floor_below_peak: float = 25.0) -> tuple[float, float]:
    """bass level per quarter second -> (drop time in s, step in dB): the largest mean(after 2 s) - mean(before
    2 s), searched only where both 2 s windows fit inside [lo_q, hi_q). A step whose "before" window is near
    silence (full level more than floor_below_peak dB under the track's loud level) is a fade-in, not a drop."""
    ref = full_db_quarters if full_db_quarters is not None else bass_db_quarters
    floor = np.percentile(ref, 95) - floor_below_peak
    best, best_k = -1e9, lo_q + span_q
    for k in range(max(span_q, lo_q + span_q), min(len(bass_db_quarters) - span_q, hi_q)):
        if ref[k - span_q:k].mean() < floor:
            continue
        step = bass_db_quarters[k:k + span_q].mean() - bass_db_quarters[k - span_q:k].mean()
        if step > best:
            best, best_k = step, k
    return best_k / 4.0, float(best)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("tracks", nargs="+")
    ap.add_argument("--from", dest="t0", type=float, default=0.0)
    ap.add_argument("--to", dest="t1", type=float, default=120.0)
    ap.add_argument("--table", action="store_true", help="print bass and full level for every second")
    a = ap.parse_args()
    for t in a.tracks:
        bass = ac.load(t, sr=SR, af="lowpass=f=200,lowpass=f=200")
        full = ac.load(t, sr=SR)
        q = SR // 4
        bq = np.array([ac.db(bass[i:i + q]) for i in range(0, len(bass) - q, q)])
        fq = np.array([ac.db(full[i:i + q]) for i in range(0, len(full) - q, q)])[:len(bq)]
        drop, step = find_drop(bq, int(a.t0 * 4), int(a.t1 * 4), full_db_quarters=fq)
        fs = per_second(full)
        i = int(drop)
        print(f"{os.path.basename(t)}: drop at {drop:.2f}s (bass +{step:.1f} dB over 2 s; full level "
              f"{fs[max(0, i - 2):i].mean():.1f} -> {fs[i:i + 2].mean():.1f} dB)")
        if a.table:
            bs = per_second(bass)
            print("  " + "  ".join(f"{s}:{bs[s]:.0f}/{fs[s]:.0f}" for s in range(int(a.t0), min(len(bs), int(a.t1)))))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
