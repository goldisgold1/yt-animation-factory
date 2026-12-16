"""
Measure reference videos the same way every time (DOCUMENTARY-ADDENDUM A1, tier 1).

    python measure_reference.py --out <dir> video1.mp4 video2.mp4 ...

For each video (all values MEASURED, with the method named in the output):
  - length, size, frame rate
  - transcript with word times (faster-whisper, local model, no download)
  - time to the first spoken word (how long music or silence plays first)
  - words per minute while talking, in the hook (first 60 s of speech) and in the body
  - pauses between words of 0.35 s or more: count per minute, median, 90th percentile, longest
  - scene changes (FFmpeg scdet): per minute, in the first 30 s, in the first 2 minutes, median shot length
  - loudness range and integrated loudness of the file (a YouTube copy is already loudness-normalised)
Writes <out>/<video>.json (with the transcript) and <out>/SUMMARY.md (median and range across videos).
It describes the reference. It never decides whether our video matches it.
"""
import argparse
import json
import re
import shutil
import statistics as st
import subprocess
import sys
from pathlib import Path

import os
_WINGET_FFMPEG = Path(
    r"C:\Users\Administrator\AppData\Local\Microsoft\WinGet\Packages"
    r"\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-8.1.1-full_build\bin\ffmpeg.exe"
)
# The full build decodes AV1 (YouTube's 720p is often AV1); a minimal build decodes 0 frames and finds "0 cuts".
FFMPEG = os.environ.get("FFMPEG") or (str(_WINGET_FFMPEG) if _WINGET_FFMPEG.exists() else (shutil.which("ffmpeg") or "ffmpeg"))
FFPROBE = os.environ.get("FFPROBE") or (
    FFMPEG[: -len("ffmpeg.exe")] + "ffprobe.exe" if FFMPEG.lower().endswith("ffmpeg.exe") else (shutil.which("ffprobe") or "ffprobe")
)
PAUSE_S = 0.35
SCDET_THRESHOLD = 10.0


def probe(p: Path) -> dict:
    d = json.loads(subprocess.check_output([FFPROBE, "-v", "error", "-select_streams", "v:0", "-show_entries",
                                            "stream=width,height,r_frame_rate:format=duration", "-of", "json", str(p)]))
    s = d["streams"][0]
    num, den = s["r_frame_rate"].split("/")
    return {"duration_s": round(float(d["format"]["duration"]), 2), "width": s["width"], "height": s["height"],
            "fps": round(float(num) / float(den), 3)}


