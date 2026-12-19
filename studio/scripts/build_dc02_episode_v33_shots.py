"""DC-02 picture v3.3: writes studio/props/dc02_episode_v33.shots.json and studio/props/dc02_episode_v33.sfx.json from the
finished v3.2 files (studio/props/dc02_episode_v32.shots.json, built by build_dc02_episode_v32_shots.py, and
dc02_episode_v32.sfx.json, both kept untouched). Shot starts, cues and the soundtrack's timing are unchanged.

Why (2026-12-18): the blind in-motion side-by-side of the v3.2 render against The Space Race
(Videos/spacerace_study/dc02_sbs_v32/verdict_pair1_hook.txt, verdict_pair2_2d.txt, verdict_pair3_mixed.txt; ours 3/3/3/3,
3/3/3/3 and 4/4/3/4 against v3's 3/3/3/4, 3/3/2/3 and 3/3/3/3) and a look at the rendered stills named these concrete
defects; each fix below says which:
1. textHandoff (engine, opt-in): in 7 dissolves two different credit lines stacked at the top edge, and labels
   ("GRAVITY MAP", "MAGNETIC SORTING?") hung as ghosts over the next shot. Old text now leaves by the middle of a
   dissolve, new text arrives after it.
2. H6: "two spacecraft slipped into orbit around it ... weigh this planet from the inside" played over the SDO solar
   transit (checker: a 7 s story mismatch at the hook's climax, and a fiery palette break). Now BepiColombo's two
   orbiters drawing their orbits around the globe, no text (the hook keeps no text).
3. Globe halo 0.5 (engine, opt-in): the warm limb halation read as "a pale halo around airless Mercury".
4. W1 Earth beside Mercury: Earth was clipped at the top and bottom of the frame and lit from the front while Mercury
   had a deep crescent shadow; now both fit, both lit from the viewer's side, with a slow push and a wider drift.
5. W2 density chart: 7 s nearly frozen after the highlights, and "generic marbles" (Earth without continents, Saturn
   without rings). Now the real Earth and Mars discs, banded Jupiter and Saturn with its ring, markers that sway, and a
   push that closes in on Mercury and Earth after "only Earth is denser".
6. S4 topography (SVS 30820): the push started at 1.08, so NASA's own title "Mercury Topography" (top left of the
   source picture) and its elevation legend (bottom) were in frame. Now 1.30 to 1.45.
7. Sound: MESSENGER's night liftoff was silent for its first 1.7 s and its rumble sat under speech (checker: "zero
   launch rumble"). The rumble now starts in the pause before "You can't drill", at 0 dB low-passed at 200 Hz instead of -15 (measured:
   at -12 it was still about 15 dB under the bed; unfiltered at -2 it masked the line, clarity 17.6 dB).

Run: python studio/scripts/build_dc02_episode_v33_shots.py   (no arguments; prints every change it made)
"""
from __future__ import annotations

import copy
import json
import os

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SRC = f"{REPO}/studio/props/dc02_episode_v32.shots.json"
OUT = f"{REPO}/studio/props/dc02_episode_v33.shots.json"
SFX_SRC = f"{REPO}/studio/props/dc02_episode_v32.sfx.json"
SFX_OUT = f"{REPO}/studio/props/dc02_episode_v33.sfx.json"
MAP = "spacerace_assets/textures/mercury_messenger_pia17386_orig.jpg"
EARTH_DISC = "spacerace_assets/textures/earth_apollo17_as17-148-22727_disc.png"
MARS_DISC = "spacerace_assets/textures/mars_viking_pia00407_disc.png"
HALO = 0.5

doc = json.load(open(SRC, encoding="utf-8"))
shots = doc["shots"]
done: list[str] = []


def shot(prefix: str) -> dict:
    hits = [s for s in shots if s.get("id", "").startswith(prefix)]
    if len(hits) != 1:
        raise SystemExit(f"expected one shot with id starting {prefix!r}, found {len(hits)}")
    return hits[0]


# 1. text handoff in dissolves
doc["textHandoff"] = True
done.append("textHandoff on")

