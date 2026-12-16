"""
Bridge so Claude Code can use Gemini (Antigravity) as a tool.

Two modes:

  ask-chat   Send a message into an existing Antigravity desktop chat (for example chat "I",
             which remembers the whole Dizzy Cosmos project) and wait for its reply.
             Needs the Antigravity desktop app open. Uses the app's own agent-to-agent channel
             (`language_server agentapi send-message`) and reads the reply from the chat's local
             store, read-only.

  ask-fresh  Ask a brand-new Gemini chat through the Antigravity CLI (`agy -p`). Use this for any
             judging or listening check: a fresh chat has no notes or history to bias it
             (Flodit PDF section 15 check 6, DOCUMENTARY-ADDENDUM A4).

    python scripts/gemini_bridge.py ask-chat  --chat b72e0a9d-13da-4d2e-bed7-fc2f70f5dad0 --text "..."
    python scripts/gemini_bridge.py ask-fresh --text "..." [--model gemini-4-neon-xhigh] [--workdir DIR]

Prints the reply text. Exit 1 on timeout or error. Never prints the app's session token.
"""
import argparse
import json
import os
import re
import sqlite3
import subprocess
import sys
import time
from pathlib import Path

AG = Path.home() / ".gemini" / "antigravity"
LS = Path(os.environ.get("LOCALAPPDATA", "")).parent / "Local" / "Programs" / "antigravity" / "resources" / "bin" / "language_server.exe"
if not LS.exists():
    LS = Path(r"C:\Users\Administrator\AppData\Local\Programs\antigravity\resources\bin\language_server.exe")
AGY = Path(os.environ.get("LOCALAPPDATA", r"C:\Users\Administrator\AppData\Local")) / "agy" / "bin" / "agy.exe"
STEP_USER_INPUT = 14   # observed: the user's typed message
STEP_MODEL_REPLY = 15  # observed: the model's reply text
SENDER_TAG = "[From Claude Code via the Antigravity bridge]"


def app_env() -> dict:
    """Address and session token of the running desktop app, from its newest hub file."""
    hubs = sorted((AG / "daemon").glob("hub_*.json"), key=lambda p: p.stat().st_mtime, reverse=True)
    if not hubs:
        sys.exit("Antigravity desktop app not found: open it first.")
    h = json.loads(hubs[0].read_text(encoding="utf-8"))
    env = dict(os.environ)
    env["ANTIGRAVITY_LS_ADDRESS"] = f"127.0.0.1:{h['httpPort']}"
    env["ANTIGRAVITY_CSRF_TOKEN"] = h["csrfToken"]
    return env


def agentapi(env: dict, *args: str) -> dict:
    res = subprocess.run([str(LS), "agentapi", *args], capture_output=True, text=True, env=env, encoding="utf-8")
    try:
        out = json.loads(res.stdout or res.stderr)
    except json.JSONDecodeError:
        sys.exit(f"agentapi gave no JSON (is the Antigravity app open?): {(res.stdout or res.stderr)[:300]}")
    if out.get("error"):
        sys.exit(f"agentapi error: {out['error']}")
    return out


def chat_db(chat: str) -> Path:
    p = AG / "conversations" / f"{chat}.db"
    if not p.exists():
        sys.exit(f"chat store not found: {p}")
    return p


def steps_after(db: Path, after_idx: int) -> list[tuple[int, int, bytes]]:
    con = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
    try:
        return [(i, t, bytes(b or b"")) for i, t, b in
                con.execute("select idx, step_type, step_payload from steps where idx > ? order by idx", (after_idx,))]
    finally:
        con.close()


def max_idx(db: Path) -> int:
    con = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
    try:
        return con.execute("select coalesce(max(idx), -1) from steps").fetchone()[0]
    finally:
        con.close()


def chat_idle(chat: str) -> bool:
    con = sqlite3.connect(f"file:{AG / 'conversation_summaries.db'}?mode=ro", uri=True)
    try:
        row = con.execute("select status from conversation_summaries where conversation_id = ?", (chat,)).fetchone()
        return bool(row) and "IDLE" in (row[0] or "")
    finally:
        con.close()


