"""Flodit PDF section 13 voice clarity: for each spoken sentence, the voice stem's level minus the music (or
"everything else") stem's level, both above 250 Hz, mean over the sentence. Target: at least 18 dB.

Usage: voice_clarity.py MIX_DIR [MIX_DIR ...]      (each dir holds voice_stem.wav and music_stem.wav)
Prints one line per dir (PASS or FAIL with the worst sentence) and every sentence under target.
"""
from __future__ import annotations

import argparse
import os

import audio_common as ac

TARGET = 18.0


def rows(voice_path: str, music_path: str, sents: list[tuple[float, float, str]]) -> list[tuple[float, float, str, float]]:
    # both channels, like FFmpeg volumedetect: folding wide stereo music to mono hides up to 3 dB of it
    v = ac.load(voice_path, channels=2, af=ac.HP250)
    m = ac.load(music_path, channels=2, af=ac.HP250)
    out = []
    for s, e, txt in sents:
        if e - s <= 0.3:
            continue
        i0, i1 = int(s * ac.SR), int(e * ac.SR)
        out.append((s, e, txt[:40], ac.db(v[i0:i1]) - ac.db(m[i0:i1])))
    return out


def check(d: str) -> tuple[bool, float, list]:
    voice, music = os.path.join(d, "voice_stem.wav"), os.path.join(d, "music_stem.wav")
    ws = ac.words(voice, vad=True)
    r = rows(voice, music, ac.sentences(ws))
    worst = min(x[3] for x in r)
    return worst >= TARGET, worst, r


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("dirs", nargs="+")
    a = ap.parse_args()
    bad = 0
    for d in a.dirs:
        ok, worst, r = check(d)
        bad += not ok
        print(f"{d}: {len(r)} sentences; worst clarity {worst:.1f} dB (target >= {TARGET:.0f}): {'PASS' if ok else 'FAIL'}")
        for s, e, txt, c in r:
            if c < TARGET:
                print(f"   {s:5.2f}-{e:5.2f}s {c:5.1f} dB  '{txt}'")
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
