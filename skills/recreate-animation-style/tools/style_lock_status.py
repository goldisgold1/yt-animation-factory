"""Where are we in the style lock? Prints one summary line, then each stage with its ticked and open boxes,
and the next open box (the only thing to work on). Also flags ticked boxes with no proof and any box ticked
after an open one (a skipped step). An open box whose text contains "Waiting:" (blocked on someone outside, e.g.
"Waiting: Gemini quota") is parked: it is listed, it is not the next step, and later boxes in the SAME stage may go on.
A later STAGE never starts while any box of an earlier stage is open, parked or not. Inside a stage, each "### "
block (a match-test part) is its own sequence: parts may move in parallel, steps inside a part may not be skipped.

Usage: python style_lock_status.py <STYLE_LOCK file>   (exit 0 always; it reports, it does not judge style)
"""
from __future__ import annotations

import io
import re
import sys


def parse(path: str):
    stages, cur, part = [], None, [0]
    for n, line in enumerate(io.open(path, encoding="utf-8"), 1):
        m = re.match(r"##\s+((?:Stage|Subsystem)\s+\d+\w*.*)", line)
        if m:
            cur = {"name": m.group(1).split(":")[0].strip() + ": " + m.group(1).split(":", 1)[-1].split("(")[0].strip(),
                   "boxes": []}
            stages.append(cur)
            continue
        if cur is not None and re.match(r"###\s+", line):
            part[0] += 1
            continue
        b = re.match(r"\s*- \[( |x|X)\]\s*(.*)", line)
        if b and cur is not None:
            text = b.group(2).strip()
            proof = re.search(r"Proof:\s*(\S.*)?$", text)
            cur["boxes"].append({"line": n, "part": part[0], "done": b.group(1).lower() == "x", "text": text,
                                 "proof": bool(proof and proof.group(1))})
    return stages


def report(path: str) -> list[str]:
    stages = parse(path)
    out, warnings, nxt, seen_open, parked = [], [], None, False, []
    for st in stages:
        stage_open_before = seen_open
        open_parts = set()
        done = sum(b["done"] for b in st["boxes"]); total = len(st["boxes"])
        state = "done" if total and done == total else ("open" if done == 0 else "in progress")
        out.append(f"  {st['name']}: {done}/{total} {state}")
        for b in st["boxes"]:
            if b["done"] and not b["proof"]:
                warnings.append(f"  ! line {b['line']}: ticked with no proof: {b['text'][:70]}")
            waiting = (not b["done"]) and "Waiting:" in b["text"]
            if b["done"] and (stage_open_before or b["part"] in open_parts):
                warnings.append(f"  ! line {b['line']}: ticked while an earlier box is open (skipped step): {b['text'][:60]}")
            if waiting:
                parked.append(f"  parked (line {b['line']}): {b['text'].split('Proof:')[0].strip()[:80]}")
                seen_open = True
                continue
            if not b["done"] and nxt is None:
                nxt = (st["name"], b)
            if not b["done"]:
                seen_open = True
                open_parts.add(b["part"])
    head = (f"STYLE LOCK: at {nxt[0]}; next: {nxt[1]['text'].split('Proof:')[0].strip()[:90]} (line {nxt[1]['line']})"
            if nxt else "STYLE LOCK: every box ticked")
    return [head] + out + parked + warnings


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print(__doc__); raise SystemExit(2)
    print("\n".join(report(sys.argv[1])))
