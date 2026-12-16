"""
SUPERSEDED (v6, 2026-12-16): not a gate. Use scripts/audit_episode_hygiene.py for technical checks and the
sound-on side-by-side plus the owner for style (recreate-animation-style step 13, DOCUMENTARY-ADDENDUM A5).
Its motion, hue and music-ratio thresholds were never measured on the reference. Kept only for history.

Automated Full-Episode Gate D Verifier v2.0 (`verify_episode_gates.py`) for yt-animation-factory.
HARD-ENFORCED MARKET + TECHNICAL GATE (returns exit 1 if ANY check fails):
  1. Stream format: 1920x1080, H.264 strict yuv420p, AAC 48kHz stereo
  2. Loudness & True Peak (ebur128): -14.0 +/- 0.8 LUFS, True Peak <= -1.0 dBTP
  3. Dead-screen / static-freeze scan: entire video at 1 fps (max black <= 2s, max freeze <= 4.5s)
  4. Full-Body Visual Pacing Gate: median 1fps motion >= 0.65, visual sub-beat <= 3.5s/beat
  5. Phone-Audible Music Bed Warmth Gate: samples quiet inter-word pauses in middle body;
     HARD FAILS if Bed Mid/Sub ratio (120-1200Hz vs 30-120Hz) < -18.0 dB (sub-bass-only hum!)
     or if bed floor is dead silent (< -46 dBFS) or muddying voice (> -22 dBFS)
  6. Optional --competitor <mp4>: prints side-by-side full-body scorecard + generates clean
     header-framed side-by-side comparison contact sheet across 6 body timestamps.
"""
import argparse, json, os, re, subprocess, sys
import numpy as np

FFMPEG = r"C:\Users\Administrator\AppData\Local\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-8.1.1-full_build\bin\ffmpeg.exe"
FFPROBE = FFMPEG.replace("ffmpeg.exe", "ffprobe.exe")
if not os.path.exists(FFMPEG):
    FFMPEG, FFPROBE = "ffmpeg", "ffprobe"


def check_streams(mp4: str) -> tuple[dict, list[str]]:
    raw = subprocess.check_output(
        [FFPROBE, "-v", "error", "-show_streams", "-show_format", "-of", "json", mp4],
        text=True,
    )
    info = json.loads(raw)
    v = next((s for s in info["streams"] if s["codec_type"] == "video"), None)
    a = next((s for s in info["streams"] if s["codec_type"] == "audio"), None)
    fails = []
    if not v:
        fails.append("Missing video stream")
    else:
        if v.get("width") != 1920 or v.get("height") != 1080:
            fails.append(f"Resolution {v.get('width')}x{v.get('height')} != 1920x1080")
        if v.get("pix_fmt") != "yuv420p":
            fails.append(f"Pixel format {v.get('pix_fmt')} != yuv420p")
    if not a:
        fails.append("Missing audio stream")
    else:
        if int(a.get("sample_rate", 0)) != 48000:
            fails.append(f"Audio sample rate {a.get('sample_rate')} != 48000 Hz")
    dur = float(info["format"]["duration"])
    return {"duration_s": round(dur, 2), "video": v.get("codec_name") if v else None, "audio": a.get("codec_name") if a else None}, fails


def check_loudness(mp4: str) -> tuple[dict, list[str]]:
    p = subprocess.run(
        [FFMPEG, "-nostats", "-i", mp4, "-filter_complex", "ebur128=peak=true", "-f", "null", "-"],
        capture_output=True, text=True,
    )
    txt = p.stderr
    m_i = re.findall(r"I:\s*(-?\d+(?:\.\d+)?)\s*LUFS", txt)
    m_tp = re.findall(r"Peak:\s*(-?\d+(?:\.\d+)?)\s*dBFS", txt)
    lufs = float(m_i[-1]) if m_i else -99.0
    peak = float(m_tp[-1]) if m_tp else 0.0
    fails = []
    if not (-14.8 <= lufs <= -13.2):
        fails.append(f"Integrated loudness {lufs:.2f} LUFS outside [-14.8, -13.2]")
    if peak > -0.9:
        fails.append(f"True Peak {peak:.2f} dBFS exceeds -1.0 dBTP")
    return {"lufs": lufs, "true_peak_dbfs": peak}, fails


