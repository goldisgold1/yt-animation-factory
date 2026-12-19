"""DC-02 v7 (2026-12-18): one shot list for the four new pieces (hook, bridge, Earth line, verdict), back to back.

Pieces: hook, test ("So which is it?"), bridge, earth, verdict.
Why: v7 reuses the clean v6 render for every reused sentence (Videos/spacerace_study/dc02_v7/edl_v7.json). The four new
lines need new pictures; putting them in one DC-Episode list makes one small Colab render job, and the assembly cuts
each piece out by its range. Shot designs are reused from dc02_episode_v35.shots.json, re-cued to the new words:
- hook: H1 crescent, H5 the planet opens on "mostly", P3 the core against the Moon, H3 slow push-in, then Earth
  (Apollo 17 AS17-148-22727) on the Earth stake;
- bridge: the hollows photo (PIA16426) without the v6 labels;
- earth: Mercury, Mars (Viking PIA00407) and Earth to scale, easing in on Earth;
- verdict: the SDO transit clip with the three origin stories the v7 script names (no hit-and-run, which v7 cut).

Run (from studio/): python scripts/build_dc02_v7_newshots.py VOICE_DIR
  VOICE_DIR holds <piece>_v7_db_words.json ([[start, end, word], ...] in take seconds, scripts/check_take_text.py).
Writes props/dc02_v7_new.shots.json and props/dc02_v7_new.pieces.json (each piece's range and where its take starts).
"""
import copy
import json
import math
import os
import re
import sys

SPECS = json.load(open(r"C:/Users/Administrator/Videos/spacerace_study/dc02_v7/reuse_specs.json", encoding="utf-8"))
v35 = json.load(open("props/dc02_episode_v35.shots.json", encoding="utf-8"))
# lead: seconds before the take starts inside its piece; tail: after the take ends (the next crossfade eats into it)
PIECES = [("hook", 1.5, 1.2), ("test", 0.6, 0.7), ("bridge", 0.8, 0.7), ("earth", 0.9, 0.9), ("verdict", 0.7, 0.8)]
norm = lambda w: re.sub(r"[^a-z0-9]", "", w.lower())
frames = lambda x: math.ceil(x * 24 - 1e-6) / 24


def spec(key, **over):
    s = copy.deepcopy(SPECS[key])
    s.update(over)
    return s


