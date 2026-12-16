"""
PICTURE-ONLY blind preparation (muted). This is NOT a style or sound verdict (v6, 2026-12-16).
A muted model judge scored DC-01 8.5/10 while the real sound-on comparison scored 4.5/10.
For anything about feel, sound, voice or pacing use make_sound_on_pair.py (sound on, back to back).

- True 50/50 coin-flip randomization (Studio 1 vs Studio 2) stored privately in blind_key_DO_NOT_READ.json.
- Muted visual-only (-an) 1920x1080 24fps BT.709 tv side-by-side MP4: picture comparison only.
- Completely symmetric 15-spot SBS sheet AND paired 360px phone sheet for BOTH Studio 1 and Studio 2.
- Deterministic ffprobe stream, hard cut-count, negative style budget, pre-cut flash, frozen tail, and audio LUFS/dBTP checks.
"""
import argparse
import json
import os
import re
import secrets
import shutil
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

TOOLS_DIR = os.path.dirname(os.path.abspath(__file__))
if TOOLS_DIR not in sys.path:
    sys.path.insert(0, TOOLS_DIR)

import extract_negative_style_budget as ensb

FFMPEG = ensb.FFMPEG
FFPROBE = (
    FFMPEG.replace("ffmpeg.exe", "ffprobe.exe")
    if FFMPEG.lower().endswith("ffmpeg.exe")
    else (shutil.which("ffprobe") or "ffprobe")
)

BT709_FLAGS = [
    "-color_range", "tv",
    "-colorspace", "bt709",
    "-color_primaries", "bt709",
    "-color_trc", "bt709",
    "-pix_fmt", "yuv420p",
]
NORM = "scale=1920:1080:in_range=auto:out_range=tv:out_color_matrix=bt709,setsar=1,fps=24,format=yuv420p"


def load_font(path: str, size: int):
    try:
        return ImageFont.truetype(path, size)
    except OSError:
        return ImageFont.load_default()


def probe_video(mp4_path: str) -> dict:
    cmd = [
        FFPROBE, "-v", "error", "-show_streams", "-show_format",
        "-of", "json", mp4_path,
    ]
    raw = subprocess.check_output(cmd, text=True)
    data = json.loads(raw)
    vstream = next((s for s in data.get("streams", []) if s.get("codec_type") == "video"), {})
    astream = next((s for s in data.get("streams", []) if s.get("codec_type") == "audio"), None)
    duration = float(data.get("format", {}).get("duration", 0.0) or 0.0)
    w = int(vstream.get("width", 0) or 0)
    h = int(vstream.get("height", 0) or 0)
    r_fps = vstream.get("r_frame_rate", "")
    pix_fmt = vstream.get("pix_fmt", "")
    c_range = vstream.get("color_range", "")
    c_space = vstream.get("color_space", "")
    ok = (
        w == 1920
        and h == 1080
        and r_fps in ("24/1", "24000/1000")
        and pix_fmt == "yuv420p"
        and c_range == "tv"
        and c_space == "bt709"
    )
    return {
        "width": w,
        "height": h,
        "r_frame_rate": r_fps,
        "pix_fmt": pix_fmt,
        "color_range": c_range,
        "color_space": c_space,
        "duration_s": round(duration, 3),
        "has_audio": astream is not None,
        "stream_pass": ok,
    }


def count_cuts(mp4_path: str, thresh: float = 0.28) -> dict:
    res = subprocess.run(
        [
            FFMPEG, "-hide_banner", "-i", mp4_path,
            "-vf", f"select='gt(scene,{thresh})',showinfo",
            "-f", "null", "-",
        ],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )
    times = []
    for line in res.stderr.splitlines():
        if "pts_time:" in line:
            try:
                times.append(round(float(line.split("pts_time:")[1].split()[0]), 2))
            except ValueError:
                pass
    return {"cut_count": len(times), "cut_times": times}


