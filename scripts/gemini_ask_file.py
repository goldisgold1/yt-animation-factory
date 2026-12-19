"""Send a prompt file to Gemini through scripts/gemini_bridge.py and save the reply to a file.

Why (DC-02, 2026-12-18): long prompts break when quoted on a PowerShell or bash command line, so prompts live in files;
the helpers that did this sat in a Temp scratch folder and were lost when a disk cleanup emptied Temp. This copy lives
in the repo.

Usage:
  python scripts/gemini_ask_file.py chat  PROMPT.txt OUT.txt [--chat ID] [--timeout S]
      the long-lived desktop chat ("I", which drives Colab); default chat id below
  python scripts/gemini_ask_file.py fresh PROMPT.txt OUT.txt --workdir DIR [--timeout S]
      a fresh Gemini with no history, reading files in DIR (checkers, side-by-sides, script checks)
Prints the end of the reply; exits with the bridge's exit code.
"""
from __future__ import annotations

import argparse
import os
import subprocess
import sys

BRIDGE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "gemini_bridge.py")
CHAT_I = "b72e0a9d-13da-4d2e-bed7-fc2f70f5dad0"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("mode", choices=["chat", "fresh"])
    ap.add_argument("prompt")
    ap.add_argument("out")
    ap.add_argument("--chat", default=CHAT_I)
    ap.add_argument("--workdir", default="")
    ap.add_argument("--timeout", default="900")
    a = ap.parse_args()
    text = open(a.prompt, encoding="utf-8-sig").read()
    if a.mode == "chat":
        cmd = [sys.executable, BRIDGE, "ask-chat", "--chat", a.chat, "--text", text, "--timeout", a.timeout]
    else:
        if not a.workdir:
            raise SystemExit("fresh mode needs --workdir (the folder the checker reads)")
        cmd = [sys.executable, BRIDGE, "ask-fresh", "--text", text, "--workdir", a.workdir, "--timeout", a.timeout]
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    with open(a.out, "w", encoding="utf-8") as f:
        f.write(r.stdout + ("\n[stderr]\n" + r.stderr[-1500:] if r.returncode else ""))
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    print(r.stdout[-3000:])
    return r.returncode


if __name__ == "__main__":
    raise SystemExit(main())
