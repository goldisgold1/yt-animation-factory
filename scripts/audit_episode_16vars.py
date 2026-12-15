"""
Permanent 22-Variable Market-Exact Pre-Upload Gate for Dizzy Cosmos Episodes.
Must exit 0 (22/22 MARKET VARIABLES PASS) before ANY episode is uploaded to Google Drive or YouTube.
"""
import argparse
import json
import subprocess
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, r"C:\Users\Administrator\.gemini\config\skills\recreate-animation-style\tools")
import extract_negative_style_budget as ensb

FFMPEG = ensb.FFMPEG
FFPROBE = FFMPEG.replace("ffmpeg.exe", "ffprobe.exe")
REPO = Path(r"C:\Users\Administrator\.gemini\antigravity\scratch\yt-animation-factory")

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
    cmd = [
        FFMPEG, "-v", "info", "-t", f"{window_s:.1f}", "-i", str(mp4_path),
        "-vf", "scdet=threshold=18.0", "-f", "null", "-",
    ]
    res = subprocess.run(cmd, stderr=subprocess.PIPE, stdout=subprocess.DEVNULL, text=True)
    return sum(1 for ln in res.stderr.splitlines() if "lavfi.scd.time:" in ln)


def measure_visual_budget(mp4_path: Path) -> dict:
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
    sentences_p = proj / "dc01_sentences.json"
    sentences = json.loads(sentences_p.read_text(encoding="utf-8")) if sentences_p.exists() else []
    audio_rep_path = proj / "dc01_audio_master_report.json"
    if not audio_rep_path.exists():
        audio_rep_path = sorted(proj.glob("*audio_master_report.json"))[0]
    audio_qa = json.loads(audio_rep_path.read_text(encoding="utf-8"))
    script_txt = (proj / "01-SCRIPT-DC-01.txt").read_text(encoding="utf-8")

    # 1-2: Authentic 1.00x WPM (HARD BAN on FFmpeg atempo!) & Duration
    total_s = float(words_meta.get("total_dur_s", words_meta.get("total_duration_s", 795.76)))
    duration_min = round(total_s / 60.0, 2)
    spoken_s = total_s - float(words_meta.get("nasa_plasma_window", {}).get("dur_s", 5.5))
    spoken_wpm = float(words_meta.get("spoken_wpm", len(words_meta["words"]) / (spoken_s / 60.0)))
    atempo_factor = float(words_meta.get("atempo_factor", 1.0))
    rc_script = REPO / "scripts" / "prep_dc01_radio_cut.py"
    rc_has_atempo = ("atempo=" in rc_script.read_text(encoding="utf-8")) if rc_script.exists() else False
    wpm_authentic_ok = (145.0 <= spoken_wpm <= 188.0) and (abs(atempo_factor - 1.0) < 0.001) and (not rc_has_atempo)

    # 3-9: Segment mix, zero repeats, zero wrong planets, zero Three.js planets
    segs = manifest["segments"]
    c2d_counts = Counter(s["clip_id"] for s in segs if s["category"] == "2d_vector")
    c3d_counts = Counter(s["clip_id"] for s in segs if s["category"] == "3d_cycles")
    max_2d_uses = max(c2d_counts.values()) if c2d_counts else 0
    max_3d_uses = max(c3d_counts.values()) if c3d_counts else 0
    unique_2d_scenes = len(c2d_counts)
    adjacent_dups = sum(1 for i in range(1, len(segs)) if segs[i]["clip_id"] == segs[i - 1]["clip_id"])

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

    # 10-14: Video probe + CFR + zero xfade drift + Hook cuts + Visual budget
    vprobe = probe_video(mp4)
    vstream = vprobe["streams"][0]
    mp4_dur = float(vprobe["format"]["duration"])
    drift_s = abs(mp4_dur - total_s)
    bt709_ok = (
        vstream.get("width") == 1920
        and vstream.get("height") == 1080
        and vstream.get("pix_fmt") == "yuv420p"
        and vstream.get("color_range") == "tv"
        and vstream.get("r_frame_rate") == "24/1"
        and drift_s <= 0.30
    )
    hook_cuts = measure_hook_hard_cuts(mp4, 30.0)
    vbudget = measure_visual_budget(mp4)

    # 15: Audio master
    lufs = float(audio_qa.get("integrated_lufs", audio_qa.get("measured_lufs", -99.0)))
    dbtp = float(audio_qa.get("true_peak_dbtp", audio_qa.get("measured_dbtp", 0.0)))
    slices_under_14 = int(audio_qa["slices_under_14db"])

    # 16: Zero em-dashes / en-dashes
    pkg_path = proj / "05-PACKAGE-DC-01.md"
    pkg_txt = pkg_path.read_text(encoding="utf-8") if pkg_path.exists() else ""
    dashes = script_txt.count("\u2014") + script_txt.count("\u2013") + pkg_txt.count("\u2014") + pkg_txt.count("\u2013")

    # 17: Zero mid-sentence cuts (verified against dc01_sentences.json & words.json)
    valid_cuts = {0.0, round(total_s, 3)}
    for s in sentences:
        valid_cuts.add(round(float(s["cut_after_s"]), 3))
    mid_sentence_cuts = 0
    for seg in segs[:-1]:
        cut_t = float(seg["end_s"])
        if not any(abs(cut_t - vc) <= 0.045 for vc in valid_cuts):
            mid_sentence_cuts += 1

    # 18: Smooth xfade transitions (fade + fadeblack act resets, zero raw 0.00s concat chain)
    xfade_segs = [
        s for s in segs[:-1]
        if s.get("transition_out", {}).get("type") in ("fade", "fadeblack")
        and float(s.get("transition_out", {}).get("dur_s", 0.0)) >= 0.25
    ]
    fadeblack_count = sum(1 for s in segs[:-1] if s.get("transition_out", {}).get("type") == "fadeblack")
    xfade_ok = (len(xfade_segs) == len(segs) - 1) and (fadeblack_count >= 4)

    # 19: Animated 2D-07 wipe lower-thirds
    lt_segs = [s for s in segs if s.get("lower_third") and s["lower_third"].get("title")]
    lt_count = len(lt_segs)

    # 20: Max 3D clip reuse <= 3x and 0 adjacent duplicates
    reuse_3d_ok = (max_3d_uses <= 3) and (adjacent_dups == 0)

    # 21: Real moving NASA/ESA video B-roll segments
    moving_broll = [
        s for s in segs
        if s.get("kind") == "video_broll" and str(s.get("source", "")).lower().endswith(".mp4")
    ]
    moving_broll_count = len(moving_broll)

    # 22: Semantic visual-to-narration sync + upgraded 2D NASA planet spheres & 3D paper tilt
    def active_clip_at(t_mid: float) -> str:
        for s in segs:
            if float(s["start_s"]) - 0.05 <= t_mid <= float(s["end_s"]) + 0.05:
                return s["clip_id"]
        return "NONE"

    landmarks = [
        (5, ("Gan_03_MagnetosphereFlyby",)),
        (16, ("DC01-2D-01-PlanetScale24s",)),
        (28, ("D4_cycles_io_volcanic_caldera",)),
        (29, ("Eur_05_AlabasterIceFlyby",)),
        (60, ("DC01-2D-06-Galileo1996WorldShift28s",)),
        (87, ("DC01-2D-09-OceanVolumeBars22s",)),
        (103, ("DC01-2D-11-ClubSandwichCutaway26s",)),
        (112, ("kb_tros_zoom",)),
        (117, ("broll_roth_hubble_vapor",)),
        (123, ("broll_esa_ariane5_liftoff",)),
        (129, ("Gan_05_JuicePolarOrbit",)),
    ]
    sem_mismatches = []
    sent_by_idx = {int(s["idx"]): s for s in sentences}
    for s_idx, allowed in landmarks:
        if s_idx in sent_by_idx:
            st = sent_by_idx[s_idx]
            t_mid = 0.5 * (float(st["start_s"]) + float(st["end_s"]))
            got = active_clip_at(t_mid)
            if got not in allowed:
                sem_mismatches.append(f"s{s_idx}@{t_mid:.1f}s={got}")
    tsx_2d = (REPO / "studio" / "src" / "spacerace_engine" / "episodes" / "dc01_ganymede" / "DC01_Ganymede2D.tsx").read_text(encoding="utf-8")
    has_real_2d_planets = ("nasa_pluto_sputnik_t8.jpg" in tsx_2d) and ("ganymede_usgs_4k.jpg" in tsx_2d)
    has_3d_paper_tilt = ("1400px" in tsx_2d or "perspective: 1400" in tsx_2d) and ("rotateX(" in tsx_2d)
    semantic_ok = (len(sem_mismatches) == 0) and has_real_2d_planets and has_3d_paper_tilt

    checks = [
        ("01_spoken_wpm_1x_native", wpm_authentic_ok, f"{spoken_wpm:.1f} WPM @ {atempo_factor:.2f}x (145-188 WPM, ZERO atempo)"),
        ("02_duration_min", 11.8 <= duration_min <= 22.0, f"{duration_min:.2f} min (target 11.8-22.0)"),
        ("03_max_2d_clip_uses", max_2d_uses == 1, f"max {max_2d_uses}x per 2D clip (target == 1)"),
        ("04_unique_word_synced_2d", unique_2d_scenes == 12, f"{unique_2d_scenes} unique 2D scenes (target == 12)"),
        ("05_wrong_planet_clips", wrong_planet == 0, f"{wrong_planet} off-topic clips (target == 0)"),
        ("06_threejs_3d_planets", threejs_3d == 0, f"{threejs_3d} Three.js 3D planet clips (target == 0)"),
        ("07_pct_3d_cycles", 35.0 <= pct_3d <= 45.0, f"{pct_3d:.2f}% 3D Cycles (target 35-45%)"),
        ("08_pct_2d_vector", 35.0 <= pct_2d <= 45.0, f"{pct_2d:.2f}% 2D Vector (target 35-45%)"),
        ("09_pct_nasa_archival", 16.0 <= pct_nasa <= 25.0, f"{pct_nasa:.2f}% NASA/ESA Archival (target 16-25%)"),
        ("10_bt709_1080p24_cfr_tv", bt709_ok, f"{vstream.get('width')}x{vstream.get('height')} {vstream.get('r_frame_rate')} {vstream.get('color_range')} drift={drift_s:.3f}s"),
        ("11_hook_hard_cuts_30s", hook_cuts <= 2, f"{hook_cuts} hard cuts in 0-30s (target <= 2)"),
        ("12_dominant_bg_pct", 55.0 <= vbudget["dominant_bg_pct"] <= 94.0, f"{vbudget['dominant_bg_pct']:.1f}% dark void (target 55-94%)"),
        ("13_edge_density_pct", 0.8 <= vbudget["edge_density_pct"] <= 10.0, f"{vbudget['edge_density_pct']:.2f}% edge density (target 0.8-10%)"),
        ("14_long_h_lines", vbudget["long_h_lines_per_frame"] == 0.0, f"{vbudget['long_h_lines_per_frame']} HUD lines/frame (target 0.0)"),
        ("15_audio_master_clarity", (-14.5 <= lufs <= -13.5) and (dbtp <= -1.0) and (slices_under_14 == 0), f"{lufs:.1f} LUFS, {dbtp:.1f} dBTP, {slices_under_14} slices <14dB"),
        ("16_zero_dashes", dashes == 0, f"{dashes} em/en-dashes (target 0)"),
        ("17_zero_mid_sentence_cuts", mid_sentence_cuts == 0, f"{mid_sentence_cuts}/{len(segs)-1} mid-sentence cuts (target 0)"),
        ("18_xfade_transitions", xfade_ok, f"{len(xfade_segs)}/{len(segs)-1} xfade transitions ({fadeblack_count} fadeblack resets)"),
        ("19_lower_thirds_2d07", lt_count >= 5, f"{lt_count} animated 2D-07 wipe lower-thirds (target >= 5)"),
        ("20_max_3d_clip_reuse", reuse_3d_ok, f"max {max_3d_uses}x per 3D clip, {adjacent_dups} adjacent dups (target <= 3x, 0 adj)"),
        ("21_moving_agency_broll", moving_broll_count >= 5, f"{moving_broll_count} real moving NASA/ESA video B-roll shots (target >= 5)"),
        ("22_semantic_visual_sync", semantic_ok, f"{len(landmarks)-len(sem_mismatches)}/{len(landmarks)} landmarks synced, 2D NASA spheres={has_real_2d_planets}, 3D paper={has_3d_paper_tilt}"),
    ]

    total_checks = len(checks)
    passed = sum(1 for _, ok, _ in checks if ok)
    print("=" * 84)
    for name, ok, detail in checks:
        tag = "PASS" if ok else "FAIL"
        print(f"[{tag}] {name:26s} | {detail}")
    print("=" * 84)
    print(f"AUDIT RESULT: {passed}/{total_checks} MARKET VARIABLES PASS")

    payload = {
        "passed": passed,
        "total": total_checks,
        "checks": [{"name": n, "pass": ok, "detail": d} for n, ok, d in checks],
    }
    (proj / "dc01_v2_audit_16vars.json").write_text(json.dumps(payload, indent=2), encoding="utf-8")
    (proj / "dc01_v4_audit_22vars.json").write_text(json.dumps(payload, indent=2), encoding="utf-8")

    if passed != total_checks:
        sys.exit(1)


if __name__ == "__main__":
    main()
