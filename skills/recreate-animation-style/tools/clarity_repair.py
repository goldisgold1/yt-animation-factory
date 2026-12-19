"""Dip the music under any line that misses the voice clarity target, measured exactly as voice_clarity.py does.

Why (DC-02 soundtrack v5, 2026-12-18): mix_hook_ride.py holds the music under each sentence it finds and lets it
rise in the gaps. Its own Whisper pass can split or miss a short line differently from the clarity check ("That's
odd." was treated as a gap; "The diamonds are safe, and they might matter." as two sentences with a gap between),
so the music rose 3 to 4 dB inside lines the check counts as one, and they failed at 16.5 to 17.5 dB. Raising the
hold everywhere (20.5 to 22 dB) barely helped and changes the approved sound. This pass leaves the approved ride
alone and only dips the music by the shortfall (plus a small margin) under the failing lines, with short ramps.
It takes the lines from voice_clarity.check() itself and repeats until they pass: a first version ran its own
Whisper split and saw "That's odd, because ..." as one line where the check saw "That's odd." alone, so it fixed
the wrong lines. It never rewrites the voice stem (a rescaled file can change Whisper's split).

Usage: clarity_repair.py MIX_DIR [--target 18] [--margin 0.5]
MIX_DIR holds voice_stem.wav, music_stem.wav and hook.wav (mix_hook_ride.py output). Rewrites music_stem.wav,
hook.wav and hook.mp4, and prints every line it dipped. Run voice_clarity.py on MIX_DIR afterwards.
"""
from __future__ import annotations

import argparse
import os

import numpy as np

import audio_common as ac

RAMP = 0.12  # seconds of raised-cosine ramp on each side of a dip
PAD = 0.05   # seconds the full dip extends past the line's first and last word


FRAME = 0.02       # seconds per energy frame
VOICED_DB = -45.0  # voice stem level (dBFS, above 250 Hz) that counts as speech, as in mix_sfx.py
MIN_PAUSE = 0.15   # shorter silences stay inside a phrase
MAX_INNER = 0.8    # a sentence may hold pauses up to this long (commas, breaths)
MAX_SPAN, MAX_PHRASES = 14.0, 8


def phrases(vh: np.ndarray, sr: int) -> list[tuple[float, float]]:
    """Spoken phrases from the voice stem's own energy: deterministic, unlike a Whisper sentence split."""
    hop = int(FRAME * sr)
    p = (vh.astype(np.float64) ** 2).mean(axis=1) if vh.ndim == 2 else vh.astype(np.float64) ** 2
    nf = len(p) // hop
    lvl = 10 * np.log10(p[: nf * hop].reshape(nf, hop).mean(axis=1) + 1e-12)
    voiced = lvl > VOICED_DB
    out, start, last = [], None, None
    for i, v in enumerate(voiced):
        t = i * FRAME
        if v:
            if start is None:
                start = t
            elif t - last > MIN_PAUSE:
                out.append((start, last))
                start = t
            last = t + FRAME
    if start is not None:
        out.append((start, last))
    return [(s, e) for s, e in out if e - s >= 0.2]


def phrase_runs(ph: list[tuple[float, float]]) -> list[tuple[float, float]]:
    """Every run of consecutive phrases a sentence could span: inner pauses <= MAX_INNER, at most MAX_PHRASES
    phrases and MAX_SPAN seconds. Any Whisper sentence (split at pauses) is one of these, give or take its edges."""
    runs = []
    for i in range(len(ph)):
        for j in range(i, min(len(ph), i + MAX_PHRASES)):
            if j > i and ph[j][0] - ph[j - 1][1] > MAX_INNER:
                break
            if ph[j][1] - ph[i][0] > MAX_SPAN:
                break
            runs.append((ph[i][0], ph[j][1]))
    return runs


