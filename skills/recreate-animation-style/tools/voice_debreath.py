"""Turn down the TTS exhale after each phrase and trim dead silence, without touching any word or the speed.

Why (DC-02 hook rounds 5 to 7, 2026-12-17): blind judges heard ElevenLabs' exhale 0.1 to 0.3 s after most
sentences as "a heavy sigh", and long dead gaps as "theatrical pauses".
- Exhale: inside each gap of at least 0.25 s, from TAIL after the previous word (Whisper ends words early, so
  this keeps the real ending) to LEAD before the next word, the gain drops by ATT dB with short ramps. Nothing
  is cut there.
- Silence: only measured digital silence (below QUIET_DB) is removed, so the gap shrinks toward SENT_GAP after a
  sentence or INNER_GAP inside one. The last KEEP_BEFORE_WORD seconds before a word are never cut: the closure
  before a "t" or "k" is part of the word (cutting it blunted "two").
Always re-check the result with Whisper: same words, and no word's confidence should drop.

Usage: voice_debreath.py in.mp3 out.wav
"""
from __future__ import annotations

import argparse
import re

import numpy as np

import audio_common as ac

TAIL, LEAD, ATT, RAMP = 0.12, 0.08, 15.0, 0.02
QUIET_DB, SENT_GAP, INNER_GAP, KEEP_AFTER, KEEP_BEFORE_WORD = -60.0, 0.50, 0.28, 0.06, 0.15


def plan(x: np.ndarray, sr: int, ws: list) -> tuple[np.ndarray, list[tuple[int, int]]]:
    """Return (gain per sample, list of (start, end) sample ranges to remove). Pure function, testable."""
    h = max(1, int(0.005 * sr))
    frames = [20 * np.log10(np.sqrt(np.mean(x[i:i + h] ** 2)) + 1e-9) for i in range(0, len(x), h)]
    lvl = np.repeat(frames, h)[:len(x)]
    gain = np.ones(len(x), dtype=np.float32)
    cuts: list[tuple[int, int]] = []
    for a, b in zip(ws, ws[1:]):
        if b.start - a.end < 0.25:
            continue
        s0, e0 = int((a.end + TAIL) * sr), int((b.start - LEAD) * sr)
        if e0 - s0 > int(0.1 * sr):
            g = np.full(e0 - s0, 10 ** (-ATT / 20), dtype=np.float32)
            r = int(RAMP * sr)
            g[:r] = np.linspace(1, g[r], r)
            g[-r:] = np.linspace(g[-r - 1], 1, r)
            gain[s0:e0] = np.minimum(gain[s0:e0], g)
        target = SENT_GAP if re.search(r"[.?!]$", a.word.strip()) else INNER_GAP
        excess = (b.start - a.end) - target
        if excess <= 0.03 or e0 <= s0:
            continue
        q = np.append(lvl[s0:e0] < QUIET_DB, False)
        best_s, best_len, run_s = 0, 0, None
        for i, v in enumerate(q):
            if v and run_s is None:
                run_s = i
            elif not v and run_s is not None:
                if i - run_s > best_len:
                    best_s, best_len = run_s, i - run_s
                run_s = None
        pre, post = int(KEEP_AFTER * sr), int(KEEP_BEFORE_WORD * sr)
        run_end = s0 + best_s + best_len
        avail = best_len - pre - max(0, post - (e0 - run_end))
        take = min(int(excess * sr), avail)
        if take > int(0.08 * sr):
            c0 = s0 + best_s + pre
            cuts.append((c0, c0 + take))
    return gain, cuts


def apply(x: np.ndarray, gain: np.ndarray, cuts: list[tuple[int, int]]) -> np.ndarray:
    keep = np.ones(len(x), dtype=bool)
    for c0, c1 in cuts:
        keep[c0:c1] = False
    return (x * gain)[keep]


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("src")
    ap.add_argument("dst")
    a = ap.parse_args()
    x = ac.load(a.src)
    gain, cuts = plan(x, ac.SR, ac.words(a.src))
    y = apply(x, gain, cuts)
    ac.save(a.dst, y)
    n_att = int(np.sum(np.diff((gain < 1).astype(int)) == 1))
    print(f"{n_att} exhales turned down {ATT:.0f} dB; {len(cuts)} silences trimmed; {len(x) / ac.SR:.2f}s -> {len(y) / ac.SR:.2f}s")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
