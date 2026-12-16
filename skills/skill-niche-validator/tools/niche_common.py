"""Shared helpers for the niche teardown tools: FFmpeg path, yt-dlp calls, and caption (VTT) parsing.

FFmpeg: set FFMPEG to override; default is the full winget build (it decodes AV1), then `ffmpeg` on PATH.
yt-dlp: must be on PATH. YouTube rate-limits caption and comment pulls (HTTP 429): the tools pause between
videos and report failures instead of retrying forever.
"""
from __future__ import annotations

import os
import re
import shutil
import subprocess
from pathlib import Path

_WINGET_FFMPEG = Path(
    os.environ.get("LOCALAPPDATA", r"C:\Users\Administrator\AppData\Local")
    + r"\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-8.1.1-full_build\bin\ffmpeg.exe"
)
FFMPEG = os.environ.get("FFMPEG") or (str(_WINGET_FFMPEG) if _WINGET_FFMPEG.exists() else (shutil.which("ffmpeg") or "ffmpeg"))
FFPROBE = (FFMPEG[: -len("ffmpeg.exe")] + "ffprobe.exe") if FFMPEG.lower().endswith("ffmpeg.exe") else (shutil.which("ffprobe") or "ffprobe")
YTDLP = shutil.which("yt-dlp") or "yt-dlp"


def ytdlp(args: list[str], timeout: int = 600) -> subprocess.CompletedProcess:
    return subprocess.run([YTDLP, "--no-warnings", *args], capture_output=True, text=True, encoding="utf-8",
                          errors="replace", timeout=timeout)


def vtt_to_lines(vtt: str) -> list[tuple[int, str]]:
    """YouTube auto-captions repeat each line as it rolls; keep each cue's last line once, with its start second."""
    out: list[tuple[int, str]] = []
    last = ""
    for block in vtt.replace("\r\n", "\n").split("\n\n"):
        m = re.search(r"(\d+):(\d+):(\d+)\.\d+ -->", block)
        if not m:
            continue
        t = int(m.group(1)) * 3600 + int(m.group(2)) * 60 + int(m.group(3))
        body = [re.sub(r"<[^>]+>", "", ln).strip() for ln in block.split("\n")[1:] if ln.strip() and "-->" not in ln]
        if not body:
            continue
        cur = body[-1]
        if cur and cur != last:
            out.append((t, cur))
            last = cur
    return out


def chunk_lines(lines: list[tuple[float, str]], every_s: float = 10.0) -> list[str]:
    """Join timed lines into about every_s-second chunks, each prefixed [m:ss]."""
    chunks, buf, t0 = [], [], None
    for t, text in lines:
        if t0 is None:
            t0 = int(t)
        buf.append(text)
        if t - t0 >= every_s:
            chunks.append(f"[{t0 // 60}:{t0 % 60:02d}] " + " ".join(buf))
            buf, t0 = [], None
    if buf:
        chunks.append(f"[{t0 // 60}:{t0 % 60:02d}] " + " ".join(buf))
    return chunks
