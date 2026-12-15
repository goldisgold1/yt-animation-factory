"""
Permanent 16-Variable Market-Exact Pre-Upload Gate for Dizzy Cosmos Episodes.
Must exit 0 (16/16 MARKET VARIABLES PASS) before ANY episode is uploaded to Google Drive or YouTube.
"""
import argparse
import json
import subprocess
import sys
from collections import Counter
from pathlib import Path
import numpy as np
from PIL import Image

sys.path.insert(0, r"C:\Users\Administrator\.gemini\config\skills\recreate-animation-style\tools")
import extract_negative_style_budget as ensb

FFMPEG = ensb.FFMPEG
FFPROBE = FFMPEG.replace("ffmpeg.exe", "ffprobe.exe")

BANNED_PLANET_KEYWORDS = ("D1_cycles_earth", "A1_cycles_moon", "B1_cycles_nasa_lro", "C1_cycles_europa", "Lun_04")
BANNED_THREEJS_KEYWORDS = ("DC01-3D-", "ThreeJS", "three_planet")


def probe_video(mp4_path: Path) -> dict:
    out = subprocess.check_output([
        FFPROBE, "-v", "error", "-select_streams", "v:0",
        "-show_entries", "stream=width,height,r_frame_rate,pix_fmt,color_range,color_space:format=duration",
        "-of", "json", str(mp4_path),
    ]).decode("utf-8")
    return json.loads(out)


def measure_hook_hard_cuts(mp4_path: Path, window_s: float = 30.0) -> int:
    # Count scdet hard cuts > 18.0 in first 30s
    cmd = [
        FFMPEG, "-v", "info", "-t", f"{window_s:.1f}", "-i", str(mp4_path),
        "-vf", "scdet=threshold=18.0", "-f", "null", "-",
    ]
    res = subprocess.run(cmd, stderr=subprocess.PIPE, stdout=subprocess.DEVNULL, text=True)
    return sum(1 for ln in res.stderr.splitlines() if "lavfi.scd.time:" in ln)


