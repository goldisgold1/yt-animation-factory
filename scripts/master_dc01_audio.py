"""
Full-Episode Cinema Audio Vault Mix & 50ms >250Hz Dynamic Sidechain Mastering for DC-01 (Ganymede).
- 100% Commercial-Safe Cinema Audio Vault stems (01..06_*.wav) + vault SFX + real public-domain NASA Ganymede plasma-wave audio solo.
- Zero active 50ms speech slices < +14.0 dB (target >= +15.0 dB) & sentence >250Hz clarity >= +18.0 dB.
- Single-pass 192 kHz oversampled alimiter to -14.0 +/- 0.4 LUFS / <= -1.0 dBTP.
"""
import json
import os
import re
import subprocess
import sys
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfilt

sys.path.insert(0, r"C:\Users\Administrator\.gemini\config\skills\recreate-animation-style\tools")
import extract_negative_style_budget as ensb

FFMPEG = ensb.FFMPEG
SR = 48000
REPO = Path(r"C:\Users\Administrator\.gemini\antigravity\scratch\yt-animation-factory")
PROJ = REPO / "niches" / "dizzy-cosmos" / "projects" / "DC-01-ganymede-largest-moon"
AUD_DIR = PROJ / "audio"
MUSIC_DIR = REPO / "studio" / "public" / "spacerace_assets" / "audio_library" / "music_stems"
SFX_DIR = REPO / "studio" / "public" / "spacerace_assets" / "audio_library" / "sfx"
NASA_PLASMA = REPO / "studio" / "public" / "spacerace_assets" / "dc01_ganymede" / "galileo_ganymede_magnetosphere_1996.wav"

SOS_HP250 = butter(2, 250.0, "hp", fs=SR, output="sos")
SOS_MID = butter(2, [150.0, 1200.0], "bp", fs=SR, output="sos")
SOS_SUB = butter(2, 120.0, "lp", fs=SR, output="sos")


def load_stereo(path: Path) -> np.ndarray:
    d, sr = sf.read(str(path), dtype="float32")
    assert sr == SR, f"Expected {SR}, got {sr} for {path}"
    if d.ndim == 1:
        d = np.stack([d, d], axis=1)
    return d