# 2. H6: BepiColombo's two orbiters in place of the SDO transit
h6 = shot("H6 ")
i6 = shots.index(h6)
shots[i6] = {
    "id": "H6 two spacecraft slip into orbit: BepiColombo's two orbiters draw their orbits (v3.3, was the SDO transit; no text)",
    "type": "orbits",
    "start": h6["start"],
    "dissolveIn": h6.get("dissolveIn", 0.9),
    "map": MAP,
    "section": "mercury",
    "stars": {"dx": {"rate": -5}},
    "planet": {"cx": 960, "cy": 560, "radiusPx": {"from": 340, "to": 410, "ease": "inOutQuad"}, "yaw": {"base": 200, "rate": 6},
               "tilt": 8, "sun": [-0.5, 0.35, 0.8], "expo": 1.05},
    "rot": -24,
    "orbits": [
        {"a": 1.3, "flat": 0.4, "c": 0, "phase": {"base": 0.6, "rate": 1.4}, "glow": "#9fd0ff", "drawAt": "two+0.35"},
        {"a": 1.85, "flat": 0.4, "c": 0.7, "phase": {"base": 2.2, "rate": 0.32}, "glow": "#ffd59a", "drawAt": "two+1.15"},
    ],
    "tag": False,
}
done.append(f"H6 -> orbits (two orbiters, drawn on 'two spacecraft slipped into orbit'), start {h6['start']}")

# 3. lower the limb halation on every globe view
n_halo = 0
for s in shots:
    views = []
    if s["type"] == "globe":
        views.append(s.setdefault("view", {}))
    if s["type"] == "orbits":
        views.append(s.setdefault("planet", {}))
    if s["type"] == "fieldLines":
        views += [p.setdefault("view", {}) for p in s.get("planets", []) if p.get("kind", "globe") == "globe"]
    for v in views:
        v["halo"] = HALO
        n_halo += 1
done.append(f"halo {HALO} on {n_halo} globe views")

# 4. W1 Earth beside Mercury, to scale (2,440 / 6,371 km = 0.383)
w1 = shot("W1 ")
merc, earth = w1["planets"][0], w1["planets"][1]
assert earth.get("kind") == "image" and "earth" in earth["map"], earth
r_earth = 440
earth.update({"cx": {"from": 640, "to": 692, "ease": "inOutQuad"}, "cy": 540, "r": r_earth})
merc.update({"cx": 1470, "cy": 600, "r": round(r_earth * 2440 / 6371, 1)})
merc["view"]["sun"] = [-0.3, 0.25, 0.92]
w1["zoom"] = {"from": 1.0, "to": 1.12, "ease": "inOutQuad"}
for lab in w1["labels"]:
    if lab["text"] in ("EARTH", "RADIUS 6,371 KM"):
        lab["x"] = 80
done.append(f"W1 Earth r {r_earth} (fits the frame), Mercury r {merc['r']}, Mercury lit from the viewer's side, push 1.12")

# 5. W2 density chart
w2 = shot("W2 ")
look = {
    "EARTH": {"image": EARTH_DISC},
    "MARS": {"image": MARS_DISC},
    "JUPITER": {"bands": ["#e9d8bd", "#c99a6e", "#efe2c8", "#b9825a", "#ecdcc0", "#c79d74", "#e6d3b4"]},
    "SATURN": {"bands": ["#efe0b8", "#dcc390", "#f2e6c4", "#d6bb88", "#eddcb2"], "ring": "#e8d6a6"},
}
for b in w2["bars"]:
    if b["name"] in look:
        b["marker"].update(look[b["name"]])
w2["zoom"] = {"keys": [["@start", 1.0], ["only_earth", 1.03], ["@end", 1.14]], "ease": "inOutQuad"}
w2["zoomFocus"] = [600, 150]  # near the top, so the push grows the bars downward, away from the heading
w2["float"] = 5
done.append("W2 real Earth and Mars discs, banded Jupiter and Saturn with a ring, markers sway 5 px, push to 1.14 on Mercury and Earth")

# 6. S4 topography: crop NASA's title and legend
s4 = shot("S4 ")
assert "svs30820" in s4["src"], s4["src"]
s4["push"] = {"from": 1.30, "to": 1.45, "ease": "inOutQuad"}
done.append("S4 topography push 1.30 to 1.45 (title and legend out of frame)")

