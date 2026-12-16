"""Build a blind music lineup for a listener: the reference hook first, then N candidate excerpts in shuffled
order, each loudness-matched, with 2 s of silence between. The listener ranks them by FIT; the key (which
excerpt is which track) is written OUTSIDE the folder the listener gets.

How it was used (DC-02, 2026-12-17): three lineups of 7 to 10 library excerpts, ranked by a fresh Gemini
against Space Race's Pluto hook. It found "Song of Mirrors" (5/5), which then carried the hook to 4/5.

Usage: music_lineup.py --ref REF_VIDEO --ref-start 0 --ref-dur 40 --out DIR TRACK@START [TRACK@START ...]
  Writes DIR/checker/lineup.mp4 (black picture), DIR/LINEUP_KEY_DO_NOT_GIVE_TO_CHECKER.json, and prints the
  prompt timestamps. Give the listener only DIR/checker.
"""
from __future__ import annotations

import argparse
import json
import os
import random
import subprocess

import audio_common as ac

SEG, GAP = 45.0, 2.0


def schedule(ref_dur: float, n: int, seg: float = SEG, gap: float = GAP) -> list[float]:
    """Start time of each excerpt in the lineup."""
    return [ref_dur + gap + i * (seg + gap) for i in range(n)]


def mmss(t: float) -> str:
    return f"{int(t // 60)}:{int(t % 60):02d}"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--ref", required=True)
    ap.add_argument("--ref-start", type=float, default=0.0)
    ap.add_argument("--ref-dur", type=float, default=40.0)
    ap.add_argument("--out", required=True)
    ap.add_argument("--seed", type=int, default=None)
    ap.add_argument("cands", nargs="+", help="TRACK@START_SECONDS")
    a = ap.parse_args()
    cands = [(c.rsplit("@", 1)[0], float(c.rsplit("@", 1)[1])) for c in a.cands]
    random.Random(a.seed).shuffle(cands)
    work = os.path.join(a.out, "work")
    chk = os.path.join(a.out, "checker")
    os.makedirs(work, exist_ok=True)
    os.makedirs(chk, exist_ok=True)
    tail = "aresample=48000,aformat=channel_layouts=stereo"
    parts = [os.path.join(work, "00_ref.wav")]
    subprocess.run([ac.FFMPEG, "-y", "-v", "error", "-ss", str(a.ref_start), "-t", str(a.ref_dur), "-i", a.ref, "-vn",
                    "-af", f"loudnorm=I=-18:TP=-2,{tail}", parts[0]], check=True)
    sil = os.path.join(work, "sil.wav")
    subprocess.run([ac.FFMPEG, "-y", "-v", "error", "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo", "-t", str(GAP), sil], check=True)
    starts = schedule(a.ref_dur, len(cands))
    key = {}
    for i, ((f, s), t) in enumerate(zip(cands, starts), 1):
        o = os.path.join(work, f"{i:02d}.wav")
        subprocess.run([ac.FFMPEG, "-y", "-v", "error", "-ss", str(s), "-t", str(SEG), "-i", f, "-af",
                        f"loudnorm=I=-20:TP=-2,{tail},afade=t=in:d=0.5,afade=t=out:st={SEG - 1.5}:d=1.5", o], check=True)
        parts += [sil, o]
        key[f"Excerpt {i}"] = {"file": f, "start_s": s, "lineup_at": f"{mmss(t)}-{mmss(t + SEG)}"}
    lst = os.path.join(work, "list.txt")
    with open(lst, "w", encoding="utf-8") as fh:
        fh.write("".join(f"file '{p}'\n" for p in parts))
    wav = os.path.join(work, "lineup.wav")
    subprocess.run([ac.FFMPEG, "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", wav], check=True)
    ac.black_mp4(wav, os.path.join(chk, "lineup.mp4"))
    with open(os.path.join(a.out, "LINEUP_KEY_DO_NOT_GIVE_TO_CHECKER.json"), "w", encoding="utf-8") as fh:
        json.dump(key, fh, indent=1)
    print(f"lineup: {os.path.join(chk, 'lineup.mp4')} (reference 0:00-{mmss(a.ref_dur)})")
    print("excerpt starts for the prompt: " + ", ".join(f"{i} at {mmss(t)}" for i, t in enumerate(starts, 1)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
