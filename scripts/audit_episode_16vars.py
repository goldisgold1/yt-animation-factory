"""
Permanent 7-Core Hard Mechanical Space Race Pre-Upload Gate for Dizzy Cosmos Episodes.
Replaces count-only proxies with real pixel-motion, AST engine reuse, rhythm, LRA, clean B-roll,
and 100% QA-sheet checks. Must exit 0 (7/7 CORE SPACE RACE GATES PASS) before ANY upload.
"""
import argparse
import json
import subprocess
import sys
from collections import Counter
from pathlib import Path
import numpy as np

sys.path.insert(0, r"C:\Users\Administrator\.gemini\config\skills\recreate-animation-style\tools")
import extract_negative_style_budget as ensb

FFMPEG = ensb.FFMPEG
FFPROBE = FFMPEG.replace("ffmpeg.exe", "ffprobe.exe")
REPO = Path(r"C:\Users\Administrator\.gemini\antigravity\scratch\yt-animation-factory")

BANNED_PLANET_KEYWORDS = (
    "D1_cycles_earth",
    "D2_cycles_interstellar_anomaly",
    "A1_cycles_moon",
    "A2_cycles_shackleton",
    "B1_cycles_nasa_lro",
    "C2_cycles_lunar_base",
    "D3_cycles_spacecraft_scale_lineup",
    "Lun_04",
    "juno_jiram_jupiter_ir",
    "pioneer10_1973",
)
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


def measure_clip_motion(mp4_path: Path, t0: float, dur: float) -> tuple[float, float]:
    cmd = [
        FFMPEG, "-v", "error", "-ss", f"{t0 + 0.4:.2f}", "-t", f"{max(1.5, dur - 0.8):.2f}",
        "-i", str(mp4_path), "-vf", "fps=2,scale=320:180,format=gray", "-f", "rawvideo", "-",
    ]
    raw = subprocess.check_output(cmd)
    n = len(raw) // (320 * 180)
    if n < 3:
        return (1.0, 0.0)
    arr = np.frombuffer(raw[:n * 320 * 180], dtype=np.uint8).reshape(n, 180, 320).astype(np.float32)
    diffs = np.mean(np.abs(np.diff(arr, axis=0)), axis=(1, 2))
    frozen_pct = 100.0 * float(np.mean(diffs < 0.25))
    return (round(float(np.mean(diffs)), 3), round(frozen_pct, 1))


