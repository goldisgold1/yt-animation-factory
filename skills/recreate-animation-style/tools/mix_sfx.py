"""Lay sound effects on a finished voice-and-music mix, placed on word cues, kept under the voice.

Why (DC-02 pilot, 2026-12-17): a fresh judge scored our sound 2 of 5 against a competitor's 4, mainly because big
visual moments were silent (the orbits drawing, the map line, the slice closing, a giant impact). Effects must
support the picture without fighting the narrator, so every effect is ducked while the voice speaks.

Usage:
  python mix_sfx.py MIX.wav VOICE_STEM.wav SFX_PLAN.json CUES.json OUT.wav
SFX_PLAN.json: {"sfx_dir": "...", "events": [{"at": "slammed+0.1", "file": "rock_thud_low.wav", "gain_db": -14,
                 "fade_out": 0.4, "max_len": 2.0}, ...]}
  at: seconds, or a cue name with an optional +/- offset ("name.end" is the word's end), as in the shot lists.
  lowpass (optional): Hz; keeps only the effect's low end, so a loud rumble under a line does not mask the voice.
  weighting (optional): "A" measures rel_db A-weighted, as the ear hears it (use it for low thuds, rumbles, booms).
  rel_db (preferred): how loud the effect sounds against the mix where it lands: its loudest 0.1 s, after ducking,
    this many dB from the mix's level over the same stretch (-4 a big hit, -10 an accent, -14 a soft touch).
    Why (DC-02, 2026-12-18): gain_db is relative to the file, the vault's files differ by 40 dB, and measured in the
    mix 34 of 35 effects sat 18 to 68 dB under the bed: the whole effects layer was silent.
  gain_db: the old way, relative to the file; used only without rel_db.
CUES.json: either {"cues": {name: [start, end]}} (a shot list) or {name: [start, end]}.
Each effect is ducked by DUCK_DB where the voice stem is active (with a short release), so clarity is kept.
Prints where every effect landed. Run voice_clarity.py-style checks again on the result if levels change a lot.
"""
from __future__ import annotations

import json
import os
import re
import sys

import numpy as np

import audio_common as ac

DUCK_DB = -8.0
MAX_GAIN_DB = 18.0  # rel_db never raises an effect more than this
VOICE_GATE_DB = -45.0  # voice stem level (dBFS, 20 ms windows) above which the voice counts as speaking


def resolve(at, cues: dict) -> float:
    if isinstance(at, (int, float)):
        return float(at)
    m = re.fullmatch(r"\s*([A-Za-z0-9_]+)(\.end)?\s*([+-]\s*[0-9.]+)?\s*", str(at))
    if not m or m.group(1) not in cues:
        raise SystemExit(f"unknown time {at!r}")
    base = cues[m.group(1)][1 if m.group(2) else 0]
    return base + (float(m.group(3).replace(" ", "")) if m.group(3) else 0.0)


def voice_activity(voice: np.ndarray, sr: int) -> np.ndarray:
    """Per-sample 0..1 'voice is speaking' envelope with 50 ms attack and 250 ms release."""
    mono = np.abs(voice).mean(axis=1) if voice.ndim == 2 else np.abs(voice)
    w = int(0.02 * sr)
    n = len(mono) // w
    rms = np.sqrt(np.mean(mono[: n * w].reshape(n, w) ** 2, axis=1) + 1e-12)
    active = (20 * np.log10(rms) > VOICE_GATE_DB).astype(float)
    env = np.zeros_like(active)
    a, r = 1 - np.exp(-1 / 2.5), 1 - np.exp(-1 / 12.5)  # 20 ms steps: ~50 ms attack, ~250 ms release
    for i, x in enumerate(active):
        prev = env[i - 1] if i else 0.0
        env[i] = prev + (a if x > prev else r) * (x - prev)
    out = np.repeat(env, w)
    return np.pad(out, (0, max(0, len(mono) - len(out))), mode="edge")[: len(mono)]


def event_af(ev: dict) -> str | None:
    """The ffmpeg filter an effect is decoded through: `"lowpass": Hz` keeps only the low end (two stacked 12 dB/octave
    stages). Why (DC-02 v3.3): a launch rumble raised enough to be heard masked the line over it above 250 Hz
    (clarity 17.6 dB); low-passed at 200 Hz it still rumbles and leaves the voice band alone."""
    lp = ev.get("lowpass")
    return f"lowpass=f={lp},lowpass=f={lp}" if lp else None


def _db(x: np.ndarray) -> float:
    return float(20 * np.log10(np.sqrt(np.mean(np.square(x))) + 1e-12))


