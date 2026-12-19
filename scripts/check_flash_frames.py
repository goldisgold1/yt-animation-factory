"""Find flash frames in a finished render: single frames (or short runs) much darker or brighter than the frames on
both sides, such as a globe that failed to draw on the first frame of a render tab.

Why (DC-Episode, 2026-12-17): the globe could release its delayRender before its first WebGL draw, so the first
frame a fresh render tab took of a globe shot came out black. A full render opens several tabs, so this shows up
as a few black flashes in an otherwise fine video. Every render gets this check before anyone watches it.

Usage: python scripts/check_flash_frames.py VIDEO [--jump 12] [--max-run 3]
Prints each suspect frame with its time and brightness, and exits 1 if any are found.
A frame is suspect when its mean luma differs by more than JUMP (0-255) from BOTH the last steady frame before it
and the first steady frame after it, for a run of at most MAX_RUN frames (a real cut changes brightness once and
stays changed, so it is not flagged).
"""
from __future__ import annotations

import argparse
import re
import shutil
import subprocess
import sys

FFMPEG = shutil.which("ffmpeg") or r"C:\Users\Administrator\AppData\Local\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-8.1.1-full_build\bin\ffmpeg.exe"


def luma_series(video: str) -> tuple[list[float], float]:
    r = subprocess.run([FFMPEG, "-v", "info", "-nostats", "-i", video, "-vf", "scale=320:-2,signalstats,metadata=print:key=lavfi.signalstats.YAVG", "-f", "null", "-"],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    vals = [float(x) for x in re.findall(r"lavfi\.signalstats\.YAVG=([0-9.]+)", r.stdout + r.stderr)]
    fps_r = subprocess.run([FFMPEG.replace("ffmpeg.exe", "ffprobe.exe") if FFMPEG.endswith("ffmpeg.exe") else "ffprobe", "-v", "error", "-select_streams", "v:0",
                            "-show_entries", "stream=r_frame_rate", "-of", "csv=p=0", video], capture_output=True, text=True)
    rate = (fps_r.stdout.strip().splitlines() or ["24/1"])[0].strip().rstrip(",")
    num, _, den = rate.partition("/")
    return vals, float(num) / float(den or 1)


def find_flashes(y: list[float], jump: float, max_run: int) -> list[tuple[int, int]]:
    """Runs [i, j) of at most max_run frames that differ by more than jump from both neighbours outside the run."""
    out = []
    i = 1
    n = len(y)
    while i < n - 1:
        before = y[i - 1]
        if abs(y[i] - before) > jump:
            for run in range(1, max_run + 1):
                j = i + run
                if j >= n:
                    break
                after = y[j]
                if abs(after - before) <= jump / 2 and all(abs(y[k] - before) > jump and abs(y[k] - after) > jump for k in range(i, j)):
                    out.append((i, j))
                    i = j
                    break
        i += 1
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("video")
    ap.add_argument("--jump", type=float, default=12.0)
    ap.add_argument("--max-run", type=int, default=3)
    a = ap.parse_args()
    y, fps = luma_series(a.video)
    if not y:
        print("could not read frames")
        return 2
    flashes = find_flashes(y, a.jump, a.max_run)
    print(f"{len(y)} frames at {fps:.3f} fps; {len(flashes)} flash run(s)")
    for i, j in flashes:
        print(f"  frames {i}-{j - 1} at {i / fps:.2f} s: luma {', '.join(f'{v:.1f}' for v in y[i:j])} (before {y[i - 1]:.1f}, after {y[j]:.1f})")
    return 1 if flashes else 0


if __name__ == "__main__":
    raise SystemExit(main())