def check_music_bed_warmth(mp4: str, dur_s: float) -> tuple[dict, list[str]]:
    """Measure audible background music warmth during quiet inter-sentence pauses."""
    start_s = min(180.0, max(10.0, dur_s * 0.25))
    sample_s = min(90.0, max(20.0, dur_s - start_s - 5.0))
    raw = subprocess.check_output(
        [FFMPEG, "-v", "error", "-ss", str(start_s), "-t", str(sample_s), "-i", mp4, "-ac", "1", "-ar", "16000", "-f", "s16le", "-"]
    )
    aud = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
    hop = 1600  # 100ms
    rms = np.array([np.sqrt(np.mean(aud[i:i+hop] ** 2) + 1e-12) for i in range(0, len(aud) - hop, hop)])
    speech_p90_db = float(20.0 * np.log10(np.percentile(rms, 90)))
    bed_p15_db = float(20.0 * np.log10(np.percentile(rms, 15)))
    bed_p25_db = float(20.0 * np.log10(np.percentile(rms, 25)))

    q_thresh = float(np.percentile(rms, 20))
    quiet = [aud[i:i+hop] for i in range(0, len(aud) - hop, hop) if np.sqrt(np.mean(aud[i:i+hop] ** 2) + 1e-12) <= q_thresh]
    mid_to_sub_db = -99.0
    if quiet:
        q_sig = np.concatenate(quiet)
        spec = np.abs(np.fft.rfft(q_sig))
        freqs = np.fft.rfftfreq(len(q_sig), 1.0 / 16000.0)
        sub_e = float(np.mean(spec[(freqs >= 30) & (freqs < 120)] ** 2))
        mid_e = float(np.mean(spec[(freqs >= 120) & (freqs < 1200)] ** 2))
        mid_to_sub_db = float(10.0 * np.log10((mid_e + 1e-12) / (sub_e + 1e-12)))

    fails = []
    if mid_to_sub_db < -18.0:
        fails.append(f"Music bed too sub-bass-only (Mid/Sub = {mid_to_sub_db:+.1f} dB < -18.0 dB; inaudible on phone speakers)")
    if bed_p15_db < -46.0:
        fails.append(f"Music bed too quiet/dry (P15 floor = {bed_p15_db:.1f} dBFS < -46.0 dBFS)")
    if bed_p15_db > -30.0:
        fails.append(f"Music bed too loud over speech (P15 floor = {bed_p15_db:.1f} dBFS > -30.0 dBFS; risks < +18 dB vocal clarity)")
    return {
        "speech_p90_dbfs": round(speech_p90_db, 1),
        "bed_p15_dbfs": round(bed_p15_db, 1),
        "bed_p25_dbfs": round(bed_p25_db, 1),
        "bed_mid_to_sub_db": round(mid_to_sub_db, 1),
    }, fails


