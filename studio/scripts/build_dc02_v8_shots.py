"""DC-02 v8 (2026-12-18): the whole-episode shot list for the rebuilt script, re-timed to the v8 voice.

Why: the owner asked for a whole new build, not v6 footage patched. The v8 script reuses most v6 sentences in a new order
and adds new chapters. Every proven shot design in dc02_episode_v35.shots.json is re-timed here to the v8 voice by word
alignment: each cue in the v35 list names a word of the v6 voice; the v6 and v8 word lists are aligned (difflib on
normalised words), and each cue moves to its word's time in v8. A shot whose start word is not in v8 is dropped; shots of
reordered chapters move with their words. The new chapters' shots (NEW_SHOTS, new shot types) are cued to v8 phrases.
The result renders as one whole episode (DC-Episode), never spliced with old renders.

Run (from studio/): python scripts/build_dc02_v8_shots.py --v8-words <v8 words on the mix clock> --duration <s>
  [--report]   prints every dropped shot and every cue that did not map.
Writes props/dc02_episode_v8.shots.json.
"""
import argparse
import copy
import difflib
import json
import re

V35 = "props/dc02_episode_v35.shots.json"
V6_WORDS = "props/dc02_episode_v5_words_mix.json"   # the v6 voice on its mix clock (lead 3.0 s)
OUT = "props/dc02_episode_v8.shots.json"
norm = lambda w: re.sub(r"[^a-z0-9]", "", w.lower())


def align(w6, w8, k=4):
    """v6 word index -> v8 word index, order-free (v8 reorders whole chapters, so an in-order diff misses them): every
    run of k words that occurs exactly once in v8 anchors a match, which then extends word by word in both directions."""
    a, b = [norm(x[2]) for x in w6], [norm(x[2]) for x in w8]
    pos = {}
    for j in range(len(b) - k + 1):
        pos.setdefault(tuple(b[j:j + k]), []).append(j)
    m = {}
    i = 0
    while i < len(a) - k + 1:
        js = pos.get(tuple(a[i:i + k]), [])
        if len(js) == 1 and i not in m:
            j = js[0]
            s, u = i, j
            while s > 0 and u > 0 and (s - 1) not in m and a[s - 1] == b[u - 1]:
                s, u = s - 1, u - 1
            while s < len(a) and u < len(b) and a[s] == b[u]:
                m.setdefault(s, u)
                s, u = s + 1, u + 1
            i = s
        else:
            i += 1
    return m


def cue_word_index(cue, w6):
    """The v6 word a cue [start, end] was made from (its start equals the word's start)."""
    s = cue[0]
    best = min(range(len(w6)), key=lambda i: abs(w6[i][0] - s))
    return best if abs(w6[best][0] - s) < 0.02 else None


def phrase_at(w8, phrase, after=0.0):
    """[start, end] of a phrase in the v8 words, first occurrence after a time."""
    toks = [norm(t) for t in phrase.split()]
    W = [norm(x[2]) for x in w8]
    for i in range(len(W) - len(toks) + 1):
        if W[i:i + len(toks)] == toks and w8[i][0] >= after:
            return [w8[i][0], w8[i + len(toks) - 1][1]]
    raise SystemExit(f"phrase not in the v8 voice: '{phrase}'")


START_RE = re.compile(r"^\s*([A-Za-z_][A-Za-z0-9_]*)")