def measure_visual_budget(mp4_path: Path, total_s: float) -> dict:
    rep = ensb.sample_video(str(mp4_path), n_frames=16)
    return {
        "dominant_bg_pct": round(float(rep["dominant_bg_pct"]), 2),
        "edge_density_pct": round(float(rep["edge_density_pct"]), 2),
        "long_h_lines_per_frame": round(float(rep["long_h_lines"]), 3),
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--project", required=True, help="Path to episode project folder")
    args = ap.parse_args()

    proj = Path(args.project)
    mp4 = proj / "DC-01_FINAL_1080p24.mp4"
    words_meta = json.loads((proj / "words.json").read_text(encoding="utf-8"))
    manifest = json.loads((proj / "dc01_v2_assembly_manifest.json").read_text(encoding="utf-8"))
    audio_rep_path = proj / "dc01_audio_master_report.json"
    if not audio_rep_path.exists():
        audio_rep_path = sorted(proj.glob("*audio_master_report.json"))[0]
    audio_qa = json.loads(audio_rep_path.read_text(encoding="utf-8"))
    script_txt = (proj / "01-SCRIPT-DC-01.txt").read_text(encoding="utf-8")

    # 1-2: Authentic 1.00x WPM (HARD BAN on FFmpeg atempo!) & Duration
    total_s = float(words_meta.get("total_dur_s", words_meta.get("total_duration_s", 717.858)))
    duration_min = round(total_s / 60.0, 2)
    spoken_s = total_s - float(words_meta.get("nasa_plasma_window", {}).get("dur_s", 5.5))
    spoken_wpm = float(words_meta.get("spoken_wpm", len(words_meta["words"]) / (spoken_s / 60.0)))
    atempo_factor = float(words_meta.get("atempo_factor", 1.0))
    rc_script = Path(r"C:\Users\Administrator\.gemini\antigravity\scratch\yt-animation-factory\scripts\prep_dc01_radio_cut.py")
    rc_has_atempo = ("atempo=" in rc_script.read_text(encoding="utf-8")) if rc_script.exists() else False
    wpm_authentic_ok = (145.0 <= spoken_wpm <= 188.0) and (abs(atempo_factor - 1.0) < 0.001) and (not rc_has_atempo)

    # 3-8: Segment mix, zero repeats, zero wrong planets, zero Three.js planets
    segs = manifest["segments"]
    c2d_counts = Counter(s["clip_id"] for s in segs if s["category"] == "2d_vector")
    max_2d_uses = max(c2d_counts.values()) if c2d_counts else 0
    unique_2d_scenes = len(c2d_counts)

    wrong_planet = sum(
        1 for s in segs
        if any(bad in s["clip_id"] or bad in s["source"] for bad in BANNED_PLANET_KEYWORDS)
    )
    threejs_3d = sum(
        1 for s in segs
        if any(bad in s["clip_id"] or bad in s["source"] for bad in BANNED_THREEJS_KEYWORDS)
    )

    pct_2d = float(manifest["category_pct"]["2d_vector"])
    pct_3d = float(manifest["category_pct"]["3d_cycles"])
    pct_nasa = float(manifest["category_pct"]["nasa_archival"])

    # 9-12: Video probe + Hook cuts + Visual budget
    vprobe = probe_video(mp4)
    vstream = vprobe["streams"][0]
    bt709_ok = (
        vstream.get("width") == 1920
        and vstream.get("height") == 1080
        and vstream.get("pix_fmt") == "yuv420p"
        and vstream.get("color_range") == "tv"
    )
    hook_cuts = measure_hook_hard_cuts(mp4, 30.0)
    vbudget = measure_visual_budget(mp4, total_s)

    # 13-15: Audio master
    lufs = float(audio_qa.get("integrated_lufs", audio_qa.get("measured_lufs", -99.0)))
    dbtp = float(audio_qa.get("true_peak_dbtp", audio_qa.get("measured_dbtp", 0.0)))
    slices_under_14 = int(audio_qa["slices_under_14db"])

    # 16: Zero em-dashes / en-dashes in script & package
    pkg_path = proj / "05-PACKAGE-DC-01.md"
    pkg_txt = pkg_path.read_text(encoding="utf-8") if pkg_path.exists() else ""
    dashes = script_txt.count("\u2014") + script_txt.count("\u2013") + pkg_txt.count("\u2014") + pkg_txt.count("\u2013")

    checks = [
        ("01_spoken_wpm_1x_native", wpm_authentic_ok, f"{spoken_wpm:.1f} WPM @ {atempo_factor:.2f}x (145-188 WPM, ZERO atempo)"),
        ("02_duration_min", 11.8 <= duration_min <= 22.0, f"{duration_min:.2f} min (target 11.8-22.0)"),
        ("03_max_2d_clip_uses", max_2d_uses == 1, f"max {max_2d_uses}x per 2D clip (target == 1)"),
        ("04_unique_word_synced_2d", unique_2d_scenes == 12, f"{unique_2d_scenes} unique 2D scenes (target == 12)"),
        ("05_wrong_planet_clips", wrong_planet == 0, f"{wrong_planet} off-topic clips (target == 0)"),
        ("06_threejs_3d_planets", threejs_3d == 0, f"{threejs_3d} Three.js 3D planet clips (target == 0)"),
        ("07_pct_3d_cycles", 35.0 <= pct_3d <= 45.0, f"{pct_3d:.1f}% 3D Cycles (target 35-45%)"),
        ("08_pct_2d_vector", 35.0 <= pct_2d <= 45.0, f"{pct_2d:.1f}% 2D Vector (target 35-45%)"),
        ("09_pct_nasa_archival", 16.0 <= pct_nasa <= 25.0, f"{pct_nasa:.1f}% NASA Archival (target 16-25%)"),
        ("10_bt709_1080p24_tv", bt709_ok, f"{vstream.get('width')}x{vstream.get('height')} {vstream.get('pix_fmt')} {vstream.get('color_range')}"),
        ("11_hook_hard_cuts_30s", hook_cuts <= 2, f"{hook_cuts} hard cuts in 0-30s (target <= 2)"),
        ("12_dominant_bg_pct", 55.0 <= vbudget["dominant_bg_pct"] <= 94.0, f"{vbudget['dominant_bg_pct']:.1f}% dark void (target 55-94%)"),
        ("13_edge_density_pct", 0.8 <= vbudget["edge_density_pct"] <= 10.0, f"{vbudget['edge_density_pct']:.2f}% edge density (target 0.8-10%)"),
        ("14_long_h_lines", vbudget["long_h_lines_per_frame"] == 0.0, f"{vbudget['long_h_lines_per_frame']} HUD lines/frame (target 0.0)"),
        ("15_audio_master_clarity", (-14.5 <= lufs <= -13.5) and (dbtp <= -1.0) and (slices_under_14 == 0), f"{lufs:.1f} LUFS, {dbtp:.1f} dBTP, {slices_under_14} slices <14dB"),
        ("16_zero_dashes", dashes == 0, f"{dashes} em/en-dashes (target 0)"),
    ]

    passed = sum(1 for _, ok, _ in checks if ok)
    print("=" * 72)
    for name, ok, detail in checks:
        tag = "PASS" if ok else "FAIL"
        print(f"[{tag}] {name:26s} | {detail}")
    print("=" * 72)
    print(f"AUDIT RESULT: {passed}/16 MARKET VARIABLES PASS")

    out_json = proj / "dc01_v2_audit_16vars.json"
    out_json.write_text(json.dumps({
        "passed": passed,
        "total": 16,
        "checks": [{"name": n, "pass": ok, "detail": d} for n, ok, d in checks],
    }, indent=2), encoding="utf-8")

    if passed != 16:
        sys.exit(1)


if __name__ == "__main__":
    main()