def check_tail_and_flashes(mp4_path: str, duration_s: float, cut_times: list) -> dict:
    # Check last 0.35s for frozen tail frame (mean abs diff between t=dur-0.38 and t=dur-0.06)
    tmp_a = mp4_path + "._tail_a.png"
    tmp_b = mp4_path + "._tail_b.png"
    tail_diff = None
    try:
        t1 = max(0.0, duration_s - 0.38)
        t2 = max(0.0, duration_s - 0.06)
        subprocess.run([FFMPEG, "-y", "-v", "error", "-ss", f"{t1:.3f}", "-i", mp4_path, "-frames:v", "1", tmp_a], check=True)
        subprocess.run([FFMPEG, "-y", "-v", "error", "-ss", f"{t2:.3f}", "-i", mp4_path, "-frames:v", "1", tmp_b], check=True)
        if os.path.exists(tmp_a) and os.path.exists(tmp_b):
            arr_a = np.asarray(Image.open(tmp_a).convert("L"), dtype=np.float32)
            arr_b = np.asarray(Image.open(tmp_b).convert("L"), dtype=np.float32)
            tail_diff = round(float(np.mean(np.abs(arr_b - arr_a))), 3)
    finally:
        for p in (tmp_a, tmp_b):
            if os.path.exists(p):
                os.remove(p)

    # Check pre-cut 2-frame brightness jump at each detected cut
    max_pre_cut_jump = 0.0
    for ct in cut_times[:10]:
        f1 = mp4_path + "._pre1.png"
        f2 = mp4_path + "._pre2.png"
        try:
            subprocess.run([FFMPEG, "-y", "-v", "error", "-ss", f"{max(0.0, ct - 0.12):.3f}", "-i", mp4_path, "-frames:v", "1", f1], check=True)
            subprocess.run([FFMPEG, "-y", "-v", "error", "-ss", f"{max(0.0, ct - 0.04):.3f}", "-i", mp4_path, "-frames:v", "1", f2], check=True)
            if os.path.exists(f1) and os.path.exists(f2):
                m1 = float(np.mean(np.asarray(Image.open(f1).convert("L"), dtype=np.float32)))
                m2 = float(np.mean(np.asarray(Image.open(f2).convert("L"), dtype=np.float32)))
                max_pre_cut_jump = max(max_pre_cut_jump, round(abs(m2 - m1), 2))
        finally:
            for p in (f1, f2):
                if os.path.exists(p):
                    os.remove(p)

    return {
        "tail_mean_abs_diff": tail_diff,
        "max_pre_cut_luma_jump": max_pre_cut_jump,
        "pre_cut_flash_pass": max_pre_cut_jump < 28.0,
    }


def check_audio_lufs(mp4_path: str) -> dict:
    res = subprocess.run(
        [
            FFMPEG, "-hide_banner", "-i", mp4_path,
            "-af", "ebur128=peak=true", "-f", "null", "-",
        ],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )
    i_match = re.findall(r"I:\s*(-?\d+(?:\.\d+)?)\s*LUFS", res.stderr)
    p_match = re.findall(r"Peak:\s*(-?\d+(?:\.\d+)?)\s*dBFS", res.stderr)
    lufs = float(i_match[-1]) if i_match else None
    peak = float(p_match[-1]) if p_match else None
    lufs_ok = lufs is not None and (-14.6 <= lufs <= -13.4)
    peak_ok = peak is not None and (peak <= -1.0)
    return {
        "integrated_lufs": lufs,
        "true_peak_dbtp": peak,
        "lufs_pass": lufs_ok,
        "peak_pass": peak_ok,
    }


def build_muted_sbs(studio1_mp4: str, studio2_mp4: str, out_mp4: str, duration_s: float, label: str):
    bg = out_mp4 + "._bg.png"
    im = Image.new("RGB", (1920, 1080), (8, 11, 18))
    dr = ImageDraw.Draw(im)
    fh = load_font(r"C:\Windows\Fonts\segoeuib.ttf", 28)
    fs = load_font(r"C:\Windows\Fonts\consolab.ttf", 20)
    dr.rectangle([0, 0, 1920, 190], fill=(10, 14, 24))
    dr.rectangle([0, 860, 1920, 1080], fill=(10, 14, 24))
    dr.text((40, 125), "LEFT: STUDIO 1 (1080p24)", fill=(210, 224, 242), font=fh)
    dr.text((1000, 125), "RIGHT: STUDIO 2 (1080p24)", fill=(210, 224, 242), font=fh)
    dr.text((40, 910), f"BLIND VISUAL COMPARISON (MUTED) | {label}", fill=(180, 194, 214), font=fs)
    im.save(bg)
    dur_str = f"{duration_s:.3f}"
    subprocess.run(
        [
            FFMPEG, "-y", "-v", "error",
            "-framerate", "24", "-loop", "1", "-t", dur_str, "-i", bg,
            "-i", studio1_mp4, "-i", studio2_mp4,
            "-filter_complex",
            f"[1:v]scale=940:529:flags=lanczos,fps=24,setsar=1[lv];"
            f"[2:v]scale=940:529:flags=lanczos,fps=24,setsar=1[rv];"
            f"[0:v][lv]overlay=14:265[tmp];"
            f"[tmp][rv]overlay=966:265,{NORM}[vout]",
            "-map", "[vout]", "-an",
            "-t", dur_str, "-video_track_timescale", "24000",
            "-c:v", "libx264", "-crf", "16", *BT709_FLAGS, "-r", "24",
            out_mp4,
        ],
        check=True,
    )
    if os.path.exists(bg):
        os.remove(bg)