def build(voice_dir):
    cues, shots, ranges, t0 = {}, [], {}, 0.0
    for name, lead, tail in PIECES:
        words = json.load(open(os.path.join(voice_dir, f"{name}_v7_db_words.json"), encoding="utf-8"))
        seen, c = {}, {}
        for s, e, w in words:
            k = norm(w)
            if not k:
                continue
            seen[k] = seen.get(k, 0) + 1
            c[k if seen[k] == 1 else f"{k}{seen[k]}"] = [round(t0 + lead + s, 3), round(t0 + lead + e, 3)]
        dur = round(frames(lead + words[-1][1] + tail), 5)
        P = lambda k: f"{name}_{k}"           # cue names are prefixed by piece, so the four pieces never clash
        cues.update({P(k): v for k, v in c.items()})
        if name == "hook":
            for k in ("but", "mostly", "its", "core", "bigger", "no", "whatever"):
                assert k in c, f"hook take is missing '{k}'"
            cues["that"], cues["bigger"] = cues[P("core")], cues[P("bigger")]      # P3's labels use these names
            shots += [
                spec("H1", id="N1 crescent rises (hero): Mercury looks like a ball of rock", start=t0),
                spec("H5", id="N2 but it's mostly metal: the planet opens", start=f"{P('but')}-0.15", dissolveIn=0.8,
                     cutaway={"mode": "open-at", "at": f"{P('mostly')}+0.1"}),
                spec("P3", id="N3 its iron core is bigger than our entire Moon, in a thin shell of rock", start=f"{P('its')}-0.25", dissolveIn=0.5),
                spec("H3", id="N4 no other planet is built like this, and nobody knows why", start=f"{P('no')}-0.3", dissolveIn=1.0),
                {"id": "N5 how Earth got its iron core too: Earth, Apollo 17 (NASA AS17-148-22727)", "type": "still",
                 "start": f"{P('whatever')}-0.2", "dissolveIn": 0.8,
                 "src": "spacerace_assets/textures/earth_apollo17_as17-148-22727_disc.png", "size": [1024, 1024], "fit": "contain",
                 "push": {"from": 0.62, "to": 0.74, "ease": "inOutQuad"}, "focus": [0.5, 0.5], "background": "#050c1a",
                 "grade": "space"},
            ]
        elif name == "test":
            assert "inside" in c, "test take is missing 'inside'"
            shots.append(spec("H5", id="T1 so which is it? scientists had to look inside: the planet opens on 'inside'", start=t0, dissolveIn=0,
                              view=dict(SPECS["H5"]["view"], yaw={"from": 20, "to": 48, "ease": "inOutQuad"},
                                        radiusPx={"from": 470, "to": 540, "ease": "inOutQuad"}),
                              cutaway={"mode": "open-at", "at": f"{P('inside')}-0.1"}))
        elif name == "bridge":
            ho = spec("Ho1", id="B1 the most violent versions have a problem, sitting right on the surface (PIA16426, no labels)",
                      start=t0, dissolveIn=0, push={"from": 1.0, "to": 1.08, "ease": "linear"})
            ho.pop("labels", None)
            shots.append(ho)
        elif name == "earth":
            for k in ("pattern", "earths"):
                assert k in c, f"earth take is missing {k}"
            lineup = spec("W1", id="X1 the pattern: Mercury, Earth, Mars in order from the Sun, to scale, easing in on Earth "
                                   "(Apollo 17 AS17-148-22727, Viking PIA00407)",
                          start=t0, zoom={"keys": [[t0, 1.0], [P("earths"), 1.04], [round(t0 + dur, 3), 1.3]], "ease": "inOutQuad"},
                          dissolveIn=0,
                          labels=[{"text": "MERCURY", "x": 330, "y": 830, "size": 34, "at": "@start+0.3", "anchor": "middle", "box": True},
                                  {"text": "EARTH", "x": 900, "y": 1010, "size": 34, "at": "@start+0.5", "anchor": "middle", "box": True},
                                  {"text": "MARS", "x": 1560, "y": 880, "size": 34, "at": "@start+0.7", "anchor": "middle", "box": True},
                                  {"text": "CLOSER TO THE SUN: MORE METAL", "x": 960, "y": 90, "size": 36, "at": f"{P('pattern')}", "anchor": "middle", "box": True}])
            pl = lineup["planets"]
            pl[0]["labels"], pl[0]["cx"], pl[0]["cy"] = [], 330, 600       # Mercury, r 153 (2,440 km)
            pl[1]["cx"], pl[1]["cy"] = 900, 560                              # Earth, r 400 (6,371 km)
            pl.append({"kind": "image", "map": "spacerace_assets/textures/mars_viking_pia00407_disc.png", "cx": 1560, "cy": 600,
                       "r": 213, "labels": []})                             # Mars, r 213 (3,390 km)
            shots.append(lineup)
        elif name == "verdict":
            for k in ("violence", "iron", "stranger"):
                assert k in c, f"verdict take is missing {k}"
            e9 = spec("E9", id="V1 stripped by violence or born rich in iron, or stranger than either (SDO 2019 AIA 171)",
                      start=t0, dissolveIn=0)
            e9["labels"] = [
                {"text": "STRIPPED BY AN IMPACT?", "x": 40, "y": 420, "size": 34, "at": P("violence"), "box": True},
                {"text": "BORN RICH IN IRON?", "x": 1530, "y": 420, "size": 34, "at": P("iron"), "box": True},
                {"text": "OR STRANGER?", "x": 960, "y": 990, "size": 34, "at": P("stranger"), "anchor": "middle", "box": True},
            ]
            shots.append(e9)
        ranges[name] = {"start": round(t0, 5), "dur": dur, "take_at": round(t0 + lead, 5)}
        t0 = round(t0 + dur, 5)
    doc = {"_about": "DC-02 v7 new pieces (2026-12-18): hook, bridge, Earth line, verdict, back to back; composition "
                     "DC-Episode; built by studio/scripts/build_dc02_v7_newshots.py. Ranges in dc02_v7_new.pieces.json.",
           "_colab_assets": v35.get("_colab_assets"), "_colab_assets_why": v35.get("_colab_assets_why"),
           "textHandoff": v35.get("textHandoff", True), "durationS": t0, "cues": cues, "shots": shots}
    return doc, ranges


if __name__ == "__main__":
    doc, ranges = build(sys.argv[1])
    json.dump(doc, open("props/dc02_v7_new.shots.json", "w", encoding="utf-8"), indent=1)
    json.dump(ranges, open("props/dc02_v7_new.pieces.json", "w", encoding="utf-8"), indent=1)
    print("props/dc02_v7_new.shots.json", doc["durationS"], "s,", len(doc["shots"]), "shots;", ranges)
