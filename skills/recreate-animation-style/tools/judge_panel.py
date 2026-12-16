"""Blind sound-on judge panel: N fresh Gemini listeners each compare our clip with the reference moment, in a
random A/B order they are not told, and score them. Prints every judge's unblinded "Story and sound" score and
the median for ours.

Why (DC-02 hook, 2026-12-17): one judge's score moves by a point from run to run (the same mix scored 4, then
3 and 3). Go by the median of at least 3 judges, and confirm a new best with 3 more before calling it.
A judge's score is a model's opinion: it finds differences; the owner's sound-on yes decides (addendum A4).

Usage: judge_panel.py --ours HOOK.mp4 --ref REF_VIDEO --ref-start 0 --dur 38 --out DIR [--judges 3] [--split]
  --split also asks for separate scores: music bed, script and story, pacing and edit, voice, overall without
  the voice (the voice was the gap the owner accepted).
Needs: tools/make_sound_on_pair.py (here) and the repo's scripts/gemini_bridge.py (set GEMINI_BRIDGE to override).
"""
from __future__ import annotations

import argparse
import json
import os
import random
import re
import statistics
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import audio_common as ac

HERE = Path(__file__).resolve().parent
PAIR = HERE / "make_sound_on_pair.py"
DEFAULT_BRIDGE = Path(os.environ.get("GEMINI_BRIDGE", r"C:\Users\Administrator\.gemini\antigravity\scratch\yt-animation-factory\scripts\gemini_bridge.py"))
SPLIT = (" ALSO, at the end, give separate 1 to 5 scores for A and for B on each of these, judged by ear: (a) music bed"
         " (mood, build, fit under a narrator), (b) script and story (hook strength, wit, clarity), (c) pacing and edit"
         " (rhythm, pauses, lead-in), (d) voice (timbre and delivery only), and (e) an overall sound score that ignores"
         " the voice entirely. One line each.")


def score_for(text: str, ours: str) -> int | None:
    """Pull ours' score from a 'Story and sound: A 4, B 3' line. ours is 'A' or 'B'."""
    line = next((ln for ln in reversed(text.splitlines()) if re.search(r"story (and|&) sound", ln, re.I)), "")
    m = re.search(rf"\b{ours}\W*(?:=|:)?\W*([1-5])\b", line)
    return int(m.group(1)) if m else None


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--ours", required=True)
    ap.add_argument("--ref", required=True)
    ap.add_argument("--ref-start", type=float, default=0.0)
    ap.add_argument("--dur", type=float, default=38.0)
    ap.add_argument("--out", required=True)
    ap.add_argument("--judges", type=int, default=3)
    ap.add_argument("--kind", default="space documentary")
    ap.add_argument("--model", default="gemini-4-neon-high")
    ap.add_argument("--split", action="store_true")
    ap.add_argument("--bridge", default=str(DEFAULT_BRIDGE))
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    pairs = []
    for j in range(1, a.judges + 1):
        p = os.path.join(a.out, f"pair{j}")
        subprocess.run([sys.executable, str(PAIR), "--ours", a.ours, "--ref", a.ref, "--ref-start", str(a.ref_start),
                        "--dur", str(a.dur), "--audio-only", "--blind", "--seed", str(random.randrange(10**6)),
                        "--kind", a.kind, "--out", p], check=True, capture_output=True)
        ac.black_mp4(os.path.join(p, "pair_AB.wav"), os.path.join(p, "pair_AB.mp4"))
        pairs.append(p)

    def ask(p: str) -> str:
        brief = Path(p, "CHECKER_BRIEF.md").read_text(encoding="utf-8").replace("pair_AB.wav", "pair_AB.mp4 (black picture, sound only)")
        text = brief + " Do not run commands." + (SPLIT if a.split else "") + " Under 320 words."
        r = subprocess.run([sys.executable, a.bridge, "ask-fresh", "--workdir", p, "--model", a.model, "--timeout", "1100",
                            "--text", text], capture_output=True, text=True, encoding="utf-8", errors="replace")
        Path(p + "_verdict.txt").write_text(r.stdout + r.stderr, encoding="utf-8")
        return r.stdout

    with ThreadPoolExecutor(max_workers=a.judges) as ex:
        verdicts = list(ex.map(ask, pairs))
    scores, rows = [], []
    for j, (p, v) in enumerate(zip(pairs, verdicts), 1):
        order = json.load(open(p + "_KEY_DO_NOT_GIVE_TO_CHECKER.json", encoding="utf-8"))["order"]
        ours = "A" if order["A"] == "ours" else "B"
        ref = "B" if ours == "A" else "A"
        s_o, s_r = score_for(v, ours), score_for(v, ref)
        if s_o is not None:
            scores.append(s_o)
        rows.append({"judge": j, "ours_is": ours, "ours": s_o, "reference": s_r})
        print(f"judge {j} (ours={ours}): ours {s_o}, reference {s_r}")
    med = statistics.median(scores) if scores else None
    json.dump({"rows": rows, "median_ours": med}, open(os.path.join(a.out, "PANEL.json"), "w"), indent=1)
    print(f"median for ours: {med} of 5 from {len(scores)} judges (verdicts in {a.out}/pair*_verdict.txt)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
