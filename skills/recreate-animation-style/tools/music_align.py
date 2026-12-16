"""Cut a music excerpt so the track's drop (from music_drop.py) lands just before a sentence start about
TARGET s into the hook. If the drop comes too early in the track, the voice starts sooner (a shorter
lead-in, never under 2 s) or the next-best sentence is used.

Usage: music_align.py VOICE TRACK DROP_S OUT.wav [--lead 3.0] [--target 20] [--pre 0.25] [--word because]
  VOICE: the edited voice (after voice_debreath.py), not yet delayed by the lead-in.
  --word: pin the drop to the sentence starting with this word (Whisper sometimes misses a full stop).
Prints the sentence, the track offset and the LEAD to pass to mix_hook_ride.py.
"""
from __future__ import annotations

import argparse
import re
import subprocess

import audio_common as ac


MIN_LEAD = 2.0


def starts_of(ws: list, word: str | None = None) -> list:
    starts = [ws[0]] + [b for a, b in zip(ws, ws[1:]) if re.search(r"[.?!]$", a.word.strip())]
    if word:
        starts = [w for w in ws if w.word.strip().lower().strip(".,") == word.lower()] or starts
    return starts


def choose(ws: list, lead: float, target: float, word: str | None = None):
    return min(starts_of(ws, word), key=lambda w: abs(w.start + lead - target))


def offset_for(drop: float, sentence_start: float, lead: float, pre: float) -> tuple[float, float]:
    """Return (track offset, lead) so the drop lands `pre` s before the sentence. The music starts at hook 0,
    so a drop that comes too early in the track can only be met by starting the voice sooner (a shorter lead)."""
    off = drop - (sentence_start + lead - pre)
    if off < 0:
        return 0.0, lead + off
    return off, lead


def plan(ws: list, drop: float, lead: float, target: float, pre: float, word: str | None = None,
         min_lead: float = MIN_LEAD):
    """Pick the sentence nearest the target whose alignment keeps the lead-in at least min_lead."""
    for w in sorted(starts_of(ws, word), key=lambda w: abs(w.start + lead - target)):
        off, new_lead = offset_for(drop, w.start, lead, pre)
        if new_lead >= min_lead:
            return w, off, new_lead
    raise SystemExit(f"no sentence can take a drop at {drop}s with a lead-in of at least {min_lead}s; pick another part of the track")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("voice")
    ap.add_argument("track")
    ap.add_argument("drop", type=float)
    ap.add_argument("out")
    ap.add_argument("--lead", type=float, default=3.0)
    ap.add_argument("--target", type=float, default=20.0)
    ap.add_argument("--pre", type=float, default=0.25)
    ap.add_argument("--word")
    ap.add_argument("--length", type=float, default=50.0)
    a = ap.parse_args()
    best, off, lead = plan(ac.words(a.voice), a.drop, a.lead, a.target, a.pre, a.word)
    subprocess.run([ac.FFMPEG, "-y", "-v", "error", "-ss", f"{off:.3f}", "-t", str(a.length), "-i", a.track, a.out], check=True)
    print(f"drop at hook {best.start + lead - a.pre:.2f}s, just before '{best.word.strip()}' ({best.start + lead:.2f}s); "
          f"track offset {off:.2f}s; LEAD={lead:.2f}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
