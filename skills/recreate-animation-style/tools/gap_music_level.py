"""How present the music is in the pauses: speech level minus music level in the gaps between words, above
250 Hz, measured on a finished MIX (works on a reference too, no stems needed).

MEASURED 2026-12-17: Space Race's Pluto hook (0 to 40 s) reads 11.1 dB; our sidechain-ducked DC-02 hook read
17 dB, which blind judges heard as "the music stays flat". If the reference ducks under speech, its true
voice-to-music ratio during speech is higher than this number; the number is about the pauses.

Usage: gap_music_level.py FILE [FILE ...] [--words-from VOICE_STEM]
"""
from __future__ import annotations

import argparse

import numpy as np

import audio_common as ac


def gap_level(x: np.ndarray, sr: int, ws: list, min_gap: float = 0.3) -> tuple[float, float]:
    """Return (speech minus gap-music dB, seconds of gap measured). x is mono, already above 250 Hz."""
    sp = np.zeros(len(x), bool)
    gp = np.zeros(len(x), bool)
    for w in ws:
        sp[int(w.start * sr):int(w.end * sr)] = True
    for a, b in zip(ws, ws[1:]):
        if b.start - a.end >= min_gap:
            gp[int((a.end + 0.08) * sr):int((b.start - 0.05) * sr)] = True
    return ac.db(x[sp]) - ac.db(x[gp]), gp.sum() / sr


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("files", nargs="+")
    ap.add_argument("--words-from", help="voice stem to take word timings from (default: the file itself)")
    ap.add_argument("--start", type=float, default=0.0)
    ap.add_argument("--dur", type=float, default=None)
    a = ap.parse_args()
    for f in a.files:
        inp = ["-ss", str(a.start)] + (["-t", str(a.dur)] if a.dur else [])
        x = ac.load(f, sr=16000, af=ac.HP250, input_args=inp)
        tmp = None
        if a.words_from:
            ws = ac.words(a.words_from)
        else:
            import tempfile, os
            tmp = tempfile.NamedTemporaryFile(suffix=".wav", delete=False).name
            ac.save(tmp, ac.load(f, sr=16000, input_args=inp), sr=16000)
            ws = ac.words(tmp)
            os.unlink(tmp)
        d, secs = gap_level(x, 16000, ws)
        print(f"{f}: speech minus gap music {d:.1f} dB ({secs:.1f} s of gaps)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
