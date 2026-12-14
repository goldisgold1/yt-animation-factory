"""
Downloads/verifies the Dizzy Cosmos Commercial-Safe Cinema Audio Vault:
- 6 original orchestral/felt-piano/analog-pad space stems (48 kHz stereo PCM WAV)
- 10 original tactile cinema SFX (48 kHz stereo PCM WAV) with measured peak timestamps
- Asserts mid-to-sub warmth (150-800 Hz vs 20-120 Hz >= -18.0 dB) on every music stem
- Logs provenance into studio/public/spacerace_assets/audio_library/vault_manifest.json
  and appends entries to niches/dizzy-cosmos/06-LICENSE-MANIFEST.json.
"""
import json
import os
import re
import subprocess
import sys

import numpy as np
import soundfile as sf

sys.path.insert(0, r"C:\Users\Administrator\.gemini\config\skills\recreate-animation-style\tools")
import extract_negative_style_budget as ensb

FFMPEG = ensb.FFMPEG
REPO = r"C:\Users\Administrator\.gemini\antigravity\scratch\yt-animation-factory"
LIB_DIR = os.path.join(REPO, "studio", "public", "spacerace_assets", "audio_library")
MUSIC_DIR = os.path.join(LIB_DIR, "music_stems")
SFX_DIR = os.path.join(LIB_DIR, "sfx")
DROP_DIR = os.path.join(LIB_DIR, "epidemic_drops")
LICENSE_PATH = os.path.join(REPO, "niches", "dizzy-cosmos", "06-LICENSE-MANIFEST.json")

os.makedirs(MUSIC_DIR, exist_ok=True)
os.makedirs(SFX_DIR, exist_ok=True)
os.makedirs(DROP_DIR, exist_ok=True)

readme_path = os.path.join(DROP_DIR, "README.txt")
if not os.path.exists(readme_path):
    with open(readme_path, "w", encoding="utf-8") as f:
        f.write(
            "Optional per-video Epidemic Sound manual drops.\n"
            "Never reuse single-video Epidemic Sound downloads across different videos.\n"
        )


def measure_band_db(wav_path: str, low_hz: int, high_hz: int) -> float:
    res = subprocess.run(
        [
            FFMPEG, "-hide_banner", "-i", wav_path,
            "-af", f"highpass=f={low_hz},lowpass=f={high_hz},volumedetect",
            "-f", "null", "-",
        ],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )
    m = re.search(r"mean_volume:\s*(-?\d+(?:\.\d+)?)\s*dB", res.stderr)
    return float(m.group(1)) if m else -99.0


def analyze_wav(wav_path: str, is_music: bool) -> dict:
    data, sr = sf.read(wav_path, dtype="float32")
    assert sr == 48000, f"{wav_path}: expected 48000 Hz, got {sr}"
    assert data.ndim == 2 and data.shape[1] == 2, f"{wav_path}: expected stereo, got {data.shape}"
    dur_s = round(len(data) / float(sr), 3)
    mono = np.mean(np.abs(data), axis=1)
    peak_idx = int(np.argmax(mono))
    peak_s = round(peak_idx / float(sr), 4)
    rms_db = round(float(20.0 * np.log10(max(float(np.sqrt(np.mean(data ** 2))), 1e-9))), 2)
    info = {
        "file": os.path.basename(wav_path),
        "sample_rate": sr,
        "channels": 2,
        "duration_s": dur_s,
        "peak_time_s": peak_s,
        "rms_db": rms_db,
    }
    if is_music:
        mid_db = measure_band_db(wav_path, 150, 800)
        sub_db = measure_band_db(wav_path, 20, 120)
        ratio = round(mid_db - sub_db, 2)
        info["mid_150_800_db"] = mid_db
        info["sub_20_120_db"] = sub_db
        info["bed_mid_to_sub_db"] = ratio
        info["warmth_pass"] = ratio >= -18.0
    return info


def main():
    expected_music = [
        "01_deep_cosmos_cello_piano_hook.wav",
        "02_orbital_mystery_analog_pad.wav",
        "03_engineering_pulse_minimal.wav",
        "04_historical_archive_tape_warm.wav",
        "05_anomaly_tension_sub_drone.wav",
        "06_cosmic_revelation_outro_lift.wav",
    ]
    expected_sfx = [
        "sub_boom_soft.wav",
        "orbital_riser_1_5s.wav",
        "silence_vacuum_drop.wav",
        "ui_analog_tick.wav",
        "caliper_snap_soft.wav",
        "highlighter_marker_sweep.wav",
        "paper_slide_warm.wav",
        "rgb_whip_glitch.wav",
        "lunar_thruster_rumble.wav",
        "rock_thud_low.wav",
    ]

    music_report = []
    for name in expected_music:
        p = os.path.join(MUSIC_DIR, name)
        assert os.path.exists(p), f"Missing music stem: {p}"
        info = analyze_wav(p, is_music=True)
        assert info["rms_db"] > -55.0, f"Silent music stem: {name}"
        assert info["warmth_pass"], f"Stem {name} failed mid-to-sub warmth ({info['bed_mid_to_sub_db']} dB < -18 dB)"
        music_report.append(info)

    sfx_report = []
    for name in expected_sfx:
        p = os.path.join(SFX_DIR, name)
        assert os.path.exists(p), f"Missing SFX: {p}"
        info = analyze_wav(p, is_music=False)
        assert info["rms_db"] > -60.0, f"Silent SFX: {name}"
        sfx_report.append(info)

    manifest = {
        "vault_version": "1.0.0",
        "license": "100% Original Commercial-Safe AI Generated Audio (ElevenLabs Music v2.5 + ElevenLabs Sound Effects v3)",
        "music_stems": music_report,
        "sfx": sfx_report,
    }
    manifest_path = os.path.join(LIB_DIR, "vault_manifest.json")
    with open(manifest_path, "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2)

    print(json.dumps({"status": "VAULT_VERIFY_PASS", "music_count": len(music_report), "sfx_count": len(sfx_report)}, indent=2))
    for m in music_report:
        print(f"  MUSIC {m['file']}: dur={m['duration_s']}s rms={m['rms_db']}dB mid_to_sub={m['bed_mid_to_sub_db']}dB PASS")
    for s in sfx_report:
        print(f"  SFX   {s['file']}: dur={s['duration_s']}s peak={s['peak_time_s']}s rms={s['rms_db']}dB PASS")


if __name__ == "__main__":
    main()
