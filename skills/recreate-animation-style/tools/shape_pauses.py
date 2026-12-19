"""Shape the narration's pauses the way a voice editor does: short between linked lines, full at topic changes.

Why (DC-02 v8 Gate 3 ear test, 2026-12-18): three blind listeners scored our body's flow 2, 2 and 4 of 5 against
Space Race, Astrum and Primal Space (4, 4, 2), and named the same first fault: "the same measured gap after nearly
every short line", "related statements sit in separate pockets with full stops and uniform gaps". voice_debreath.py
evens every sentence gap toward 0.5 s, which is that uniform rhythm. Their fix: tighten the gaps between connected
thoughts and keep the longer pauses for real topic shifts.

What it does, on the radio cut and its script (paragraphs = topic units, as written in 01-SCRIPT):
- inside a paragraph, after a full stop: the silent part of the gap is cut down to SENT_IN s;
- after a comma, colon or semicolon: to COMMA s;
- at a paragraph break: left alone (the full pause stays), and never lengthened;
- the hook (everything before HOOK_END s) is left alone: it passed the hook gate as it is.
Only frames quieter than QUIET_DB are cut, from the middle of the quietest stretch of the gap, with 8 ms crossfades;
KEEP_AFTER s after a word and KEEP_BEFORE s before the next one are never cut. Words are timed by aligning the
script's words to Whisper's (digits like "85" cover "eighty-five"), so a paragraph break is known exactly.

Usage: python shape_pauses.py radio.wav words.json script.txt out.wav [--hook-end S] [--sent-in 0.22] [--comma 0.10]
  words.json: Whisper words [[start, end, word], ...] of radio.wav (check_take_text.py --words-out).
Re-run check_take_text.py and measure_reference.py on the result, then a blind ear test against the market.
"""
from __future__ import annotations

import argparse
import difflib
import json
import re

import numpy as np
import soundfile as sf

QUIET_DB, KEEP_AFTER, KEEP_BEFORE, XF = -30.0, 0.08, 0.15, 0.008
norm = lambda w: re.sub(r"[^a-z0-9]", "", w.lower())


def script_times(script: str, heard: list) -> list:
    """[(start, end, word, para_index)] for every script word, timed from Whisper's words."""
    paras = [p.split() for p in script.split("\n\n") if p.strip()]
    S = [(w, pi) for pi, p in enumerate(paras) for w in p]
    a, b = [norm(w) for w, _ in S], [norm(x[2]) for x in heard]
    t = [None] * len(S)
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(a=a, b=b, autojunk=False).get_opcodes():
        if tag == "equal":
            for k in range(i2 - i1):
                t[i1 + k] = (heard[j1 + k][0], heard[j1 + k][1])
        elif tag == "replace":
            s0, s1, n = heard[j1][0], heard[j2 - 1][1], i2 - i1
            for k in range(n):
                t[i1 + k] = (s0 + (s1 - s0) * k / n, s0 + (s1 - s0) * (k + 1) / n)
    for i in range(len(S)):
        if t[i] is None:
            prev = next((t[k] for k in range(i - 1, -1, -1) if t[k]), (0.0, 0.0))
            t[i] = (prev[1], prev[1])
    return [(t[i][0], t[i][1], S[i][0], S[i][1]) for i in range(len(S))]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("src")
    ap.add_argument("words")
    ap.add_argument("script")
    ap.add_argument("dst")
    ap.add_argument("--hook-end", type=float, default=0.0)
    ap.add_argument("--sent-in", type=float, default=0.22)
    ap.add_argument("--comma", type=float, default=0.10)
    a = ap.parse_args()
    x, sr = sf.read(a.src, always_2d=True)
    mono = x.mean(axis=1)
    W = script_times(open(a.script, encoding="utf-8").read(), json.load(open(a.words, encoding="utf-8")))
    fr = int(0.01 * sr)
    cuts, kept = [], {"paragraph": 0, "hook": 0, "tight": 0}
    for p, n in zip(W, W[1:]):
        if p[1] < a.hook_end:
            kept["hook"] += 1
            continue
        if p[3] != n[3]:
            kept["paragraph"] += 1
            continue
        if re.search(r"[.?!][\"')\]]*$", p[2]):
            keep = a.sent_in
        elif re.search(r"[,;:]$", p[2]):
            keep = a.comma
        else:
            continue
        lo, hi = p[1] + KEEP_AFTER, n[0] - KEEP_BEFORE
        i_lo, i_hi = int(lo * sr), int(hi * sr)
        nfr = (i_hi - i_lo) // fr
        if nfr < 4:
            kept["tight"] += 1
            continue
        db = np.array([20 * np.log10(np.sqrt(np.mean(mono[i_lo + k * fr:i_lo + (k + 1) * fr] ** 2)) + 1e-9) for k in range(nfr)])
        best, r0 = (0, 0), None
        for k in range(nfr + 1):
            if k < nfr and db[k] < QUIET_DB:
                r0 = k if r0 is None else r0
            elif r0 is not None:
                if k - r0 > best[1] - best[0]:
                    best = (r0, k)
                r0 = None
        run_s = (best[1] - best[0]) * 0.01
        remove = run_s - keep
        if remove < 0.04:
            continue
        mid = lo + (best[0] + best[1]) / 2 * 0.01
        cuts.append((mid - remove / 2, mid + remove / 2, p[2], round(run_s, 2), keep))
    out, pos, xf = [], 0, int(XF * sr)
    for c0, c1, *_ in cuts:
        i0, i1 = int(c0 * sr), int(c1 * sr)
        keep_seg = x[pos:i0].copy()
        if out and len(keep_seg) > xf:
            ramp = np.linspace(0, 1, xf)[:, None]
            keep_seg[:xf] = keep_seg[:xf] * ramp + out[-1][-xf:] * (1 - ramp)
            out[-1] = out[-1][:-xf]
        out.append(keep_seg)
        pos = i1
    tail = x[pos:].copy()
    if out and len(tail) > xf:
        ramp = np.linspace(0, 1, xf)[:, None]
        tail[:xf] = tail[:xf] * ramp + out[-1][-xf:] * (1 - ramp)
        out[-1] = out[-1][:-xf]
    out.append(tail)
    y = np.concatenate(out)
    sf.write(a.dst, y, sr, subtype="PCM_24")
    sent = sum(1 for c in cuts if c[4] == a.sent_in)
    print(f"{len(cuts)} gaps shaped ({sent} linked sentence ends to {a.sent_in:.2f} s of quiet, {len(cuts) - sent} commas to "
          f"{a.comma:.2f} s); left alone: {kept}; {sum(c[1] - c[0] for c in cuts):.1f} s removed; "
          f"{len(x) / sr:.2f} s -> {len(y) / sr:.2f} s")
    json.dump([{"from": round(c[0], 3), "to": round(c[1], 3), "after": c[2], "quiet_was": c[3], "kept": c[4]} for c in cuts],
              open(a.dst.rsplit(".", 1)[0] + "_shaped.json", "w", encoding="utf-8"), indent=1)


if __name__ == "__main__":
    main()