def build(w8, duration, new_shots, report=False):
    v35 = json.load(open(V35, encoding="utf-8"))
    w6 = json.load(open(V6_WORDS, encoding="utf-8"))
    m = align(w6, w8)
    def place(i, reach=8):
        """v8 start time for v6 word i: its own match, else the nearest matched neighbour within `reach` words, keeping
        the v6 gap (a cue on a cut word like 'Now,' lands just before the next word that survived)."""
        if i in m:
            return w8[m[i]][0]
        for d in range(1, reach + 1):
            for k in (i + d, i - d):
                if 0 <= k < len(w6) and k in m:
                    return w8[m[k]][0] - (w6[k][0] - w6[i][0])
        return None
    cues8, lost, w6_of = {}, [], {}
    for name, cue in v35["cues"].items():
        i = cue_word_index(cue, w6)
        w6_of[name] = cue
        x = place(i) if i is not None else None
        if x is None:
            lost.append(name)
            continue
        cues8[name] = [round(x, 3), round(x + (cue[1] - cue[0]), 3)]
    REF_RE = re.compile(r'"([A-Za-z_][A-Za-z0-9_]*)(?:\.(?:start|end))?(?:\s*[+-]\s*[0-9.]+)?"')
    shots, dropped = [], []
    for s in v35["shots"]:
        st = s["start"]
        nm = START_RE.match(st).group(1) if isinstance(st, str) else None
        if nm is None or nm not in cues8:
            dropped.append(s["id"])
            continue
        s2 = copy.deepcopy(s)
        # a cue inside the shot that did not survive: keep its v6 offset from the shot's start cue
        for ref in set(REF_RE.findall(json.dumps(s2))):
            if ref in v35["cues"] and ref not in cues8:
                cues8[ref] = [round(cues8[nm][0] + (w6_of[ref][0] - w6_of[nm][0]), 3),
                              round(cues8[nm][0] + (w6_of[ref][1] - w6_of[nm][0]), 3)]
        shots.append(s2)
    # the new chapters: each new shot names its start phrase and any cue phrases it needs
    for ns in new_shots:
        spec = copy.deepcopy(ns["spec"])
        after = ns.get("after", 0.0)
        for cname, phrase in ns.get("cues", {}).items():
            cues8[cname] = [round(x, 3) for x in phrase_at(w8, phrase, after)]
        sp = phrase_at(w8, ns["start_phrase"], after)
        cues8[f"new_{ns['key']}"] = [round(x, 3) for x in sp]
        spec["start"] = f"new_{ns['key']}-{ns.get('lead', 0.3)}"
        spec["id"] = spec.get("id") or ns["key"]
        shots.append(spec)
    # order by resolved start time
    def t0(s):
        st = s["start"]
        mm = re.match(r"^\s*([A-Za-z_][A-Za-z0-9_]*)(?:\s*([+-])\s*([\d.]+))?", st)
        base = cues8[mm.group(1)][0]
        return base + ((float(mm.group(3)) * (1 if mm.group(2) == "+" else -1)) if mm.group(2) else 0)
    shots.sort(key=t0)
    if report:
        print(f"cues mapped {len(cues8)}; lost {len(lost)}; shots kept {len(shots) - len(new_shots)}, dropped {len(dropped)}, new {len(new_shots)}")
        for d in dropped:
            print("  dropped:", d[:90])
    doc = {"_about": "DC-02 picture v8 (2026-12-18), composition DC-Episode: the whole rebuilt episode on the v8 voice. "
                     "Built by studio/scripts/build_dc02_v8_shots.py (v35 shot designs re-timed by word alignment, plus the "
                     "new chapters' shots).",
           "_colab_assets": v35.get("_colab_assets"), "_colab_assets_why": v35.get("_colab_assets_why"),
           "_kinds": v35.get("_kinds"), "textHandoff": True, "durationS": duration, "cues": cues8, "shots": shots}
    return doc, lost, dropped


# ---------------------------------------------------------------------------------------------------------------
# Plan mode (2026-12-18, the line plan 03-HINH-DC-02.md made runnable): the automatic re-timing above put reused
# shots on the wrong lines once chapters moved (the "unusually dark" map landed on the potassium line). Plan mode
# picks every shot on purpose, line by line: props/dc02_v8_plan.json lists, in script order, the phrase each shot
# starts on and either a v35 design to reuse ("use": its id's first word, with "set" to replace top-level keys,
# "strip" to drop keys such as stale labels, and "cues" to pin a cue to a v8 phrase) or a new "spec".
# Cue words inside a reused design are found again in the v8 words near the shot; a cue whose words were cut keeps
# its v6 offset from the shot's start, inside the shot. Every cue name gets the entry's number, so a design used
# twice never shares a cue.
# ---------------------------------------------------------------------------------------------------------------
TIME_RE = re.compile(r"^\s*(@start|@end|[A-Za-z_][A-Za-z0-9_]*)(?:\.(start|end))?\s*(?:([+-])\s*(\d+(?:\.\d*)?|\.\d+))?\s*$")


def script_timed(script_txt, heard):
    """The script's own words with the times Whisper heard them at (digits like '85' cover 'eighty-five')."""
    S = script_txt.split()
    a, b = [norm(x) for x in S], [norm(x[2]) for x in heard]
    sm = difflib.SequenceMatcher(a=a, b=b, autojunk=False)
    t = [None] * len(S)
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "equal":
            for k in range(i2 - i1):
                t[i1 + k] = (heard[j1 + k][0], heard[j1 + k][1])
        elif tag == "replace" and i2 > i1:
            s0, s1, n = heard[j1][0], heard[j2 - 1][1], i2 - i1
            for k in range(n):
                t[i1 + k] = (s0 + (s1 - s0) * k / n, s0 + (s1 - s0) * (k + 1) / n)
    for i in range(len(S)):
        if t[i] is None:
            prev = next((t[k] for k in range(i - 1, -1, -1) if t[k]), (0.0, 0.0))
            t[i] = (prev[1], prev[1])
    return [[round(x[0], 3), round(x[1], 3), w] for x, w in zip(t, S)]


