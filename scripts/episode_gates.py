"""Block voice, render and upload until every SOP gate for the episode has its evidence and passed.

Why (DC-02, 2026-12-18): the SOPs lived in documents and were skipped from memory: the hook was never sound-tested
against the market, three rounds of script cuts took the episode to 5:26 when every market winner runs 8 minutes or
more, and v6 footage was patched with new pieces instead of a whole new build. The owner asked to stop forgetting the
SOPs. This makes them a hard stop: the episode keeps a gate record (GATES.json in its folder), every gate points to its
evidence file, and this check refuses to pass while anything is missing, failing or outside the market range.

Usage:
  python scripts/episode_gates.py EPISODE_DIR --before hook|voice|render|upload
  hook: voicing the hook alone for the hook sound gate (kich-ban stage 4 comes before the full script).
Exit 0 only when every gate needed before that step passes; otherwise it prints each missing or failing gate, with the
SOP it comes from, and exits 1. Never voice, render or upload on a non-zero exit.

GATES.json (in EPISODE_DIR; paths are relative to it or absolute):
  {"episode": "DC-02",
   "gate_a": {"title": "...", "thumbnail": "...", "evidence": "00A-GATE-A-DC-02.md"},
   "research": {"pack": "00-RESEARCH-PACK-DC-02.md"},
   "gate0": {"evidence": "00B-STORY-SPINE-DC-02.md", "channels": ["...", "...", "..."]},
   "gate1": {"verdicts": ["...", "...", "..."], "channels": ["...", "...", "..."], "pass": false},
   "gate2": {"script": "01-SCRIPT-DC-02.txt", "part_a": "...partA.json", "rounds": [{"verdicts": ["...", "..."]}], "pass": false},
   "gate3": {"radio_cut": "...wav", "evidence": "...", "pass": false},
   "shot_list": {"path": "...shots.json", "market_check": "..."},
   "render": {"mp4": "...mp4"},
   "audit": {"hygiene": "...json", "flash_check": "...", "pass": false},
   "gate4": {"verdicts": ["...", "..."], "channels": ["...", "..."], "pass": false},
   "captions": "10-CAPTIONS-DC-02.srt", "upload_pack": "09-UPLOAD-PACK-DC-02.md",
   "owner_yes": null}

SOP v2 (2026-12-18 audit, after DC-02's loops): "sop_version": 2 in GATES.json (or "v2_from": "render" for an episode
already past voice) adds checks that are COMPUTED from the files, not typed pass flags, and moves the cheap checks in
front of the costly step they protect:
  voice:  a voice sample (the hook plus 60 s of body) passed Gate 3 against the market or sits inside the owner's
          standing voice exception ("gate3_sample"); words per pause point >= 14 counted from the script; length at
          the sample's measured speed; the script's sha256 matches the one Gate 2 and the fact trace checked.
  render: the hook (0 to "hook_end_s", default 40) has no flat shot type; every label holds 1.5 s and no tween runs
          backwards (studio/scripts/check_label_holds.py); the mix listener ran on the master now on disk (sha256)
          and its length matches the shot list; a PREVIEW render of the hook and two body stretches, built from the
          current shot list (sha256), passed the in-motion side-by-side (Gate 4a, scores read from the verdicts) against
          2+ channels and the owner watched the hook; at least 3 GB free disk.
  upload: the render was built from the current shot list and master (sha256); software render, or a full-resolution
          GPU check on disk; length >= 8 min by ffprobe; Gate 4b scores read from the verdicts (hook, 2D and mixed
          moments, 2+ channels); music files licensed and the CC-BY credit in the upload pack; final thumbnails are not
          Gate A drafts. Owner exceptions ("exceptions": [{"row": ..., "max_gap": n, "reason": ..., "date": ...}]) are
          printed with every PASS.

SOP v3 (2026-12-19 recheck, after DC-02 scored about 3 of 5 on style): "sop_version": 3 adds every v2 check plus
yes-or-no rules taken from the skills (never a percentage turned into a gate; measured shares print as notes):
  voice:  the LOOK PILOT (the voiced hook plus a body passage, 45 to 90 s) passed the in-motion side-by-side against
          2+ channels, every row 4+ (from v4 never 'at least the reference's') ("look_pilot": {"mp4", "pairs" with moments "hook" and
          "body", "owner_hook_yes"}), before the body is voiced. With the owner's standing voice exception the
          words-per-pause count is a note, not a block (owner 2026-12-18: do not chase the AI voice's pauses).
  render: no text in the hook (labels, titles, headings from the shot list); at least one hero render ("hero": true on
          a clip) in the hook; 2 to 4 music cues in mix.music_plan; no shot change inside a spoken word
          (gate3.words, [[start, end, word], ...]); the preview can no longer be waived by owner_waiver.
  upload: Gate 4b was judged on this exact file (gate4.mp4_sha256 equals the render's sha256).
  notes:  share of the runtime with text on screen (references about 22%) and share of sentences over 25 words.

SOP v4 (2026-12-19, owner: lock in the Flodit PDF page 3 work order): "sop_version": 4 adds, before every stage
(hook included), the locked work order ("style_lock": path to the channel's LOCKED_WORK_ORDER file). Every box in its
stages 1 to 4 (study, style sheet, match test, the owner's yes on the match) must be ticked "- [x]". The story does not
start until the PDF match test is approved.
"""
from __future__ import annotations

