"""
Universal Quantitative Style & Restraint Extractor for `recreate-animation-style`.
Works on ANY visual style (dark void like Carter/3B1B, bright parchment like Rover/Field Courier,
flat vector like Kurzgesagt/BodyBunch, or 3D documentary like Fern).

Measures what a benchmark competitor channel REFUSES to put on screen:
  - dominant_bg_pct: % of frame occupied by the frame's dominant empty background color (any color, not just black!)
  - edge_density_pct: Sobel gradient complexity % (catches "2x busier AI clutter" regardless of palette!)
  - long_h_lines: count of long horizontal box borders (catches SaaS/HUD card addiction)
  - bot_watermark_edge_pct: activity inside bottom-center watermark zone (catches self-branding pills)
  - vivid_pct / mean_luma / p95_luma: compares Video Body vs Thumbnail visual horsepower tier
"""
import glob, json, os, subprocess, sys, tempfile
import numpy as np
from PIL import Image

FFMPEG = r"C:\Users\Administrator\AppData\Local\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-8.1.1-full_build\bin\ffmpeg.exe"
if not os.path.exists(FFMPEG):
    FFMPEG = "ffmpeg"


def analyze_image(img_path: str) -> dict:
    im = Image.open(img_path).convert("RGB")
    arr = np.asarray(im, dtype=np.float32)
    h, w, _ = arr.shape
    luma = 0.2126 * arr[:, :, 0] + 0.7152 * arr[:, :, 1] + 0.0722 * arr[:, :, 2]

    # 1. Dominant background color % (palette-agnostic: quantize RGB to 16-level buckets, find top mode)
    q = (arr // 16).astype(np.int32)
    keys = (q[:, :, 0] << 8) | (q[:, :, 1] << 4) | q[:, :, 2]
    vals, counts = np.unique(keys, return_counts=True)
    dom_key = vals[int(np.argmax(counts))]
    dom_rgb = np.array([(dom_key >> 8) * 16 + 8, ((dom_key >> 4) & 15) * 16 + 8, (dom_key & 15) * 16 + 8], dtype=np.float32)
    dist = np.linalg.norm(arr - dom_rgb, axis=2)
    dominant_bg_pct = float((dist < 22.0).mean() * 100.0)
    active_fg_pct = round(100.0 - dominant_bg_pct, 2)

    # 2. Edge density (fast Sobel gradient magnitude on luma — palette-agnostic visual clutter meter)
    gx = np.abs(luma[:, 2:] - luma[:, :-2])
    gy = np.abs(luma[2:, :] - luma[:-2, :])
    grad = np.hypot(gx[1:-1, :], gy[:, 1:-1])
    edge_density_pct = float((grad > 22.0).mean() * 100.0)

    # 3. Long horizontal straight edge runs (detects SaaS/HUD card borders on ANY background color!)
    h_edge = gy > 24.0
    long_h_lines = 0
    for r in range(0, h_edge.shape[0], 4):
        row = h_edge[r]
        padded = np.concatenate(([False], row, [False]))
        starts = np.where(~padded[:-1] & padded[1:])[0]
        ends = np.where(padded[:-1] & ~padded[1:])[0]
        long_h_lines += int(((ends - starts) >= int(w * 0.22)).sum())

    # 4. Bottom-center watermark zone edge activity (bottom 10%, middle 50%)
    bot_grad = grad[int(grad.shape[0] * 0.90):, int(grad.shape[1] * 0.25):int(grad.shape[1] * 0.75)]
    bot_watermark_edge_pct = float((bot_grad > 22.0).mean() * 100.0)

    # 5. Color vibrancy & luma range (separates minimalist video body from volumetric thumbnails)
    mx = arr.max(axis=2)
    mn = arr.min(axis=2)
    sat = np.where(mx > 20, (mx - mn) / np.maximum(mx, 1.0), 0.0)
    vivid_pct = float((sat > 0.35).mean() * 100.0)

    return {
        "dominant_bg_pct": round(dominant_bg_pct, 2),
        "active_fg_pct": active_fg_pct,
        "edge_density_pct": round(edge_density_pct, 2),
        "long_h_lines": long_h_lines,
        "bot_watermark_edge_pct": round(bot_watermark_edge_pct, 2),
        "vivid_pct": round(vivid_pct, 2),
        "mean_luma": round(float(luma.mean()), 2),
        "p95_luma": round(float(np.percentile(luma, 95)), 2),
    }


def sample_video(mp4_path: str, n_frames: int = 16, max_sec: float = 0.0) -> dict:
    with tempfile.TemporaryDirectory() as tmp:
        ffprobe = FFMPEG.replace("ffmpeg.exe", "ffprobe.exe") if FFMPEG.endswith(".exe") else "ffprobe"
        dur_out = subprocess.check_output(
            [ffprobe, "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", mp4_path],
            text=True,
        ).strip()
        dur = float(dur_out)
        span = min(dur, max_sec) if max_sec > 0 else dur
        step = max(0.5, span / (n_frames + 1))
        stats = []
        for i in range(1, n_frames + 1):
            ts = min(span - 0.2, i * step)
            out_png = os.path.join(tmp, f"f_{i:02d}.png")
            subprocess.run(
                [FFMPEG, "-y", "-ss", f"{ts:.2f}", "-i", mp4_path, "-frames:v", "1", "-vf", "scale=960:540", out_png],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                check=True,
            )
            if os.path.exists(out_png):
                stats.append(analyze_image(out_png))
        keys = stats[0].keys()
        summary = {k: round(float(np.median([s[k] for s in stats])), 2) for k in keys}
        summary["max_bot_watermark_edge_pct"] = round(max(s["bot_watermark_edge_pct"] for s in stats), 2)
        summary["frames_sampled"] = len(stats)
        summary["duration_s"] = round(dur, 1)
        return summary


def main():
    if len(sys.argv) < 2:
        print("Usage: python extract_negative_style_budget.py <video1.mp4> [video2.mp4 ...] [--thumbs <dir>]")
        sys.exit(1)
    args = sys.argv[1:]
    thumb_dir = None
    vids = []
    i = 0
    while i < len(args):
        if args[i] == "--thumbs" and i + 1 < len(args):
            thumb_dir = args[i + 1]
            i += 2
        else:
            vids.append(args[i])
            i += 1

    out = {"videos": {}, "thumbnails": {}}
    for v in vids:
        out["videos"][os.path.basename(v)] = sample_video(v, n_frames=16)
    if thumb_dir and os.path.isdir(thumb_dir):
        t_stats = []
        for tf in sorted(glob.glob(os.path.join(thumb_dir, "*.jpg")) + glob.glob(os.path.join(thumb_dir, "*.png"))):
            s = analyze_image(tf)
            out["thumbnails"][os.path.basename(tf)] = s
            t_stats.append(s)
        if t_stats:
            out["thumbnails"]["_MEDIAN"] = {
                k: round(float(np.median([x[k] for x in t_stats])), 2) for k in t_stats[0].keys()
            }

    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
