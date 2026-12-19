"""Join narration takes (hook + chapter takes) into one voice track with planned gaps, and record where each starts.

Why (DC-02 full episode, 2026-12-17): the approved hook take is reused and the body comes in a few takes split at
chapter breaks. mix_hook_ride.py rides music under ONE voice file, so the takes are joined first: each take is
levelled to -16 LUFS on its own (as in the pilot), its leading and trailing silence is trimmed, and a planned gap
goes between the last word of one take and the first word of the next. Nothing inside a take is cut or sped up.

Usage:
  python assemble_narration.py PLAN.json OUT_DIR
PLAN.json:
  {"lead": 3.0,                       # seconds of music before the first word in the final mix (mix_hook_ride --lead)
   "parts": [{"name": "hook", "file": ".../a6_db.wav", "gap_after": 1.35},
             {"name": "body_01", "file": ".../body_01.wav", "gap_after": 1.2,
              "pauses": [{"at": 4.8, "add": 0.9}]}, ...]}
  pauses (optional): extra silence inside a take at a sentence break, "at" in seconds of the trimmed take (a word's
  end time in the first assembly's words minus the part's start; see add_pauses).
Writes OUT_DIR/voice_timeline.wav (starts at the first word) and OUT_DIR/parts.json:
  {"lead": 3.0, "parts": {"hook": [start, end], ...}}  times in the FINAL mix (lead included), for cue plans.
"""
from __future__ import annotations

import json
import os
import sys

import numpy as np

import audio_common as ac

SILENCE_DB = -48.0  # the skill's floor: quieter than this counts as silence at a take's edges


def edges(x: np.ndarray, sr: int, floor_db: float = SILENCE_DB, win: float = 0.01) -> tuple[int, int]:
    """First and last sample of sound above floor_db (20 ms windows), padded by one window."""
    mono = np.abs(x).mean(axis=1) if x.ndim == 2 else np.abs(x)
    w = max(1, int(win * sr))
    n = len(mono) // w
    if n == 0:
        return 0, len(mono)
    rms = np.sqrt(np.mean(mono[: n * w].reshape(n, w) ** 2, axis=1) + 1e-12)
    loud = np.where(20 * np.log10(rms) > floor_db)[0]
    if len(loud) == 0:
        return 0, len(mono)
    return max(0, (loud[0] - 1) * w), min(len(mono), (loud[-1] + 2) * w)


def add_pauses(x: np.ndarray, sr: int, pauses: list[dict], search: float = 0.25) -> np.ndarray:
    """Insert silence inside a take, each at the quietest 10 ms point within +/- search s of its "at" (take seconds).

    For a planned breath at a chapter turn that the take ran too tight (DC-02 listen check: the music needed room
    after "jacket" and around "Honestly, nobody knows yet."). Only ever aim these at pauses between sentences."""
    mono = np.abs(x).mean(axis=1) if x.ndim == 2 else np.abs(x)
    w = max(1, int(0.01 * sr))
    cuts = []
    for p in pauses:
        c = int(float(p["at"]) * sr)
        lo, hi = max(0, c - int(search * sr)), min(len(mono) - w, c + int(search * sr))
        starts = list(range(lo, max(lo + 1, hi), w))
        best = min(starts, key=lambda s: float(np.mean(mono[s:s + w] ** 2)))
        cuts.append((best + w // 2, int(float(p["add"]) * sr)))
    for pos, n in sorted(cuts, reverse=True):
        pad = np.zeros((n,) + x.shape[1:], dtype=x.dtype)
        x = np.concatenate([x[:pos], pad, x[pos:]])
    return x


def layout(lengths: list[float], gaps: list[float], lead: float) -> list[tuple[float, float]]:
    """Start and end of each part in the final mix, given part lengths and the gap after each part."""
    out, t = [], lead
    for length, gap in zip(lengths, gaps):
        out.append((round(t, 3), round(t + length, 3)))
        t += length + gap
    return out


def main() -> int:
    plan_p, out_dir = sys.argv[1:3]
    os.makedirs(out_dir, exist_ok=True)
    plan = json.load(open(plan_p, encoding="utf-8-sig"))
    sr, lead = ac.SR, float(plan.get("lead", 3.0))
    takes, names, gaps = [], [], []
    for p in plan["parts"]:
        x = ac.load(p["file"], channels=2, af="loudnorm=I=-16:TP=-2:LRA=7,aresample=48000")
        i0, i1 = edges(x, sr)
        x = x[i0:i1]
        if p.get("pauses"):  # "at" is seconds in the trimmed take, e.g. from a first assembly's word times
            x = add_pauses(x, sr, p["pauses"])
        takes.append(x)
        names.append(p["name"])
        gaps.append(float(p.get("gap_after", 1.0)))
        print(f"  {p['name']:10s} {len(x) / sr:6.2f} s, trimmed to {(i1 - i0) / sr:6.2f} s")
    spans = layout([len(t) / sr for t in takes], gaps, lead)
    total = int(round((spans[-1][1] - lead) * sr)) + 1
    voice = np.zeros((total, 2), dtype=np.float32)
    for x, (s, _) in zip(takes, spans):
        i = int(round((s - lead) * sr))
        voice[i:i + len(x)] += x[: total - i]
    ac.save(os.path.join(out_dir, "voice_timeline.wav"), voice)
    json.dump({"lead": lead, "parts": {n: list(s) for n, s in zip(names, spans)}},
              open(os.path.join(out_dir, "parts.json"), "w", encoding="utf-8"), indent=1)
    print(f"wrote {out_dir}/voice_timeline.wav ({total / sr:.1f} s of voice; the mix ends about {spans[-1][1] + 3:.1f} s)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