import argparse
import io
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import wave

MIN_MINUTES = 8.0          # hard floor (owner, 2026-12-18): mid-roll ads start at 8; every market winner ran 8.1+
SPEECH_WPM = 175           # our narrator's measured rate, for the word-count length check
STAGES = ["hook", "voice", "render", "upload"]
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FLAT_TYPES = {"chart", "sections", "map", "instrumentCards", "dayYear", "scale", "scenarioImpact", "scenarioMigrate",
              "spinOrbit", "radarWobble", "black"}      # read as diagrams or cartoons in the market's eyes (DC-02 Gate 4)
SCORE_ROWS = ["Main style", "Picture quality", "Movement and pace", "Story and sound"]
MIN_FREE_GB = 3.0
WORDS_PER_PAUSE = 14.0
MUSIC_CUES = (2, 4)        # style sheet sound row and lam-video step 5
WORD_EDGE = 0.04           # a shot change this close to a word edge counts as in the pause
TEXT_SHARE_REF = 22        # MEASURED on Space Race and Astrum frames (SOP-RECHECK-2026-12-19): a note, never a gate
LONG_SENTENCE = 25         # kich-ban stage 5: sentences mostly 6 to 25 words


class Check:
    def __init__(self, root: str, gates: dict):
        self.root, self.g, self.fails, self.notes = root, gates, [], []

    def p(self, rel: str | None) -> str | None:
        if not rel:
            return None
        return rel if os.path.isabs(rel) else os.path.join(self.root, rel)

    def need_file(self, rel, what, sop):
        path = self.p(rel)
        if not path or not os.path.exists(path):
            self.fails.append(f"{what}: missing ({rel or 'not recorded'}) [{sop}]")
            return None
        return path

    def need_true(self, cond, what, sop):
        if not cond:
            self.fails.append(f"{what} [{sop}]")


