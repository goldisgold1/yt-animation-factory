"""Captions (SRT) for a finished episode: the exact script text, timed from the final voice's word timings.

Why (DC-02, 2026-12-18): YouTube's automatic captions mishear names and numbers, and the upload checklist wants
captions from the exact script (Flodit PDF section 17). Whisper's words carry the timing but not always the script's
spelling ("Its" for "It's", "eighty-five percent" for "85%"), so the two word lists are matched and every script word
takes the time of the word it matched; a script word Whisper heard differently is timed between its neighbours.

Usage:
  python make_captions.py --script 01-SCRIPT.txt --words voice_words.json --offset 3.0 --out captions.srt
  --words: [[start, end, word], ...] counted from the voice's first word; --offset: the second at which the voice
  starts in the episode (DC-02: 3.0). Captions break at sentence ends, hold at most two lines of --max-chars (42),
  and last at most 6 s.
"""
from __future__ import annotations

import argparse
import difflib
import json
import re

MAX_DUR = 6.0


def norm(w: str) -> str:
    return re.sub(r"[^a-z0-9]", "", w.lower())


def align(script: list[str], words: list) -> list[tuple[float, float]]:
    """One (start, end) per script token, from the matched Whisper word; unmatched tokens share the gap between."""
    a = [norm(w) for w in script]
    b = [norm(w[2]) for w in words]
    times: list[tuple[float, float] | None] = [None] * len(script)
    for blk in difflib.SequenceMatcher(None, a, b, autojunk=False).get_matching_blocks():
        for k in range(blk.size):
            w = words[blk.b + k]
            times[blk.a + k] = (float(w[0]), float(w[1]))
    i = 0
    while i < len(times):
        if times[i] is not None:
            i += 1
            continue
        j = i
        while j < len(times) and times[j] is None:
            j += 1
        lo = times[i - 1][1] if i > 0 else (times[j][0] if j < len(times) else 0.0)
        hi = times[j][0] if j < len(times) else lo + 0.4 * (j - i)
        step = max(hi - lo, 0.05 * (j - i)) / (j - i)
        for k in range(i, j):
            times[k] = (lo + step * (k - i), lo + step * (k - i + 1))
        i = j
    return [t for t in times if t is not None]


def wrap(text: str, max_chars: int = 42) -> str:
    """One line if it fits, else two lines split at the space nearest the middle."""
    if len(text) <= max_chars:
        return text
    spaces = [m.start() for m in re.finditer(" ", text)]
    cut = min(spaces, key=lambda s: abs(s - len(text) / 2))
    return text[:cut] + "\n" + text[cut + 1:]


def cues(tokens: list[str], times: list[tuple[float, float]], max_chars: int = 42) -> list[tuple[float, float, str]]:
    """Group tokens into captions: close one at a sentence end, before it outgrows two lines or MAX_DUR."""
    out: list[tuple[float, float, str]] = []
    cur: list[int] = []

    def close() -> None:
        if cur:
            out.append((times[cur[0]][0], times[cur[-1]][1], " ".join(tokens[k] for k in cur)))
            cur.clear()

    for i, tok in enumerate(tokens):
        text = " ".join(tokens[k] for k in cur + [i])
        too_long = len(text) > 2 * max_chars - 4 or (cur and times[i][1] - times[cur[0]][0] > MAX_DUR)
        if cur and too_long:
            # break after the last comma (or semicolon, colon) in the caption if there is one, not mid-phrase
            commas = [n for n, k in enumerate(cur) if re.search(r"[,;:]$", tokens[k]) and n >= 3]
            cut = commas[-1] + 1 if commas else len(cur)
            rest = cur[cut:]
            del cur[cut:]
            close()
            cur.extend(rest)
        cur.append(i)
        if re.search(r"[.?!][\"')]*$", tok):
            close()
    close()
    # a caption under 1 s ("Odd.") joins the next one when the two fit, so nothing flashes by
    merged: list[tuple[float, float, str]] = []
    for c in out:
        if merged and merged[-1][1] - merged[-1][0] < 1.0:
            a0, _, t0 = merged[-1]
            both = f"{t0} {c[2]}"
            lines = wrap(both, max_chars).split("\n")
            if len(both) <= 2 * max_chars - 4 and max(len(x) for x in lines) <= max_chars and c[1] - a0 <= MAX_DUR:
                merged[-1] = (a0, c[1], both)
                continue
        merged.append(c)
    out = merged
    # hold each caption a little past its last word, never into the next one
    fixed = []
    for n, (a, b, t) in enumerate(out):
        nxt = out[n + 1][0] if n + 1 < len(out) else b + 1.0
        end = min(b + 0.4, nxt - 0.04)  # 0.4 s past the last word, never into the next caption
        end = max(end, min(a + 0.7, nxt - 0.04), a + 0.01)  # at least 0.7 s on screen where there is room
        fixed.append((a, end, t))
    return fixed


def srt_time(s: float) -> str:
    ms = int(round(s * 1000))
    return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--script", required=True)
    ap.add_argument("--words", required=True)
    ap.add_argument("--offset", type=float, default=0.0)
    ap.add_argument("--max-chars", type=int, default=42)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    tokens = open(a.script, encoding="utf-8-sig").read().split()
    words = json.load(open(a.words, encoding="utf-8-sig"))
    if isinstance(words, dict):
        words = [[w["start"], w["end"], w["word"]] for w in words["words"]]
    times = [(s + a.offset, e + a.offset) for s, e in align(tokens, words)]
    out = cues(tokens, times, a.max_chars)
    with open(a.out, "w", encoding="utf-8", newline="\n") as f:
        for n, (s, e, t) in enumerate(out, 1):
            f.write(f"{n}\n{srt_time(s)} --> {srt_time(e)}\n{wrap(t, a.max_chars)}\n\n")
    sm = difflib.SequenceMatcher(None, [norm(w) for w in tokens], [norm(w[2]) for w in words], autojunk=False)
    matched = sum(blk.size for blk in sm.get_matching_blocks())
    print(f"{len(out)} captions, {len(tokens)} script words ({matched} matched to the voice), "
          f"{srt_time(out[0][0])} to {srt_time(out[-1][1])} -> {a.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
