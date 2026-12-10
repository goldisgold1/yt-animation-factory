"""
Dizzy Cosmos Procedural Physics SFX & Cosmic Ambience Engine (v1.0)
- 100% royalty-free stereo 48kHz procedural sound design (zero third-party copyright risk).
- Designed strictly around the Flodit Ultra >250Hz speech clarity rule:
  ambient bed stays warm below 220Hz while surgical physics SFX stay >=18dB below voice
  across spoken lines and >=14dB below voice in 50ms active speech slices.
"""

import argparse
import json
import math
import os
import wave
import numpy as np

SR = 48000


def lowpass_1pole(x: np.ndarray, cutoff_hz: float, sr: int = SR) -> np.ndarray:
    rc = 1.0 / (2.0 * math.pi * cutoff_hz)
    dt = 1.0 / sr
    alpha = dt / (rc + dt)
    out = np.empty_like(x, dtype=np.float64)
    y = 0.0
    for i in range(len(x)):
        y += alpha * (x[i] - y)
        out[i] = y
    return out


def bandpass_fft(x: np.ndarray, f_lo: float, f_hi: float, sr: int = SR) -> np.ndarray:
    n = len(x)
    spec = np.fft.rfft(x)
    freqs = np.fft.rfftfreq(n, 1.0 / sr)
    # Smooth cosine-tapered bandpass mask (zero ringing clicks)
    mask = np.ones_like(freqs)
    if f_lo > 0:
        t_lo = np.clip((freqs - f_lo * 0.65) / max(1.0, f_lo * 0.70), 0.0, 1.0)
        mask *= 0.5 - 0.5 * np.cos(math.pi * t_lo)
    if f_hi < sr * 0.5:
        t_hi = np.clip((f_hi * 1.35 - freqs) / max(1.0, f_hi * 0.70), 0.0, 1.0)
        mask *= 0.5 - 0.5 * np.cos(math.pi * t_hi)
    return np.fft.irfft(spec * mask, n=n)


def add_stereo(buf: np.ndarray, start_s: float, mono: np.ndarray, pan: float = 0.0, gain: float = 1.0):
    """Equal-power stereo panner (-1=left, 0=center, +1=right)."""
    idx = int(round(start_s * SR))
    if idx >= len(buf) or len(mono) == 0:
        return
    end = min(len(buf), idx + len(mono))
    seg = mono[: end - idx] * gain
    angle = (pan + 1.0) * math.pi * 0.25
    buf[idx:end, 0] += seg * math.cos(angle)
    buf[idx:end, 1] += seg * math.sin(angle)


def synth_cosmic_bed(duration_s: float, seed: int = 101) -> np.ndarray:
    """Warm sub-bass deep-space drone (<210Hz) so >250Hz speech stays crystal clear."""
    n = int(round(duration_s * SR))
    t = np.arange(n, dtype=np.float64) / SR
    # D1 (36.7Hz) + A1 (55Hz) + D2 (73.4Hz) + warm fifth A2 (110Hz) + subtle F#2 (92.5Hz)
    lfo1 = 0.85 + 0.15 * np.sin(2.0 * math.pi * 0.14 * t)
    lfo2 = 0.88 + 0.12 * np.sin(2.0 * math.pi * 0.21 * t + 1.1)

    left = (
        0.42 * np.sin(2.0 * math.pi * 55.0 * t) * lfo1
        + 0.34 * np.sin(2.0 * math.pi * 73.42 * t + 0.4) * lfo2
        + 0.20 * np.sin(2.0 * math.pi * 110.0 * t + 1.2)
        + 0.10 * np.sin(2.0 * math.pi * 146.83 * t + 0.7)
    )
    right = (
        0.42 * np.sin(2.0 * math.pi * 55.12 * t + 0.3) * lfo2
        + 0.34 * np.sin(2.0 * math.pi * 73.28 * t + 1.6) * lfo1
        + 0.20 * np.sin(2.0 * math.pi * 110.18 * t + 2.1)
        + 0.10 * np.sin(2.0 * math.pi * 146.60 * t + 1.9)
    )

    # Ultra-subtle low-passed cosmic air breath (<190Hz)
    rng = np.random.default_rng(seed)
    air_l = bandpass_fft(rng.standard_normal(n), 45.0, 185.0) * 0.08
    air_r = bandpass_fft(rng.standard_normal(n), 45.0, 185.0) * 0.08

    # Gentle fade-in (0.8s) and clean tail fade-out (0.45s)
    env = np.ones(n, dtype=np.float64)
    fi = int(0.8 * SR)
    fo = int(0.45 * SR)
    env[:fi] = 0.5 - 0.5 * np.cos(math.pi * np.linspace(0, 1, fi))
    env[-fo:] = 0.5 + 0.5 * np.cos(math.pi * np.linspace(0, 1, fo))

    stereo = np.stack([(left + air_l) * env, (right + air_r) * env], axis=1)
    # Normalize bed peak to 0.045 (~ -27 dBFS, strictly <220Hz so >250Hz is virtually silent)
    peak = np.max(np.abs(stereo)) + 1e-12
    return stereo / peak * 0.048


