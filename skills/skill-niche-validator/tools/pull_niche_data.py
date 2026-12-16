"""Pull the public data a niche teardown needs (parts 3, 6, 8, 9, 11 of references/NICHE-TEARDOWN.md).

Subcommands (all read-only, public data; keep outputs OUTSIDE git, they are study material):
  list        CHANNEL_HANDLE... --out DIR        every video: id|views|duration|title -> DIR/<handle>.txt
  meta        --ids FILE --out DIR               full metadata per video (incl. the "most replayed" heatmap)
  comments    --ids FILE --out DIR [--max 300]   top comments by likes per video (yt-dlp --write-comments)
  transcripts --ids FILE --out DIR [--local-dir D] YouTube captions as timestamped text; for videos YouTube
                                                  refuses (rate limit), faster-whisper on D/<id>.mp4 if present
Examples:
  python pull_niche_data.py list TheSpaceRaceYT astrumspace --out D:/study/lists
  python pull_niche_data.py comments --ids top6.txt --out D:/study/comments
"""
from __future__ import annotations

import argparse
import glob
import json
import os
import sys
import time

import niche_common as nc


def cmd_list(a) -> int:
    os.makedirs(a.out, exist_ok=True)
    for h in a.handles:
        h = h.lstrip("@")
        r = nc.ytdlp(["--flat-playlist", "--print", "%(id)s|%(view_count)s|%(duration)s|%(title)s", f"https://www.youtube.com/@{h}/videos"])
        lines = [ln for ln in r.stdout.splitlines() if ln.count("|") >= 3]
        open(os.path.join(a.out, f"{h}.txt"), "w", encoding="utf-8").write("\n".join(lines) + "\n")
        print(f"{h}: {len(lines)} videos" + ("" if lines else f"  FAILED: {r.stderr[-200:]}"))
        time.sleep(a.pause)
    return 0


def _ids(path: str) -> list[str]:
    return [ln.strip().split("|")[0] for ln in open(path, encoding="utf-8", errors="replace") if ln.strip()]


def cmd_meta(a) -> int:
    os.makedirs(a.out, exist_ok=True)
    bad = 0
    for vid in _ids(a.ids):
        r = nc.ytdlp(["--skip-download", "--dump-json", f"https://www.youtube.com/watch?v={vid}"])
        if r.returncode or not r.stdout.strip():
            bad += 1
            print(f"meta failed {vid}")
        else:
            open(os.path.join(a.out, f"{vid}.json"), "w", encoding="utf-8").write(r.stdout)
        time.sleep(a.pause)
    print(f"meta done, {bad} failed")
    return 1 if bad else 0


def cmd_comments(a) -> int:
    os.makedirs(a.out, exist_ok=True)
    bad = 0
    for vid in _ids(a.ids):
        r = nc.ytdlp(["--skip-download", "--write-comments", "--extractor-args", f"youtube:max_comments={a.max},all,0;comment_sort=top",
                      "-o", os.path.join(a.out, "%(id)s.%(ext)s"), f"https://www.youtube.com/watch?v={vid}"], timeout=1200)
        p = os.path.join(a.out, f"{vid}.info.json")
        n = len(json.load(open(p, encoding="utf-8")).get("comments") or []) if os.path.exists(p) else 0
        print(f"{vid}: {n} comments")
        bad += n == 0
        time.sleep(a.pause)
    return 1 if bad else 0


def cmd_transcripts(a) -> int:
    os.makedirs(a.out, exist_ok=True)
    subs = os.path.join(a.out, "_vtt")
    os.makedirs(subs, exist_ok=True)
    missing = []
    for vid in _ids(a.ids):
        out = os.path.join(a.out, f"{vid}.txt")
        if os.path.exists(out):
            continue
        nc.ytdlp(["--skip-download", "--write-auto-subs", "--write-subs", "--sub-langs", "en.*,en", "--sub-format", "vtt",
                  "-o", os.path.join(subs, "%(id)s.%(ext)s"), f"https://www.youtube.com/watch?v={vid}"])
        vtts = sorted(glob.glob(os.path.join(subs, f"{vid}*.vtt")))
        if vtts:
            lines = nc.vtt_to_lines(open(vtts[0], encoding="utf-8", errors="replace").read())
            open(out, "w", encoding="utf-8").write(f"# {vid}\n" + "\n".join(nc.chunk_lines(lines)))
        else:
            missing.append(vid)
        time.sleep(a.pause)
    if missing and a.local_dir:
        from faster_whisper import WhisperModel
        model = WhisperModel("base.en", device="cpu", compute_type="int8", local_files_only=True)
        for vid in list(missing):
            src = os.path.join(a.local_dir, f"{vid}.mp4")
            if not os.path.exists(src):
                continue
            segs, _ = model.transcribe(src, vad_filter=True)
            lines = [(s.start, s.text.strip()) for s in segs]
            open(os.path.join(a.out, f"{vid}.txt"), "w", encoding="utf-8").write(f"# {vid} (whisper)\n" + "\n".join(nc.chunk_lines(lines)))
            missing.remove(vid)
    print(f"transcripts done; still missing {len(missing)}: {' '.join(missing)}")
    return 1 if missing else 0


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("list"); s.add_argument("handles", nargs="+"); s.add_argument("--out", required=True)
    for name in ("meta", "comments", "transcripts"):
        s = sub.add_parser(name); s.add_argument("--ids", required=True); s.add_argument("--out", required=True)
        if name == "comments":
            s.add_argument("--max", type=int, default=300)
        if name == "transcripts":
            s.add_argument("--local-dir")
    for s in sub.choices.values():
        s.add_argument("--pause", type=float, default=3.0, help="seconds between videos (YouTube rate limits)")
    a = ap.parse_args()
    return {"list": cmd_list, "meta": cmd_meta, "comments": cmd_comments, "transcripts": cmd_transcripts}[a.cmd](a)


if __name__ == "__main__":
    raise SystemExit(main())
