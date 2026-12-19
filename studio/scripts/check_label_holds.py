"""Shot-list checks before a render (exit 1 on any failure):
- every label stays on screen at least 1.5 s (style sheet text rule, PDF section 11);
- every tween runs forward: t0 before t1, and keyframe times in order. A backwards range makes Remotion's interpolate()
  throw on that frame and kills the whole render (DC-02 v8, 2026-12-18: a glare tween on a shortened shot, caught by the
  motion check's stills, would have crashed the Colab render at about 60%).
Usage (from studio/): python scripts/check_label_holds.py props/<ep>.shots.json"""
import json
import re
import sys

d = json.load(open(sys.argv[1], encoding="utf-8"))
TR = re.compile(r"^\s*([A-Za-z_][A-Za-z0-9_]*)(?:\.(start|end))?\s*(?:([+-])\s*([\d.]+))?\s*$")


def cue(v):
    m = TR.match(v); c = d["cues"][m.group(1)]; b = c[1] if m.group(2) == "end" else c[0]
    return b + ((float(m.group(4)) * (1 if m.group(3) == "+" else -1)) if m.group(3) else 0)


st = [float(s["start"]) if isinstance(s["start"], (int, float)) else cue(s["start"]) for s in d["shots"]] + [d["durationS"]]


def T(v, i):
    if isinstance(v, (int, float)):
        return float(v)
    m = re.match(r"^\s*@(start|end)\s*(?:([+-])\s*([\d.]+))?\s*$", v)
    if m:
        b = st[i] if m.group(1) == "start" else st[i + 1]
        return b + ((float(m.group(3)) * (1 if m.group(2) == "+" else -1)) if m.group(2) else 0)
    return cue(v)


bad = []


def walk(o, i):
    if isinstance(o, dict):
        if "text" in o and "at" in o:
            t0, t1 = T(o["at"], i), (T(o["outAt"], i) if "outAt" in o else st[i + 1])
            if t1 - t0 < 1.5:
                bad.append((i, d["shots"][i]["id"][:36], o["text"], round(t1 - t0, 2)))
        for v in o.values():
            walk(v, i)
    elif isinstance(o, list):
        for v in o:
            walk(v, i)


for i, s in enumerate(d["shots"]):
    walk(s, i)
print(f"{len(bad)} label(s) on screen under 1.5 s" + (":" if bad else ""))
for b in bad:
    print("  ", b)

back = []


def tweens(o, i, path=""):
    if isinstance(o, dict):
        if "t0" in o or "t1" in o:
            a = T(o.get("t0", "@start"), i)
            b = T(o.get("t1", "@end"), i)
            if not b > a:
                back.append((i, d["shots"][i]["id"][:36], path, round(a, 2), round(b, 2)))
        if "keys" in o and isinstance(o["keys"], list):
            ts = [T(k[0], i) for k in o["keys"]]
            if any(y <= x for x, y in zip(ts, ts[1:])):
                back.append((i, d["shots"][i]["id"][:36], path + ".keys", [round(x, 2) for x in ts]))
        for k, v in o.items():
            tweens(v, i, f"{path}.{k}")
    elif isinstance(o, list):
        for j, v in enumerate(o):
            tweens(v, i, f"{path}[{j}]")


for i, s in enumerate(d["shots"]):
    tweens(s, i)
print(f"{len(back)} tween(s) running backwards" + (":" if back else ""))
for b in back:
    print("  ", b)
sys.exit(1 if bad or back else 0)