def is_between_sentences(t: float, sentences: list[dict], total_s: float) -> bool:
    if abs(t - 0.0) <= 0.04 or abs(t - total_s) <= 0.04:
        return True
    for i, s in enumerate(sentences):
        end_s = float(s["end_s"])
        nxt_s = float(sentences[i + 1]["start_s"]) if i + 1 < len(sentences) else total_s
        if end_s - 0.045 <= t <= nxt_s + 0.045:
            return True
    return False


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--project", required=True, help="Path to episode project folder")
    args = ap.parse_args()

    proj = Path(args.project)
    mp4 = proj / "DC-01_FINAL_1080p24.mp4"
    words_meta = json.loads((proj / "words.json").read_text(encoding="utf-8"))
    manifest = json.loads((proj / "dc01_v2_assembly_manifest.json").read_text(encoding="utf-8"))
    sentences = json.loads((proj / "dc01_sentences.json").read_text(encoding="utf-8"))
    audio_qa = json.loads((proj / "dc01_audio_master_report.json").read_text(encoding="utf-8"))
    script_txt = (proj / "01-SCRIPT-DC-01.txt").read_text(encoding="utf-8")
    pkg_txt = (proj / "05-PACKAGE-DC-01.md").read_text(encoding="utf-8")

    total_s = float(words_meta.get("total_dur_s", 795.76))
    duration_min = round(total_s / 60.0, 2)
    spoken_wpm = float(words_meta.get("spoken_wpm", 154.3))
    atempo_factor = float(words_meta.get("atempo_factor", 1.0))
    rc_script = REPO / "scripts" / "prep_dc01_radio_cut.py"
    rc_has_atempo = ("atempo=" in rc_script.read_text(encoding="utf-8")) if rc_script.exists() else False

    lufs = float(audio_qa.get("integrated_lufs", -99.0))
    dbtp = float(audio_qa.get("true_peak_dbtp", 0.0))
    lra = float(audio_qa.get("lra_lu", 0.0))
    slices_u14 = int(audio_qa.get("slices_under_14db", 99))
    dashes = script_txt.count("\u2014") + script_txt.count("\u2013") + pkg_txt.count("\u2014") + pkg_txt.count("\u2013")

    # CORE 1: Voice, Duration, Breathing Audio Dynamics (LRA >= 3.2), Zero Dashes
    core1_ok = (
        145.0 <= spoken_wpm <= 188.0
        and abs(atempo_factor - 1.0) < 0.001
        and (not rc_has_atempo)
        and 11.8 <= duration_min <= 22.0
        and -14.5 <= lufs <= -13.5
        and dbtp <= -1.0
        and slices_u14 == 0
        and lra >= 3.2
        and dashes == 0
    )
    core1_detail = f"{spoken_wpm:.1f} WPM @1.00x, {duration_min}m, {lufs:.1f} LUFS, {dbtp:.1f} dBTP, LRA={lra:.1f} LU (>=3.2), {slices_u14} <14dB, {dashes} dashes"

    segs = manifest["segments"]
    c2d_counts = Counter(s["clip_id"] for s in segs if s["category"] == "2d_vector")
    c3d_counts = Counter(s["clip_id"] for s in segs if s["category"] == "3d_cycles")
    max_2d_uses = max(c2d_counts.values()) if c2d_counts else 0
    max_3d_uses = max(c3d_counts.values()) if c3d_counts else 0
    adj_dups = sum(1 for i in range(1, len(segs)) if segs[i]["clip_id"] == segs[i - 1]["clip_id"])
    wrong_planet = sum(1 for s in segs if any(b in s["clip_id"] or b in s["source"] for b in BANNED_PLANET_KEYWORDS))
    threejs_3d = sum(1 for s in segs if any(b in s["clip_id"] or b in s["source"] for b in BANNED_THREEJS_KEYWORDS))
    pct_3d = float(manifest["category_pct"]["3d_cycles"])
    pct_2d = float(manifest["category_pct"]["2d_vector"])
    pct_nasa = float(manifest["category_pct"]["nasa_archival"])

    # Subject-mismatch check: Io lava ONLY on Io narration; Europa cutaway ONLY on Europa narration
    subj_bad = []
    for s in segs:
        cid = s["clip_id"]
        nar = str(s.get("narration", "")).lower()
        if "io_volcanic" in cid and ("io" not in nar and "volcan" not in nar):
            subj_bad.append(f"{cid}@{s['start_s']}s")
        if "europa_3d_cutaway" in cid and ("europa" not in nar):
            subj_bad.append(f"{cid}@{s['start_s']}s")

    # CORE 2: 3D Space Cinema Mix & Strict Subject Lock
    core2_ok = (35.0 <= pct_3d <= 45.0) and (wrong_planet == 0) and (len(subj_bad) == 0) and (threejs_3d == 0) and (max_3d_uses <= 3) and (adj_dups == 0)
    core2_detail = f"{pct_3d:.2f}% 3D Cycles, max {max_3d_uses}x reuse, {adj_dups} adj dups, {wrong_planet} off-planet, subj_bad={subj_bad}, {threejs_3d} Three.js"

    # CORE 3: Step-5 V2D Engine AST Check + Real 2fps Motion Check on EVERY 2D Scene!
    tsx_ep = (REPO / "studio" / "src" / "spacerace_engine" / "episodes" / "dc01_ganymede" / "DC01_Ganymede2D.tsx").read_text(encoding="utf-8")
    tsx_prim = (REPO / "studio" / "src" / "spacerace_engine" / "vector_explainer" / "EpisodePrimitives.tsx").read_text(encoding="utf-8")
    uses_primitives = ("EpisodePrimitives" in tsx_ep) and ("assertSceneClearance" in tsx_prim)
    bad_p_div = ("frame / Math.max(1, durationInFrames" in tsx_ep)

    motion_fails = []
    worst_frozen = 0.0
    min_delta = 999.0
    for s in segs:
        if s["category"] == "2d_vector":
            md, frz = measure_clip_motion(mp4, float(s["start_s"]), float(s["dur_s"]))
            worst_frozen = max(worst_frozen, frz)
            min_delta = min(min_delta, md)
            if frz > 20.0 or md < 0.45:
                motion_fails.append(f"{s['clip_id']}(delta={md},frozen={frz}%)")

    core3_ok = (
        uses_primitives
        and (not bad_p_div)
        and (35.0 <= pct_2d <= 45.0)
        and (max_2d_uses == 1)
        and (len(c2d_counts) >= 15)
        and (len(motion_fails) == 0)
    )
    core3_detail = f"{len(c2d_counts)} Step-5 V2D scenes ({pct_2d:.2f}%), primitives={uses_primitives}, worst_frozen={worst_frozen:.1f}% (<=20%), min_delta={min_delta:.2f} (>=0.45), fails={motion_fails}"

    # CORE 4: Rhythm & Intercutting (<=18.5s per 2D shot, <=22s consecutive 2D, <=2 hook hard cuts)
    max_2d_shot = max((float(s["dur_s"]) for s in segs if s["category"] == "2d_vector"), default=0.0)
    max_consec_2d = 0.0
    cur_2d = 0.0
    for s in segs:
        if s["category"] == "2d_vector":
            cur_2d += float(s["dur_s"])
            max_consec_2d = max(max_consec_2d, cur_2d)
        else:
            cur_2d = 0.0
    hook_cuts = measure_hook_hard_cuts(mp4, 30.0)
    core4_ok = (max_2d_shot <= 18.5) and (max_consec_2d <= 22.0) and (hook_cuts <= 2)
    core4_detail = f"max_2d_shot={max_2d_shot:.2f}s (<=18.5s), max_consec_2d={max_consec_2d:.2f}s (<=22s), hook_hard_cuts={hook_cuts} (<=2)"

    # CORE 5: Clean 16:9 NASA/ESA B-Roll + Min Native Resolution >= 850px
    broll_segs = [s for s in segs if s.get("kind") == "video_broll" and str(s.get("source", "")).lower().endswith(".mp4")]
    ugly_broll = []
    low_res_src = []
    for s in segs:
        if s["category"] == "nasa_archival":
            src_p = Path(s["source"])
            if src_p.exists():
                pr = probe_video(src_p)
                w = int(pr["streams"][0].get("width", 0))
                if w < 850:
                    low_res_src.append(f"{s['clip_id']}({w}px)")
    for s in broll_segs:
        src_l = str(s.get("source", "")).lower()
        ss = float(s.get("params", {}).get("ss", -1.0))
        if "goddard_hubble" in src_l and 70.0 <= ss <= 120.0:
            ugly_broll.append(f"{s['clip_id']}@{ss}s")
        if "ariane5_liftoff" in src_l and 194.0 <= ss <= 206.0:
            ugly_broll.append(f"{s['clip_id']}@{ss}s")
    core5_ok = (16.0 <= pct_nasa <= 25.0) and (len(broll_segs) >= 5) and (len(ugly_broll) == 0) and (len(low_res_src) == 0)
    core5_detail = f"{pct_nasa:.2f}% NASA/ESA, {len(broll_segs)} moving 16:9 .mp4 B-roll shots, banned_windows={len(ugly_broll)}, low_res={low_res_src}"

    # CORE 6: Editorial Language (0 mid-sentence cuts, 100% xfade, V2D07 solid slabs, 11/11 landmarks)
    mid_cuts = sum(1 for seg in segs[:-1] if not is_between_sentences(float(seg["end_s"]), sentences, total_s))
    xf_cnt = sum(1 for s in segs[:-1] if s.get("transition_out", {}).get("type") in ("fade", "fadeblack") and float(s.get("transition_out", {}).get("dur_s", 0)) >= 0.25)
    fb_cnt = sum(1 for s in segs[:-1] if s.get("transition_out", {}).get("type") == "fadeblack")
    lt_cnt = sum(1 for s in segs if s.get("lower_third") and s["lower_third"].get("title"))
    lt_style_ok = manifest.get("lower_third_style") == "V2D07_solid_slab"

    def active_clip_at(tm: float) -> str:
        for s in segs:
            if float(s["start_s"]) - 0.05 <= tm <= float(s["end_s"]) + 0.05:
                return s["clip_id"]
        return "NONE"

    sent_by_idx = {int(s["idx"]): s for s in sentences}
    landmarks = [
        (5, ("Gan_03_MagnetosphereFlyby",)),
        (16, ("DC01-2D-01-PlanetScale",)),
        (28, ("D4_cycles_io_volcanic_caldera",)),
        (29, ("Eur_05_AlabasterIceFlyby",)),
        (58, ("DC01-2D-06A-Nature1996Paper",)),
        (61, ("DC01-2D-06B-PlasmaWaveLive",)),
        (87, ("DC01-2D-09-OceanVolumeBars",)),
        (104, ("DC01-2D-11B-ClubSandwichCutaway",)),
        (112, ("kb_tros_zoom",)),
        (117, ("broll_roth_hubble_vapor",)),
        (123, ("broll_esa_ariane5_pad",)),
    ]
    sem_bad = []
    for s_idx, allowed in landmarks:
        st = sent_by_idx[s_idx]
        got = active_clip_at(0.5 * (float(st["start_s"]) + float(st["end_s"])))
        if got not in allowed:
            sem_bad.append(f"s{s_idx}={got}")

    core6_ok = (mid_cuts == 0) and (xf_cnt == len(segs) - 1) and (fb_cnt >= 4) and (lt_cnt >= 5) and lt_style_ok and (len(sem_bad) == 0)
    core6_detail = f"{mid_cuts} mid-cuts, {xf_cnt}/{len(segs)-1} xfade ({fb_cnt} fadeblack), {lt_cnt} V2D07 slabs, {len(landmarks)-len(sem_bad)}/{len(landmarks)} landmarks"

    # CORE 7: Broadcast BT.709 CFR, Visual Restraint Budget & Full 100% QA Sheets
    vprobe = probe_video(mp4)
    vs = vprobe["streams"][0]
    mp4_dur = float(vprobe["format"]["duration"])
    drift = abs(mp4_dur - total_s)
    vbudget = ensb.sample_video(str(mp4), n_frames=16)
    dom_bg = round(float(vbudget["dominant_bg_pct"]), 2)
    edge_d = round(float(vbudget["edge_density_pct"]), 2)
    h_lines = round(float(vbudget["long_h_lines"]), 3)
    s2d = proj / "DC01_ALL_2D_PEAK_SHEET.jpg"
    sbr = proj / "DC01_ALL_BROLL_SHEET.jpg"
    sheets_ok = s2d.exists() and sbr.exists() and (s2d.stat().st_mtime >= mp4.stat().st_mtime - 5) and (sbr.stat().st_mtime >= mp4.stat().st_mtime - 5)

    core7_ok = (
        vs.get("width") == 1920
        and vs.get("height") == 1080
        and vs.get("pix_fmt") == "yuv420p"
        and vs.get("color_range") == "tv"
        and vs.get("r_frame_rate") == "24/1"
        and drift <= 0.25
        and 55.0 <= dom_bg <= 94.0
        and 0.8 <= edge_d <= 10.0
        and h_lines == 0.0
        and sheets_ok
    )
    core7_detail = f"1080p24 tv drift={drift:.3f}s, bg={dom_bg}%, edge={edge_d}%, hlines={h_lines}, 100%_QA_sheets={sheets_ok}"

    # CORE 8: 100% Full-Runtime Multimodal Cold-Watch Proof + Chronological Word-Order Sync
    import re as _re
    m_pluto = _re.search(r"id:\s*'pluto'.*?enterP:\s*([0-9.]+)", tsx_ep)
    m_moon = _re.search(r"id:\s*'moon'.*?enterP:\s*([0-9.]+)", tsx_ep)
    m_gan = _re.search(r"id:\s*'ganymede'.*?enterP:\s*([0-9.]+)", tsx_ep)
    word_order_ok = bool(m_pluto and m_moon and m_gan and float(m_moon.group(1)) < float(m_pluto.group(1)) < float(m_gan.group(1)))

    cw_path = proj / "cold_watch_signoff.json"
    cw_ok = False
    cw_reason = "missing cold_watch_signoff.json"
    if cw_path.exists():
        cw = json.loads(cw_path.read_text(encoding="utf-8"))
        st = mp4.stat()
        size_match = int(cw.get("mp4_size", -1)) == int(st.st_size)
        mtime_match = abs(float(cw.get("mp4_mtime", 0.0)) - float(st.st_mtime)) <= 5.0
        cov_ok = float(cw.get("coverage_pct", 0.0)) >= 100.0
        aud_ok = bool(cw.get("watched_with_audio", False))
        ref_ok = bool(cw.get("compared_against_spacerace_refs", False))
        def_ok = int(cw.get("unresolved_defects", 99)) == 0
        cw_ok = size_match and mtime_match and cov_ok and aud_ok and ref_ok and def_ok
        cw_reason = f"match={size_match and mtime_match}, cov={cw.get('coverage_pct')}%, audio={aud_ok}, refs={ref_ok}, unresolved={cw.get('unresolved_defects')}"

    core8_ok = word_order_ok and cw_ok
    core8_detail = f"word_order_sync={word_order_ok}, cold_watch=({cw_reason})"

    gates = [
        ("Core_1_Voice_Audio_LRA", core1_ok, core1_detail),
        ("Core_2_3D_Cycles_Mix", core2_ok, core2_detail),
        ("Core_3_Step5_V2D_Motion", core3_ok, core3_detail),
        ("Core_4_Rhythm_Intercut", core4_ok, core4_detail),
        ("Core_5_Clean_16x9_Broll", core5_ok, core5_detail),
        ("Core_6_Editorial_Sync", core6_ok, core6_detail),
        ("Core_7_Broadcast_And_QA", core7_ok, core7_detail),
        ("Core_8_Full_ColdWatch", core8_ok, core8_detail),
    ]

    passed = sum(1 for _, ok, _ in gates if ok)
    total_gates = len(gates)
    print("=" * 96)
    for name, ok, detail in gates:
        print(f"[{'PASS' if ok else 'FAIL'}] {name:24s} | {detail}")
    print("=" * 96)
    print(f"AUDIT RESULT: {passed}/{total_gates} CORE SPACE RACE GATES PASS")

    payload = {
        "passed": passed,
        "total": total_gates,
        "gates": [{"name": n, "pass": ok, "detail": d} for n, ok, d in gates],
    }
    (proj / "dc01_v5_audit_7core.json").write_text(json.dumps(payload, indent=2), encoding="utf-8")
    (proj / "dc01_v2_audit_16vars.json").write_text(json.dumps(payload, indent=2), encoding="utf-8")
    if passed != total_gates:
        sys.exit(1)


if __name__ == "__main__":
    main()
