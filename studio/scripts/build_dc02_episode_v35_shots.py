"""DC-02 picture v3.5 (hook only): writes studio/props/dc02_episode_v35.shots.json from the finished v3.4 list
(studio/props/dc02_episode_v34.shots.json, built by build_dc02_episode_v34_shots.py, kept untouched). Shot starts, cues
and the soundtrack (dc02_mix/v6/full/DC02_master_v33.wav) are unchanged; only the first 44 s differ.

Why (2026-12-18): the blind side-by-side of final v4 (Videos/spacerace_study/dc02_sbs_v34/verdict_pair1_hook.txt) put the
hook at 3/3/3/3 against the reference's 4/4/4/5 while the body now scores above it. Named: "jarring hard cuts at 0:12, 0:23
and 0:30" (those are 0.6 to 0.9 s dissolves; the reference dissolves slowly) and "busy Milky Way backdrops". Not changed
here: the cutaway's look and the hero sunrise (engine and Blender work).
1. Dissolves into H2, H3 and H6 last 1.5 s, into H5 1.2 s (it lands on "mostly metal"); H4 stays 0.9 s so the Sun
   still touches the limb on the music drop, and T1 stays 1.0 s (a slow dissolve from the orbits globe into the close
   horizon showed two planets at once). H6's planet starts at H5's last size and place, so that dissolve is matched.
2. The Milky Way behind the hook's globes (H3, H5, T1) at opacity 0.08 (was 0.11 to 0.16).

Run: python studio/scripts/build_dc02_episode_v35_shots.py   (no arguments; prints every change)
"""
from __future__ import annotations

import json
import os

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SRC = f"{REPO}/studio/props/dc02_episode_v34.shots.json"
OUT = f"{REPO}/studio/props/dc02_episode_v35.shots.json"

doc = json.load(open(SRC, encoding="utf-8"))
shots = doc["shots"]


def shot(prefix: str) -> dict:
    hits = [s for s in shots if s.get("id", "").startswith(prefix)]
    if len(hits) != 1:
        raise SystemExit(f"expected one shot with id starting {prefix!r}, found {len(hits)}")
    return hits[0]


for prefix, d in (("H2 ", 1.5), ("H3 ", 1.5), ("H5 ", 1.2), ("H6 ", 1.5)):
    shot(prefix)["dissolveIn"] = d
    print(f"- {prefix.strip()} dissolves in over {d} s")
for prefix in ("H3 ", "H5 ", "T1 "):
    shot(prefix)["sky"]["opacity"] = 0.08
print("- H3, H5, T1 Milky Way opacity 0.08")
# a slow dissolve between two planets of different sizes reads as a double planet (checker, v3.3: "double-planet ghosting");
# H6 starts where H5 ends (centre 950,560, radius 470) and pulls back, so the cut-open planet seems to close up
h6 = shot("H6 ")
h6["planet"].update({"cx": 950, "cy": 560, "radiusPx": {"from": 470, "to": 410, "ease": "inOutQuad"}})
print("- H6 planet starts at H5's last size and place (950,560, r 470) and pulls back to 410: a matched dissolve")

doc["_about"] = ("DC-02 picture v3.5 (2026-12-18), composition DC-Episode. Built by studio/scripts/build_dc02_episode_v35_shots.py from "
                 "dc02_episode_v34.shots.json (hook only: slower dissolves, a calmer sky). Cues and timing as v3.4.")
json.dump(doc, open(OUT, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print(len(shots), "shots ->", OUT)
