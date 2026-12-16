"""Analyse what pull_niche_data.py fetched. Numbers only; a model or the owner reads them (NICHE-TEARDOWN.md).

Subcommands:
  titles   LISTS_DIR [--newest 100] [--patterns FILE.json]
           Scores each long video (5+ min) against its own channel's median views (so channels of any size
           compare), then shows each title pattern's median score and its share of the top vs bottom quarter.
           Correlations only: topic and title are tangled (for example news topics use news words).
  comments COMMENTS_DIR [--themes FILE.json] [--digest OUT.txt]
           Share of comments and of likes per theme (regex), top-level comments only, plus a digest of the
           500 most-liked comments for a model to classify properly.
  replay   META_DIR --videos-dir DIR --out DIR [--clip 8]
           From the "most replayed" heatmaps: each video's biggest peak and quietest stretch (first 45 s and
           last 30 s left out, each against a running median), cut as shuffled clips (CLIP N labels) into
           files of 13 for a blind viewer model; the key goes in --out, the clips in --out/checker. Peaks at
           the end of a sponsor read are ad-skip overshoot, not love: say so when reporting.
"""
from __future__ import annotations

import argparse
import glob
import json
import os
import random
import re
import statistics
import subprocess
import sys

import numpy as np

import niche_common as nc

DEFAULT_TITLE_PATTERNS = {
    "starts What": r"^What\b", "starts How": r"^How\b", "Real Reason or Why": r"real reason|^why\b",
    "has a number": r"\d", "question mark": r"\?", "We / Us / Our": r"\b(we|us|our)\b", "You / Your": r"\b(you|your)\b",
    "Found / Discovered": r"\b(found|discover)", "Just / Finally / Now": r"\b(just|finally|now)\b",
    "Weird / Strange / Bizarre": r"\b(weird|strange|bizarre|terrifying|scary)\b",
}
DEFAULT_THEMES = {
    "visuals": r"animat|visual|graphic|render|\b3d\b|cgi|editing|production",
    "narrator": r"narrat|voice|delivery|accent|synthetic|\bai\b",
    "humour": r"funny|humou?r|joke|lol|lmao|laugh|hilarious|sarcas|witty",
    "learning": r"explain|learn|educat|understand|informative",
    "music": r"\bmusic\b|soundtrack|\bsong\b|\bscore\b",
}


def score_titles(lists: dict[str, list[tuple[str, int, float, str]]], newest: int = 100) -> list[dict]:
    """lists: channel -> [(id, views, duration_s, title)] newest first. Long videos only, newest N per channel."""
    rows = []
    for ch, vids in lists.items():
        vids = [v for v in vids if v[2] >= 300][:newest]
        if not vids:
            continue
        med = statistics.median(v[1] for v in vids) or 1
        rows += [{"ch": ch, "id": v[0], "views": v[1], "ratio": v[1] / med, "title": v[3]} for v in vids]
    return rows


