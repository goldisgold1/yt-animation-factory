"""Last-resort clarity fix: dip the music only under the lines voice_clarity.py still fails, then check again.

Why (DC-02, 2026-12-19): after clarity_repair.py, one short line ("Give or take a lot.") still sat at 14.8 dB over the
music, under the 18 dB floor. clarity_repair measures phrase runs its own way and did not see it; voice_clarity.py did.
This tool takes voice_clarity's own failing lines and lowers music_stem.wav there (a short ramp each side), rebuilds
hook.wav as voice + music, and repeats until the check passes (3 rounds at most).

  python clarity_floor_dip.py MIX_DIR [--target 18.8] [--pad 0.25]

MIX_DIR holds voice_stem.wav, music_stem.wav and hook.wav (hook = voice + music, as mix_hook_ride.py writes it).
Exit 0 when voice_clarity.py passes, 1 otherwise.
"""
import argparse
import os
import re
import subprocess
import sys

import numpy as np
import soundfile as sf

HERE = os.path.dirname(os.path.abspath(__file__))
LINE = re.compile(r"^\s*([\d.]+)-([\d.]+)s\s+([\d.]+) dB")


def check(mix_dir):
    r = subprocess.run([sys.executable, os.path.join(HERE, "voice_clarity.py"), mix_dir], capture_output=True, text=True)
    out = r.stdout + r.stderr
    fails = [(float(m.group(1)), float(m.group(2)), float(m.group(3))) for m in map(LINE.match, out.splitlines()) if m]
    return r.returncode == 0, fails, out.strip().splitlines()[-1] if out.strip() else "?"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("mix_dir")
    ap.add_argument("--target", type=float, default=18.8)
    ap.add_argument("--pad", type=float, default=0.25)
    a = ap.parse_args()
    for rnd in range(3):
        ok, fails, last = check(a.mix_dir)
        print(f"round {rnd}: {last}")
        if ok:
            return 0
        v, sr = sf.read(os.path.join(a.mix_dir, "voice_stem.wav"))
        m, _ = sf.read(os.path.join(a.mix_dir, "music_stem.wav"))
        gain = np.ones(len(m))
        ramp = int(0.15 * sr)
        for t0, t1, db in fails:
            if db >= a.target:
                continue
            g = 10 ** (-(a.target - db + 0.5) / 20)
            i0, i1 = max(0, int((t0 - a.pad) * sr)), min(len(m), int((t1 + a.pad) * sr))
            env = np.full(i1 - i0, g)
            r = min(ramp, (i1 - i0) // 2)
            env[:r] = np.linspace(1, g, r)
            env[-r:] = np.linspace(g, 1, r)
            gain[i0:i1] = np.minimum(gain[i0:i1], env)
            print(f"  dip {a.target - db + 0.5:.1f} dB  {t0:.2f}-{t1:.2f}s (was {db:.1f} dB)")
        m = m * (gain[:, None] if m.ndim == 2 else gain)
        n = min(len(v), len(m))
        sub = sf.info(os.path.join(a.mix_dir, "hook.wav")).subtype   # keep the stems' own format
        sf.write(os.path.join(a.mix_dir, "music_stem.wav"), m, sr, subtype=sub)
        sf.write(os.path.join(a.mix_dir, "hook.wav"), np.clip(v[:n] + m[:n], -1, 1), sr, subtype=sub)
    ok, _, last = check(a.mix_dir)
    print(f"final: {last}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