def synth_photon_ignite(dur_s: float = 0.95, seed: int = 202) -> np.ndarray:
    """Soft glassy photon beam whoosh + crystalline 587Hz harmonic shimmer."""
    n = int(round(dur_s * SR))
    t = np.arange(n, dtype=np.float64) / SR
    rng = np.random.default_rng(seed)
    air = bandpass_fft(rng.standard_normal(n), 280.0, 2600.0)
    env_air = np.sin(math.pi * np.clip(t / dur_s, 0, 1)) ** 1.6
    # Subtle crystalline chime harmonic
    tone = (
        0.55 * np.sin(2.0 * math.pi * 587.33 * t)
        + 0.30 * np.sin(2.0 * math.pi * 880.0 * t)
    ) * np.exp(-t * 4.2) * np.clip(t / 0.06, 0, 1)
    sig = air * env_air * 0.55 + tone * 0.45
    return sig / (np.max(np.abs(sig)) + 1e-12)


def synth_clock_materialize_tick(dur_s: float = 0.72) -> np.ndarray:
    """Delicate golden watch materialize shimmer + 1 crisp Swiss tick that stops dead."""
    n = int(round(dur_s * SR))
    t = np.arange(n, dtype=np.float64) / SR
    # Soft warm glass swell (0..0.38s)
    swell = (
        0.6 * np.sin(2.0 * math.pi * 440.0 * t)
        + 0.4 * np.sin(2.0 * math.pi * 659.25 * t)
    ) * np.exp(-((t - 0.28) / 0.14) ** 2) * 0.40
    # Crisp mechanical watch tick at t=0.42s (short damped resonant impulse)
    t_tick = np.maximum(0.0, t - 0.42)
    mask = (t >= 0.42).astype(np.float64)
    tick = (
        0.65 * np.sin(2.0 * math.pi * 2420.0 * t_tick) * np.exp(-t_tick * 95.0)
        + 0.45 * np.sin(2.0 * math.pi * 4150.0 * t_tick) * np.exp(-t_tick * 135.0)
        + 0.30 * np.sin(2.0 * math.pi * 1180.0 * t_tick) * np.exp(-t_tick * 65.0)
    ) * mask
    sig = swell + tick
    return sig / (np.max(np.abs(sig)) + 1e-12)


def synth_strike_zip(dur_s: float = 0.28, seed: int = 303) -> np.ndarray:
    """Tight tactile laser/pen strikethrough swish sweeping cleanly left-to-right."""
    n = int(round(dur_s * SR))
    t = np.arange(n, dtype=np.float64) / SR
    rng = np.random.default_rng(seed)
    noise = bandpass_fft(rng.standard_normal(n), 950.0, 4200.0)
    # Frequency-swept silky harmonic zip
    phase = 2.0 * math.pi * (680.0 * t + 1400.0 * (t ** 2) / dur_s)
    zip_tone = np.sin(phase) * 0.35
    env = (np.sin(math.pi * np.clip(t / dur_s, 0, 1)) ** 1.3) * np.exp(-t * 3.5)
    sig = (noise * 0.72 + zip_tone) * env
    return sig / (np.max(np.abs(sig)) + 1e-12)


def synth_sub_drop(dur_s: float = 0.55) -> np.ndarray:
    """Clean 68Hz -> 36Hz cinematic sub-bass weight pulse (0% speech masking)."""
    n = int(round(dur_s * SR))
    t = np.arange(n, dtype=np.float64) / SR
    freq = 36.0 + 34.0 * np.exp(-t * 9.5)
    phase = 2.0 * math.pi * np.cumsum(freq) / SR
    env = np.clip(t / 0.015, 0, 1) * np.exp(-t * 5.8)
    sig = np.sin(phase) * env
    return sig / (np.max(np.abs(sig)) + 1e-12)


def synth_counter_tick(freq_hz: float = 1480.0, dur_s: float = 0.045) -> np.ndarray:
    """Ultra-delicate crystalline telemetry micro-tick for distance counter."""
    n = int(round(dur_s * SR))
    t = np.arange(n, dtype=np.float64) / SR
    env = np.clip(t / 0.002, 0, 1) * np.exp(-t * 95.0)
    sig = (
        0.75 * np.sin(2.0 * math.pi * freq_hz * t)
        + 0.25 * np.sin(2.0 * math.pi * freq_hz * 1.5 * t)
    ) * env
    return sig / (np.max(np.abs(sig)) + 1e-12)