def build_sbs_15spot(sbs_mp4: str, out_jpg: str, duration_s: float):
    tw, th = 640, 360
    canvas = Image.new("RGB", (3 * tw + 40, 5 * (th + 36) + 20), (10, 12, 18))
    dr = ImageDraw.Draw(canvas)
    f_sm = load_font(r"C:\Windows\Fonts\consolab.ttf", 16)
    tmp = out_jpg + "._t.png"
    span = max(1.0, duration_s - 1.2)
    try:
        for i in range(15):
            ts = round(0.6 + i * (span / 14.0), 2)
            subprocess.run([FFMPEG, "-y", "-v", "error", "-ss", f"{ts:.2f}", "-i", sbs_mp4, "-frames:v", "1", tmp], check=True)
            im = Image.open(tmp).convert("RGB").resize((tw, th), Image.Resampling.LANCZOS)
            r, c = divmod(i, 3)
            x, y = 10 + c * (tw + 10), 10 + r * (th + 36)
            canvas.paste(im, (x, y + 24))
            dr.text((x + 6, y + 4), f"t = {ts:05.2f}s  (LEFT: STUDIO 1 | RIGHT: STUDIO 2)", fill=(235, 240, 248), font=f_sm)
    finally:
        if os.path.exists(tmp):
            os.remove(tmp)
    canvas.save(out_jpg, quality=92)


def build_symmetric_phone360(studio1_mp4: str, studio2_mp4: str, out_jpg: str, duration_s: float):
    # 15 timestamps arranged in 3 cols x 5 rows; each cell pairs Studio 1 (360x202) and Studio 2 (360x202)
    w_one, h_one = 360, 202
    gap = 8
    cell_w = w_one * 2 + gap
    cell_h = h_one + 28
    canvas = Image.new("RGB", (3 * (cell_w + 16) + 16, 5 * (cell_h + 10) + 46), (10, 12, 18))
    dr = ImageDraw.Draw(canvas)
    f_hdr = load_font(r"C:\Windows\Fonts\segoeuib.ttf", 20)
    f_sm = load_font(r"C:\Windows\Fonts\consolab.ttf", 14)
    dr.text((16, 10), "SYMMETRIC 360px PHONE CHECK: EACH CELL SHOWS STUDIO 1 (LEFT) vs STUDIO 2 (RIGHT)", fill=(235, 240, 248), font=f_hdr)
    t1_tmp = out_jpg + "._s1.png"
    t2_tmp = out_jpg + "._s2.png"
    span = max(1.0, duration_s - 1.2)
    try:
        for i in range(15):
            ts = round(0.6 + i * (span / 14.0), 2)
            subprocess.run([FFMPEG, "-y", "-v", "error", "-ss", f"{ts:.2f}", "-i", studio1_mp4, "-frames:v", "1", t1_tmp], check=True)
            subprocess.run([FFMPEG, "-y", "-v", "error", "-ss", f"{ts:.2f}", "-i", studio2_mp4, "-frames:v", "1", t2_tmp], check=True)
            im1 = Image.open(t1_tmp).convert("RGB").resize((w_one, h_one), Image.Resampling.LANCZOS)
            im2 = Image.open(t2_tmp).convert("RGB").resize((w_one, h_one), Image.Resampling.LANCZOS)
            r, c = divmod(i, 3)
            x = 16 + c * (cell_w + 16)
            y = 44 + r * (cell_h + 10)
            dr.text((x + 4, y + 4), f"t={ts:05.2f}s | STUDIO 1 (360px)", fill=(200, 215, 235), font=f_sm)
            dr.text((x + w_one + gap + 4, y + 4), f"t={ts:05.2f}s | STUDIO 2 (360px)", fill=(200, 215, 235), font=f_sm)
            canvas.paste(im1, (x, y + 22))
            canvas.paste(im2, (x + w_one + gap, y + 22))
    finally:
        for p in (t1_tmp, t2_tmp):
            if os.path.exists(p):
                os.remove(p)
    canvas.save(out_jpg, quality=92)


