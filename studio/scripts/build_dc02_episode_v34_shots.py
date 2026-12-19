"""DC-02 picture v3.4: writes studio/props/dc02_episode_v34.shots.json from the finished v3.3 list
(studio/props/dc02_episode_v33.shots.json, built by build_dc02_episode_v33_shots.py, kept untouched). Shot starts, cues
and the soundtrack (dc02_mix/v6/full/DC02_master_v33.wav, effects plan dc02_episode_v33.sfx.json) are unchanged.

Why (2026-12-18): across two blind in-motion side-by-sides of v3.3 against The Space Race
(Videos/spacerace_study/dc02_sbs_v33/ and dc02_sbs_v33fx/), the most repeated defect was stillness: "Earth and Mercury sit
almost motionless for more than 6 seconds", "8 mostly frozen seconds on the chart", "a barely moving launch shot"
(movement 2 of 5 in the 2D stretch). Also named: the hook's "lone jarring hard cut" into the cut-open planet (a 0.31 s
dissolve reads as a cut) and "an artificial hazy halo on an airless horizon" at the end of the hook.
1. W1 Earth beside Mercury: the two drift toward each other (Earth 600 to 710 px, Mercury 1540 to 1450), Mercury turns
   faster, the push goes to 1.18; Earth r 400 and Mercury r 153.2 (still to scale) so the push never clips Earth.
2. W2 density chart: the push goes to 1.15 after "only Earth is denser" (centre near the top so the names stay in
   frame), the markers sway 8 px.
3. W4a night liftoff: the picture also drifts down 90 px, so the camera seems to follow the rocket up.
4. H5: the cut-open planet dissolves in over 0.6 s instead of 0.31.
5. Halo 0.3 on every globe (v3.3: 0.5), 0.15 on the close horizon of the T1 dive.

Run: python studio/scripts/build_dc02_episode_v34_shots.py   (no arguments; prints every change)
"""
from __future__ import annotations

import json
import os

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SRC = f"{REPO}/studio/props/dc02_episode_v33.shots.json"
OUT = f"{REPO}/studio/props/dc02_episode_v34.shots.json"

doc = json.load(open(SRC, encoding="utf-8"))
shots = doc["shots"]
done: list[str] = []


def shot(prefix: str) -> dict:
    hits = [s for s in shots if s.get("id", "").startswith(prefix)]
    if len(hits) != 1:
        raise SystemExit(f"expected one shot with id starting {prefix!r}, found {len(hits)}")
    return hits[0]


# 1. W1
w1 = shot("W1 ")
merc, earth = w1["planets"][0], w1["planets"][1]
assert earth.get("kind") == "image" and merc.get("kind", "globe") == "globe"
r_earth = 400
earth.update({"cx": {"from": 600, "to": 710, "ease": "inOutQuad"}, "cy": 540, "r": r_earth})
merc.update({"cx": {"from": 1540, "to": 1450, "ease": "inOutQuad"}, "cy": 600, "r": round(r_earth * 2440 / 6371, 1)})
merc["view"]["yaw"] = {"base": 40, "rate": 10}
w1["zoom"] = {"from": 1.0, "to": 1.18, "ease": "inOutQuad"}
done.append(f"W1 Earth and Mercury drift toward each other, Mercury turns 10 deg/s, push 1.18, Earth r {r_earth}")

# 2. W2
w2 = shot("W2 ")
w2["zoom"] = {"keys": [["@start", 1.0], ["only_earth", 1.05], ["@end", 1.15]], "ease": "inOutQuad"}
w2["zoomFocus"] = [600, 170]  # at 1.2 and y 200 the names sat on the source line
w2["float"] = 8
done.append("W2 push to 1.15 (centre 600,170), markers sway 8 px")

# 3. W4a
w4 = shot("W4a ")
w4["motion"]["dy"] = {"from": 0, "to": 90, "ease": "inQuad"}
done.append("W4a liftoff drifts down 90 px with the push (the camera follows the rocket up)")

# 4. H5
h5 = shot("H5 ")
h5["dissolveIn"] = 0.6
done.append("H5 dissolves in over 0.6 s")

# 5. halo
n = 0
for s in shots:
    views = [s["view"]] if s["type"] == "globe" and "view" in s else []
    if s["type"] == "orbits":
        views.append(s["planet"])
    if s["type"] == "fieldLines":
        views += [p["view"] for p in s.get("planets", []) if p.get("kind", "globe") == "globe" and "view" in p]
    for v in views:
        v["halo"] = 0.3
        n += 1
shot("T1 ")["view"]["halo"] = 0.15
done.append(f"halo 0.3 on {n} globe views, 0.15 on the T1 dive")

doc["_about"] = ("DC-02 picture v3.4 (2026-12-18), composition DC-Episode. Built by studio/scripts/build_dc02_episode_v34_shots.py from "
                 "dc02_episode_v33.shots.json (more motion on the held shots, a softer hook dissolve, less halo). Cues and timing as v3.3.")
json.dump(doc, open(OUT, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
for d in done:
    print("-", d)
print(len(shots), "shots ->", OUT)
