"""Mix a hook (voice over a music bed) with a measured fader ride instead of a sidechain.

What it does, and why (DC-02 hook, 2026-12-17):
- A sidechain duck with a long release kept the bed buried through every pause; blind judges heard "the music
  stays flat". gap_music_level.py measured Space Race's bed at about 11 dB under the voice in the pauses, ours
  at 17 dB.
- A short-release sidechain swells inside sentences too (every comma) and breaks the Flodit clarity rule.
- So the ride is planned from the words: the music's upper band (> XO Hz) is held CLEAR dB under the voice
  across each whole sentence, from (RAMP + 0.05) s before its first word, measured the way voice_clarity.py
  measures it; between sentences and in the lead-in it rides up toward GAP dB under the voice's average level
  (at most +MAXUP dB of boost). The low band (bass pulse, < XO Hz, outside the clarity band) ducks at most
  LOW_DUCK dB, so the bed's pulse stays audible.
Settings that scored a median 4 of 5 against Space Race (3 blind judges): --music-lufs -21 --clear 20.5
--gap 11 --ramp 0.15 --hi-gain -2 --low-gain 3 --low-duck 2 --xo 120 --lead 3.0 (clarity 18.5 dB worst line).

Usage: mix_hook_ride.py VOICE MUSIC OUT_DIR [options]
Writes hook.wav, voice_stem.wav, music_stem.wav and hook.mp4 (black picture, for a Gemini listener).
Always run voice_clarity.py on OUT_DIR afterwards.
"""
from __future__ import annotations

import argparse
import os

import numpy as np

import audio_common as ac


def ride_envelope(n: int, sr: int, spans: list[tuple[float, float]], vh: np.ndarray, mh: np.ndarray,
                  clear: float, gap: float, ramp: float, maxup: float, tail: float = 0.12) -> np.ndarray:
    """Gain in dB per sample for the music's upper band. vh, mh: voice and music above 250 Hz (mono or stereo)."""
    pre = ramp + 0.05
    v_avg = float(np.mean([ac.db(vh[int(s * sr):int(e * sr)]) for s, e in spans]))
    regions = [(s - pre, e + tail, ac.db(vh[int(s * sr):int(e * sr)])) for s, e in spans]
    gaps, t = [], 0.0
    for s, e, _ in regions:
        if s > t:
            gaps.append((t, s))
        t = e
    gaps.append((t, n / sr))
    env = np.zeros(n, dtype=np.float64)

    def need_in(s, e, vdb):
        j0, j1 = max(0, int((s + pre) * sr)), min(n, int((e - tail) * sr))
        return min(0.0, (vdb - clear) - ac.db(mh[j0:j1])), j0, j1

    for s, e, vdb in regions:
        need, _, _ = need_in(s, e, vdb)
        env[max(0, int(s * sr)):min(n, int(e * sr))] = need
    for s, e in gaps:
        i0, i1 = max(0, int(s * sr)), min(n, int(e * sr))
        if i1 - i0 >= int(0.05 * sr):
            env[i0:i1] = min(maxup, (v_avg - gap) - ac.db(mh[i0:i1]))
    r = max(1, int(ramp * sr))
    env = np.convolve(env, np.ones(r) / r, mode="same")
    for s, e, vdb in regions:  # smoothing must never lift a sentence above its own target
        need, j0, j1 = need_in(s, e, vdb)
        env[j0:j1] = np.minimum(env[j0:j1], need)
    return env


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("voice"); ap.add_argument("music"); ap.add_argument("out")
    ap.add_argument("--lead", type=float, default=3.0, help="seconds of music before the first word")
    ap.add_argument("--dur", type=float, default=None, help="hook length (default: voice + lead + 3 s)")
    ap.add_argument("--music-lufs", type=float, default=-21)
    ap.add_argument("--clear", type=float, default=20.5)
    ap.add_argument("--gap", type=float, default=11.0)
    ap.add_argument("--maxup", type=float, default=4.0)
    ap.add_argument("--ramp", type=float, default=0.15)
    ap.add_argument("--hi-gain", type=float, default=-2.0)
    ap.add_argument("--low-gain", type=float, default=3.0)
    ap.add_argument("--low-duck", type=float, default=2.0)
    ap.add_argument("--xo", type=int, default=120)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    sr = ac.SR
    v_raw = ac.load(a.voice, channels=2, af="loudnorm=I=-16:TP=-2:LRA=7,aresample=48000")
    dur = a.dur or (len(v_raw) / sr + a.lead + 3.0)
    n = int(dur * sr)
    lead_n = int(a.lead * sr)
    voice = np.zeros((n, 2), dtype=np.float32)
    voice[lead_n:lead_n + len(v_raw)] = v_raw[: max(0, n - lead_n)]
    base = (f"atrim=0:{dur},loudnorm=I={a.music_lufs}:TP=-6:LRA=7,aresample=48000,"
            f"afade=t=in:d=1.0,afade=t=out:st={dur - 3}:d=3")

    def band(extra: str) -> np.ndarray:
        x = ac.load(a.music, channels=2, af=f"{base},{extra}")
        return np.pad(x, ((0, max(0, n - len(x))), (0, 0)))[:n]

    hi = band(f"highpass=f={a.xo}:poles=2,highpass=f={a.xo}:poles=2,equalizer=f=2500:t=q:w=0.8:g=-7,volume={a.hi_gain}dB")
    lo = band(f"lowpass=f={a.xo}:poles=2,lowpass=f={a.xo}:poles=2,volume={a.low_gain}dB")
    vstem = os.path.join(a.out, "voice_stem.wav")
    ac.save(vstem, voice)
    spans = [(s, e) for s, e, _ in ac.sentences(ac.words(vstem, vad=True))]
    vh = ac.filt(voice, ac.HP250)  # stereo, measured over both channels like voice_clarity.py
    mh = ac.filt(hi + lo, ac.HP250)
    env = ride_envelope(n, sr, spans, vh, mh, a.clear, a.gap, a.ramp, a.maxup)
    music = hi * (10 ** (env / 20))[:, None] + lo * (10 ** (np.maximum(env, -a.low_duck) / 20))[:, None]
    mix = voice + music
    peak = float(np.abs(mix).max())
    if peak > 0.89:  # about -1 dBFS sample peak; final loudness and true peak are set at master
        k = 0.89 / peak
        mix, music, voice = mix * k, music * k, voice * k
    ac.save(os.path.join(a.out, "hook.wav"), mix)
    ac.save(vstem, voice)
    ac.save(os.path.join(a.out, "music_stem.wav"), music)
    ac.black_mp4(os.path.join(a.out, "hook.wav"), os.path.join(a.out, "hook.mp4"))
    print(f"mixed {a.out}: {len(spans)} sentences held {a.clear} dB under the voice, pauses ride toward {a.gap} dB under; "
          f"now run voice_clarity.py {a.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