def sha256(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def v2(g: dict, stage: str) -> bool:
    """SOP v2 checks apply from sop_version 2, or from the stage named in v2_from (episodes already under way)."""
    if g.get("sop_version", 1) >= 2:
        return True
    start = g.get("v2_from")
    return bool(start) and STAGES.index(stage) >= STAGES.index(start)


def v3(g: dict) -> bool:
    return g.get("sop_version", 1) >= 3


def v4(g: dict) -> bool:
    return g.get("sop_version", 1) >= 4


def check_style_lock(c: "Check"):
    """SOP v4: the Flodit PDF page 3 work order. Study, style sheet, match test and the owner's yes on the match
    come before the story. Every box in stages 1 to 4 of the locked work order file must be ticked ("- [x]")."""
    path = c.need_file(c.g.get("style_lock"), "Locked work order (Flodit PDF page 3)", "Flodit PDF section 2 work order")
    if not path:
        return
    stage, open_boxes = None, {}
    for line in io.open(path, encoding="utf-8"):
        m = re.match(r"##\s+Stage\s+(\d+)", line)
        if m:
            stage = int(m.group(1))
            continue
        if stage is not None and stage <= 4 and re.match(r"\s*- \[ \]", line):
            open_boxes[stage] = open_boxes.get(stage, 0) + 1
    for st in sorted(open_boxes):
        c.fails.append(f"Locked work order stage {st}: {open_boxes[st]} box(es) not ticked "
                       f"({os.path.basename(path)}) [Flodit PDF section 2 and 3]")


def resolve_t(v, s0: float, s1: float, cues: dict) -> float:
    """A shot-list time: a number, "@start", "@end", or a cue name with optional .start/.end and +/- seconds."""
    if isinstance(v, (int, float)):
        return float(v)
    m = re.match(r"^\s*([A-Za-z0-9_@]+)(?:\.(start|end))?\s*(?:([+-])\s*([\d.]+))?\s*$", str(v))
    n = m.group(1)
    b = s0 if n == "@start" else s1 if n == "@end" else (cues[n][1] if m.group(2) == "end" else cues[n][0])
    return b + ((float(m.group(4)) * (1 if m.group(3) == "+" else -1)) if m.group(3) else 0.0)


def text_intervals(doc: dict) -> list:
    """(start, end) of every big text item (labels, planet labels, titles, headings); credits do not count."""
    starts = shot_starts(doc)
    ends = starts[1:] + [float(doc.get("durationS", starts[-1] if starts else 0))]
    out = []

    def add(x, s0, s1):
        if not isinstance(x, dict) or not x.get("text"):
            return
        a = max(resolve_t(x.get("at", "@start"), s0, s1, doc["cues"]), s0)
        b = min(resolve_t(x["outAt"], s0, s1, doc["cues"]) if x.get("outAt") else s1, s1)
        if b > a:
            out.append((a, b))
    for s, s0, s1 in zip(doc.get("shots", []), starts, ends):
        for lab in s.get("labels", []) or []:
            add(lab, s0, s1)
        for pl in s.get("planets", []) or []:
            for lab in pl.get("labels", []) or []:
                add(lab, s0, s1)
        if isinstance(s.get("title"), dict):
            add(s["title"], s0, s1)
        h = s.get("heading")
        if isinstance(h, dict):
            add(h, s0, s1)
        elif isinstance(h, str):
            add({"text": h, "at": s.get("headingAt", "@start")}, s0, s1)
    return sorted(out)


def covered(iv: list) -> float:
    tot, cur = 0.0, None
    for a, b in iv:
        if cur and a <= cur[1]:
            cur[1] = max(cur[1], b)
        else:
            if cur:
                tot += cur[1] - cur[0]
            cur = [a, b]
    return tot + (cur[1] - cur[0] if cur else 0.0)


def cuts_on_words(doc: dict, words: list) -> list:
    """Shot changes (after the first shot) that fall inside a spoken word."""
    bad = []
    for t in shot_starts(doc)[1:]:
        for w in words:
            if w[0] + WORD_EDGE < t < w[1] - WORD_EDGE:
                bad.append((round(t, 2), w[2]))
                break
    return bad


def read_scores(verdict: str, key: str) -> dict | None:
    """{row: (ours, reference)} from a side-by-side verdict and its KEY file; None if the rows cannot be read."""
    order = json.load(open(key, encoding="utf-8"))["order"]
    ours = "A" if order.get("A") == "ours" else "B"
    txt = open(verdict, encoding="utf-8", errors="replace").read()
    out = {}
    for row in SCORE_ROWS:
        # a table row starts with "|"; prose such as "1. **Picture quality, ...** | `A 0:03`" can carry a "|" too (2026-12-18)
        lines = txt.splitlines()
        line = next((ln for ln in lines if ln.strip().startswith("|") and row.lower() in ln.lower()), None)             or next((ln for ln in lines if row.lower() in ln.lower() and "|" in ln), None)
        if not line:
            return None
        nums = re.findall(r"(?<![\d/])([1-5])(?:\s*/\s*5)?(?![\d])", line.split(row, 1)[-1] if row in line else line)
        if len(nums) < 2:
            return None
        a, b = int(nums[0]), int(nums[1])
        out[row] = (a, b) if ours == "A" else (b, a)
    return out


def check_pairs(c: "Check", pairs: list, what: str, sop: str, moments_needed: set):
    """Every pair readable; each row ours >= 4 (before v4 also: or >= the reference), unless an owner exception allows the gap."""
    exc = {e["row"]: e for e in c.g.get("exceptions", []) if "row" in e}
    chans, moments = set(), set()
    for pr in pairs:
        v, k = c.p(pr.get("verdict")), c.p(pr.get("key"))
        if not (v and k and os.path.exists(v) and os.path.exists(k)):
            c.fails.append(f"{what}: verdict or key missing for {pr.get('channel')} {pr.get('moment')} [{sop}]")
            continue
        sc = read_scores(v, k)
        if sc is None:
            c.fails.append(f"{what}: could not read the four score rows in {os.path.basename(os.path.dirname(v))} [{sop}]")
            continue
        chans.add(pr.get("channel")); moments.add(pr.get("moment"))
        for row, (ours, ref) in sc.items():
            if ours >= 4 or (not v4(c.g) and ours >= ref):  # v4: PDF section 15 check 4, below 4 never passes
                continue
            e = exc.get(row)
            if e and ref - ours <= e.get("max_gap", 0):
                continue
            c.fails.append(f"{what}: {pr.get('moment')} vs {pr.get('channel')}: {row} {ours} against {ref} [{sop}]")
    c.need_true(len(chans) >= 2, f"{what}: fewer than 2 channels", sop)
    missing = moments_needed - moments
    c.need_true(not missing, f"{what}: moments not covered: {sorted(missing)}", sop)


def shot_starts(doc: dict) -> list:
    tr = re.compile(r"^\s*([A-Za-z_][A-Za-z0-9_]*)(?:\.(start|end))?\s*(?:([+-])\s*([\d.]+))?\s*$")
    out = []
    for s in doc.get("shots", []):
        v = s.get("start")
        if isinstance(v, (int, float)):
            out.append(float(v)); continue
        m = tr.match(str(v)); cue = doc["cues"][m.group(1)]
        b = cue[1] if m.group(2) == "end" else cue[0]
        out.append(b + ((float(m.group(4)) * (1 if m.group(3) == "+" else -1)) if m.group(3) else 0.0))
    return out


def wav_seconds(path: str) -> float | None:
    try:
        with wave.open(path, "rb") as w:
            return w.getnframes() / float(w.getframerate())
    except Exception:
        return ffprobe_seconds(path)      # 24-bit masters are WAVE_FORMAT_EXTENSIBLE, which the wave module refuses


def ffprobe_seconds(path: str) -> float | None:
    fp = shutil.which("ffprobe") or os.path.join(os.environ.get("LOCALAPPDATA", ""), "Microsoft", "WinGet", "Packages",
         "Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe", "ffmpeg-8.1.1-full_build", "bin", "ffprobe.exe")
    try:
        return float(subprocess.check_output([fp, "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path]).strip())
    except Exception:
        return None


def check_hook(c: Check):
    """Before voicing the hook alone (kich-ban stage 4): packaging, research and the market card exist."""
    g = c.g
    a = g.get("gate_a", {})
    c.need_true(a.get("title") and a.get("thumbnail"), "Gate A: title and thumbnail not chosen", "kich-ban stage 1")
    c.need_file(g.get("research", {}).get("pack"), "Research pack", "kich-ban stage 2")
    g0 = g.get("gate0", {})
    c.need_file(g0.get("evidence"), "Gate 0 rhythm card", "MARKET-GATES gate 0")
    c.need_true(len(set(g0.get("channels", []))) >= 3, "Gate 0: rhythm card from fewer than 3 channels", "MARKET-GATES gate 0")


def check_voice(c: Check):
    g = c.g
    a = g.get("gate_a", {})
    c.need_true(a.get("title") and a.get("thumbnail"), "Gate A: title and thumbnail not chosen",
                "kich-ban stage 1; skill-topic-hunter")
    c.need_file(a.get("evidence"), "Gate A evidence", "kich-ban stage 1")
    c.need_file(g.get("research", {}).get("pack"), "Research pack", "kich-ban stage 2; skill-researcher")
    g0 = g.get("gate0", {})
    c.need_file(g0.get("evidence"), "Gate 0 rhythm card", "MARKET-GATES gate 0")
    c.need_true(len(set(g0.get("channels", []))) >= 3, "Gate 0: rhythm card from fewer than 3 channels", "MARKET-GATES gate 0")
    g1 = g.get("gate1", {})
    for v in g1.get("verdicts", []):
        c.need_file(v, "Gate 1 hook sound verdict", "MARKET-GATES gate 1; kich-ban stage 4")
    c.need_true(len(set(g1.get("channels", []))) >= 3, "Gate 1: hook sound not compared against 3 channels",
                "MARKET-GATES gate 1")
    c.need_true(g1.get("pass") is True, "Gate 1: hook sound gate not passed", "MARKET-GATES gate 1")
    g2 = g.get("gate2", {})
    script = c.need_file(g2.get("script"), "Script", "kich-ban stage 5")
    if script:
        words = len(open(script, encoding="utf-8").read().split())
        minutes = words / SPEECH_WPM
        c.need_true(minutes >= MIN_MINUTES,
                    f"Length: the script is {words} words, about {minutes:.1f} min at {SPEECH_WPM} wpm, under the "
                    f"{MIN_MINUTES:.0f}-minute floor (add a researched chapter, never pad)", "kich-ban stage 5 HARD RULE")
    pa = c.need_file(g2.get("part_a"), "Gate 2 Part A (measured against the market)", "MARKET-GATES gate 2 Part A")
    if pa:
        summ = json.load(open(pa, encoding="utf-8")).get("summary", {})
        c.need_true("minutes" in summ, "Gate 2 Part A has no length row (re-run measure_script_patterns.py)",
                    "MARKET-GATES gate 2 Part A")
        for k, v in summ.items():
            if isinstance(v, dict) and "min" in v and "max" in v and isinstance(v.get("ours"), (int, float)):
                c.need_true(v["min"] <= v["ours"] <= v["max"],
                            f"Gate 2 Part A: {k} = {v['ours']} outside the market range {v['min']} to {v['max']}",
                            "MARKET-GATES gate 2 Part A")
        if "minutes" in summ and isinstance(summ["minutes"].get("ours"), (int, float)):
            c.need_true(summ["minutes"]["ours"] >= MIN_MINUTES, f"Length {summ['minutes']['ours']} min under the floor",
                        "kich-ban stage 5 HARD RULE")
    rounds = g2.get("rounds", [])
    c.need_true(len(rounds) >= 1, "Gate 2 Part B: no checker round recorded", "MARKET-GATES gate 2 Part B")
    for r in rounds:
        c.need_true(len(r.get("verdicts", [])) >= 2, "Gate 2 Part B: a round with fewer than 2 checkers",
                    "MARKET-GATES gate 2 Part B")
        for v in r.get("verdicts", []):
            c.need_file(v, "Gate 2 Part B verdict", "MARKET-GATES gate 2 Part B")
    c.need_true(g2.get("pass") is True, "Gate 2 not passed (Part A in range and no problem both checkers named left)",
                "MARKET-GATES gate 2")
    st5 = g.get("stage5", {})
    c.need_file(st5.get("humanizer_audit"), "Humanizer audit output (script_human_audit.py PASS)", "kich-ban stage 5 step 4")
    c.need_true(st5.get("humanizer_pass") is True, "Humanizer audit not passed", "kich-ban stage 5 step 4")
    c.need_file(st5.get("humour_pass"), "Humour pass note (jokes a minute in the style sheet band)", "kich-ban stage 5 step 6")
    ft = st5.get("fact_trace", [])
    c.need_true(len(ft) >= 2, "Fact trace: fewer than 2 fresh-checker rounds", "kich-ban stage 5 step 7")
    for v in ft:
        c.need_file(v, "Fact trace verdict", "kich-ban stage 5 step 7")
    c.need_true(st5.get("fact_trace_clean") is True, "Fact trace: the last round still found unsupported claims",
                "kich-ban stage 5 step 7")
    if v2(g, "voice") and script:
        txt = open(script, encoding="utf-8").read()
        words = len(txt.split())
        ends = len(re.findall(r"[.?!](\s|$)", txt)); commas = len(re.findall(r"[,;:]", txt))
        wpp = words / max(1.0, ends + 0.45 * commas)       # DC-02: about 93% of full stops and 44% of commas became pauses
        sample = g.get("gate3_sample", {})
        if v3(g) and sample.get("exception"):
            if wpp < WORDS_PER_PAUSE:
                c.notes.append(f"{wpp:.1f} words per pause point (under {WORDS_PER_PAUSE:.0f}); covered by the owner's voice exception")
        else:
            c.need_true(wpp >= WORDS_PER_PAUSE, f"Pacing from the script: {wpp:.1f} words per pause point, under {WORDS_PER_PAUSE:.0f} "
                        "(join linked sentences before voicing)", "MARKET-GATES gate 3; runbook lesson 44")
        sents = [x for x in re.split(r"(?<=[.?!])\s+", txt) if x.strip()]
        long_n = sum(1 for x in sents if len(x.split()) > LONG_SENTENCE)
        c.notes.append(f"{long_n} of {len(sents)} sentences over {LONG_SENTENCE} words (kich-ban stage 5: mostly 6 to 25)")
        c.need_file(sample.get("evidence"), "Gate 3 voice sample (hook plus 60 s of body) measured and ear-tested against 3 channels",
                    "MARKET-GATES gate 3 (v2: before the body is voiced)")
        c.need_true(sample.get("pass") is True or bool(sample.get("exception")),
                    "Gate 3 voice sample: outside the market and no owner exception recorded", "MARKET-GATES gate 3")
        wpm = sample.get("wpm")
        if isinstance(wpm, (int, float)) and wpm > 0:
            c.need_true(words / wpm >= MIN_MINUTES, f"Length at the sample's measured {wpm:.0f} wpm: {words / wpm:.1f} min, under the floor",
                        "kich-ban stage 5 HARD RULE")
        cur = sha256(script)
        c.need_true(g2.get("script_sha256") == cur, "Gate 2 was passed on a different script (sha256 changed since)", "MARKET-GATES gate 2")
        c.need_true(st5.get("fact_trace_sha256") == cur, "The fact trace checked a different script (sha256 changed since)",
                    "kich-ban stage 5 step 7")
    if v3(g):
        lp = g.get("look_pilot", {})
        c.need_file(lp.get("mp4"), "Look pilot (the voiced hook plus a body passage) before the body is voiced",
                    "MARKET-GATES gate 4a (v3: before voice, no waiver)")
        check_pairs(c, lp.get("pairs", []), "Look pilot side-by-side", "MARKET-GATES gate 4a (v3)", {"hook", "body"})
        c.need_true(bool(lp.get("owner_hook_yes")), "The owner has not watched the look pilot's hook",
                    "lam-video step 5b; recreate-animation-style step 6")


def check_render(c: Check):
    g = c.g
    g3 = g.get("gate3", {})
    c.need_file(g3.get("radio_cut"), "Radio cut (the whole narration, one consistent pass)", "kich-ban stage 6")
    c.need_file(g3.get("evidence"), "Gate 3 voice pacing evidence", "MARKET-GATES gate 3")
    c.need_true(g3.get("pass") is True, "Gate 3: voice pacing not inside the market range", "MARKET-GATES gate 3")
    sl = g.get("shot_list", {})
    path = c.need_file(sl.get("path"), "Shot list for the whole episode", "lam-video stage shot list")
    if path:
        dur = json.load(open(path, encoding="utf-8")).get("durationS", 0)
        c.need_true(dur >= MIN_MINUTES * 60, f"Shot list is {dur / 60:.1f} min, under the floor", "kich-ban stage 5 HARD RULE")
    c.need_file(sl.get("market_check"), "Market check on the shot plan", "lam-video market check on the plan")
    c.need_file(g.get("line_plan"), "Line plan 03-HINH (Line, Key word, What we see, Action, Camera, Sound)", "kich-ban deliverable 5")
    c.need_file(g3.get("ear_check"), "Ear check of flagged spots and names in the takes", "kich-ban stage 6 step 4")
    c.need_file(sl.get("stills_check"), "Stills against the reference (checker verdict)", "lam-video step 4")
    c.need_file(sl.get("motion_check"), "Motion check (start, middle, end frame of every shot)", "lam-video step 3")
    c.need_true(sl.get("budget_ok") is True, "Plan budget: under 3 min of real footage or no hero shots for hook and payoffs",
                "lam-video step 2")
    man = c.p(g.get("license_manifest", "../../06-LICENSE-MANIFEST.json"))
    if path and man and os.path.exists(man):
        mtxt = open(man, encoding="utf-8").read()
        shots = json.load(open(path, encoding="utf-8")).get("shots", [])
        srcs = set()
        for s in shots:
            for k in ("src", "map", "texture"):
                if isinstance(s.get(k), str):
                    srcs.add(s[k])
            for pl in s.get("planets", []) + s.get("bodies", []):
                for k in ("map", "texture"):
                    if isinstance(pl.get(k), str):
                        srcs.add(pl[k])
        for src in sorted(srcs):
            c.need_true(os.path.basename(src) in mtxt, f"Licence: {os.path.basename(src)} is not in 06-LICENSE-MANIFEST.json",
                        "kich-ban stage 2 step 2; lam-video archival")
    else:
        c.need_true(False, "Licence manifest not found", "kich-ban stage 2 step 2")
    if not v2(g, "render") or not path:
        return
    doc = json.load(open(path, encoding="utf-8"))
    starts = shot_starts(doc)
    hook_end = float(g.get("hook_end_s", 40.0))
    flat = [s["id"].split(" [")[0][:40] for s, st in zip(doc["shots"], starts) if st < hook_end and s.get("type") in FLAT_TYPES]
    c.need_true(not flat, f"Hook (0 to {hook_end:.0f} s) uses flat or cartoon shot types: {flat}", "lam-video tier A hook (v2)")
    chk = os.path.join(REPO, "studio", "scripts", "check_label_holds.py")
    r = subprocess.run([sys.executable, chk, path], capture_output=True, text=True)
    c.need_true(r.returncode == 0, "Label holds or tween timings fail (studio/scripts/check_label_holds.py)", "runbook lessons 49 and 50")
    mx = g.get("mix", {})
    master = c.need_file(mx.get("master"), "Mastered mix", "lam-video step 5")
    c.need_file(g.get("mix_listener"), "Fresh listener on the mix (before the render, v2)", "lam-video step 5")
    if master:
        c.need_true(mx.get("listener_master_sha256") == sha256(master), "The mix listener heard a different master than the one on disk",
                    "lam-video step 5 (v2)")
        secs = wav_seconds(master)
        c.need_true(secs is not None and abs(secs - doc.get("durationS", 0)) < 0.1,
                    f"Master length {secs} s does not match the shot list {doc.get('durationS')} s", "lam-video step 6 (v2)")
    if v3(g):
        iv = text_intervals(doc)
        hook_txt = [(round(a, 1), round(b, 1)) for a, b in iv if a < hook_end]
        c.need_true(not hook_txt, f"Text on screen in the hook (0 to {hook_end:.0f} s): {hook_txt[:6]}", "style sheet text row (v3)")
        hero = [s for s, st in zip(doc["shots"], starts) if st < hook_end and s.get("hero") and s.get("type") == "clip"]
        c.need_true(bool(hero), "No hero render (a clip marked \"hero\": true) in the hook", "lam-video tier A (v3)")
        dur = float(doc.get("durationS", 0)) or 1.0
        c.notes.append(f"text on screen {100 * covered(iv) / dur:.0f}% of the runtime (references about {TEXT_SHARE_REF}%)")
        mp = c.p(mx.get("music_plan"))
        if mp and os.path.exists(mp):
            n = len(json.load(open(mp, encoding="utf-8")).get("cues", []))
            c.need_true(MUSIC_CUES[0] <= n <= MUSIC_CUES[1], f"{n} music cues, outside {MUSIC_CUES[0]} to {MUSIC_CUES[1]}",
                        "lam-video step 5 (v3)")
        else:
            c.need_true(False, "Music plan not recorded (mix.music_plan)", "lam-video step 5 (v3)")
        wp = c.need_file(g3.get("words"), "Word timings of the radio cut (gate3.words)", "kich-ban stage 6 step 3")
        if wp:
            bad = cuts_on_words(doc, json.load(open(wp, encoding="utf-8")))
            c.need_true(not bad, f"{len(bad)} shot changes inside a spoken word, first: {bad[:4]}", "lam-video step 3 (v3)")
    pv = g.get("preview", {})
    if pv.get("owner_waiver") and v3(g):
        c.need_true(False, "Preview waiver is not accepted from SOP v3: the look pilot must pass", "SOP-RECHECK-2026-12-19 change 1")
    elif pv.get("owner_waiver"):
        # the owner may choose to render without a passing look pilot (DC-02, 2026-12-19); it prints with every PASS
        # and the upload gate's Gate 4b side-by-side on the full render still applies
        c.need_file(pv.get("mp4"), "Preview render (at least one round) before the full render", "MARKET-GATES gate 4a (v2)")
    else:
        c.need_file(pv.get("mp4"), "Preview render (the hook plus two body stretches) before the full render", "MARKET-GATES gate 4a (v2)")
        c.need_true(pv.get("shot_list_sha256") == sha256(path), "The preview was rendered from a different shot list", "MARKET-GATES gate 4a (v2)")
        check_pairs(c, pv.get("pairs", []), "Gate 4a preview side-by-side", "MARKET-GATES gate 4a (v2)", {"hook", "2d", "mixed"})
        c.need_true(bool(pv.get("owner_hook_yes")), "The owner has not watched the preview hook", "kich-ban stage 4 (v2)")
    free = shutil.disk_usage(c.root).free / 1e9
    c.need_true(free >= MIN_FREE_GB, f"Free disk {free:.1f} GB, under {MIN_FREE_GB:.0f} GB for a render cycle", "runbook lesson 35 (v2)")


def check_upload(c: Check):
    g = c.g
    c.need_file(g.get("render", {}).get("mp4"), "Final render", "lam-video Colab render")
    au = g.get("audit", {})
    c.need_file(au.get("hygiene"), "Hygiene audit (audit_episode_hygiene.py)", "lam-video technical checks")
    c.need_file(au.get("flash_check"), "Flash-frame check (check_flash_frames.py)", "lam-video technical checks")
    c.need_true(au.get("pass") is True, "Technical checks not passed", "lam-video technical checks")
    g4 = g.get("gate4", {})
    for v in g4.get("verdicts", []):
        c.need_file(v, "Gate 4 side-by-side verdict", "MARKET-GATES gate 4")
    c.need_true(len(set(g4.get("channels", []))) >= 2, "Gate 4: side-by-side against fewer than 2 channels", "MARKET-GATES gate 4")
    c.need_true(g4.get("pass") is True, "Gate 4 not passed", "MARKET-GATES gate 4")
    for v in g.get("chunk_checkers", []):
        c.need_file(v, "Chunk checker verdict (about 100 s each)", "lam-video step 8")
    c.need_true(len(g.get("chunk_checkers", [])) >= 3, "Chunk checkers: the whole render not covered", "lam-video step 8")
    c.need_file(g.get("mix_listener"), "Fresh listener on the mix", "lam-video step 5")
    th = g.get("thumbnails", [])
    c.need_true(len(th) >= 3, "Three final thumbnails not recorded", "lam-video step 10")
    for f in th:
        c.need_file(f, "Final thumbnail", "lam-video step 10")
    c.need_file(g.get("captions"), "Captions from the exact script", "09 upload pack")
    c.need_file(g.get("upload_pack"), "Upload pack", "09 upload pack")
    c.need_true(bool(g.get("owner_yes")), "The owner's yes is not recorded (no upload without it)", "standing rule")
    if not v2(g, "upload"):
        return
    rd = g.get("render", {})
    mp4 = c.p(rd.get("mp4"))
    sl = c.p(g.get("shot_list", {}).get("path"))
    if sl and os.path.exists(sl):
        c.need_true(rd.get("shot_list_sha256") == sha256(sl), "The render was built from a different shot list", "whole builds (v2)")
    master = c.p(g.get("mix", {}).get("master"))
    if master and os.path.exists(master):
        c.need_true(rd.get("master_sha256") == sha256(master), "The render carries a different master than the one on disk", "whole builds (v2)")
    c.need_true(rd.get("gl") == "swangle" or bool(rd.get("gpu_fullres_check") and os.path.exists(c.p(rd["gpu_fullres_check"]))),
                "GPU render without a full-resolution globe check on disk", "runbook lesson 51 (v2)")
    if mp4 and os.path.exists(mp4):
        secs = ffprobe_seconds(mp4)
        c.need_true(secs is not None and secs >= MIN_MINUTES * 60, f"Render length {secs} s under the floor", "kich-ban HARD RULE")
    check_pairs(c, g.get("gate4", {}).get("pairs", []), "Gate 4b side-by-side", "MARKET-GATES gate 4 (v2)", {"hook", "2d", "mixed"})
    if v3(g) and mp4 and os.path.exists(mp4):
        c.need_true(g.get("gate4", {}).get("mp4_sha256") == sha256(mp4), "Gate 4b was judged on a different file than the final render",
                    "SOP-RECHECK-2026-12-19 change 3 (v3)")
    mp = c.p(g.get("mix", {}).get("music_plan"))
    if mp and os.path.exists(mp):
        lic = " ".join(open(f, encoding="utf-8", errors="replace").read() for f in
                       [c.p(g.get("license_manifest", "../../06-LICENSE-MANIFEST.json")), c.p(g.get("music_licenses", ""))]
                       if f and os.path.exists(f))
        files = [os.path.basename(cue["file"]) for cue in json.load(open(mp, encoding="utf-8")).get("cues", [])]
        for f in sorted(set(files)):
            c.need_true(f in lic, f"Music licence: {f} not in the manifest or the music licence file", "lam-video music (v2)")
        pack = c.p(g.get("upload_pack"))
        if any(f.startswith("sb_") for f in files) and pack and os.path.exists(pack):
            c.need_true("released under CC-BY 4.0" in open(pack, encoding="utf-8").read(), "Scott Buckley CC-BY credit missing from the upload pack",
                        "style sheet music licence (v2)")
    else:
        c.need_true(False, "Music plan not recorded (mix.music_plan)", "lam-video music (v2)")
    for f in g.get("thumbnails", []):
        c.need_true("GATE_A" not in f.upper(), f"Thumbnail is a Gate A draft: {os.path.basename(f)}", "lam-video step 10 (v2)")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("episode_dir")
    ap.add_argument("--before", choices=STAGES, required=True)
    a = ap.parse_args()
    gp = os.path.join(a.episode_dir, "GATES.json")
    if not os.path.exists(gp):
        print(f"FAIL: no gate record at {gp}; create it from this script's docstring", file=sys.stderr)
        return 1
    c = Check(a.episode_dir, json.load(open(gp, encoding="utf-8")))
    if v4(c.g):
        check_style_lock(c)
    if a.before == "hook":
        check_hook(c)
    else:
        check_voice(c)
    if a.before in ("render", "upload"):
        check_render(c)
    if a.before == "upload":
        check_upload(c)
    for n in c.notes:
        print("  note:", n)
    if c.fails:
        print(f"BLOCKED before {a.before}: {len(c.fails)} gate(s) missing or failing")
        for f in c.fails:
            print("  -", f)
        return 1
    print(f"PASS: every gate before {a.before} has its evidence and passed")
    for e in c.g.get("exceptions", []):
        print(f"  owner exception ({e.get('date', '?')}): {e.get('row', e.get('gate', ''))}: {e.get('reason', '')}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