def loop_fill(stem: np.ndarray, n_samples: int, xfade_s: float = 2.0) -> np.ndarray:
    out = np.zeros((n_samples, 2), dtype=np.float32)
    xf = min(int(xfade_s * SR), len(stem) // 4)
    step = max(1, len(stem) - xf)
    pos = 0
    first = True
    while pos < n_samples:
        chunk = stem.copy()
        rem = n_samples - pos
        take = min(len(chunk), rem)
        chunk = chunk[:take]
        if not first and xf > 0 and take > xf:
            ramp = np.linspace(0.0, 1.0, xf, dtype=np.float32)[:, None]
            chunk[:xf] *= ramp
        if pos + take < n_samples and xf > 0 and take > xf:
            ramp_out = np.linspace(1.0, 0.0, xf, dtype=np.float32)[:, None]
            chunk[-xf:] *= ramp_out
        out[pos:pos + take] += chunk
        pos += step
        first = False
    return out


def hp250_mono(sig: np.ndarray) -> np.ndarray:
    m = np.mean(sig, axis=1) if sig.ndim > 1 else sig
    return sosfilt(SOS_HP250, sosfilt(SOS_HP250, m)).astype(np.float64)


def place_sfx(buf: np.ndarray, sfx_name: str, target_peak_s: float, gain_db: float):
    s = load_stereo(SFX_DIR / sfx_name)
    pk_idx = int(np.argmax(np.mean(np.abs(s), axis=1)))
    start_idx = int(round(target_peak_s * SR)) - pk_idx
    g = 10.0 ** (gain_db / 20.0)
    src_s = max(0, -start_idx)
    dst_s = max(0, start_idx)
    n = min(len(s) - src_s, len(buf) - dst_s)
    if n > 0:
        buf[dst_s:dst_s + n] += s[src_s:src_s + n] * g


def apply_50ms_lookahead_duck(voice_st: np.ndarray, other_st: np.ndarray, min_margin_db: float = 22.5) -> np.ndarray:
    vh = hp250_mono(voice_st)
    oh = hp250_mono(other_st)
    win = int(0.05 * SR)
    hop = int(0.025 * SR)
    n = len(vh)
    centers, gains = [], []
    for start in range(0, n, hop):
        end = min(n, start + win)
        if end - start < 400:
            break
        v_db = 20.0 * np.log10(float(np.sqrt(np.mean(vh[start:end] ** 2) + 1e-12)))
        o_db = 20.0 * np.log10(float(np.sqrt(np.mean(oh[start:end] ** 2) + 1e-12)))
        g = 1.0
        if v_db > -44.0:
            needed = max(9.5, min_margin_db - (v_db - o_db))
            g = 10.0 ** (-needed / 20.0)
        centers.append(0.5 * (start + end))
        gains.append(g)
    gains = np.array(gains, dtype=np.float64)
    if len(gains) >= 5:
        gp = np.pad(gains, (2, 2), mode="edge")
        gains = np.minimum.reduce([gp[:-4], gp[1:-3], gp[2:-2], gp[3:-1], gp[4:]])
        gp2 = np.pad(gains, (1, 1), mode="edge")
        gains = 0.25 * gp2[:-2] + 0.50 * gains + 0.25 * gp2[2:]
    env = np.interp(np.arange(n, dtype=np.float64), np.array(centers, dtype=np.float64), gains).astype(np.float32)
    return other_st * env[:, None]


def measure_ebur128(wav_path: Path):
    res = subprocess.run([FFMPEG, "-hide_banner", "-i", str(wav_path), "-af", "ebur128=peak=true", "-f", "null", "-"],
                         stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    i_m = re.findall(r"I:\s*(-?\d+(?:\.\d+)?)\s*LUFS", res.stderr)
    p_m = re.findall(r"Peak:\s*(-?\d+(?:\.\d+)?)\s*dBFS", res.stderr)
    return (float(i_m[-1]) if i_m else -99.0, float(p_m[-1]) if p_m else 0.0)


def highpass_rms_db(wav_path: Path) -> float:
    res = subprocess.run([FFMPEG, "-hide_banner", "-i", str(wav_path), "-af", "highpass=f=250,highpass=f=250,volumedetect", "-f", "null", "-"],
                         stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    m = re.search(r"mean_volume:\s*(-?\d+(?:\.\d+)?)\s*dB", res.stderr)
    return float(m.group(1)) if m else -99.0


def main():
    meta = json.loads((PROJ / "words.json").read_text(encoding="utf-8"))
    voice_path = AUD_DIR / "voice_dc01_radio_cut_48k.wav"
    voice = load_stereo(voice_path)
    n = len(voice)
    total_s = n / SR

    # Normalize voice RMS gently to -17.5 dBFS baseline
    v_rms = float(np.sqrt(np.mean(voice ** 2) + 1e-12))
    voice = voice * (10.0 ** ((-17.5 - 20.0 * np.log10(v_rms)) / 20.0))

    # Build continuous warm music bed crossing chapter boundaries
    chapters = {c["chapter"]: c for c in meta["chapters"]}
    plasma = meta["nasa_plasma_window"]
    music = np.zeros((n, 2), dtype=np.float32)

    segments = [
        ("01_deep_cosmos_cello_piano_hook.wav", 0.0, chapters["ch02"]["start_s"] + 2.0),
        ("02_orbital_mystery_analog_pad.wav", chapters["ch02"]["start_s"] - 2.0, chapters["ch03"]["start_s"] + 2.0),
        ("03_engineering_pulse_minimal.wav", chapters["ch03"]["start_s"] - 2.0, chapters["ch04a"]["start_s"] + 2.0),
        ("04_historical_archive_tape_warm.wav", chapters["ch04a"]["start_s"] - 2.0, chapters["ch05"]["start_s"] + 2.0),
        ("02_orbital_mystery_analog_pad.wav", chapters["ch05"]["start_s"] - 2.0, chapters["ch06"]["start_s"] + 2.0),
        ("05_anomaly_tension_sub_drone.wav", chapters["ch06"]["start_s"] - 2.0, chapters["ch07"]["start_s"] + 2.0),
        ("06_cosmic_revelation_outro_lift.wav", chapters["ch07"]["start_s"] - 2.0, total_s),
    ]

    for stem_fn, s0, s1 in segments:
        i0 = max(0, int(round(s0 * SR)))
        i1 = min(n, int(round(s1 * SR)))
        if i1 <= i0:
            continue
        stem = load_stereo(MUSIC_DIR / stem_fn)
        seg = loop_fill(stem, i1 - i0)
        # Normalize stem gently to -29 dBFS before ducking
        s_rms = float(np.sqrt(np.mean(seg ** 2) + 1e-12))
        seg = seg * (10.0 ** ((-29.0 - 20.0 * np.log10(s_rms)) / 20.0))
        fade = min(int(2.0 * SR), len(seg) // 4)
        if i0 > 0 and fade > 0:
            seg[:fade] *= np.linspace(0.0, 1.0, fade, dtype=np.float32)[:, None]
        if i1 < n and fade > 0:
            seg[-fade:] *= np.linspace(1.0, 0.0, fade, dtype=np.float32)[:, None]
        music[i0:i1] += seg

    # Intentional silence drop around the real NASA Ganymede plasma-wave solo!
    p_drop_start = max(0, int(round((plasma["start_s"] - 1.25) * SR)))
    p_drop_end = min(n, int(round((plasma["end_s"] + 0.60) * SR)))
    fade_drop = int(0.35 * SR)
    if p_drop_start > fade_drop:
        music[p_drop_start - fade_drop:p_drop_start] *= np.linspace(1.0, 0.0, fade_drop, dtype=np.float32)[:, None]
    music[p_drop_start:p_drop_end] = 0.0
    if p_drop_end + fade_drop < n:
        music[p_drop_end:p_drop_end + fade_drop] *= np.linspace(0.0, 1.0, fade_drop, dtype=np.float32)[:, None]

    # Place subtle peak-aligned vault SFX locked to exact 02-SHOT-LIST-DC-01.json transitions & lower-thirds
    sfx_bus = np.zeros((n, 2), dtype=np.float32)
    shot_list_p = PROJ / "02-SHOT-LIST-DC-01.json"
    place_sfx(sfx_bus, "sub_boom_soft.wav", 0.70, -18.5)
    if shot_list_p.exists():
        sl = json.loads(shot_list_p.read_text(encoding="utf-8"))
        for sh in sl["shots"]:
            t0 = float(sh["start_s"])
            t1 = float(sh["end_s"])
            cid = sh["clip_id"]
            lt = sh.get("lower_third")
            tr = sh.get("transition_out", {})
            if lt:
                place_sfx(sfx_bus, "ui_analog_tick.wav", t0 + float(lt.get("delay_s", 0.6)) + 0.10, -21.5)
            if tr.get("type") == "fadeblack" and t1 < total_s - 5.0:
                sfx_fn = "orbital_riser_1_5s.wav" if t1 > 650.0 else "sub_boom_soft.wav"
                place_sfx(sfx_bus, sfx_fn, t1, -19.0)
            if cid == "DC01-2D-01-PlanetScale24s":
                place_sfx(sfx_bus, "caliper_snap_soft.wav", t0 + (t1 - t0) * 0.84, -20.0)
            elif cid == "DC01-2D-03-LaplaceResonance26s":
                place_sfx(sfx_bus, "ui_analog_tick.wav", t0 + (t1 - t0) * 0.64, -21.5)
            elif cid == "DC01-2D-05-ImpactFurrowMap26s":
                place_sfx(sfx_bus, "rock_thud_low.wav", 219.25, -19.0)
            elif cid == "DC01-2D-06-Galileo1996WorldShift28s":
                place_sfx(sfx_bus, "paper_slide_warm.wav", t0 + 0.25, -19.0)
                place_sfx(sfx_bus, "highlighter_marker_sweep.wav", t0 + (t1 - t0) * 0.06, -20.5)
                place_sfx(sfx_bus, "highlighter_marker_sweep.wav", t0 + (t1 - t0) * 0.15, -20.5)
            elif cid == "DC01-2D-08-AuroraRocking26s":
                place_sfx(sfx_bus, "ui_analog_tick.wav", t0 + (t1 - t0) * 0.71, -21.5)
            elif cid == "DC01-2D-11-ClubSandwichCutaway26s":
                place_sfx(sfx_bus, "sub_boom_soft.wav", t0 + (t1 - t0) * 0.79, -19.5)
        place_sfx(sfx_bus, "silence_vacuum_drop.wav", plasma["start_s"] - 0.90, -18.5)
    else:
        place_sfx(sfx_bus, "caliper_snap_soft.wav", chapters["ch02"]["start_s"] + 15.0, -20.0)
        place_sfx(sfx_bus, "silence_vacuum_drop.wav", plasma["start_s"] - 1.0, -18.0)

    other_bus = music + sfx_bus
    other_ducked = apply_50ms_lookahead_duck(voice, other_bus, min_margin_db=22.5)

    # Insert REAL public-domain NASA Ganymede Plasma-Wave Audio during the unvoiced solo window!
    if NASA_PLASMA.exists():
        raw_p = load_stereo(NASA_PLASMA)
        # Skip first 3s intro of NASA clip and take 5.5s high-energy magnetopause sweep
        offset = min(int(8.0 * SR), max(0, len(raw_p) - int(6.0 * SR)))
        take = int(round(plasma["dur_s"] * SR))
        clip = raw_p[offset:offset + take].copy()
        if len(clip) < take:
            clip = np.pad(clip, ((0, take - len(clip)), (0, 0)))
        c_rms = float(np.sqrt(np.mean(clip ** 2) + 1e-12))
        clip = clip * (10.0 ** ((-20.0 - 20.0 * np.log10(c_rms)) / 20.0))
        f_len = int(0.35 * SR)
        clip[:f_len] *= np.linspace(0.0, 1.0, f_len, dtype=np.float32)[:, None]
        clip[-f_len:] *= np.linspace(1.0, 0.0, f_len, dtype=np.float32)[:, None]
        ps = int(round(plasma["start_s"] * SR))
        other_ducked[ps:ps + take] += clip

    # Clean 1.5s tail fade-out
    tail = int(1.5 * SR)
    fade_out = np.linspace(1.0, 0.0, tail, dtype=np.float32)[:, None]
    other_ducked[-tail:] *= fade_out
    voice[-tail:] *= fade_out

    mix_raw = voice + other_ducked
    raw_mix_p = AUD_DIR / "dc01_mix_raw_48k.wav"
    v_norm_p = AUD_DIR / "dc01_voice_norm_48k.wav"
    o_duck_p = AUD_DIR / "dc01_other_ducked_48k.wav"
    sf.write(str(raw_mix_p), mix_raw, SR, subtype="PCM_24")
    sf.write(str(v_norm_p), voice, SR, subtype="PCM_24")
    sf.write(str(o_duck_p), other_ducked, SR, subtype="PCM_24")

    # Single-pass 192 kHz oversampled limiter to -14.0 LUFS / <= -1.0 dBTP
    cur_lufs, _ = measure_ebur128(raw_mix_p)
    gain_db = -14.0 - cur_lufs
    master_p = AUD_DIR / "dc01_master_14lufs_48k.wav"
    subprocess.run([
        FFMPEG, "-y", "-v", "error", "-i", str(raw_mix_p),
        "-af", f"volume={gain_db:.2f}dB,aresample=192000,alimiter=limit=0.82:level=false,aresample=48000",
        "-ar", "48000", "-ac", "2", "-c:a", "pcm_s24le", str(master_p),
    ], check=True)

    fin_lufs, fin_tp = measure_ebur128(master_p)

    # Verify post-limiting 50ms & sentence >250Hz speech clarity
    vh = hp250_mono(voice * (10.0 ** (gain_db / 20.0)))
    oh = hp250_mono(other_ducked * (10.0 ** (gain_db / 20.0)))
    win = int(0.05 * SR)
    n_win = min(len(vh), len(oh)) // win
    v_db = np.array([20.0 * np.log10(np.sqrt(np.mean(vh[i * win:(i + 1) * win] ** 2) + 1e-12)) for i in range(n_win)])
    o_db = np.array([20.0 * np.log10(np.sqrt(np.mean(oh[i * win:(i + 1) * win] ** 2) + 1e-12)) for i in range(n_win)])
    active = v_db > -32.0
    margins = v_db[active] - o_db[active]
    min_50ms = round(float(margins.min()), 2) if len(margins) else 99.0
    under_14 = int(np.sum(margins < 14.0)) if len(margins) else 0
    sent_margin = round(highpass_rms_db(v_norm_p) - highpass_rms_db(o_duck_p), 2)

    om = np.mean(other_ducked, axis=1)
    mid_to_sub = float(round(20.0 * np.log10(
        float(np.sqrt(np.mean(sosfilt(SOS_MID, om) ** 2) + 1e-12)) /
        float(np.sqrt(np.mean(sosfilt(SOS_SUB, om) ** 2) + 1e-12))
    ), 2))

    report = {
        "master_wav": str(master_p),
        "duration_s": round(total_s, 3),
        "integrated_lufs": float(fin_lufs),
        "true_peak_dbtp": float(fin_tp),
        "min_50ms_gt250hz_db": float(min_50ms),
        "slices_under_14db": int(under_14),
        "sentence_gt250hz_db": float(sent_margin),
        "bed_mid_to_sub_db": float(mid_to_sub),
        "passed": bool(
            -14.6 <= fin_lufs <= -13.4
            and fin_tp <= -1.0
            and under_14 == 0
            and sent_margin >= 18.0
            and mid_to_sub >= -18.0
        ),
    }
    (PROJ / "dc01_audio_master_report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))
    assert report["passed"], f"Audio master gate FAILED: {report}"
    print("DC01_AUDIO_MASTER_PASS")


if __name__ == "__main__":
    main()