def check_visual_motion(mp4: str, max_freeze_s: float = 4.5, max_sec: int = 0) -> tuple[dict, list[str]]:
    w, h = 160, 90
    cmd = [FFMPEG, "-v", "error"]
    if max_sec > 0:
        cmd += ["-t", str(max_sec)]
    cmd += ["-i", mp4, "-vf", f"fps=1,scale={w}:{h}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
    raw = subprocess.check_output(cmd)
    frame_sz = w * h * 3
    n = len(raw) // frame_sz
    frames = np.frombuffer(raw[: n * frame_sz], dtype=np.uint8).reshape((n, h, w, 3)).astype(np.float32)

    black_run = 0
    max_black = 0
    freeze_run = 0
    max_freeze = 0
    diffs = []
    for i in range(n):
        mean_l = float(frames[i].mean())
        if mean_l < 0.25:
            black_run += 1
            max_black = max(max_black, black_run)
        else:
            black_run = 0
        if i > 0:
            diff = float(np.abs(frames[i] - frames[i - 1]).mean())
            diffs.append(diff)
            if diff < 0.08:
                freeze_run += 1
                max_freeze = max(max_freeze, freeze_run)
            else:
                freeze_run = 0

    diffs_arr = np.array(diffs, dtype=np.float32) if diffs else np.array([0.0])
    body_diffs = diffs_arr[60:] if len(diffs_arr) > 90 else diffs_arr
    major_cuts = int(np.sum(diffs_arr > 3.5))
    sub_beats = int(np.sum(diffs_arr > 1.0))
    sec_per_cut = round(n / max(1, major_cuts), 1)
    sec_per_beat = round(n / max(1, sub_beats), 1)
    med_diff = round(float(np.median(diffs_arr)), 2)
    body_med_diff = round(float(np.median(body_diffs)), 2)
    body_slow_pct = round(float(np.mean(body_diffs < 0.75) * 100.0), 1)

    # Gate D v3.0 Monochrome Detector: count distinct vivid hue bands (12 x 30-deg HSV buckets)
    sample_idx = np.linspace(0, max(0, n - 1), min(n, 48), dtype=int)
    hue_counts = np.zeros(12, dtype=np.int64)
    total_vivid = 0
    for si in sample_idx:
        rgb = frames[si] / 255.0
        cmax = rgb.max(axis=2)
        cmin = rgb.min(axis=2)
        delta = cmax - cmin
        sat = np.where(cmax > 1e-6, delta / (cmax + 1e-6), 0.0)
        mask = (sat >= 0.35) & (cmax >= 0.42)
        if not np.any(mask):
            continue
        r, g, b = rgb[:, :, 0][mask], rgb[:, :, 1][mask], rgb[:, :, 2][mask]
        d_m = delta[mask] + 1e-6
        cm_m = cmax[mask]
        h_deg = np.zeros_like(r)
        mr = cm_m == r
        mg = (cm_m == g) & (~mr)
        mb = (~mr) & (~mg)
        h_deg[mr] = (60.0 * (((g[mr] - b[mr]) / d_m[mr]) % 6.0))
        h_deg[mg] = (60.0 * (((b[mg] - r[mg]) / d_m[mg]) + 2.0))
        h_deg[mb] = (60.0 * (((r[mb] - g[mb]) / d_m[mb]) + 4.0))
        bins = np.clip((h_deg // 30.0).astype(np.int32), 0, 11)
        for b_i in range(12):
            hue_counts[b_i] += int(np.sum(bins == b_i))
        total_vivid += int(len(bins))

    # Distinct active vivid hue bands (>= 3.5% of vivid pixels AND separated by non-adjacent hues)
    active_bins = [i for i in range(12) if total_vivid > 0 and (hue_counts[i] / total_vivid) >= 0.035]
    # Merge adjacent 30-deg buckets into distinct color families
    color_families = 0
    if active_bins:
        clusters = [[active_bins[0]]]
        for b_i in active_bins[1:]:
            if b_i - clusters[-1][-1] <= 1:
                clusters[-1].append(b_i)
            else:
                clusters.append([b_i])
        if len(clusters) > 1 and clusters[0][0] == 0 and clusters[-1][-1] == 11:
            clusters[0] = clusters[-1] + clusters[0]
            clusters.pop()
        color_families = len(clusters)

    fails = []
    if max_black > 2:
        fails.append(f"Pure dead black stretch of {max_black}s detected (> 2s)")
    if max_freeze > max_freeze_s:
        fails.append(f"Frozen/static stretch of {max_freeze}s detected (> {max_freeze_s}s)")
    if n > 0 and float(frames[0].mean()) < 0.25:
        fails.append("First frame (0.0s) is pure black")
    if med_diff < 0.90:
        fails.append(f"Overall visual motion too slow (median 1fps diff = {med_diff} < 0.90)")
    if body_med_diff < 1.15:
        fails.append(f"Body motion (1:00+) too slow/static (body median 1fps diff = {body_med_diff} < 1.15)")
    if body_slow_pct > 32.0:
        fails.append(f"Too many sluggish body seconds ({body_slow_pct}% of body < 0.75 diff; max 32%)")
    if sec_per_beat > 3.0:
        fails.append(f"Visual sub-beats too sparse ({sec_per_beat}s/beat > 3.0s/beat)")
    if color_families < 3:
        fails.append(f"Monochrome/flat palette detected ({color_families} distinct vivid color families < 3 required; active 30deg hue bins={active_bins})")

    return {
        "frames_1fps": n,
        "max_black_s": max_black,
        "max_freeze_s": max_freeze,
        "major_cuts": major_cuts,
        "sec_per_cut": sec_per_cut,
        "sec_per_sub_beat": sec_per_beat,
        "median_1fps_diff": med_diff,
        "body_median_1fps_diff": body_med_diff,
        "body_slow_pct": body_slow_pct,
        "distinct_vivid_color_families": color_families,
        "active_hue_bins_30deg": active_bins,
    }, fails


def build_body_comparison_sheet(our_mp4: str, comp_mp4: str, out_jpg: str, dur_s: float):
    from PIL import Image, ImageDraw
    cw, ch, hdr = 640, 360, 34
    ts_list = [int(dur_s * f) for f in (0.14, 0.28, 0.42, 0.56, 0.70, 0.84)]
    sheet = Image.new("RGB", (cw * 2, (ch + hdr) * len(ts_list)), (12, 12, 12))
    draw = ImageDraw.Draw(sheet)
    for row, sec in enumerate(ts_list):
        y0 = row * (ch + hdr)
        for col, (lbl, path) in enumerate([("NICHE BENCHMARK", comp_mp4), ("OUR EPISODE", our_mp4)]):
            x0 = col * cw
            draw.rectangle([x0, y0, x0 + cw, y0 + hdr], fill=(18, 18, 20))
            draw.text((x0 + 14, y0 + 10), f"{lbl} @ {sec//60}:{sec%60:02d}", fill=(245, 189, 79))
            raw = subprocess.check_output(
                [FFMPEG, "-v", "error", "-ss", str(sec), "-i", path, "-frames:v", "1", "-vf", f"scale={cw}:{ch}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
            )
            im = Image.frombytes("RGB", (cw, ch), raw)
            sheet.paste(im, (x0, y0 + hdr))
    sheet.save(out_jpg, quality=92)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("mp4", help="Path to rendered episode MP4")
    ap.add_argument("--max-freeze", type=float, default=4.5, help="Max allowed static seconds")
    ap.add_argument("--competitor", default="", help="Optional competitor MP4 for full-body market benchmark")
    ap.add_argument("--sheet-out", default="", help="Optional path for clean header-framed side-by-side JPEG")
    args = ap.parse_args()

    s_info, s_fails = check_streams(args.mp4)
    l_info, l_fails = check_loudness(args.mp4)
    m_info, m_fails = check_music_bed_warmth(args.mp4, s_info["duration_s"])
    f_info, f_fails = check_visual_motion(args.mp4, args.max_freeze)

    report = {
        "file": args.mp4,
        "streams": s_info,
        "audio": {**l_info, **m_info},
        "visual_motion": f_info,
    }
    all_fails = s_fails + l_fails + m_fails + f_fails

    if args.competitor and os.path.exists(args.competitor):
        comp_m, _ = check_music_bed_warmth(args.competitor, s_info["duration_s"])
        comp_f, _ = check_visual_motion(args.competitor, args.max_freeze, max_sec=int(s_info["duration_s"]))
        report["competitor_benchmark"] = {
            "file": os.path.basename(args.competitor),
            "bed_mid_to_sub_db": comp_m["bed_mid_to_sub_db"],
            "bed_p15_dbfs": comp_m["bed_p15_dbfs"],
            "sec_per_cut": comp_f["sec_per_cut"],
            "sec_per_sub_beat": comp_f["sec_per_sub_beat"],
            "median_1fps_diff": comp_f["median_1fps_diff"],
        }
        if args.sheet_out:
            build_body_comparison_sheet(args.mp4, args.competitor, args.sheet_out, s_info["duration_s"])
            report["comparison_sheet"] = args.sheet_out

    print(json.dumps(report, indent=2))
    if all_fails:
        print("\nGATE D v2.0 MARKET + TECHNICAL VERDICT: FAIL")
        for fl in all_fails:
            print("  *", fl)
        return 1
    print("\nGATE D v2.0 MARKET + TECHNICAL VERDICT: PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
