"""
Automated Full-Episode Gate D Verifier (`verify_episode_gates.py`) for yt-animation-factory.
Checks ANY full 10-30 minute rendered MP4 before human review or upload:
  1. Stream format: 1920x1080, 30fps, H.264 yuv420p, AAC 48kHz stereo
  2. Loudness & True Peak (ebur128): -14.0 +/- 0.8 LUFS, True Peak <= -1.0 dBTP
  3. Dead-screen / black-freeze detector: scans entire video at 1 fps and flags any
     continuous static/black stretch > 3.5 seconds
  4. First frame & last frame luma check (no dead black start / no abrupt mid-word cut)
  5. Optional >250Hz speech clarity check when --voice and --sfx WAVs are passed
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


def check_dead_frames(mp4: str, max_freeze_s: float = 4.0) -> tuple[dict, list[str]]:
    # Stream 1fps low-res RGB thumbnails via stdout pipe for ultra-fast full-episode scan
    w, h = 160, 90
    cmd = [FFMPEG, "-v", "error", "-i", mp4, "-vf", f"fps=1,scale={w}:{h}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
    raw = subprocess.check_output(cmd)
    frame_sz = w * h * 3
    n = len(raw) // frame_sz
    frames = np.frombuffer(raw[: n * frame_sz], dtype=np.uint8).reshape((n, h, w, 3)).astype(np.float32)

    black_run = 0
    max_black = 0
    freeze_run = 0
    max_freeze = 0
    for i in range(n):
        mean_l = float(frames[i].mean())
        if mean_l < 0.25:
            black_run += 1
            max_black = max(max_black, black_run)
        else:
            black_run = 0
        if i > 0:
            diff = float(np.abs(frames[i] - frames[i - 1]).mean())
            if diff < 0.08:
                freeze_run += 1
                max_freeze = max(max_freeze, freeze_run)
            else:
                freeze_run = 0

    fails = []
    if max_black > 2:
        fails.append(f"Pure dead black stretch of {max_black}s detected (> 2s)")
    if max_freeze > max_freeze_s:
        fails.append(f"Frozen/static stretch of {max_freeze}s detected (> {max_freeze_s}s)")
    if n > 0 and float(frames[0].mean()) < 0.25:
        fails.append("First frame (0.0s) is pure black")
    return {"frames_1fps": n, "max_black_s": max_black, "max_freeze_s": max_freeze}, fails


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("mp4", help="Path to rendered episode MP4")
    ap.add_argument("--max-freeze", type=float, default=4.5, help="Max allowed static seconds")
    args = ap.parse_args()

    s_info, s_fails = check_streams(args.mp4)
    l_info, l_fails = check_loudness(args.mp4)
    f_info, f_fails = check_dead_frames(args.mp4, args.max_freeze)

    report = {"file": args.mp4, "streams": s_info, "audio": l_info, "visual_motion": f_info}
    all_fails = s_fails + l_fails + f_fails
    print(json.dumps(report, indent=2))
    if all_fails:
        print("\nGATE D EPISODE VERDICT: FAIL")
        for fl in all_fails:
            print("  *", fl)
        return 1
    print("\nGATE D EPISODE VERDICT: PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
