"""Make original space-documentary sound effects in code: no downloads, no licence to clear.

Why (DC-02, 2026-12-19): the final mix listener heard the effects layer as "barely audible" at every physical moment,
though each effect was placed at its target level. The library's impacts were soft sub-bass thuds (most of their
energy under 80 Hz), which phones and headphones barely reproduce; the main thud also hit mix_sfx.py's +18 dB limit.
These effects carry their weight in the 150 Hz to 4 kHz range the ear and small speakers hear, with a low body under it.

Usage: python synth_sfx.py OUT_DIR [--seed 7]
Writes 48 kHz stereo 24-bit WAVs:
  impact_mid.wav       about 6 s  a hit: low swell, warm 80-250 Hz body, low crunch, dark hall tail
  rock_rumble_mid.wav  about 6 s  low grinding and scrapes (cliffs, a crust shoving up), high-passed at 30 Hz
  orbit_whoosh.wav     about 6.5 s  a slow dark pass-by with a small Doppler glide
  radar_ping.wav       about 6.5 s  a warm ping and a dark diffuse return about 1 s later
Results (DC-02, 2026-12-19, two fresh blind listeners, score out of 5 for a calm space documentary): v1 impact 2,
rumble 1, whoosh 2, ping 2; v2 impact 2, rumble 2, whoosh 3, ping 1. Only orbit_whoosh is used. Code-made hits read as
"muffled cannon" or "submarine sonar cliche"; prefer real recorded effects, level-fixed (see build_v8_audio.py SWAP).
Deterministic for a given seed. Levels are normalised to -3 dBFS peak; mix_sfx.py sets the level in the mix (rel_db).
"""
import argparse
import os

import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfilt

SR = 48000


def bp(x, lo, hi, order=4):
    return sosfilt(butter(order, [lo, hi], btype="band", fs=SR, output="sos"), x)


def lp(x, hi, order=4):
    return sosfilt(butter(order, hi, btype="low", fs=SR, output="sos"), x)


def env_exp(n, tau_s, attack_s=0.002):
    t = np.arange(n) / SR
    a = np.clip(t / max(attack_s, 1e-4), 0, 1)
    return a * np.exp(-t / tau_s)


def stereo(x, rng, width=0.15):
    """Two slightly different channels: the same sound with a small decorrelated part."""
    d = lp(rng.standard_normal(len(x)), 4000) * np.max(np.abs(x)) * 0.02
    return np.stack([x + width * d, x - width * d], axis=1)


def norm(x, peak_db=-3.0):
    return x * (10 ** (peak_db / 20) / (np.max(np.abs(x)) + 1e-12))


def fade_out(x, s=0.25):
    n = int(s * SR)
    x[-n:] *= np.linspace(1, 0, n)[:, None] if x.ndim == 2 else np.linspace(1, 0, n)
    return x


def hp(x, lo, order=4):
    return sosfilt(butter(order, lo, btype="high", fs=SR, output="sos"), x)


def dark_reverb(x, rng, seconds=3.5, tone=1800, pre=0.02, wet=0.55):
    """Convolve with a synthetic dark hall: decaying stereo noise, low-passed, with a short pre-delay."""
    n = int(seconds * SR)
    t = np.arange(n) / SR
    ir = np.stack([lp(rng.standard_normal(n), tone) * np.exp(-t / (seconds / 5)) for _ in range(2)], axis=1)
    ir[: int(pre * SR)] = 0
    ir /= np.sqrt((ir ** 2).sum(axis=0, keepdims=True)) + 1e-12
    mono = x.mean(axis=1) if x.ndim == 2 else x
    from scipy.signal import fftconvolve
    tail = np.stack([fftconvolve(mono, ir[:, c])[: len(mono) + n] for c in range(2)], axis=1)
    dry = np.zeros_like(tail)
    dry[: len(mono)] = x if x.ndim == 2 else np.stack([x, x], axis=1)
    return (1 - wet) * dry + wet * tail * (np.max(np.abs(dry)) / (np.max(np.abs(tail)) + 1e-12))


def impact(rng):
    """v2 after the listener (2026-12-19): warm 80-250 Hz body, no dry crackle or late pops, a dark hall tail."""
    n = int(1.6 * SR)
    t = np.arange(n) / SR
    swell = lp(rng.standard_normal(n), 300) * np.clip((t - 0.0) / 0.25, 0, 1) * np.exp(-np.maximum(0, t - 0.25) / 0.08) * 0.25
    hit_t = t - 0.25
    on = hit_t >= 0
    body_noise = np.zeros(n); body_noise[on] = bp(rng.standard_normal(on.sum()), 45, 260)[: on.sum()]
    body_noise *= np.where(on, np.exp(-np.maximum(hit_t, 0) / 0.5) * np.clip(hit_t / 0.01, 0, 1), 0)
    f = 70 - 25 * (1 - np.exp(-np.maximum(hit_t, 0) / 0.3))
    sine = np.where(on, np.tanh(2.2 * np.sin(2 * np.pi * np.cumsum(f) / SR)), 0) * np.where(on, np.exp(-np.maximum(hit_t, 0) / 0.6), 0)
    crunch = np.zeros(n); crunch[on] = lp(bp(rng.standard_normal(on.sum()), 150, 1200), 900)[: on.sum()]
    crunch *= np.where(on, np.exp(-np.maximum(hit_t, 0) / 0.12) * np.clip(hit_t / 0.004, 0, 1), 0)
    x = 0.35 * swell + 1.0 * body_noise / (np.std(body_noise) + 1e-9) * 0.25 + 0.7 * sine + 0.6 * crunch / (np.std(crunch) + 1e-9) * 0.2
    x = hp(x, 30)
    y = dark_reverb(stereo(x, rng, 0.2), rng, seconds=4.5, tone=1200, wet=0.5)
    return fade_out(norm(y), 0.8)


