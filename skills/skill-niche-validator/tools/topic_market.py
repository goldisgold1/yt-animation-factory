"""What already exists on a topic, and how well each video did against its own channel's normal.

For Gate A (title and thumbnail) and topic picks, when NexLev is not available (its free plan allows 50 calls a week).
Made for DC-02 (Mercury, 2026-12-17), where it showed that mystery framing beat a plain topic label 4x to 33x.

Usage:
  python topic_market.py --queries "planet mercury" "inside mercury planet" ... --must mercury --out DIR
      [--keep REGEX] [--drop REGEX] [--min-seconds 360] [--per-query 60]
Writes DIR/topic_videos.json: id, title, views, duration, channel, channel_median (median views of the channel's
last 60 long uploads), outlier (views / channel_median), queries. Prints the top by views and by outlier.
--keep / --drop filter titles (the word "mercury" also finds the element, the singer and astrology).
Public data only, study material: keep DIR outside git.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import statistics
import sys
import time

from niche_common import ytdlp


def flat(url: str) -> list[dict]:
    r = ytdlp(["--flat-playlist", "-J", url], timeout=300)
    try:
        return json.loads(r.stdout).get("entries", []) or []
    except json.JSONDecodeError:
        return []


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--queries", nargs="+", required=True)
    ap.add_argument("--must", default="", help="a word every title must contain (case-insensitive)")
    ap.add_argument("--keep", default="", help="regex a title must match")
    ap.add_argument("--drop", default="", help="regex that removes a title")
    ap.add_argument("--min-seconds", type=int, default=360)
    ap.add_argument("--per-query", type=int, default=60)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    keep = re.compile(a.keep, re.I) if a.keep else None
    drop = re.compile(a.drop, re.I) if a.drop else None
    cands: dict[str, dict] = {}
    for q in a.queries:
        for e in flat(f"ytsearch{a.per_query}:{q}"):
            if not e or not e.get("id") or (e.get("duration") or 0) < a.min_seconds:
                continue
            t = e.get("title") or ""
            if a.must and a.must.lower() not in t.lower():
                continue
            if (keep and not keep.search(t)) or (drop and drop.search(t)):
                continue
            v = cands.setdefault(e["id"], {"id": e["id"], "title": t, "views": e.get("view_count"), "duration": e.get("duration"),
                                           "channel": e.get("channel") or e.get("uploader"), "channel_id": e.get("channel_id"), "queries": []})
            v["queries"].append(q)
        time.sleep(1.5)
    medians: dict[str, float | None] = {}
    for cid in {v["channel_id"] for v in cands.values() if v["channel_id"]}:
        es = flat(f"https://www.youtube.com/channel/{cid}/videos")[:60]
        views = [e.get("view_count") for e in es if e and e.get("view_count") and (e.get("duration") or 0) >= a.min_seconds]
        medians[cid] = statistics.median(views) if views else None
        time.sleep(1.0)
    rows = []
    for v in cands.values():
        med = medians.get(v["channel_id"] or "")
        v["channel_median"] = med
        v["outlier"] = round(v["views"] / med, 2) if v.get("views") and med else None
        rows.append(v)
    rows.sort(key=lambda r: -(r["views"] or 0))
    json.dump(rows, open(os.path.join(a.out, "topic_videos.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)

    def line(x):
        return f"{(x['views'] or 0):>11,} | {str(x['outlier']):>6}x | {str(x['channel'])[:24]:24} | {x['title'][:80]}"

    print(f"{len(rows)} videos")
    print("--- most viewed"); [print(line(x)) for x in rows[:15]]
    print("--- biggest outliers (20k+ views)")
    for x in sorted([x for x in rows if x["outlier"] and (x["views"] or 0) >= 20000], key=lambda x: -x["outlier"])[:15]:
        print(line(x))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
