"""
Technical hygiene check for a finished episode file. Any channel, any episode.

    python scripts/audit_episode_hygiene.py --mp4 <final.mp4> --shot-list <02-SHOT-LIST.json>
        [--words words.json] [--voice-offset S] [--text 01-SCRIPT.txt 05-PACKAGE.md ...]

Picture and sound are measured on the file itself, never read from another script's report.
Two inputs can't be measured on a mixed file and are marked as such: the time of the last word
(from words.json, shifted by --voice-offset, the second at which the voice track starts in the
episode) and the voice speed (from words.json, labelled REPORTED, "not checked" if missing).
Checks only things with one right answer (Flodit PDF sections 13 and 17, addendum A5):
format, length, loudness and true peak, first frame not blank, ending not cut off, voice not
sped up, no em or en dashes. Every run also lists what it did NOT check. It never judges style,
sound, story or pacing: that is the job of the sound-on side-by-side and the user (addendum A4).

Format targets are this repo's long-form spec (each channel's STYLE_SHEET.md section 7); change
SPEC below together with the style sheet.

Exit code 0 when every check that ran passes, 1 otherwise. Writes <mp4 stem>_hygiene.json next to the MP4.
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

_WINGET_FFMPEG = Path(
    r"C:\Users\Administrator\AppData\Local\Microsoft\WinGet\Packages"
    r"\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-8.1.1-full_build\bin\ffmpeg.exe"
)
FFMPEG = os.environ.get("FFMPEG") or (str(_WINGET_FFMPEG) if _WINGET_FFMPEG.exists() else (shutil.which("ffmpeg") or "ffmpeg"))
FFPROBE = os.environ.get("FFPROBE") or (
    FFMPEG[: -len("ffmpeg.exe")] + "ffprobe.exe" if FFMPEG.lower().endswith("ffmpeg.exe") else (shutil.which("ffprobe") or "ffprobe")
)

# Targets: niches/<channel>/STYLE_SHEET.md section 7 and Flodit PDF section 13.
SPEC = {
    "width": 1920, "height": 1080, "fps": "24/1", "pix_fmt": "yuv420p", "color_range": "tv",
    "vcodec": "h264", "acodec": "aac", "sample_rate": "48000",
    "lufs": -14.0, "lufs_tol": 0.5, "max_true_peak": -1.0,
    "max_drift_s": 0.25, "min_tail_after_last_word_s": 1.2,
}


def probe(mp4: Path) -> dict:
    out = subprocess.check_output([FFPROBE, "-v", "error", "-show_streams", "-show_format", "-of", "json", str(mp4)])
    return json.loads(out)


def loudness(mp4: Path) -> tuple[float | None, float | None]:
    res = subprocess.run([FFMPEG, "-hide_banner", "-nostats", "-i", str(mp4), "-vn", "-af", "ebur128=peak=true",
                          "-f", "null", "-"], capture_output=True, text=True)
    summary = res.stderr.split("Summary:")[-1]
    i = re.search(r"I:\s*(-?[\d.]+|-inf)\s*LUFS", summary)
    tp = re.search(r"True peak:\s*Peak:\s*(-?[\d.]+|-inf)\s*dBFS", summary, re.S)
    to_f = lambda m: (float("-inf") if m.group(1) == "-inf" else float(m.group(1))) if m else None  # noqa: E731
    return to_f(i), to_f(tp)


def first_frame_stats(mp4: Path) -> tuple[float, float]:
    """(max luma, luma standard deviation) of frame 0, on a 320x180 grey copy."""
    raw = subprocess.check_output([FFMPEG, "-v", "error", "-i", str(mp4), "-frames:v", "1",
                                   "-vf", "scale=320:180,format=gray", "-f", "rawvideo", "-"])
    px = list(raw)
    mean = sum(px) / len(px)
    std = (sum((p - mean) ** 2 for p in px) / len(px)) ** 0.5
    return float(max(px)), std


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--mp4", required=True)
    ap.add_argument("--shot-list", required=True)
    ap.add_argument("--words", default=None, help="words.json from the radio cut")
    ap.add_argument("--voice-offset", type=float, default=0.0,
                    help="second in the episode at which the voice track (and words.json time 0) starts")
    ap.add_argument("--text", nargs="*", default=[], help="Script, package or any text that will be published")
    args = ap.parse_args()

    mp4 = Path(args.mp4)
    sl = json.loads(Path(args.shot_list).read_text(encoding="utf-8"))
    checks: list[tuple[str, bool, str]] = []
    not_checked: list[str] = [
        "voice clarity (PDF section 13: 18 dB per line, 14 dB per 0.05 s above 250 Hz; needs the separate voice and other-sound stems)",
        "phone and headphones listen (PDF section 15 check 3; a person has to do it)",
        "style, sound, story and pacing against the reference (sound-on side-by-side and the user, addendum A4)",
    ]

    info = probe(mp4)
    v = next((s for s in info["streams"] if s.get("codec_type") == "video"), {})
    a = next((s for s in info["streams"] if s.get("codec_type") == "audio"), None)
    dur = float(info["format"].get("duration", 0.0))

    fmt_bad = []
    for key, got in (("width", v.get("width")), ("height", v.get("height")), ("fps", v.get("r_frame_rate")),
                     ("pix_fmt", v.get("pix_fmt")), ("color_range", v.get("color_range")), ("vcodec", v.get("codec_name"))):
        if got != SPEC[key]:
            fmt_bad.append(f"{key}={got} (want {SPEC[key]})")
    if a is None:
        fmt_bad.append("no audio stream")
    else:
        if a.get("codec_name") != SPEC["acodec"]:
            fmt_bad.append(f"acodec={a.get('codec_name')} (want {SPEC['acodec']})")
        if a.get("sample_rate") != SPEC["sample_rate"]:
            fmt_bad.append(f"sample_rate={a.get('sample_rate')} (want {SPEC['sample_rate']})")
    checks.append(("format", not fmt_bad,
                   "; ".join(fmt_bad) or f"{v.get('width')}x{v.get('height')} {v.get('r_frame_rate')} {v.get('pix_fmt')} {v.get('color_range')}, {a.get('codec_name')} {a.get('sample_rate')} Hz"))

    target = float(sl["total_duration_s"] if "total_duration_s" in sl else sl["durationS"])  # DC-Episode lists: durationS
    drift = abs(dur - target)
    checks.append(("length", drift <= SPEC["max_drift_s"], f"file {dur:.3f}s vs shot list {target:.3f}s (drift {drift:.3f}s)"))

    lufs, tp = loudness(mp4) if a is not None else (None, None)
    loud_ok = lufs is not None and abs(lufs - SPEC["lufs"]) <= SPEC["lufs_tol"]
    checks.append(("loudness", loud_ok, f"integrated {lufs} LUFS (want {SPEC['lufs']} +/- {SPEC['lufs_tol']})"))
    checks.append(("true peak", tp is not None and tp <= SPEC["max_true_peak"], f"{tp} dBTP (want <= {SPEC['max_true_peak']})"))

    fmax, fstd = first_frame_stats(mp4)
    checks.append(("first frame", fmax >= 30 or fstd >= 2.0, f"max luma {fmax:.0f}, spread {fstd:.1f} (blank if both tiny)"))

    if args.words:
        w = json.loads(Path(args.words).read_text(encoding="utf-8-sig"))
        if isinstance(w, list):  # make_shot_cues / check_take_text format: [[start, end, word], ...]
            w = {"words": [{"start": x[0], "end": x[1], "word": x[2]} for x in w]}
        words = w.get("words") or []
        if words:
            last_end = float(words[-1]["end"]) + args.voice_offset
            tail = dur - last_end
            checks.append(("ending", tail >= SPEC["min_tail_after_last_word_s"],
                           f"{tail:.2f}s after the last word at {last_end:.2f}s (voice offset {args.voice_offset}s; "
                           f"want >= {SPEC['min_tail_after_last_word_s']}s, PDF section 13)"))
        else:
            not_checked.append("ending (words.json has no words)")
        if "atempo_factor" in w:
            factor = float(w["atempo_factor"])
            checks.append(("voice speed", abs(factor - 1.0) < 1e-6,
                           f"REPORTED by words.json: atempo_factor {factor} (native speed only)"))
        else:
            not_checked.append("voice speed (words.json does not record atempo_factor)")
    else:
        not_checked.append("ending and voice speed (no --words given)")

    if args.text:
        hits = []
        for t in args.text:
            body = Path(t).read_text(encoding="utf-8")
            n = body.count("\u2014") + body.count("\u2013")
            if n:
                hits.append(f"{Path(t).name}: {n}")
        checks.append(("dashes", not hits, "; ".join(hits) or f"0 em/en dashes in {len(args.text)} file(s)"))

    passed = sum(1 for _, ok, _ in checks if ok)
    print("=" * 96)
    print("Measured on the file itself:", mp4)
    for name, ok, detail in checks:
        print(f"[{'PASS' if ok else 'FAIL'}] {name:12s} | {detail}")
    for item in not_checked:
        print(f"[NOT CHECKED] {item}")
    print("=" * 96)
    print(f"TECHNICAL CHECK {passed}/{len(checks)} passed, {len(not_checked)} NOT CHECKED. TECHNICAL ONLY, NOT A STYLE "
          "VERDICT: style, sound and story are judged by the sound-on side-by-side and the user.")

    report = {"mp4": str(mp4), "passed": passed, "total": len(checks), "style_verdict": None,
              "checks": [{"name": n, "pass": ok, "detail": d} for n, ok, d in checks],
              "not_checked": not_checked}
    (mp4.parent / f"{mp4.stem}_hygiene.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    return 0 if passed == len(checks) else 1


if __name__ == "__main__":
    sys.exit(main())
