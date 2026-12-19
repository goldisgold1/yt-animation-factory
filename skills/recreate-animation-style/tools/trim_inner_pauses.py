"""Shorten the pauses INSIDE sentences (at commas and colons) to a target, leaving sentence-end pauses and every word alone.

Why (DC-02 v8 Gate 3, 2026-12-18): the market's voices pause about 7 to 14 times a minute (gap >= 0.35 s between
words: Space Race 7.5 to 13.2, Astrum 13.6). The v8 radio cut paused 18.5 times a minute: 99 pauses at sentence ends
(median 0.58 s, the market median) and 53 inside sentences (median 0.44 s), which checkers hear as a segmented voice.
This trims only the inside-sentence ones, from the middle of the gap, so they fall under the pause threshold.

It is not the DC-01 mistake (every pause over 0.36 s cut to 0.24 s, sentence ends included, which made a metronome):
sentence-end pauses, planned pauses and word audio are never touched, and nothing is sped up.

Safety: Whisper ends words early and starts them late, so KEEP_AFTER s after a word and KEEP_BEFORE s before the next
are never cut; inside the gap only the longest run of 10 ms frames quieter than MAX_DB may go, keeping
QUIET_HOLD s of it (a breath tail or a word Whisper mistimed is never cut into); cuts get 8 ms crossfades. Re-run check_take_text.py on the result: same words, and measure_reference.py for the new pause rate.

Usage: python trim_inner_pauses.py in.wav words.json out.wav [--target 0.30] [--min 0.35]
  words.json: Whisper words [[start, end, word], ...] on in.wav's clock (check_take_text.py --words-out).
"""
from __future__ import annotations

import argparse
import json
import re

import numpy as np
import soundfile as sf

KEEP_AFTER, KEEP_BEFORE, XF, QUIET_HOLD = 0.08, 0.15, 0.008, 0.10


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("src")
    ap.add_argument("words")
    ap.add_argument("dst")
    ap.add_argument("--target", type=float, default=0.30, help="inside-sentence gap after trimming (s)")
    ap.add_argument("--min", type=float, default=0.35, help="only gaps at least this long are trimmed (s)")
    ap.add_argument("--max-db", type=float, default=-38.0, help="only frames quieter than this are cut (dBFS)")
    ap.add_argument("--keep-quiet", type=float, default=None,
                    help="instead of a target gap: keep this many seconds of the quiet stretch (e.g. 0.12)")
    a = ap.parse_args()
    x, sr = sf.read(a.src, always_2d=True)
    w = json.load(open(a.words, encoding="utf-8"))
    cuts, skipped = [], []
    for p, n in zip(w, w[1:]):
        gap = n[0] - p[1]
        if gap < a.min or re.search(r"[.?!][\"')\]]*$", p[2].strip()):
            continue
        want = gap - a.target if a.keep_quiet is None else 1.0
        lo, hi = p[1] + KEEP_AFTER, n[0] - KEEP_BEFORE
        if want < 0.04 or hi - lo < 0.06:
            skipped.append((round(p[1], 2), p[2], "too tight"))
            continue
        # the quietest stretch of the gap, in 10 ms frames: only frames under QUIET_DB may go, and QUIET_HOLD s of
        # that quiet stays, so a breath tail or a mistimed word is never cut into
        fr = int(0.01 * sr)
        i_lo, i_hi = int(lo * sr), int(hi * sr)
        nfr = (i_hi - i_lo) // fr
        if nfr < 4:
            skipped.append((round(p[1], 2), p[2], "too tight"))
            continue
        rms = np.array([np.sqrt(np.mean(x[i_lo + k * fr:i_lo + (k + 1) * fr] ** 2)) for k in range(nfr)])
        quiet = 20 * np.log10(rms + 1e-9) < a.max_db
        best, run0 = (0, 0), None
        for k in range(nfr + 1):
            if k < nfr and quiet[k]:
                run0 = k if run0 is None else run0
            elif run0 is not None:
                if k - run0 > best[1] - best[0]:
                    best = (run0, k)
                run0 = None
        run_s = (best[1] - best[0]) * 0.01
        remove = (run_s - a.keep_quiet) if a.keep_quiet is not None else min(want, run_s - QUIET_HOLD)
        if remove < 0.04:
            skipped.append((round(p[1], 2), p[2], f"only {run_s:.2f} s under {a.max_db:.0f} dBFS"))
            continue
        mid = lo + (best[0] + best[1]) / 2 * 0.01
        c0, c1 = mid - remove / 2, mid + remove / 2
        cuts.append((c0, c1, p[2], n[2], round(gap, 2)))
    # build the output: keep everything between cuts, crossfade at each join
    out, pos, xf = [], 0, int(XF * sr)
    for c0, c1, *_ in cuts:
        i0, i1 = int(c0 * sr), int(c1 * sr)
        keep = x[pos:i0].copy()
        if out and len(keep) > xf:
            ramp = np.linspace(0, 1, xf)[:, None]
            keep[:xf] = keep[:xf] * ramp + out[-1][-xf:] * (1 - ramp)
            out[-1] = out[-1][:-xf]
        out.append(keep)
        pos = i1
    tail = x[pos:].copy()
    if out and len(tail) > xf:
        ramp = np.linspace(0, 1, xf)[:, None]
        tail[:xf] = tail[:xf] * ramp + out[-1][-xf:] * (1 - ramp)
        out[-1] = out[-1][:-xf]
    out.append(tail)
    y = np.concatenate(out)
    sf.write(a.dst, y, sr, subtype="PCM_24")
    removed = sum(c1 - c0 for c0, c1, *_ in cuts)
    print(f"{len(cuts)} inside-sentence pauses trimmed to {a.target:.2f} s ({removed:.1f} s removed); "
          f"{len(skipped)} skipped; {len(x) / sr:.2f} s -> {len(y) / sr:.2f} s")
    for s in skipped:
        print("  skipped:", s)
    json.dump({"cuts": [{"from": round(c0, 3), "to": round(c1, 3), "after": wa, "before": wb, "gap_was": g}
                        for c0, c1, wa, wb, g in cuts], "skipped": skipped},
              open(a.dst.rsplit(".", 1)[0] + "_trims.json", "w", encoding="utf-8"), indent=1)


if __name__ == "__main__":
    main()