NOT_TIME = {"icon", "look", "kind", "type", "mode", "src", "map", "text", "title", "line", "name", "sub", "ease", "grade",
            "theme", "fit", "section", "anchor", "filter", "credit", "note", "heading", "subheading", "source", "valueText",
            "axisLabel", "unit", "planetText", "earthSrc", "background", "id", "glow", "color", "solidText", "measuredText",
            "exaggerated", "look", "layout", "tint", "value"}


def _walk(o, fn, key=None):
    """Apply fn to every string that sits in a time field (never to names, icons, texts or file paths)."""
    if isinstance(o, dict):
        return {k: _walk(v, fn, k) for k, v in o.items()}
    if isinstance(o, list):
        return [_walk(v, fn, key) for v in o]
    return fn(o) if isinstance(o, str) and key not in NOT_TIME else o


def _strip(o, keys):
    if isinstance(o, dict):
        return {k: _strip(v, keys) for k, v in o.items() if k not in keys}
    if isinstance(o, list):
        return [_strip(v, keys) for v in o]
    return o


def build_from_plan(plan, W, duration, report=False):
    """W: script words on the mix clock. Returns the DC-Episode document."""
    v35 = json.load(open(V35, encoding="utf-8"))
    w6 = json.load(open(V6_WORDS, encoding="utf-8"))
    by_id = {s["id"].split()[0]: s for s in v35["shots"]}
    nW = [norm(x[2]) for x in W]

    def find(phrase, lo, hi=None):
        toks = [norm(x) for x in phrase.split() if norm(x)]
        for i in range(len(nW) - len(toks) + 1):
            if W[i][0] >= lo and (hi is None or W[i][0] <= hi) and nW[i:i + len(toks)] == toks:
                return [W[i][0], W[i + len(toks) - 1][1]]
        return None

    after = 0.0
    for k, e in enumerate(plan):
        if e.get("start0"):
            e["_ph"] = [0.0, 0.0]
        elif "at_end" in e:
            e["_ph"] = [W[-1][1] + e["at_end"]] * 2
        else:
            ph = find(e["at"], after)
            if ph is None:
                raise SystemExit(f"plan entry {k}: phrase not found after {after:.1f}s: '{e['at']}'")
            e["_ph"] = ph
        after = e["_ph"][0] + 0.01
    cues8, shots, notes = {}, [], []
    for k, e in enumerate(plan):
        t0 = e["_ph"][0]
        nxt = plan[k + 1]["_ph"][0] if k + 1 < len(plan) else duration
        pins = e.get("cues", {})
        if "use" in e:
            base = copy.deepcopy(by_id[e["use"]])
            m0 = START_RE.match(base["start"])
            mm = TIME_RE.match(base["start"])
            v35lead = (float(mm.group(4)) * (1 if mm.group(3) == "-" else -1)) if mm.group(3) else 0.0
            start6 = v35["cues"][m0.group(1)][0] if m0.group(1) in v35["cues"] else None
            for kk, vv in e.get("set", {}).items():
                base[kk] = copy.deepcopy(vv)
            if e.get("strip"):
                base = _strip(base, set(e["strip"]))
            if e.get("add_labels"):
                base["labels"] = list(base.get("labels", [])) + copy.deepcopy(e["add_labels"])
            if e.get("field_reach"):  # fit a reused field shot's outer loops inside the frame
                for pl in base.get("planets", []):
                    if pl.get("field"):
                        pl["field"]["reach"] = e["field_reach"]
            base["id"] = f"{base['id'].split(' (')[0]} [v8 #{k}]"
        else:
            base = copy.deepcopy(e["spec"])
            v35lead, start6 = 0.3, None
            base["id"] = base.get("id") or f"new #{k}"
        lead = e.get("lead", v35lead)

        def ren(s):
            m = TIME_RE.match(s)
            if not m or m.group(1) in ("@start", "@end"):
                return s
            name = m.group(1)
            if name not in pins and name not in v35["cues"]:
                return s
            new = f"{name}__{k}"
            if new not in cues8:
                if name in pins:
                    ph = find(pins[name], t0 - 1.0, nxt + 1.0) or find(pins[name], t0 - 1.0)
                    if ph is None:
                        raise SystemExit(f"plan entry {k}: cue '{name}' phrase not found: '{pins[name]}'")
                    cues8[new] = [round(ph[0], 3), round(ph[1], 3)]
                else:
                    c6 = v35["cues"][name]
                    i = cue_word_index(c6, w6)
                    ph = None
                    if i is not None:
                        for n in (3, 2, 1):
                            toks = " ".join(x[2] for x in w6[i:i + n])
                            if n == 1 and len(norm(toks)) <= 3:
                                break
                            ph = find(toks, t0 - 0.5, nxt + 0.5)
                            if ph:
                                break
                    if ph is None:
                        off = (c6[0] - start6) if start6 is not None else 0.0
                        x = min(max(t0, t0 + off), max(t0, nxt - 0.3))
                        ph = [x, x + (c6[1] - c6[0])]
                        notes.append(f"#{k} {e.get('use', 'new')}: cue {name} placed by offset at {x:.2f}s")
                    cues8[new] = [round(ph[0], 3), round(ph[1], 3)]
            out = new + (f".{m.group(2)}" if m.group(2) else "")
            if m.group(3):
                out += f"{m.group(3)}{m.group(4)}"
            return out

        start_val = base.get("start")
        base.pop("start", None)
        base = _walk(base, ren)
        sc = f"s{k:02d}"
        cues8[sc] = [round(e["_ph"][0], 3), round(e["_ph"][1], 3)]
        if e.get("start0"):
            base["start"] = 0
        else:
            base["start"] = f"{sc}-{lead:.2f}" if lead > 0 else (f"{sc}+{-lead:.2f}" if lead < 0 else sc)
        shots.append(base)
    # One world (2026-12-18 hook look pilot, Gate 4 "mixed styles"): the navy blueprint grid read as a second, flat
    # style between the 3D shots. Every diagram now sits in the same dark starfield as the globes.
    for s in shots:
        if s.get("type") == "chart" and s.get("theme") in ("blueprint", "dark", None):
            s["theme"] = "dark"
            s.setdefault("background", "#000")
        if s.get("type") in ("fieldLines", "sections", "scenarioMigrate") and (s.get("grid") or str(s.get("background", "")).startswith("radial-gradient")):
            s.pop("grid", None)
            s["background"] = "#000"
    # every shot must stay on screen long enough to read
    starts = []
    for s in shots:
        st = s["start"]
        if isinstance(st, (int, float)):
            starts.append(float(st)); continue
        m = TIME_RE.match(st)
        b = cues8[m.group(1)][0]
        starts.append(b + ((float(m.group(4)) * (1 if m.group(3) == "+" else -1)) if m.group(3) else 0))
    starts.append(duration)
    short = [(shots[i]["id"], round(starts[i + 1] - starts[i], 2)) for i in range(len(shots)) if starts[i + 1] - starts[i] < 1.5]
    order = [i for i in range(len(shots) - 1) if starts[i + 1] < starts[i]]
    if order:
        raise SystemExit(f"shots out of order at {[shots[i]['id'] for i in order]}")
    if report:
        for i, s in enumerate(shots):
            words = " ".join(x[2] for x in W if starts[i] <= x[0] < starts[i + 1])
            print(f"{starts[i]:7.2f} {starts[i + 1] - starts[i]:5.1f}s  {s['id'][:44]:44s} | {words[:90]}")
        for n in notes:
            print("  note:", n)
        print("SHORT (<1.5 s):", short)
    doc = {"_about": "DC-02 picture v8 (2026-12-18), composition DC-Episode: the whole rebuilt episode on the v8 voice. "
                     "Built by studio/scripts/build_dc02_v8_shots.py --plan (the line plan, props/dc02_v8_plan.json).",
           "_colab_assets": v35.get("_colab_assets"), "_colab_assets_why": v35.get("_colab_assets_why"),
           "_kinds": v35.get("_kinds"), "textHandoff": True, "durationS": round(duration, 3), "cues": cues8, "shots": shots}
    return doc, short


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--v8-words", required=True, help="Whisper words of the radio cut, on the voice clock")
    ap.add_argument("--duration", type=float, help="episode length (default: last word + lead + tail)")
    ap.add_argument("--plan", help="plan mode: props/dc02_v8_plan.json")
    ap.add_argument("--script", default="../niches/dizzy-cosmos/projects/DC-02-mercury-interior/02-VOICE-DC-02.txt")
    ap.add_argument("--lead", type=float, default=0.5, help="seconds of music before the first word")
    ap.add_argument("--tail", type=float, default=5.0)
    ap.add_argument("--new-shots", default="props/dc02_v8_new_shots.json")
    ap.add_argument("--report", action="store_true")
    a = ap.parse_args()
    heard = json.load(open(a.v8_words, encoding="utf-8"))
    if a.plan:
        W = script_timed(open(a.script, encoding="utf-8").read(), heard)
        W = [[x[0] + a.lead, x[1] + a.lead, x[2]] for x in W]
        dur = a.duration or round(W[-1][1] + a.tail, 3)
        doc, short = build_from_plan(json.load(open(a.plan, encoding="utf-8")), W, dur, a.report)
        json.dump(W, open("props/dc02_episode_v8_words_mix.json", "w", encoding="utf-8"))
    else:
        try:
            new = json.load(open(a.new_shots, encoding="utf-8"))
        except FileNotFoundError:
            new = []
        doc, lost, dropped = build(heard, a.duration, new, a.report)
    json.dump(doc, open(OUT, "w", encoding="utf-8"), indent=1)
    print(OUT, doc["durationS"], "s,", len(doc["shots"]), "shots")