def reply_text(payload: bytes) -> str:
    """The reply is stored packed; its readable text is the longest natural-language run."""
    runs = re.findall(rb"[\x20-\x7e\xc2-\xf4\n][\x20-\x7e\x80-\xbf\xc2-\xf4\n]{9,}", payload)
    texts = [r.decode("utf-8", errors="replace") for r in runs]
    texts = [t for t in texts if re.search(r"[A-Za-z]{3,} [A-Za-z]{3,}", t)]
    return max(texts, key=len).rstrip('"Z2`').strip() if texts else ""


def ask_chat(chat: str, text: str, timeout: int) -> int:
    env = app_env()
    agentapi(env, "get-conversation-metadata", chat)  # proves the app is reachable before sending
    db = chat_db(chat)
    start = max_idx(db)
    agentapi(env, "send-message", "--title=Claude Code", chat, f"{SENDER_TAG} {text}")
    deadline = time.time() + timeout
    replies: list[str] = []
    seen_ours = False
    while time.time() < deadline:
        time.sleep(10)
        new = steps_after(db, start)
        replies = []
        for idx, typ, payload in new:
            if SENDER_TAG.encode() in payload:
                seen_ours = True
                continue
            if seen_ours and typ == STEP_USER_INPUT:
                break  # the user typed something; stop at our exchange
            if seen_ours and typ == STEP_MODEL_REPLY:
                t = reply_text(payload)
                if t and t not in replies:
                    replies.append(t)
        if seen_ours and replies and chat_idle(chat):
            print("\n\n".join(replies))
            return 0
    print("\n\n".join(replies) if replies else "", file=sys.stdout)
    print(f"TIMEOUT after {timeout}s (message delivered: {seen_ours}, replies so far: {len(replies)})", file=sys.stderr)
    return 1


def ask_fresh(text: str, model: str, workdir: str | None, timeout: int) -> int:
    if not AGY.exists():
        sys.exit(f"Antigravity CLI not found at {AGY}")
    cwd = workdir or os.getcwd()
    res = subprocess.run([str(AGY), "-p", text, "--model", model, "--output-format", "json",
                          "--print-timeout", f"{timeout}s"], capture_output=True, text=True, cwd=cwd, encoding="utf-8")
    line = next((ln for ln in reversed(res.stdout.splitlines()) if ln.strip().startswith("{")), "")
    try:
        out = json.loads(line)
    except json.JSONDecodeError:
        sys.exit(f"agy gave no JSON: {(res.stdout + res.stderr)[-500:]}")
    if out.get("status") != "SUCCESS":
        sys.exit(f"agy error: {out.get('error') or out.get('status')}")
    print(out.get("response", "").strip())
    return 0


def read_last(chat: str) -> int:
    """Print the replies after the most recent bridge message, without sending anything."""
    db = chat_db(chat)
    steps = steps_after(db, -1)
    last = max((i for i, (idx, typ, b) in enumerate(steps) if SENDER_TAG.encode() in b), default=None)
    if last is None:
        sys.exit("no bridge message found in this chat")
    replies: list[str] = []
    for idx, typ, payload in steps[last + 1:]:
        if typ == STEP_USER_INPUT:
            break
        if typ == STEP_MODEL_REPLY:
            t = reply_text(payload)
            if t and t not in replies:
                replies.append(t)
    print("\n\n".join(replies) if replies else "(no reply yet)")
    return 0 if replies else 1


def main() -> int:
    # Windows consoles and redirects default to cp1252; replies contain any Unicode.
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("ask-chat")
    c.add_argument("--chat", required=True)
    c.add_argument("--text", required=True)
    c.add_argument("--timeout", type=int, default=900)
    r = sub.add_parser("read-last", help="print the replies to the most recent bridge message, without sending")
    r.add_argument("--chat", required=True)
    f = sub.add_parser("ask-fresh")
    f.add_argument("--text", required=True)
    f.add_argument("--model", default="gemini-4-neon-xhigh")
    f.add_argument("--workdir", default=None)
    f.add_argument("--timeout", type=int, default=900)
    a = ap.parse_args()
    if a.cmd == "ask-chat":
        return ask_chat(a.chat, a.text, a.timeout)
    if a.cmd == "read-last":
        return read_last(a.chat)
    return ask_fresh(a.text, a.model, a.workdir, a.timeout)


if __name__ == "__main__":
    sys.exit(main())