def a_weighting(sr: int):
    """IEC 61672 A-weighting as a digital filter (b, a) for lfilter."""
    from scipy.signal import bilinear
    f1, f2, f3, f4 = 20.598997, 107.65265, 737.86223, 12194.217
    num = [(2 * np.pi * f4) ** 2 * (10 ** (1.9997 / 20)), 0, 0, 0, 0]
    den = np.polymul([1, 4 * np.pi * f4, (2 * np.pi * f4) ** 2], [1, 4 * np.pi * f1, (2 * np.pi * f1) ** 2])
    den = np.polymul(np.polymul(den, [1, 2 * np.pi * f3]), [1, 2 * np.pi * f2])
    return bilinear(num, den, sr)


def level_gain_db(snd: np.ndarray, duck: np.ndarray, bed: np.ndarray, sr: int, rel_db: float, weighting: str = "") -> float:
    """The gain that puts the effect's loudest 0.1 s, after ducking, rel_db from the bed over the same stretch.
    snd, duck and bed are mono and aligned (duck and bed may be shorter than snd near the end of the mix).
    weighting "A": both are A-weighted first, so rel_db is how loud the effect is to the ear. Why (DC-02, 2026-12-19):
    with flat levels the low thuds and booms all reached their targets on paper and sat about 21 dB(A) under the mix,
    and the final mix listener heard the effects layer as missing."""
    n = min(len(snd), len(duck), len(bed))
    fx = snd[:n] * duck[:n]
    if weighting.upper() == "A":
        from scipy.signal import lfilter
        b, a = a_weighting(sr)
        fx = lfilter(b, a, fx)
        bed = lfilter(b, a, bed[:n])
    w = max(1, min(n, int(0.1 * sr)))
    e = np.convolve(np.square(fx), np.ones(w) / w, "valid")
    loud = float(10 * np.log10(e.max() + 1e-24))
    return rel_db - (loud - _db(bed[:n]))


def main() -> int:
    mix_p, voice_p, plan_p, cues_p, out_p = sys.argv[1:6]
    # --bed: the mix rel_db is measured against (default MIX). Laying the same plan on a music stem for a clarity
    # check must pass the full mix here, or the two runs would give the effects different gains.
    bed_p = sys.argv[sys.argv.index("--bed") + 1] if "--bed" in sys.argv else mix_p
    sr = ac.SR
    mix = ac.load(mix_p, channels=2)
    voice = ac.load(voice_p, channels=2)
    n = len(mix)
    # the channel average in both cases (ffmpeg's own mono fold is about 3 dB louder, which shifted every gain)
    bed = ac.load(bed_p, channels=2)[:n].mean(axis=1) if bed_p != mix_p else mix.mean(axis=1)
    plan = json.load(open(plan_p, encoding="utf-8-sig"))
    c = json.load(open(cues_p, encoding="utf-8-sig"))
    cues = c.get("cues", c)
    act = voice_activity(voice[:n] if len(voice) >= n else np.pad(voice, ((0, n - len(voice)), (0, 0))), sr)
    duck = 10 ** ((DUCK_DB * act) / 20)
    fx = np.zeros_like(mix)
    for ev in plan["events"]:
        t = resolve(ev["at"], cues)
        snd = ac.load(os.path.join(plan["sfx_dir"], ev["file"]), channels=2, af=event_af(ev))
        max_len = ev.get("max_len")
        if max_len:
            snd = snd[: int(max_len * sr)]
        fo = int(ev.get("fade_out", 0.0) * sr)
        if fo and fo < len(snd):
            snd[-fo:] *= np.linspace(1, 0, fo)[:, None]
        i0 = int(t * sr)
        if i0 >= n:
            print(f"  skipped {ev['file']} at {t:.2f} s (after the end)")
            continue
        i1 = min(n, i0 + len(snd))
        if "rel_db" in ev:
            gain = level_gain_db(snd.mean(axis=1), duck[i0:i1], bed[i0:i1], sr, float(ev["rel_db"]), ev.get("weighting", ""))
            gain = min(gain, MAX_GAIN_DB)  # past this the file's own noise comes up with it: pick a louder file
            how = f"{gain:+.1f} dB for {ev['rel_db']:+g} dB{'(A)' if ev.get('weighting') else ''} against the mix"
        else:
            gain = float(ev.get("gain_db", -12))
            how = f"{gain:+.0f} dB"
        snd = snd * 10 ** (gain / 20)
        fx[i0:i1] += snd[: i1 - i0]
        print(f"  {t:6.2f} s  {ev['file']:28s} {how}  ({ev.get('why', '')})")
    out = mix + fx * duck[:, None]
    peak = float(np.abs(out).max())
    if peak > 0.89:
        out *= 0.89 / peak
        print(f"  peak scaled by {20 * np.log10(0.89 / peak):+.1f} dB")
    ac.save(out_p, out)
    print(f"wrote {out_p}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
