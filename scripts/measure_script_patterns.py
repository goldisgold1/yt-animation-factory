"""Measure what a niche's winning scripts do, the same way on every transcript, and compare our script with them.

Why (DC-02, 2026-12-18): before the market gates turned "thumbnail payoff in the first seconds", "stakes", "share
moments", "a comment prompt" and "a next video" into rules, the owner asked for proof from the niche's own transcripts,
and whether the rules hold for every channel. This measures each one; the numbers are per niche, so each channel runs it
on its own market set.

Usage:
  python scripts/measure_script_patterns.py --ours OUR.srt --title "Our title" REF1.txt REF2.vtt ... [--out report.json]
  Reference files: YouTube .vtt subtitles (yt-dlp) or "[m:ss] text" transcripts whose first line is "# <id> | <title>".
  For a .vtt, pass its title with --title-of "id=Title" (repeat the flag once per video).

Measures (all from words and times, nothing judged by a model):
  title_15s / title_30s: share of the title's content words said by 0:15 and by 0:30 (does the opening pay off the click)
  you_60s, stakes_60s: "you/your" and "Earth/us/our/humans/life" words in the first 60 s (does it make the viewer care)
  superlatives_per_min: most/largest/first/only/... (quotable "share" facts)
  questions_per_min: question marks (open loops and rhetorical questions)
  end_question, end_comment, end_next, end_subscribe: in the last 60 s, a question to the viewer, a mention of comments,
  a pointer to another video, a subscribe ask
"""
from __future__ import annotations

import argparse
import json
import re
import statistics as st
from pathlib import Path

STOP = set("a an the of on in at to is are was were be been it its this that these those and or but for with what why how "
           "who where when which do does did not no so as by from into than then there here we you i he she they them his her "
           "our your their my about just really actually finally ever never".split())
# Superlative claims only. Before 2026-12-18 it also counted "only" (usually "just"), "record" ("track record"),
# "most of" (a share) and "first" in "but first" or "twenty-first", which inflated every script's rate alike.
SUPER = re.compile(r"\b(most(?!\s+of\b)|largest|biggest|smallest|(?<!but )(?<!-)first|fastest|hottest|coldest|deepest|"
                   r"highest|strangest|weirdest|oldest|youngest|times (?:more|bigger|larger|faster|stronger))\b", re.I)
YOU = re.compile(r"\b(you|your|you're|yourself)\b", re.I)
STAKES = re.compile(r"\b(earth|us|our|we|humans?|humanity|life|alive|survive|dangerous|deadly|threat|future)\b", re.I)


def ts(s: str) -> float:
    p = [float(x) for x in s.replace(",", ".").split(":")]
    return sum(v * 60 ** i for i, v in enumerate(reversed(p)))


def read_vtt(path: Path) -> list[tuple[float, str]]:
    """Cue start and text of a YouTube .vtt, with the rolling duplicate lines of auto captions removed."""
    out, seen = [], set()
    for block in path.read_text(encoding="utf-8", errors="replace").split("\n\n"):
        lines = block.strip().splitlines()
        if not lines or "-->" not in lines[0]:
            continue
        start = ts(lines[0].split("-->")[0].strip())
        for ln in lines[1:]:
            txt = re.sub(r"<[^>]+>", "", ln).strip()
            if txt and txt not in seen:
                seen.add(txt)
                out.append((start, txt))
    return out


def read_bracket(path: Path) -> tuple[str, list[tuple[float, str]]]:
    lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
    title = lines[0].split("|", 1)[1].strip() if lines and lines[0].startswith("#") and "|" in lines[0] else path.stem
    out = []
    for ln in lines[1:]:
        m = re.match(r"\[(\d+:\d+(?::\d+)?)\]\s*(.*)", ln)
        if m:
            out.append((ts(m.group(1)), m.group(2)))
    return title, out


def read_srt(path: Path) -> list[tuple[float, str]]:
    out = []
    for block in path.read_text(encoding="utf-8").strip().split("\n\n"):
        lines = block.splitlines()
        if len(lines) >= 3 and "-->" in lines[1]:
            out.append((ts(lines[1].split("-->")[0].strip()), " ".join(lines[2:])))
    return out


def words(text: str) -> list[str]:
    return [w for w in re.findall(r"[a-z0-9']+", text.lower()) if w not in STOP and len(w) > 2]


def measure(title: str, cues: list[tuple[float, str]]) -> dict:
    if not cues:
        return {}
    first = cues[0][0]
    end = cues[-1][0]
    minutes = max((end - first) / 60, 0.1)
    tw = set(words(title))
    def said_by(sec: float) -> float:
        got = set(words(" ".join(t for s, t in cues if s - first <= sec)))
        return round(len(tw & got) / len(tw), 2) if tw else 0.0
    first60 = " ".join(t for s, t in cues if s - first <= 60)
    last60 = " ".join(t for s, t in cues if s >= end - 60)
    alltext = " ".join(t for _, t in cues)
    return {
        "title": title, "minutes": round(minutes, 1),
        "title_15s": said_by(15), "title_30s": said_by(30),
        "you_60s": len(YOU.findall(first60)), "stakes_60s": len(STAKES.findall(first60)),
        "superlatives_per_min": round(len(SUPER.findall(alltext)) / minutes, 2),
        "questions_per_min": round(alltext.count("?") / minutes, 2),
        "end_question": "?" in last60,
        "end_comment": bool(re.search(r"comment|let (me|us) know|what do you think", last60, re.I)),
        "end_next": bool(re.search(r"next video|watch (this|next)|check out|in this video here|on screen now|link", last60, re.I)),
        "end_subscribe": bool(re.search(r"subscribe", last60, re.I)),
    }


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("refs", nargs="+")
    ap.add_argument("--ours", required=True)
    ap.add_argument("--title", required=True)
    ap.add_argument("--title-of", action="append", default=[], help="id=Title for a .vtt file; repeat per video")
    ap.add_argument("--out", default="")
    a = ap.parse_args()
    titles = dict(t.split("=", 1) for t in a.title_of)
    rows = []
    for r in a.refs:
        p = Path(r)
        if p.suffix == ".vtt":
            vid = p.stem.split("__")[-1].split(".")[0]
            rows.append({"file": p.name, **measure(titles.get(vid, vid), read_vtt(p))})
        else:
            title, cues = read_bracket(p)
            rows.append({"file": p.name, **measure(title, cues)})
    ours = {"file": Path(a.ours).name, **measure(a.title, read_srt(Path(a.ours)))}
    num = ["minutes", "title_15s", "title_30s", "you_60s", "stakes_60s", "superlatives_per_min", "questions_per_min"]  # minutes: added 2026-12-18 after cuts took DC-02 to 5:26, under every winner (8.1 to 31 min)
    flags = ["end_question", "end_comment", "end_next", "end_subscribe"]
    summary = {k: {"median": st.median(r[k] for r in rows), "min": min(r[k] for r in rows), "max": max(r[k] for r in rows),
                   "ours": ours[k]} for k in num}
    summary.update({k: {"share_of_refs": round(sum(r[k] for r in rows) / len(rows), 2), "ours": ours[k]} for k in flags})
    print(f"{len(rows)} reference transcripts")
    for k, v in summary.items():
        print(f"  {k:22s} {v}")
    if a.out:
        Path(a.out).write_text(json.dumps({"summary": summary, "refs": rows, "ours": ours}, indent=1), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