def main():
    parser = argparse.ArgumentParser(description="Unbiased 50/50 Blind-Judge Prep & Deterministic Gate")
    parser.add_argument("--ours", required=True, help="Path to our rendered clip MP4")
    parser.add_argument("--comp", required=True, help="Path to competitor benchmark clip MP4")
    parser.add_argument("--out-dir", required=True, help="Output directory for blind assets and telemetry")
    parser.add_argument("--label", default="30s SPACE DOCUMENTARY", help="Neutral topic label for SBS footer")
    args = parser.parse_args()

    os.makedirs(args.out_dir, exist_ok=True)
    ours_probe = probe_video(args.ours)
    comp_probe = probe_video(args.comp)
    dur = min(ours_probe["duration_s"] or 30.0, comp_probe["duration_s"] or 30.0)

    # True 50/50 coin-flip randomization
    flip = secrets.randbelow(2)
    if flip == 0:
        studio1_mp4, studio2_mp4 = args.ours, args.comp
        key_payload = {"flip": 0, "studio_1": "OURS", "studio_2": "COMPETITOR"}
    else:
        studio1_mp4, studio2_mp4 = args.comp, args.ours
        key_payload = {"flip": 1, "studio_1": "COMPETITOR", "studio_2": "OURS"}

    key_path = os.path.join(args.out_dir, "blind_key_DO_NOT_READ.json")
    with open(key_path, "w", encoding="utf-8") as f:
        json.dump(key_payload, f, indent=2)

    sbs_mp4 = os.path.join(args.out_dir, "blind_sbs_muted_30s.mp4")
    sbs_15 = os.path.join(args.out_dir, "blind_sbs_15spot.jpg")
    phone_360 = os.path.join(args.out_dir, "blind_phone360_studio1_vs_studio2.jpg")

    build_muted_sbs(studio1_mp4, studio2_mp4, sbs_mp4, dur, args.label)
    build_sbs_15spot(sbs_mp4, sbs_15, dur)
    build_symmetric_phone360(studio1_mp4, studio2_mp4, phone_360, dur)

    ours_cuts = count_cuts(args.ours)
    comp_cuts = count_cuts(args.comp)
    cut_delta = abs(ours_cuts["cut_count"] - comp_cuts["cut_count"])
    ours_tail = check_tail_and_flashes(args.ours, ours_probe["duration_s"], ours_cuts["cut_times"])
    ours_audio = check_audio_lufs(args.ours) if ours_probe["has_audio"] else {"skipped": True}
    ours_budget = ensb.sample_video(args.ours, 16)
    comp_budget = ensb.sample_video(args.comp, 16)

    # Cut counts are reported, never gated (DOCUMENTARY-ADDENDUM A5).
    overall_pass = bool(
        ours_probe["stream_pass"]
        and ours_tail["pre_cut_flash_pass"]
        and (ours_audio.get("skipped") or (ours_audio["lufs_pass"] and ours_audio["peak_pass"]))
    )

    scope = "PICTURE ONLY (muted) technical prep. Not a style, sound or quality verdict."
    report = {
        "scope": scope,
        "overall_deterministic_pass": overall_pass,
        "blind_outputs": {
            "muted_sbs_mp4": sbs_mp4,
            "sbs_15spot_jpg": sbs_15,
            "symmetric_phone360_jpg": phone_360,
        },
        "ours_stream": ours_probe,
        "comp_stream": comp_probe,
        "ours_cuts": ours_cuts,
        "comp_cuts": comp_cuts,
        "cut_delta": cut_delta,
        "ours_tail_and_flashes": ours_tail,
        "ours_audio": ours_audio,
        "ours_negative_budget": ours_budget,
        "comp_negative_budget": comp_budget,
    }
    report_path = os.path.join(args.out_dir, "deterministic_gate_report.json")
    with open(report_path, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)

    summary = {
        "scope": scope,
        "overall_deterministic_pass": overall_pass,
        "stream_pass": ours_probe["stream_pass"],
        "cut_delta": cut_delta,
        "pre_cut_flash_pass": ours_tail["pre_cut_flash_pass"],
        "audio_lufs": ours_audio.get("integrated_lufs"),
        "audio_peak_dbtp": ours_audio.get("true_peak_dbtp"),
        "muted_sbs_mp4": sbs_mp4,
        "sbs_15spot_jpg": sbs_15,
        "symmetric_phone360_jpg": phone_360,
        "report_json": report_path,
    }
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