def scene_changes(p: Path, duration_s: float, fps: float) -> list[float] | None:
    """Hard-cut times, or None when the video could not be decoded (never report missing data as 0 cuts)."""
    r = subprocess.run([FFMPEG, "-hide_banner", "-v", "info", "-i", str(p), "-an", "-vf",
                        f"scale=480:-2,scdet=threshold={SCDET_THRESHOLD}", "-f", "null", "-"],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    frames = [int(x) for x in re.findall(r"frame=\s*(\d+)", r.stderr)]
    decoded = frames[-1] if frames else 0
    if decoded < 0.5 * duration_s * fps:
        print(f"  WARNING {p.name}: decoded only {decoded} frames of about {int(duration_s * fps)}; cuts NOT MEASURED", flush=True)
        return None
    return [round(float(x), 2) for x in re.findall(r"lavfi\.scd\.time:\s*([0-9.]+)", r.stderr)]


def cut_fields(cuts: list[float] | None, duration_s: float) -> dict:
    if cuts is None:
        return {"cuts_total": None, "cuts_per_min": None, "cuts_first_30s": None, "cuts_first_120s": None,
                "median_shot_s": None, "cuts_note": "NOT MEASURED: video not decodable by this FFmpeg build"}
    shots = [b - a for a, b in zip([0.0] + cuts, cuts + [duration_s])]
    return {"cuts_total": len(cuts), "cuts_per_min": round(len(cuts) / (duration_s / 60), 2),
            "cuts_first_30s": sum(1 for c in cuts if c < 30), "cuts_first_120s": sum(1 for c in cuts if c < 120),
            "median_shot_s": round(st.median(shots), 2) if shots else None, "cut_times": cuts}


def loudness(p: Path) -> dict:
    r = subprocess.run([FFMPEG, "-hide_banner", "-nostats", "-i", str(p), "-vn", "-af", "ebur128", "-f", "null", "-"],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    s = r.stderr.split("Summary:")[-1]
    i = re.search(r"I:\s*(-?[\d.]+)\s*LUFS", s)
    lra = re.search(r"LRA:\s*([\d.]+)\s*LU", s)
    return {"integrated_lufs": float(i.group(1)) if i else None, "loudness_range_lu": float(lra.group(1)) if lra else None}


def pause_stats(words: list[dict], minutes: float) -> dict:
    gaps = [b["start"] - a["end"] for a, b in zip(words, words[1:])]
    long = sorted(g for g in gaps if g >= PAUSE_S)
    if not long:
        return {"count": 0, "per_min": 0.0, "median_s": None, "p90_s": None, "max_s": None}
    return {"count": len(long), "per_min": round(len(long) / max(minutes, 1e-6), 2), "median_s": round(st.median(long), 2),
            "p90_s": round(long[int(0.9 * (len(long) - 1))], 2), "max_s": round(long[-1], 2)}


def wpm(words: list[dict]) -> float | None:
    if len(words) < 2:
        return None
    talk = sum(w["end"] - w["start"] for w in words) + sum(
        min(b["start"] - a["end"], PAUSE_S) for a, b in zip(words, words[1:]) if b["start"] > a["end"])
    return round(len(words) / talk * 60, 1) if talk > 0 else None


def measure(p: Path, model) -> dict:
    info = probe(p)
    segs, _ = model.transcribe(str(p), word_timestamps=True, vad_filter=False, beam_size=1)
    words = [{"w": w.word.strip(), "start": round(w.start, 2), "end": round(w.end, 2)} for s in segs for w in s.words]
    dur_min = info["duration_s"] / 60
    first = words[0]["start"] if words else None
    hook = [w for w in words if first is not None and w["start"] < first + 60]
    body = [w for w in words if first is not None and w["start"] >= first + 60]
    cuts = scene_changes(p, info["duration_s"], info["fps"])
    return {
        "file": p.name, **info,
        "method": {"transcript": "faster-whisper base.en int8, word timestamps, beam 1",
                   "cuts": f"ffmpeg scdet threshold {SCDET_THRESHOLD} on 480p (hard cuts; slow dissolves may be missed)",
                   "pause": f"gap between words >= {PAUSE_S}s",
                   "wpm": f"speech rate: words per minute of speaking time, each gap counted up to {PAUSE_S}s (long pauses excluded)"},
        "first_word_s": first,
        "words": len(words),
        "wpm_hook": wpm(hook), "wpm_body": wpm(body),
        "pauses_hook": pause_stats(hook, (hook[-1]["end"] - hook[0]["start"]) / 60 if len(hook) > 1 else 1),
        "pauses_body": pause_stats(body, (body[-1]["end"] - body[0]["start"]) / 60 if len(body) > 1 else 1),
        **cut_fields(cuts, info["duration_s"]),
        **loudness(p),
        "transcript_head": " ".join(w["w"] for w in words[:60]),
        "words_timed": words,
    }


def summarize(rows: list[dict]) -> str:
    keys = [("first_word_s", "Time to first word (s)"), ("wpm_hook", "WPM, first 60 s of speech"),
            ("wpm_body", "WPM, body"), (("pauses_hook", "median_s"), "Median pause in hook (s)"),
            (("pauses_body", "median_s"), "Median pause in body (s)"), (("pauses_body", "per_min"), "Pauses per minute, body"),
            ("cuts_per_min", "Scene changes per minute"), ("cuts_first_30s", "Scene changes in first 30 s"),
            ("median_shot_s", "Median shot length (s)"), ("loudness_range_lu", "Loudness range (LU)"),
            ("duration_s", "Length (s)")]
    out = [f"# Reference measurements ({len(rows)} videos)", "",
           "All MEASURED by `measure_reference.py`; methods are in each JSON. Scene changes count hard cuts only. WPM is speech rate (long pauses excluded), so it reads higher than words divided by elapsed time.", "",
           "| Measure | Median | Min | Max | n |", "|---|---|---|---|---|"]
    for k, label in keys:
        vals = [(r[k[0]] or {}).get(k[1]) if isinstance(k, tuple) else r.get(k) for r in rows]
        vals = [v for v in vals if isinstance(v, (int, float))]
        if vals:
            out.append(f"| {label} | {round(st.median(vals), 2)} | {round(min(vals), 2)} | {round(max(vals), 2)} | {len(vals)} |")
    out += ["", "| Video | Length | First word | WPM hook | WPM body | Cuts/min | Cuts in 30 s | Opening words |",
            "|---|---|---|---|---|---|---|---|"]
    for r in rows:
        out.append(f"| {r['file']} | {r['duration_s'] / 60:.1f}m | {r['first_word_s']} | {r['wpm_hook']} | {r['wpm_body']} | "
                   f"{r['cuts_per_min']} | {r['cuts_first_30s']} | {r['transcript_head'][:70]} |")
    return "\n".join(out) + "\n"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("videos", nargs="+")
    ap.add_argument("--out", required=True)
    ap.add_argument("--model", default="base.en")
    ap.add_argument("--recut", action="store_true", help="recompute cuts only, reusing cached transcripts")
    a = ap.parse_args()
    if a.recut:
        out = Path(a.out)
        rows = []
        for v in a.videos:
            p = Path(v)
            j = out / f"{p.stem}.json"
            if not j.exists():
                print(f"[no cache] {p.name}", flush=True)
                continue
            r = json.loads(j.read_text(encoding="utf-8"))
            r.update(cut_fields(scene_changes(p, r["duration_s"], r["fps"]), r["duration_s"]))
            r["method"]["cuts"] = f"ffmpeg ({Path(FFMPEG).parent.parent.name}) scdet threshold {SCDET_THRESHOLD} on 480p"
            j.write_text(json.dumps(r, indent=1, ensure_ascii=False), encoding="utf-8")
            rows.append(r)
            print(f"[recut] {p.name}: {r['cuts_per_min']} cuts/min", flush=True)
        (out / "SUMMARY.md").write_text(summarize(rows), encoding="utf-8")
        return 0
    from faster_whisper import WhisperModel
    model = WhisperModel(a.model, device="cpu", compute_type="int8", local_files_only=True)
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    rows = []
    for v in a.videos:
        p = Path(v)
        j = out / f"{p.stem}.json"
        if j.exists():
            rows.append(json.loads(j.read_text(encoding="utf-8")))
            print(f"[cached] {p.name}", flush=True)
            continue
        r = measure(p, model)
        j.write_text(json.dumps(r, indent=1, ensure_ascii=False), encoding="utf-8")
        rows.append(r)
        print(f"[done] {p.name}: first word {r['first_word_s']}s, WPM hook {r['wpm_hook']} body {r['wpm_body']}, "
              f"{r['cuts_per_min']} cuts/min", flush=True)
    (out / "SUMMARY.md").write_text(summarize(rows), encoding="utf-8")
    print(f"SUMMARY: {out / 'SUMMARY.md'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
