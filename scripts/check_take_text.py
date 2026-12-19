"""Check a voice take against its script: missing, extra or changed words, pace, and long pauses.

Why (DC-02 full narration, 2026-12-17): the skill's radio-cut step asks for a listen for names, numbers, missing
words and cut-off endings. This catches the word-level part automatically before a hearing check, so the listener
can spend its attention on delivery.

Usage:
  python scripts/check_take_text.py --audio body_01.mp3 --text body_01.txt [--words-out body_01_words.json]
  python scripts/check_take_text.py --words body_01_words.json --text body_01.txt
Numbers are compared loosely (Whisper writes "430" where the script says "four hundred and thirty"): every run of
number words or digits becomes one <num> token, so a number problem shows as a <num> mismatch, not as noise.
Exit 1 if any word differs; pauses over --long-pause are listed but do not fail the check.
"""
from __future__ import annotations

import argparse
import difflib
import json
import os
import re
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NUMBER_WORDS = set(
    "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen "
    "eighteen nineteen twenty thirty forty fifty sixty seventy eighty ninety hundred thousand million billion "
    "percent and first second third fourth fifth sixth seventh eighth ninth tenth twentieth thirtieth".split()
)
ORDINAL_DIGITS = re.compile(r"[0-9]+(st|nd|rd|th)")


def norm(w: str) -> str:
    w = w.lower().replace("’", "'")
    w = re.sub(r"[^a-z0-9'%.]", "", w).strip(".")
    return w if re.fullmatch(r"[0-9.,%]+", w) else w.replace(".", "")  # "D.C." and "DC" match; "5.4" keeps its point


def tokens(words: list[str]) -> list[str]:
    """Lowercase words with every run of number words or digits folded into one <num>."""
    out: list[str] = []
    for raw in words:
        for part in re.split(r"[-\s]+", raw):
            w = norm(part)
            if not w:
                continue
            w = w.rstrip("'")  # plural possessive "planets'" reads as "planets"
            is_num = (bool(re.fullmatch(r"[0-9][0-9,.%]*|%", w)) or bool(ORDINAL_DIGITS.fullmatch(w))
                      or (w in NUMBER_WORDS and w != "and"))
            if w == "third" and out and out[-1] != "<num>":
                is_num = False  # "a third as wide" is a fraction word, keep it as a word
            if w == "and" and out and out[-1] == "<num>":
                continue  # "four hundred and thirty": keep the run together
            if is_num:
                if not (out and out[-1] == "<num>"):
                    out.append("<num>")
            else:
                out.append(w.rstrip("%") if w.endswith("%") else w)
    return out


def join_splits(a: list[str], b: list[str]) -> list[str]:
    """Join two heard tokens when together they spell one script word ("bepi colombo" -> "bepicolombo")."""
    vocab, out, i = set(a), [], 0
    while i < len(b):
        if i + 1 < len(b) and b[i] + b[i + 1] in vocab and b[i] not in vocab:
            out.append(b[i] + b[i + 1])
            i += 2
        else:
            out.append(b[i])
            i += 1
    return out


def diff(script_words: list[str], heard_words: list[str]) -> list[str]:
    a = tokens(script_words)
    b = join_splits(a, tokens(heard_words))
    problems = []
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(a=a, b=b, autojunk=False).get_opcodes():
        if op == "equal":
            continue
        ctx = " ".join(a[max(0, i1 - 4):i1])
        problems.append(f"{op:7s} script [{' '.join(a[i1:i2])}] heard [{' '.join(b[j1:j2])}]  after: ...{ctx}")
    return problems


def transcribe(audio: str) -> list[list]:
    sys.path.insert(0, os.path.join(REPO, "skills", "recreate-animation-style", "tools"))
    from audio_common import words  # faster-whisper base.en, local cache only

    return [[round(w.start, 3), round(w.end, 3), w.word.strip()] for w in words(audio)]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--audio")
    ap.add_argument("--words")
    ap.add_argument("--words-out")
    ap.add_argument("--text", required=True)
    ap.add_argument("--long-pause", type=float, default=0.8)
    a = ap.parse_args()
    if a.words:
        heard = json.load(open(a.words, encoding="utf-8"))
    else:
        heard = transcribe(a.audio)
        if a.words_out:
            json.dump(heard, open(a.words_out, "w", encoding="utf-8"), indent=0)
    script = open(a.text, encoding="utf-8").read()
    script = re.sub(r"\[[^\]]*\]", " ", script)  # drop delivery tags like [warmly]
    problems = diff(script.split(), [w[2] for w in heard])
    if heard:
        dur = heard[-1][1] - heard[0][0]
        print(f"{len(heard)} words in {dur:.1f} s speaking span = {len(heard) / dur * 60:.0f} wpm")
        gaps = [(heard[i][1], heard[i + 1][0] - heard[i][1], heard[i][2], heard[i + 1][2])
                for i in range(len(heard) - 1) if heard[i + 1][0] - heard[i][1] > a.long_pause]
        for t, g, w1, w2 in gaps:
            print(f"  pause {g:.2f} s at {t:.1f} s between '{w1}' and '{w2}'")
    for p in problems:
        print(" ", p)
    print("TEXT MATCH" if not problems else f"{len(problems)} DIFFERENCES (check by ear; Whisper also mishears)")
    return 1 if problems else 0


if __name__ == "__main__":
    raise SystemExit(main())