def synth_lock_chime(dur_s: float = 0.85) -> np.ndarray:
    """Soft glassy harmonic resolution chime when counter locks at 93.0 billion light-years."""
    n = int(round(dur_s * SR))
    t = np.arange(n, dtype=np.float64) / SR
    env = np.clip(t / 0.012, 0, 1) * np.exp(-t * 4.6)
    sig = (
        0.55 * np.sin(2.0 * math.pi * 587.33 * t)
        + 0.35 * np.sin(2.0 * math.pi * 880.0 * t)
        + 0.18 * np.sin(2.0 * math.pi * 1174.66 * t)
    ) * env
    return sig / (np.max(np.abs(sig)) + 1e-12)


def build_dizzy_match_sfx(duration_s: float = 13.2) -> np.ndarray:
    """Build synchronized physics SFX + warm deep-space bed for the 13.2s Dizzy Cosmos Match Test."""
    n = int(round(duration_s * SR))
    buf = synth_cosmic_bed(duration_s)

    # Apply subtle Silence Drop ducking (-8dB on bed) during key punchlines:
    # 1) "Not at all." (7.10s..7.95s)  2) "no time whatsoever." (11.50s..12.90s)
    t = np.arange(n, dtype=np.float64) / SR
    duck = np.ones(n, dtype=np.float64)
    for t0, t1 in [(7.05, 7.95), (11.45, 13.10)]:
        d_in = np.clip((t - (t0 - 0.15)) / 0.15, 0, 1)
        d_out = np.clip(((t1 + 0.20) - t) / 0.20, 0, 1)
        window = np.minimum(d_in, d_out)
        duck *= 1.0 - 0.62 * window
    buf *= duck[:, None]

    # 1. f=0 (0.00s): Soft photon warp ignition (panned slightly left at photon x=600)
    add_stereo(buf, 0.02, synth_photon_ignite(0.95), pan=-0.28, gain=0.055)

    # 2. f=121..148 (4.03s..4.93s): Minimalist gold clock materializes + 1 crisp tick -> freeze!
    add_stereo(buf, 4.10, synth_clock_materialize_tick(0.75), pan=-0.28, gain=0.135)

    # 3. f=211 (7.03s): Crisp dusty-rose strikethrough zip across "Not slowly." (lands cleanly in pause!)
    add_stereo(buf, 7.01, synth_strike_zip(0.24), pan=0.25, gain=0.135)

    # 4. f=214 (7.13s): Deep cinematic sub-bass drop beneath "Not at all." (zero speech clash!)
    add_stereo(buf, 7.13, synth_sub_drop(0.55), pan=0.0, gain=0.175)

    # 5. f=248..348 (8.27s..11.60s): Delicate accelerating telemetry ticks synced to 0.0 -> 93.0B ly!
    tick_times = [
        8.35, 8.65, 8.92, 9.15, 9.36, 9.54, 9.70, 9.85,
        10.00, 10.15, 10.30, 10.46, 10.64, 10.84, 11.08, 11.36,
    ]
    for idx_t, ts in enumerate(tick_times):
        prog = idx_t / max(1, len(tick_times) - 1)
        # Rising pitch shimmer 1180Hz -> 1960Hz, audible yet crystal-clear behind voice
        freq = 1180.0 + 780.0 * prog
        add_stereo(buf, ts, synth_counter_tick(freq, 0.04), pan=0.28, gain=0.044)

    # 6. f=348 (11.60s): Soft glassy resolution chime + gentle sub anchor as 93.0 locks & "No time whatsoever." enters
    add_stereo(buf, 11.50, synth_lock_chime(0.85), pan=0.22, gain=0.088)
    add_stereo(buf, 11.60, synth_sub_drop(0.65), pan=0.0, gain=0.145)

    return np.clip(buf, -0.98, 0.98)


def save_wav(path: str, stereo: np.ndarray, sr: int = SR):
    pcm = np.round(np.clip(stereo, -1.0, 1.0) * 32767.0).astype(np.int16)
    with wave.open(path, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes(pcm.tobytes())


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", required=True, help="Output stereo 48kHz WAV path")
    parser.add_argument("--duration", type=float, default=13.2)
    args = parser.parse_args()
    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    buf = build_dizzy_match_sfx(args.duration)
    save_wav(args.out, buf)
    print(f"WROTE_SFX_BED: {args.out} ({args.duration:.2f}s, peak={np.max(np.abs(buf)):.4f})")


if __name__ == "__main__":
    main()