def rumble(rng):
    """v2: high-passed at 30 Hz (v1 drifted below 20 Hz), continuous low grinding, scrapes low-passed, dark hall."""
    n = int(3.2 * SR)
    t = np.arange(n) / SR
    brown = hp(np.cumsum(rng.standard_normal(n)), 30, order=6)
    grind = bp(brown, 40, 400)
    grind /= np.std(grind) + 1e-9
    grind *= 0.6 + 0.4 * np.abs(np.sin(2 * np.pi * 1.7 * t + rng.uniform(0, 6)))
    scrape = np.zeros(n)
    for _ in range(10):
        at = int(SR * rng.uniform(0.2, 2.4)); L = int(SR * rng.uniform(0.15, 0.5))
        seg = bp(rng.standard_normal(L), 180, 1400) * np.hanning(L)
        scrape[at:at + L] += seg[: max(0, min(L, n - at))] * rng.uniform(0.4, 1.0)
    scrape = lp(scrape, 1500)
    scrape /= np.std(scrape) + 1e-9
    shape = np.clip(t / 0.5, 0, 1) * np.clip((3.2 - t) / 1.2, 0, 1)
    x = hp((0.8 * grind + 0.35 * scrape) * shape, 30)
    y = dark_reverb(stereo(x, rng, 0.35), rng, seconds=3.0, tone=1000, wet=0.4)
    return fade_out(norm(y), 0.8)


def whoosh(rng):
    """v2: 4 s, dark (low-passed noise 120 to 600 Hz), a low hum with a small Doppler glide, panned, dark hall."""
    n = int(4.0 * SR)
    t = np.arange(n) / SR
    noise = np.cumsum(rng.standard_normal(n)); noise = hp(noise, 30)
    out = np.zeros(n); hop = 2048
    for i in range(0, n, hop):
        u = i / n
        c = 150 + 450 * np.sin(np.pi * u) ** 2
        seg = lp(noise[max(0, i - 8192):i + hop], c, order=2)[-hop:]
        out[i:i + len(seg)] = seg[: min(hop, n - i)]
    out /= np.std(out) + 1e-9
    f = 72 * 2 ** (-(2.5 / 12) * (1 / (1 + np.exp(-(t - 2.0) * 3))))  # glides down 2.5 semitones past the middle
    hum = np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.5 + 0.2 * np.sin(2 * np.pi * np.cumsum(2 * f) / SR)
    shape = np.sin(np.pi * np.clip(t / 4.0, 0, 1)) ** 2
    x = (0.6 * out + 0.6 * hum) * shape
    L = np.stack([x, x], axis=1)
    pan = np.linspace(-0.7, 0.7, n)
    L[:, 0] *= np.sqrt((1 - pan) / 2) * 1.4
    L[:, 1] *= np.sqrt((1 + pan) / 2) * 1.4
    y = dark_reverb(L, rng, seconds=2.5, tone=900, wet=0.35)
    return fade_out(norm(y), 0.6)


def ping(rng):
    """v2: a warmer 760 Hz ping with a soft attack and slight shimmer, no slapback; a dark diffuse return about 1 s later."""
    n = int(1.0 * SR)
    t = np.arange(n) / SR
    f = 760 * (1 + 0.004 * np.sin(2 * np.pi * 5 * t))
    p = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.18) * np.clip(t / 0.006, 0, 1)
    p += 0.15 * np.sin(2 * np.pi * np.cumsum(2 * f) / SR) * np.exp(-t / 0.08)
    total = int(4.0 * SR)
    x = np.zeros(total); x[:n] = p
    ret = lp(p, 1200) * 0.3
    d = int(1.0 * SR); x[d:d + n] += ret
    y = dark_reverb(np.stack([x, x], axis=1), rng, seconds=2.5, tone=1500, wet=0.45)
    return fade_out(norm(y), 0.8)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("out_dir")
    ap.add_argument("--seed", type=int, default=7)
    a = ap.parse_args()
    os.makedirs(a.out_dir, exist_ok=True)
    rng = np.random.default_rng(a.seed)
    for name, fn in (("impact_mid", impact), ("rock_rumble_mid", rumble), ("orbit_whoosh", whoosh), ("radar_ping", ping)):
        x = fn(rng)
        p = os.path.join(a.out_dir, f"{name}.wav")
        sf.write(p, x.astype(np.float32), SR, subtype="PCM_24")
        spec = np.abs(np.fft.rfft(x.mean(axis=1)))
        fr = np.fft.rfftfreq(len(x), 1 / SR)
        mid = spec[(fr >= 150) & (fr <= 4000)].sum() / (spec.sum() + 1e-12)
        print(f"{p}: {len(x) / SR:.2f} s, share of energy 150 Hz to 4 kHz {100 * mid:.0f}%")


if __name__ == "__main__":
    main()
