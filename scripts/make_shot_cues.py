"""Word cues for a shot list, from the final mixed audio (runbook stage 7).

Step 1, transcribe once and look at the numbered words:
  python scripts/make_shot_cues.py --audio <mix.wav> --words-out <ep>_words.json --list
Step 2, write a cue spec (one cue per line, `#` starts a comment):
  water      = water          # the first "water"
  strangest2 = strangest#1    # the 1st "strangest" (#2 = the 2nd, and so on)
  pct85      = 85             # numbers match as Whisper writes them
  so1        = @106           # word number 106 in the --list output
Step 3, write the cues into the shot list (other keys are kept):
  python scripts/make_shot_cues.py --words <ep>_words.json --spec <ep>_cues.txt --shots studio/props/<ep>.shots.json \
      [--duration 85.8]

Words are matched lowercased, without punctuation. Times are [word start, word end] in seconds, rounded to 0.01.
Whisper (faster-whisper base.en, audio_common.words) ends words a little early: put cuts on word starts.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def norm(w: str) -> str:
    return re.sub(r"[^a-z0-9']", "", w.lower().replace("’", "'"))


def transcribe(audio: str) -> list[list]:
    sys.path.insert(0, os.path.join(REPO, "skills", "recreate-animation-style", "tools"))
    from audio_common import words  # faster-whisper base.en, local cache only

    return [[round(w.start, 3), round(w.end, 3), w.word.strip()] for w in words(audio)]


def parse_spec(path: str) -> list[tuple[str, str]]:
    out = []
    for n, line in enumerate(open(path, encoding="utf-8"), 1):
        line = re.sub(r"(^|\s)#(?!\d).*$", "", line).strip()  # comments: a # after a space, not #<digit>
        if not line:
            continue
        if "=" not in line:
            raise SystemExit(f"{path}:{n}: expected `name = word`, got {line!r}")
        name, rhs = (x.strip() for x in line.split("=", 1))
        if not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", name):
            raise SystemExit(f"{path}:{n}: cue name {name!r} must be letters, digits and _ (not starting with a digit)")
        out.append((name, rhs.split()[0]))
    return out


def find(words: list[list], rhs: str) -> list:
    if rhs.startswith("@"):
        return words[int(rhs[1:])]
    m = re.fullmatch(r"(.+?)(?:#(\d+))?", rhs)
    target, nth = norm(m.group(1)), int(m.group(2) or 1)
    hits = [w for w in words if norm(w[2]) == target]
    if len(hits) < nth:
        raise SystemExit(f'"{rhs}": found {len(hits)} of "{target}", need #{nth}')
    return hits[nth - 1]


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--audio", help="final mix to transcribe")
    ap.add_argument("--words", help="words JSON from an earlier run ([[start, end, word], ...])")
    ap.add_argument("--words-out", help="save the transcribed words here")
    ap.add_argument("--list", action="store_true", help="print the numbered words")
    ap.add_argument("--spec", help="cue spec file (name = word)")
    ap.add_argument("--shots", help="shot list JSON to write the cues into")
    ap.add_argument("--duration", type=float, help="also set durationS")
    a = ap.parse_args()
    if a.words:
        words = json.load(open(a.words, encoding="utf-8"))
    elif a.audio:
        words = transcribe(a.audio)
        if a.words_out:
            json.dump(words, open(a.words_out, "w", encoding="utf-8"))
            print(f"{len(words)} words -> {a.words_out}")
    else:
        raise SystemExit("give --audio or --words")
    if a.list:
        for i, (s, e, w) in enumerate(words):
            print(f"@{i:<4} {s:7.2f} {e:7.2f}  {w}")
    if not a.spec:
        return 0
    cues = {}
    for name, rhs in parse_spec(a.spec):
        s, e, w = find(words, rhs)
        cues[name] = [round(s, 2), round(e, 2)]
        print(f"{name:14} {cues[name][0]:7.2f} {cues[name][1]:7.2f}  {w}")
    if a.shots:
        doc = json.load(open(a.shots, encoding="utf-8")) if os.path.exists(a.shots) else {"shots": []}
        doc["cues"] = cues
        if a.duration:
            doc["durationS"] = a.duration
        json.dump(doc, open(a.shots, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
        print(f"{len(cues)} cues -> {a.shots}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