def pattern_table(rows: list[dict], patterns: dict[str, str]) -> list[tuple[str, int, float, float, float]]:
    """(pattern, n, median score with, share in top quarter, share in bottom quarter)."""
    rs = sorted(rows, key=lambda r: r["ratio"])
    q = max(1, len(rs) // 4)
    bot, top = rs[:q], rs[-q:]
    out = []
    for name, rx in patterns.items():
        hit = [r for r in rows if re.search(rx, r["title"], re.I)]
        med = statistics.median(r["ratio"] for r in hit) if hit else float("nan")
        share = lambda grp: sum(1 for r in grp if re.search(rx, r["title"], re.I)) / len(grp)
        out.append((name, len(hit), med, share(top), share(bot)))
    return out


def theme_table(comments: list[tuple[int, str]], themes: dict[str, str]) -> list[tuple[str, int, float, float]]:
    """comments: (likes, text). Returns (theme, count, share of comments, share of likes)."""
    total_likes = sum(l for l, _ in comments) or 1
    out = []
    for name, rx in themes.items():
        hit = [(l, t) for l, t in comments if re.search(rx, t, re.I)]
        out.append((name, len(hit), len(hit) / max(1, len(comments)), sum(l for l, _ in hit) / total_likes))
    return out


def peak_and_valley(times: np.ndarray, values: np.ndarray, duration: float, skip_start: float = 45, skip_end: float = 30):
    """Index of the biggest replay peak and quietest stretch, each measured against a 15-point running median."""
    ok = (times > skip_start) & (times < duration - skip_end)
    pad = np.pad(values, 7, mode="edge")
    trend = np.array([np.median(pad[i:i + 15]) for i in range(len(values))])
    rel = values - trend
    return int(np.argmax(np.where(ok, rel, -9))), int(np.argmin(np.where(ok, rel, 9))), rel


def cmd_titles(a) -> int:
    lists = {}
    for f in glob.glob(os.path.join(a.lists_dir, "*.txt")):
        vids = []
        for ln in open(f, encoding="utf-8", errors="replace"):
            p = ln.rstrip("\n").split("|", 3)
            if len(p) == 4 and p[1].isdigit():
                vids.append((p[0], int(p[1]), float(p[2]) if p[2].replace(".", "").isdigit() else 0.0, p[3]))
        lists[os.path.basename(f)[:-4]] = vids
    pats = json.load(open(a.patterns, encoding="utf-8")) if a.patterns else DEFAULT_TITLE_PATTERNS
    rows = score_titles(lists, a.newest)
    print(f"{len(rows)} long videos, newest {a.newest} per channel, scored against each channel's median")
    print(f"{'pattern':28s} {'n':>4s} {'median x':>8s}   top 25% vs bottom 25%")
    for name, n, med, t, b in pattern_table(rows, pats):
        print(f"{name:28s} {n:4d} {med:8.2f}   {t:5.0%} vs {b:5.0%}")
    return 0


def cmd_comments(a) -> int:
    comments = []
    for f in glob.glob(os.path.join(a.comments_dir, "*.info.json")):
        d = json.load(open(f, encoding="utf-8"))
        comments += [(c.get("like_count") or 0, c.get("text", ""), d.get("id", "")) for c in (d.get("comments") or []) if c.get("parent", "root") == "root"]
    themes = json.load(open(a.themes, encoding="utf-8")) if a.themes else DEFAULT_THEMES
    print(f"{len(comments)} top-level comments")
    for name, n, sc, sl in theme_table([(l, t) for l, t, _ in comments], themes):
        print(f"{name:12s} {n:5d} comments ({sc:5.1%}), {sl:5.1%} of likes")
    if a.digest:
        top = sorted(comments, reverse=True)[:500]
        open(a.digest, "w", encoding="utf-8").write("\n".join(f"[{l} likes] [{v}] {t.replace(chr(10), ' ')[:400]}" for l, t, v in top))
        print("digest written:", a.digest)
    return 0


def cmd_replay(a) -> int:
    picks = []
    for f in sorted(glob.glob(os.path.join(a.meta_dir, "*.json"))):
        d = json.load(open(f, encoding="utf-8"))
        hm = d.get("heatmap") or []
        src = os.path.join(a.videos_dir, d["id"] + ".mp4")
        if not hm or not os.path.exists(src):
            continue
        t = np.array([(h["start_time"] + h["end_time"]) / 2 for h in hm])
        v = np.array([h["value"] for h in hm])
        ip, iv, rel = peak_and_valley(t, v, d["duration"])
        for kind, i in (("peak", ip), ("valley", iv)):
            picks.append({"id": d["id"], "title": d.get("title", ""), "kind": kind, "t": float(t[i]), "rel": float(rel[i]), "src": src})
    random.Random(a.seed).shuffle(picks)
    clips, chk = os.path.join(a.out, "clips"), os.path.join(a.out, "checker")
    os.makedirs(clips, exist_ok=True)
    os.makedirs(chk, exist_ok=True)
    for n, p in enumerate(picks, 1):
        p["clip"] = n
        subprocess.run([nc.FFMPEG, "-y", "-v", "error", "-ss", f"{max(0, p['t'] - a.clip / 2):.2f}", "-t", str(a.clip), "-i", p["src"],
                        "-vf", f"scale=854:-2,drawtext=text='CLIP {n}':x=12:y=10:fontsize=28:fontcolor=white:box=1:boxcolor=black@0.6",
                        "-c:v", "libx264", "-crf", "30", "-preset", "veryfast", "-c:a", "aac", "-b:a", "96k", "-ar", "44100", "-ac", "2",
                        os.path.join(clips, f"c{n:02d}.mp4")], check=True)
    for k in range(0, len(picks), 13):
        group = picks[k:k + 13]
        lst = os.path.join(clips, f"list{k // 13 + 1}.txt")
        open(lst, "w").write("".join(f"file 'c{p['clip']:02d}.mp4'\n" for p in group))
        joined = os.path.join(chk, f"clips_{k // 13 + 1}.mp4")
        subprocess.run([nc.FFMPEG, "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c:v", "libx264", "-crf", "30",
                        "-preset", "veryfast", "-c:a", "aac", "-b:a", "96k", joined], check=True)
        # in the first run one joined file came out short and the viewer missed 3 clips: check every file's length
        got = float(subprocess.check_output([nc.FFPROBE, "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", joined]))
        if got < len(group) * a.clip - 1.0:
            print(f"WARNING {joined}: {got:.1f}s, expected about {len(group) * a.clip:.0f}s; some clips are missing")
    json.dump(picks, open(os.path.join(a.out, "REPLAY_KEY_DO_NOT_GIVE_TO_CHECKER.json"), "w"), indent=1)
    print(f"{len(picks)} clips in {chk} (give the viewer model only that folder); key in {a.out}")
    return 0


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("titles"); s.add_argument("lists_dir"); s.add_argument("--newest", type=int, default=100); s.add_argument("--patterns")
    s = sub.add_parser("comments"); s.add_argument("comments_dir"); s.add_argument("--themes"); s.add_argument("--digest")
    s = sub.add_parser("replay"); s.add_argument("meta_dir"); s.add_argument("--videos-dir", required=True); s.add_argument("--out", required=True)
    s.add_argument("--clip", type=float, default=8.0); s.add_argument("--seed", type=int, default=42)
    a = ap.parse_args()
    return {"titles": cmd_titles, "comments": cmd_comments, "replay": cmd_replay}[a.cmd](a)


if __name__ == "__main__":
    raise SystemExit(main())
