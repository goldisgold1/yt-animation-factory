"""Build one music bed for a whole episode from cues on the narration's part times (the music arc).

Why (DC-02 full episode, 2026-12-17): one 6 minute track under a 9.5 minute episode is the "one bed" the variables
checklist flags (style sheet 1b: the episode needs 2 to 4 music cues). mix_hook_ride.py rides ONE music file, so
the cues are laid into one bed first. Each cue is levelled to the same loudness, cut from a chosen start point in
its track, and crossfaded into the next; a cue longer than its track loops with a crossfade.

Usage:
  python build_music_bed.py PLAN.json PARTS.json OUT.wav
PLAN.json:
  {"lufs": -21, "cues": [
     {"file": ".../lib2.mp3", "from": 2.63, "at": 0, "fade_in": 0, "fade_out": 3.0},
     {"file": ".../lib4.mp3", "from": 41.0, "at": "body_02-1.5", "fade_in": 2.5, "fade_out": 3.0}, ...],
   "end": "body_05.end+3"}
  at / end: seconds, or a part name from PARTS.json (assemble_narration.py) with optional ".end" and +/- offset.
  A cue plays from its "at" until the next cue's "at" plus that cue's fade_in (the overlap is the crossfade).
  Optional "until" (same time syntax) ends a cue early with its own fade_out, leaving silence before the next cue.
  Times can also name words: pass a words file as a 4th argument (make_shot_cues.py --words-out format) together with
  a "words" map in PLAN.json, e.g. {"words": {"honestly": "honestly#1"}}, then use "honestly-0.4" in at/until.
"""
from __future__ import annotations

import json
import re
import sys

import numpy as np

import audio_common as ac

LOOP_XFADE = 3.0


def resolve(at, parts: dict) -> float:
    if isinstance(at, (int, float)):
        return float(at)
    m = re.fullmatch(r"\s*([A-Za-z0-9_]+)(\.end)?\s*([+-]\s*[0-9.]+)?\s*", str(at))
    if not m or m.group(1) not in parts:
        raise SystemExit(f"unknown time {at!r}")
    base = parts[m.group(1)][1 if m.group(2) else 0]
    return base + (float(m.group(3).replace(" ", "")) if m.group(3) else 0.0)


def fade(n: int, kind: str) -> np.ndarray:
    """Equal-power fade curve of n samples."""
    t = np.linspace(0.0, 1.0, max(n, 1))
    return np.sin(t * np.pi / 2) if kind == "in" else np.cos(t * np.pi / 2)


def fill(src: np.ndarray, start: int, n: int, sr: int) -> np.ndarray:
    """n samples of src from start, looping with an equal-power crossfade if src runs out."""
    out = np.zeros((n, src.shape[1]), dtype=np.float32)
    x = LOOP_XFADE and int(LOOP_XFADE * sr)
    pos, i = start, 0
    while i < n:
        take = min(n - i, len(src) - pos)
        if take <= 0:
            pos = 0
            continue
        seg = src[pos:pos + take].copy()
        if i > 0 and pos == 0 and x:
            k = min(x, len(seg), i)
            seg[:k] *= fade(k, "in")[:, None]
            out[i - k:i] *= fade(k, "out")[:, None]
            i -= k
        out[i:i + len(seg)] += seg[: n - i]
        i += len(seg)
        pos += take
    return out


def word_times(words: list, spec: str, lead: float) -> list[float]:
    """[start, end] in the final mix of the nth occurrence of a word ("honestly#1"), from a words file."""
    word, _, nth = spec.partition("#")
    hits = [w for w in words if re.sub(r"[^a-z0-9']", "", w[2].lower()) == word.lower()]
    k = int(nth or 1)
    if len(hits) < k:
        raise SystemExit(f"word {spec!r} not found")
    return [hits[k - 1][0] + lead, hits[k - 1][1] + lead]


def main() -> int:
    plan_p, parts_p, out_p = sys.argv[1:4]
    plan = json.load(open(plan_p, encoding="utf-8-sig"))
    pj = json.load(open(parts_p, encoding="utf-8-sig"))
    parts = dict(pj["parts"])
    if len(sys.argv) > 4:  # words of the voice timeline (no lead), e.g. make_shot_cues.py --words-out
        words = json.load(open(sys.argv[4], encoding="utf-8-sig"))
        for name, spec in plan.get("words", {}).items():
            parts[name] = word_times(words, spec, float(pj.get("lead", 0.0)))
    sr = ac.SR
    cues = plan["cues"]
    end = resolve(plan["end"], parts)
    n = int(end * sr)
    bed = np.zeros((n, 2), dtype=np.float32)
    starts = [resolve(c["at"], parts) for c in cues]
    for k, c in enumerate(cues):
        t0 = starts[k]
        t1 = end if k == len(cues) - 1 else starts[k + 1] + float(cues[k + 1].get("fade_in", 0.0))
        if "until" in c:  # stop early, leaving silence before the next cue (a planned silence drop)
            t1 = min(t1, resolve(c["until"], parts))
        i0, i1 = int(t0 * sr), min(n, int(t1 * sr))
        lufs = float(plan.get("lufs", -21)) + float(c.get("gain_db", 0.0))  # gain_db: this cue louder or softer
        src = ac.load(c["file"], channels=2, af=f"loudnorm=I={lufs}:TP=-6:LRA=7,aresample=48000")
        seg = fill(src, int(float(c.get("from", 0.0)) * sr), i1 - i0, sr)
        fi, fo = int(float(c.get("fade_in", 0.0)) * sr), int(float(c.get("fade_out", 0.0)) * sr)
        if k + 1 < len(cues) and "until" not in c:
            fo = max(fo, int(float(cues[k + 1].get("fade_in", 0.0)) * sr))  # crossfade length into the next cue
        if fi:
            seg[:fi] *= fade(min(fi, len(seg)), "in")[:, None]
        if fo:
            fo = min(fo, len(seg))
            seg[-fo:] *= fade(fo, "out")[:, None]
        bed[i0:i0 + len(seg)] += seg
        print(f"  {t0:7.2f} to {t1:7.2f} s  {c['file'].split('/')[-1].split(chr(92))[-1]} from {c.get('from', 0)} s")
    ac.save(out_p, bed)
    print(f"wrote {out_p} ({end:.1f} s)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
