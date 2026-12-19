"""Where are we in the style lock? Prints one summary line, then each stage with its ticked and open boxes,
and the next open box (the only thing to work on). Also flags ticked boxes with no proof and any box ticked
after an open one in an earlier stage (a skipped step).

Usage: python style_lock_status.py <STYLE_LOCK file>   (exit 0 always; it reports, it does not judge style)
"""
from __future__ import annotations

import io
import re
import sys


def parse(path: str):
    stages, cur = [], None
    for n, line in enumerate(io.open(path, encoding="utf-8"), 1):
        m = re.match(r"##\s+((?:Stage|Subsystem)\s+\d+\w*.*)", line)
        if m:
            cur = {"name": m.group(1).split(":")[0].strip() + ": " + m.group(1).split(":", 1)[-1].split("(")[0].strip(),
                   "boxes": []}
            stages.append(cur)
            continue
        b = re.match(r"\s*- \[( |x|X)\]\s*(.*)", line)
        if b and cur is not None:
            text = b.group(2).strip()
            proof = re.search(r"Proof:\s*(\S.*)?$", text)
            cur["boxes"].append({"line": n, "done": b.group(1).lower() == "x", "text": text,
                                 "proof": bool(proof and proof.group(1))})
    return stages


def report(path: str) -> list[str]:
    stages = parse(path)
    out, warnings, nxt, seen_open = [], [], None, False
    for st in stages:
        done = sum(b["done"] for b in st["boxes"]); total = len(st["boxes"])
        state = "done" if total and done == total else ("open" if done == 0 else "in progress")
        out.append(f"  {st['name']}: {done}/{total} {state}")
        for b in st["boxes"]:
            if b["done"] and not b["proof"]:
                warnings.append(f"  ! line {b['line']}: ticked with no proof: {b['text'][:70]}")
            if b["done"] and seen_open:
                warnings.append(f"  ! line {b['line']}: ticked while an earlier box is open (skipped step): {b['text'][:60]}")
            if not b["done"] and nxt is None:
                nxt = (st["name"], b)
            if not b["done"]:
                seen_open = True
    head = (f"STYLE LOCK: at {nxt[0]}; next: {nxt[1]['text'].split('Proof:')[0].strip()[:90]} (line {nxt[1]['line']})"
            if nxt else "STYLE LOCK: every box ticked")
    return [head] + out + warnings


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print(__doc__); raise SystemExit(2)
    print("\n".join(report(sys.argv[1])))
