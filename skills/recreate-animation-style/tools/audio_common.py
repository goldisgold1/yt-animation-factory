"""Shared helpers for the hook sound tools: FFmpeg path, PCM in and out, levels, Whisper words and sentences.

FFmpeg: set FFMPEG to override. The default is the full winget build (the raea FFmpeg on PATH cannot decode AV1),
then whatever `ffmpeg` is on PATH. Whisper: faster-whisper `base.en`, from the local cache only.
"""
from __future__ import annotations

import os
import re
import shutil
import subprocess
from pathlib import Path

import numpy as np

_WINGET_FFMPEG = Path(
    os.environ.get("LOCALAPPDATA", r"C:\Users\Administrator\AppData\Local")
    + r"\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-8.1.1-full_build\bin\ffmpeg.exe"
)
FFMPEG = os.environ.get("FFMPEG") or (str(_WINGET_FFMPEG) if _WINGET_FFMPEG.exists() else (shutil.which("ffmpeg") or "ffmpeg"))
FFPROBE = (
    FFMPEG[: -len("ffmpeg.exe")] + "ffprobe.exe" if FFMPEG.lower().endswith("ffmpeg.exe") else (shutil.which("ffprobe") or "ffprobe")
)
SR = 48000


def load(path: str | os.PathLike, sr: int = SR, channels: int = 1, af: str | None = None,
         input_args: list[str] | None = None) -> np.ndarray:
    """Decode any audio or video file to float32 PCM. Mono gives shape (n,), stereo (n, 2)."""
    cmd = [FFMPEG, "-v", "error", *(input_args or []), "-i", str(path)]
    if af:
        cmd += ["-af", af]
    cmd += ["-vn", "-ac", str(channels), "-ar", str(sr), "-f", "f32le", "-"]
    x = np.frombuffer(subprocess.check_output(cmd), dtype=np.float32).copy()
    return x.reshape(-1, channels) if channels > 1 else x


def save(path: str | os.PathLike, x: np.ndarray, sr: int = SR) -> None:
    """Write float32 PCM (mono (n,) or stereo (n, 2)) to a file; the extension picks the format."""
    ch = 1 if x.ndim == 1 else x.shape[1]
    subprocess.run([FFMPEG, "-y", "-v", "error", "-f", "f32le", "-ar", str(sr), "-ac", str(ch), "-i", "-", str(path)],
                   input=np.ascontiguousarray(x, dtype=np.float32).tobytes(), check=True)


def filt(x: np.ndarray, af: str, sr: int = SR) -> np.ndarray:
    """Run PCM through an FFmpeg audio filter chain and return PCM of the same length and channels."""
    ch = 1 if x.ndim == 1 else x.shape[1]
    raw = subprocess.check_output([FFMPEG, "-v", "error", "-f", "f32le", "-ar", str(sr), "-ac", str(ch), "-i", "-",
                                   "-af", af, "-f", "f32le", "-"], input=np.ascontiguousarray(x, dtype=np.float32).tobytes())
    y = np.frombuffer(raw, dtype=np.float32).copy()
    y = y.reshape(-1, ch) if ch > 1 else y
    n = len(x)
    if len(y) < n:
        y = np.pad(y, ((0, n - len(y)),) + (((0, 0),) if ch > 1 else ()))
    return y[:n]


HP250 = "highpass=f=250,highpass=f=250"  # the band the Flodit PDF section 13 clarity rule talks about


def db(x: np.ndarray) -> float:
    """Mean power in dB (the same quantity as FFmpeg volumedetect's mean_volume)."""
    return float(10 * np.log10(np.mean(np.asarray(x, dtype=np.float64) ** 2) + 1e-12))


class Word:
    def __init__(self, start: float, end: float, text: str, prob: float = 1.0):
        self.start, self.end, self.word, self.probability = start, end, text, prob

    def __repr__(self) -> str:
        return f"Word({self.start:.2f}-{self.end:.2f} {self.word!r})"


def words(path: str | os.PathLike, vad: bool = False) -> list[Word]:
    """Word timings from faster-whisper base.en (local cache only). Note: Whisper ends words early by up to
    about 0.1 s, so never cut audio right at a word end it reports."""
    from faster_whisper import WhisperModel

    model = WhisperModel("base.en", device="cpu", compute_type="int8", local_files_only=True)
    segs, _ = model.transcribe(str(path), word_timestamps=True, vad_filter=vad)
    return [Word(w.start, w.end, w.word, w.probability) for s in segs for w in s.words]


def sentences(ws: list[Word]) -> list[tuple[float, float, str]]:
    """Split words into sentences on . ? ! (how the clarity check counts a 'line')."""
    out, cur = [], []
    for w in ws:
        cur.append(w)
        if re.search(r"[.?!]$", w.word.strip()):
            out.append((cur[0].start, cur[-1].end, " ".join(x.word.strip() for x in cur)))
            cur = []
    if cur:
        out.append((cur[0].start, cur[-1].end, " ".join(x.word.strip() for x in cur)))
    return out


def black_mp4(wav: str | os.PathLike, mp4: str | os.PathLike) -> None:
    """Wrap a sound file in a tiny black-picture MP4 (Gemini's file reader takes MP4, not WAV)."""
    # the picture gets the sound's exact length: with an endless color source, -shortest overran by about 4.5 s
    dur = float(subprocess.check_output([FFPROBE, "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(wav)]))
    subprocess.run([FFMPEG, "-y", "-v", "error", "-f", "lavfi", "-i", f"color=c=black:s=64x64:r=4:d={dur:.3f}", "-i", str(wav),
                    "-shortest", "-c:v", "libx264", "-preset", "veryfast", "-crf", "40", "-c:a", "aac", "-b:a", "160k",
                    str(mp4)], check=True)