doc["_about"] = (
    "DC-02 picture v3.3 (2026-12-18), composition DC-Episode. Built by studio/scripts/build_dc02_episode_v33_shots.py from "
    "dc02_episode_v32.shots.json (see that script's docstring for the v3.2 to v3.3 fixes). Cues and timing as v3.2."
)
kinds = doc.get("_kinds")
if isinstance(kinds, list) and len(kinds) == len(shots):
    kinds[i6] = "orbit diagram (whole globe)"
json.dump(doc, open(OUT, "w", encoding="utf-8"), indent=1, ensure_ascii=False)

# 7. the launch rumble
sfx = json.load(open(SFX_SRC, encoding="utf-8"))
sfx = copy.deepcopy(sfx)
hits = [e for e in sfx["events"] if e.get("why") == "MESSENGER's liftoff"]
if len(hits) != 1:
    raise SystemExit(f"expected one liftoff effect, found {len(hits)}")
# -2 dB, not -12: the rumble file sits near -20 dB RMS and fades in over 1.5 s, so at -12 (and 8 dB of ducking under
# the voice) it landed near -40 dBFS, measured inaudible; a checker again heard "a silent rocket launch" (v3.3 check)
# low-passed at 200 Hz: at -2 dB unfiltered it masked "You can't drill into a planet" above 250 Hz (clarity 17.6 dB)
hits[0].update({"at": "b281-0.25", "max_len": 3.4, "fade_out": 1.2,
                "why": "MESSENGER's liftoff (v3.3: starts in the pause before 'You can't drill', on the liftoff picture)"})
done.append("SFX liftoff rumble at b281-0.25, low-passed at 200 Hz, 3.4 s")

# 8. every effect at a level against the mix (mix_sfx.py rel_db), not a gain against its file. Measured in the v3.3
# mix (2026-12-18), 34 of 35 effects sat 18 to 68 dB under the bed: the vault's files differ by 40 dB (paper_slide_warm
# peaks at -32 dBFS, sub_boom_soft above 0), so a -22 dB gain on a quiet file was silence, and checkers kept reporting
# "no sound design". Low hits are low-passed so they never cover the voice band; bright accents stay well under.
LEVELS = {  # file: (rel_db, lowpass Hz or None)
    "sub_boom_soft.wav": (-6, 250),
    "rock_thud_low.wav": (-7, 600),  # its body sits near 2 kHz: 300 Hz removed most of it
    "lunar_thruster_rumble.wav": (-10, 200),
    "orbital_riser_1_5s.wav": (-13, None),
    "caliper_snap_soft.wav": (-11, None),
    "ui_analog_tick.wav": (-13, None),
    "paper_slide_warm.wav": (-15, None),
    "highlighter_marker_sweep.wav": (-15, None),
}
BIG = {"MESSENGER's liftoff": -5, "the giant impact": -4, "impact weight": -4, "the glancing hit-and-run": -6,
       "the impactor flies on": -6}
# the slice at 1:59 lands on "Slice Mercury open, and most of what you": at -7 and -11 that line fell to 16.5 dB clarity
AT = {"slice+0.25": -11, "slice+0.1": -14}
for e in sfx["events"]:
    rel, lp = LEVELS[e["file"]]
    key = next((k for k in BIG if e.get("why", "").startswith(k)), None)
    e["rel_db"] = AT.get(e["at"], BIG[key] if key else rel)
    if lp:
        e["lowpass"] = lp
    e.pop("gain_db", None)
sfx["_about"] = ("DC-02 v3.3 effects: dc02_episode_v32.sfx.json with the liftoff rumble moved, and every effect placed by its "
                 "level against the mix (rel_db) instead of a gain against its file (build_dc02_episode_v33_shots.py).")
json.dump(sfx, open(SFX_OUT, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
done.append("SFX levels: every effect by rel_db against the mix (big hits -4 to -6, accents -11 to -15), low hits low-passed")

for d in done:
    print("-", d)
print(len(shots), "shots ->", OUT)
print(len(sfx["events"]), "effects ->", SFX_OUT)