def dips(n: int, sr: int, fixes: list[tuple[float, float, float]]) -> np.ndarray:
    """Gain in dB per sample: 0 everywhere, -depth over each (start, end, depth) with raised-cosine ramps.
    Overlapping dips keep the deeper one."""
    env = np.zeros(n, dtype=np.float64)
    r = max(1, int(RAMP * sr))
    for s, e, depth in fixes:
        i0, i1 = max(0, int((s - PAD) * sr)), min(n, int((e + PAD) * sr))
        seg = np.full(i1 - i0, -depth)
        a0 = max(0, i0 - r)
        up = -depth * 0.5 * (1 - np.cos(np.linspace(0, np.pi, i0 - a0))) if i0 > a0 else np.zeros(0)
        b1 = min(n, i1 + r)
        down = -depth * 0.5 * (1 + np.cos(np.linspace(0, np.pi, b1 - i1))) if b1 > i1 else np.zeros(0)
        env[a0:i0] = np.minimum(env[a0:i0], up)
        env[i0:i1] = np.minimum(env[i0:i1], seg)
        env[i1:b1] = np.minimum(env[i1:b1], down)
    return env


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("mix_dir")
    ap.add_argument("--target", type=float, default=18.0)
    ap.add_argument("--margin", type=float, default=0.5)
    ap.add_argument("--rounds", type=int, default=4)
    ap.add_argument("--extra", nargs="*", default=[], metavar="START-END",
                    help="extra spans (s) to hold to the target as if they were lines: short sentences that Whisper "
                         "sometimes merges into the next one (DC-02: 'That's odd.' was split alone in one run, "
                         "merged in the next, so it was dipped once and missed once)")
    a = ap.parse_args()
    from voice_clarity import check  # the checker's own lines and measurement, so the two always agree

    sr = ac.SR
    vp, mp = os.path.join(a.mix_dir, "voice_stem.wav"), os.path.join(a.mix_dir, "music_stem.wav")
    voice = ac.load(vp, channels=2)  # never rewritten here: a changed voice file can change Whisper's split
    music = ac.load(mp, channels=2)
    n = min(len(voice), len(music))
    voice, music = voice[:n], music[:n]
    extra = [tuple(float(x) for x in span.split("-")) for span in a.extra]
    vh = ac.filt(voice, ac.HP250)
    runs = phrase_runs(phrases(vh, sr))  # split-independent: every sentence the checker could form
    print(f"  {len(runs)} phrase runs held to {a.target + a.margin} dB, plus the checker's own lines")
    total = 0
    for rnd in range(1, a.rounds + 1):
        _, worst, rows = check(a.mix_dir)
        mh = ac.filt(music, ac.HP250)
        for s, e in extra + runs:  # measured exactly like a line in voice_clarity.rows()
            i0, i1 = int(s * sr), int(e * sr)
            c = ac.db(vh[i0:i1]) - ac.db(mh[i0:i1])
            if c < a.target + a.margin:
                rows.append((s, e, f"(span {s:.2f}-{e:.2f})", c))
        # 0.05 dB slack: without it, lines that already sit at the target get re-dipped by rounding noise each round
        fixes = [(s, e, a.target + a.margin - c) for s, e, _, c in rows if c < a.target + a.margin - 0.05]
        if not fixes:
            break
        for (s, e, depth), (_, _, txt, c) in zip(fixes, [r for r in rows if r[3] < a.target + a.margin - 0.05]):
            print(f"  round {rnd}: dip {depth:4.1f} dB  {s:7.2f}-{e:7.2f}s  was {c:5.1f} dB  '{txt}'")
        music = music * (10 ** (dips(n, sr, fixes) / 20))[:, None]
        ac.save(mp, music)
        total += len(fixes)
    if not total:
        print(f"{a.mix_dir}: every line already at {a.target + a.margin} dB or more; nothing changed")
        return 0
    mix = voice + music
    peak = float(np.abs(mix).max())
    if peak > 0.89:  # same ceiling as mix_hook_ride.py; only the mix is scaled, the stems keep their ratio
        mix = mix * (0.89 / peak)
    ac.save(os.path.join(a.mix_dir, "hook.wav"), mix)
    ac.black_mp4(os.path.join(a.mix_dir, "hook.wav"), os.path.join(a.mix_dir, "hook.mp4"))
    print(f"{a.mix_dir}: {total} dip(s) over {rnd} round(s); now run voice_clarity.py {a.mix_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
