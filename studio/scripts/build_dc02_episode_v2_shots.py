"""DC-02 picture v2: writes studio/props/dc02_episode_v2.shots.json and its cue spec studio/props/dc02_episode_v2_cues.txt.

Why v2 (04-BUILD-LOG-DC-02.md, 2026-12-18): the v1 picture failed the market check (A8) and the side-by-side against
Space Race: one grey ball on black for two thirds of the shots, about 7 picture kinds, 10% real imagery, a hook with
four clashing looks, text slides, charts opening on empty axes, recycled images. v2 follows the variety rules
(lam-video-dizzy-cosmos SKILL.md section 3 step 3; STYLE_SHEET.md section 2b):
- hook (to about 0:43): one cinematic look, no text, no callouts, no orbit lines, slow dissolves, every shot moving;
- real footage, photos and NASA visualisations in every chapter except the approved core reveal (P1 to P7);
- at most 2 globe or cutaway shots in a row (orbit and field-line diagrams count as diagrams, as the A8 checker did);
- no file used twice; short labels and a few title cards only; every chart opens populated; photos push 15% or more;
- dissolves only between related shots, clean cuts in pauses between unrelated ones; no fades through black
  except the end.

Times. Every shot start is a word cue plus an offset ("b12-0.40": 0.40 s before the word that follows the pause), so the
shot list re-times itself to a re-voiced take: run make_shot_cues.py with the new take's words on the cue spec this
script writes (cues are "word#n", not word numbers). The numbers below were chosen in silences measured on the v2
voice stem (Videos/spacerace_study/dc02_mix/v2/full/voice_stem.wav).

Usage (from the repo root):
  python studio/scripts/build_dc02_episode_v2_shots.py [--hero auto|on|off] [--map pia17386|usgs]
  python scripts/make_shot_cues.py --words studio/props/dc02_episode_words.json \
      --spec studio/props/dc02_episode_v2_cues.txt --shots studio/props/dc02_episode_v2.shots.json --duration 536.69
--hero: the three Blender hero clips (spacerace_assets/dc02_hero/) are used when on; off uses the globe-shot fallback
(the pilot shots) so the list renders before the clips exist; auto (default) = on only if all three files exist.
--map: the globe texture. usgs is the public-domain USGS MESSENGER mosaic (licence-safer); it has black no-data gaps
north of about 84 N and small gaps down to about 24 N, so check every globe still for black specks before using it.
Shot definitions reused from v1 come from studio/props/dc02_episode.shots.json (v1 itself is not changed).
"""
from __future__ import annotations

import argparse
import copy
import json
import os
import re
import sys

ap = argparse.ArgumentParser()
ap.add_argument("--repo", default=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
ap.add_argument("--hero", choices=["auto", "on", "off"], default="auto")
ap.add_argument("--map", choices=["pia17386", "usgs"], default="pia17386")
A = ap.parse_args()
REPO = A.repo
PUB = f"{REPO}/studio/public/"
OUT = f"{REPO}/studio/props/dc02_episode_v2.shots.json"
SPEC = f"{REPO}/studio/props/dc02_episode_v2_cues.txt"
WORDS = json.load(open(f"{REPO}/studio/props/dc02_episode_words.json", encoding="utf-8"))
V1 = json.load(open(f"{REPO}/studio/props/dc02_episode.shots.json", encoding="utf-8"))
V1SPEC = f"{REPO}/studio/props/dc02_episode_cues.txt"

D2 = "spacerace_assets/dc02_mercury/"
HERO = {
    "crescent": "spacerace_assets/dc02_hero/hero_crescent_rise.mp4",  # 8 s
    "sunrise": "spacerace_assets/dc02_hero/hero_sunrise_limb.mp4",  # 6 s, sun contact at 2.5 s
    "flyover": "spacerace_assets/dc02_hero/hero_messenger_flyover.mp4",  # 8 s
}
USE_HERO = A.hero == "on" or (A.hero == "auto" and all(os.path.isfile(PUB + p) for p in HERO.values()))
MAP = {"pia17386": "spacerace_assets/textures/mercury_messenger_pia17386_orig.jpg",
       "usgs": D2 + "usgs_mdis_global_color_665m_4k.jpg"}[A.map]
PIA17386 = "spacerace_assets/textures/mercury_messenger_pia17386_orig.jpg"
CUT_SUN = [-0.5, 0.42, 0.75]
CREDIT_APL = "Image courtesy of NASA/JHU APL/Carnegie Institution of Washington"
CREDIT_APL_LONG = "Image courtesy of NASA/Johns Hopkins University Applied Physics Laboratory/Carnegie Institution of Washington"
CREDIT_NASA = "Image courtesy of NASA"

# ---------------------------------------------------------------- word cues


def norm(w: str) -> str:  # as scripts/make_shot_cues.py
    return re.sub(r"[^a-z0-9']", "", w.lower().replace("’", "'"))


def word_ref(i: int) -> str:
    """'text#n' for word i (the n-th word with that spelling), which survives a re-voiced take better than @i."""
    t = norm(WORDS[i][2])
    n = sum(1 for k in range(i + 1) if norm(WORDS[k][2]) == t)
    return f"{t}#{n}"


SPEC_LINES: dict[str, str] = {}
for line in open(V1SPEC, encoding="utf-8"):  # the v1 pop cues, rewritten as word#n
    m = re.match(r"\s*([A-Za-z_]\w*)\s*=\s*@(\d+)", line)
    if m:
        SPEC_LINES[m[1]] = word_ref(int(m[2]))


def B(t: float) -> str:
    """A shot start at t seconds as 'b<i>-<offset>': offset before the first word that starts after t."""
    i = next(k for k, w in enumerate(WORDS) if w[0] > t + 0.005 and norm(w[2]))
    name = f"b{i}"
    SPEC_LINES[name] = word_ref(i)
    return f"{name}-{WORDS[i][0] - t:.2f}"


def C(cue: str, extra: str = "") -> str:  # a pop on a v1 cue name
    assert cue in SPEC_LINES, cue
    return cue + extra


# ---------------------------------------------------------------- helpers
shots: list[dict] = []
V1S = {s["id"].split(" ")[0]: s for s in V1["shots"]}


def add(s):
    shots.append(s)
    return s


def start_fields(s: dict, t: float, diss: float | None):
    s["start"] = B(t)
    if diss:
        s["dissolveIn"] = diss
    else:
        s.pop("dissolveIn", None)


def v1(key: str, id_: str, t: float, diss: float | None, **over):
    s = copy.deepcopy(V1S[key])
    s["id"] = id_
    start_fields(s, t, diss)
    if "map" in s and s["map"] == PIA17386:
        s["map"] = MAP
    for p in s.get("planets", []):
        if p.get("map") == PIA17386:
            p["map"] = MAP
    for k, v in over.items():
        if v is None:
            s.pop(k, None)
        else:
            s[k] = v
    return add(s)


def sky(u, v, roll, op=0.28, rate=-6, zoom=2.4):
    return {"u": u, "v": v, "zoom": zoom, "roll": roll, "opacity": op, "dx": {"rate": rate}}


def globe(id_, t, diss, view, **kw):
    s = {"id": id_, "type": "globe"}
    start_fields(s, t, diss)
    s.update({"map": MAP, "section": "mercury", "view": view})
    s.update(kw)
    return add(s)


def still(id_, t, diss, src, size, push, focus, fit="cover", **kw):
    s = {"id": id_, "type": "still"}
    start_fields(s, t, diss)
    s.update({"src": D2 + src, "size": size, "fit": fit, "push": push, "focus": focus})
    s.update(kw)
    return add(s)


def clip(id_, t, diss, src, start_from, rate=1.0, w=None, h=None, **kw):
    s = {"id": id_, "type": "clip"}
    start_fields(s, t, diss)
    s.update({"src": src if src.startswith("spacerace_assets/") else D2 + src, "startFromS": start_from, "playbackRate": rate})
    if w:
        s["width"], s["height"] = w, h
    s.update(kw)
    return add(s)


def tw(a, b, t0=None, t1=None, ease=None):
    d = {"from": a, "to": b}
    if t0 is not None:
        d["t0"] = t0
    if t1 is not None:
        d["t1"] = t1
    if ease:
        d["ease"] = ease
    return d


def lab(text, x, y, size=40, at=None, **kw):
    d = {"text": text, "x": x, "y": y, "size": size}
    if at is not None:
        d["at"] = at
    d.update(kw)
    return d


def populated(bars, keep_cued=()):
    """Charts open populated: every bar not named in keep_cued is already grown at the shot's first frame."""
    for b in bars:
        if b["name"] not in keep_cued:
            b["at"] = "@start-0.7"
    return bars


# ================================================================ 0:00 HOOK: one cinematic look, no text
if USE_HERO:
    clip("H1 crescent rises out of the dark (hero)", 0.0, None, HERO["crescent"], 0.0)
else:
    v1("H1", "H1 crescent out of darkness (fallback for hero_crescent_rise)", 0.0, None)
still("H2 water ice, full frame (PIA19411)", 5.05, 0.47, "pia19411_water_ice_mercury.jpg", [4000, 2179],
      {"from": 1.0, "to": 1.35, "ease": "inOutQuad"}, [0.47, 0.53])
v1("H3", "H3 long push in", 11.64, 0.46)
if USE_HERO:
    # sun contact (2.5 s into the clip) lands on the music drop at "When" (17.78 s): 0.62 s after the start at 0.7x
    clip("H4 sunrise over the limb (hero), contact on the drop", 17.16, 0.5, HERO["sunrise"], 2.066, 0.7)
else:
    v1("H4", "H4 sunrise on the drop (fallback for hero_sunrise_limb)", 17.16, 0.5)
v1("H5", "H5 mostly metal (cut open)", 22.3, 0.45, tag=False)
clip("H6 two spacecraft: Mercury crossing the Sun (SDO 2016, BepiColombo stand-in)", 29.42, 0.44,
     "sdo_mercury_transit_2016_gsfc_m12268_4k_1080p.mp4", 34.0)
v1("T1", "T1 tease: dive to the core boundary, diamond glint", 37.2, 1.0, tag=False)

# ================================================================ 0:44 THE ICE
clip("I1 by day 430 C: Mercury crosses the Sun (SDO 2019 HMI)", 44.3, None, "sdo_mercury_transit_2019_svs4763_hmi_visible.mp4", 1.0,
     1.0, 1080, 1080, credit="Video courtesy of NASA/SDO",
     labels=[lab("~430 °C BY DAY", 80, 560, 48, C("c430"), box=True)])
clip("I2 permanent shadow at the north pole (SVS 11184)", 53.45, None, "svs11184_mercury_north_pole_shadowed_craters_540p.mp4", 15.5,
     0.95, credit="Video courtesy of NASA's Goddard Space Flight Center Scientific Visualization Studio",
     labels=[lab("PERMANENT SHADOW", 90, 980, 40, C("permanent"), box=True)])
v1("I3", "I3 Arecibo radar, 1991 (NSF dish photo)", 59.1, None)
still("I4 MESSENGER in the clean room (KSC 04PD-1472)", 66.6, None, "ksc_04pd1472_messenger_hartka_media_briefing.jpg", [3000, 1968],
      {"from": 1.0, "to": 1.2, "ease": "inOutQuad"}, [0.66, 0.4],
      labels=[lab("NEARLY PURE WATER ICE", 80, 990, 40, C("buried1"), box=True)])
still("I5 Washington, D.C.: more than 2 miles thick (Mercury transit 2019)", 74.55, None,
      "nhq201911110002_mercury_transit_2019_washington_monument.jpg", [2507, 2507],
      {"from": 1.0, "to": 1.2, "ease": "inOutQuad"}, [0.5, 0.62], credit="Image courtesy of NASA/Bill Ingalls",
      labels=[lab("MORE THAN 2 MILES THICK", 960, 140, 48, C("two_mi"), anchor="middle", box=True)])

# ================================================================ 1:22 WEIGHING MERCURY
v1("W1", "W1 weigh Mercury: small beside Earth (to scale)", 82.3, None)
w2 = v1("W2", "W2 density of the 8 planets (opens populated)", 89.15, 0.35, zoom=tw(1.0, 1.08))
populated(w2["bars"])
v1("W3", "W3 something heavy hiding inside", 97.45, None, labels=None)
still("W3b the pad: you can't drill into a planet (KSC 04PD-1622)", 99.95, None, "ksc_04pd1622_delta2_messenger_on_pad_17b.jpg",
      [3008, 2000], {"from": 1.0, "to": 1.16, "ease": "linear"}, [0.5, 0.42])
still("W4a liftoff: but you can orbit it (KSC 04PD-1628)", 101.8, None, "ksc_04pd1628_messenger_liftoff.jpg", [2185, 3000],
      {"from": 2.44, "to": 2.8, "ease": "linear"}, [0.5, 0.93], fit="height", credit=CREDIT_NASA)
if USE_HERO:
    clip("W4b MESSENGER circles Mercury (hero flyover)", 104.15, None, HERO["flyover"], 0.5)
else:
    v1("W4", "W4b MESSENGER's long orbit, tugs on every pass (fallback for hero_messenger_flyover)", 104.15, None)
w5 = v1("W5", "W5 tiny tugs", 110.6, 0.3, labels=[lab("TINY TUGS", 1540, 480, 40, "@start+0.6", box=True)])
w5["gravity"] = {"t0": C("tiny"), "t1": C("tugs", "+0.9"), "detail": 1}
still("W6 the weight inside a world: MESSENGER gravity map (SVS 4258)", 114.4, None, "svs4258_mercury_gravity_mascons.jpg",
      [2400, 3000], {"from": 1.0, "to": 1.18, "ease": "linear"}, [0.5, 0.5], fit="height",
      credit="Image courtesy of NASA's Scientific Visualization Studio",
      labels=[lab("GRAVITY MAP", 1500, 540, 44, "@start+0.2", box=True)])

# ================================================================ 1:57 THE REVEAL (approved pilot shots)
v1("P1", "P1 slice and ruler", 117.4, 0.5)
v1("P3", "P3 core vs Moon", 128.66, 0.46)
v1("P4", "P4 rocky shell", 132.98, 0.46)
v1("P5", "P5 LA to Vegas", 140.82, 0.42)
v1("P6", "P6 Earth vs Mercury sections", 143.58, 0.5)
v1("P7", "P7 cannonball (slice flies back)", 147.5, 0.46)

# ================================================================ 2:32 THE SOLID HEART
still("HT0 layers: NASA's 2019 cutaway (GSFC)", 152.45, 0.6, "gsfc2019_mercury_interior_sliced.png", [1600, 1610],
      {"from": 0.84, "to": 0.96, "ease": "linear"}, [0.5, 0.95], fit="height",
      credit="Image courtesy of NASA's Goddard Space Flight Center")
v1("HT1", "HT1 spin wobbles", 155.8, 0.3)
v1("HT2", "HT2 solid inner core lights up", 161.45, 0.4)
v1("HT3", "HT3 two inner cores side by side", 168.1, 0.46)
v1("HT4", "HT4 three layers", 175.04, 0.46)
v1("HT5", "HT5 a magnetic field grows out of Mercury", 181.72, 0.5)

# ================================================================ 3:06 THE LOPSIDED FIELD
clip("F1 only two make their own field: Mercury's magnetosphere (SVS 4954)", 186.5, None,
     "svs4954_mercury_magnetosphere_solar_wind_noulf.mp4", 22.0, credit="Video courtesy of NASA's Scientific Visualization Studio")
v1("F2", "F2 powered by churning molten metal", 193.4, None)
add({"id": "F3 weak: about 1% of Earth's (chart, opens populated)", "type": "chart", "start": B(197.3), "kind": "bars",
     "area": [560, 300, 800, 520], "max": 120, "ticks": [0, 25, 50, 75, 100], "zoom": tw(1.0, 1.08),
     "axisLabel": "FIELD STRENGTH, % OF EARTH'S", "title": {"text": "A WEAK FIELD", "at": "@start+0.2"},
     "bars": populated([{"name": "EARTH", "value": 100, "valueText": "100%"},
                        {"name": "MERCURY", "value": 1, "valueText": "~1%", "highlightAt": C("pct1")}])})
v1("F4a", "F4a lopsided: magnetic equator 484 km north", 203.3, None)
v1("F4b", "F4b north 3.4x stronger than south", 211.3, 0.34)
v1("F5", "F5 old: magnetized crust (SVS 4312 still)", 215.6, None,
   labels=[lab("MAGNETIZED CRUST", 90, 190, 44, C("magnetized"), box=True),
           lab("3.7 TO 3.9 BILLION YEARS AGO", 90, 260, 36, C("already"), box=True)])
add({"id": "F6a an engine like Earth's? (textbook field, flat)", "type": "fieldLines", "start": B(222.2),
     "planets": [{"kind": "globe", "map": MAP, "cx": 960, "cy": 540, "r": 210,
                  "view": {"yaw": {"base": 200, "rate": 4}, "tilt": 0, "sun": [-0.6, 0.3, 0.75]},
                  "field": {"lines": 4, "inner": 1.4, "reach": 2.8, "planes": 1, "opacity": 0.5, "width": 2.4, "offset": 0.2,
                            "drawAt": "@start+0.2", "drawDur": 1.4}}],
     "labels": [lab("WHY SO WEAK?", 960, 950, 44, C("weak2"), anchor="middle", box=True)]})
v1("F6b", "F6b still molten, still moving (dive to the liquid core)", 228.15, 0.31)

# ================================================================ 3:55 A SHRINKING PLANET
v1("S1a", "S1a heat leaking away (inner glow drains)", 235.2, 0.8)
still("S1b the whole planet tightens: Mariner 10's Mercury, pulling back (PIA03104)", 239.3, None,
      "pia03104_mariner10_mercury_outbound_mosaic.jpg", [2209, 3303], {"from": 0.96, "to": 0.82, "ease": "inOutQuad"},
      [0.5, 0.95], fit="height", credit="Image courtesy of NASA/JPL")
globe("S2 cliffs up to a mile high (surface flyover)", 245.7, None,
      {"cx": 960, "cy": 3600, "radiusPx": 2900, "yaw": {"base": 140, "rate": -1.2}, "tilt": 10,
       "roll": {"from": -2, "to": 1}, "sun": [0.72, 0.42, 0.55], "relief": 3},
      sky=sky(0.62, 0.45, 12, 0.4, 4), vignette=0.5,
      labels=[lab("CLIFFS UP TO 1 MILE HIGH", 120, 190, 44, C("mile1"), box=True),
              lab("HUNDREDS OF MILES LONG", 120, 260, 36, C("hundreds"), box=True)])
s3 = v1("S3", "S3 how much smaller? (estimates, opens populated)", 253.4, None, zoom=tw(1.0, 1.07))
populated(s3["bars"], keep_cued=("NISHIYAMA ET AL. 2026",))
still("S4 rough terrain hides some of it (SVS 30820 topography)", 261.7, None, "svs30820_mercury_global_topography_color.png",
      [3840, 2160], {"from": 1.04, "to": 1.24, "ease": "inOutQuad"}, [0.55, 0.5], fit="width", credit=CREDIT_NASA,
      labels=[lab("ROUGH TERRAIN HIDES SOME SHRINKING", 960, 1000, 40, C("rough"), anchor="middle", box=True)])
s5a = v1("S5a", "S5a small young cliffs, still contracting (NASA 2016 image)", 265.95, None)
s5a["labels"] = s5a["labels"][:2]  # "SMALL, YOUNG CLIFFS" with its pointer, and "(2016)"; no text stack
globe("S5b like Earth, still on the move", 274.55, None,
      {"cx": {"from": 1180, "to": 1130}, "cy": 560, "radiusPx": {"from": 360, "to": 400, "ease": "inOutQuad"},
       "yaw": {"base": 40, "rate": 4}, "tilt": 6, "roll": -6, "sun": [-0.62, 0.3, 0.7]},
      sky=sky(0.36, 0.5, 16, 0.32, -6), vignette=0.55)

# ================================================================ 4:39 THE HOLLOWS
still("Ho1 the hollows, house-sized to over a mile (PIA16426)", 278.8, None, "pia16426_hollowed_hills.png", [1020, 1024],
      {"from": 0.80, "to": 0.97, "ease": "linear"}, [0.469, 0.7037], fit="height", credit=CREDIT_APL_LONG,
      labels=[lab("HOLLOWS", 60, 520, 60, C("hollows"), box=True, pointer={"from": [330, 500], "to": [878, 702]}),
              lab("~60 FT ACROSS", 1500, 330, 40, C("some1"), box=True),
              lab("OVER 1 MILE ACROSS", 1500, 400, 34, C("some2", "-0.25"), box=True)])
v1("Ho3", "Ho3 not seen on any other world visited", 290.3, None)
v1("Ho4", "Ho4 young, something evaporating", 293.95, None)
v1("Ho5", "Ho5 that's odd (? badge)", 302.6, 0.35)

# ================================================================ 5:11 THE DIAMOND LAYER
v1("D1", "D0 unusually dark (PIA17386 enhanced colour map)", 310.2, None)
still("D1 MESSENGER's final low passes (KSC 04PD-1369)", 316.5, None, "ksc_04pd1369_messenger_solar_array_test.jpg", [3008, 2000],
      {"from": 1.0, "to": 1.2, "ease": "inOutQuad"}, [0.5, 0.45])
v1("D2", "D2 graphite, as in a pencil", 322.45, None)
v1("D3", "D3 crust on a magma ocean (magma ocean stand-in)", 326.45, None)
v1("D4", "D4 carbon in the molten core, where rock meets metal", 331.75, None)
v1("D5", "D5a over 50,000 times the air pressure", 340.35, 0.35,
   labels=[lab("OVER 50,000× AIR PRESSURE", 90, 130, 44, C("k50000"), box=True),
           lab("5.4 TO 5.8 GPA", 90, 190, 32, C("k50000", "+0.3"), box=True)])
add({"id": "D5b recreated in the lab (pressure, opens populated)", "type": "chart", "start": B(345.5), "kind": "range",
     "min": 0, "max": 6, "ticks": [0, 1, 2, 3, 4, 5, 6], "unit": " GPA", "zoom": tw(1.0, 1.08),
     "axisLabel": "PRESSURE (GPA)", "title": {"text": "RECREATED IN THE LAB", "at": "@start+0.2"},
     "bars": populated([{"name": "AT THE TOP OF MERCURY'S CORE", "min": 5.4, "max": 5.8, "highlight": True, "valueText": "5.4 TO 5.8 GPA"},
                        {"name": "AIR AROUND YOU", "value": 0.0001, "valueText": "0.0001 GPA"}])})
v1("D6", "D6 diamond comes out of the metal", 348.95, None)
v1("D7", "D7 15 to 18 km thick, give or take 10", 357.0, 0.44)
d8 = v1("D8", "D8 a few km to nearly 30 (two models, opens populated)", 362.75, None, zoom=tw(1.0, 1.07))
populated(d8["bars"], keep_cued=("EITHER WAY",))
d9 = v1("D9", "D9 thicker than the ocean is deep (opens populated)", 372.3, None, zoom=tw(1.0, 1.08))
populated(d9["bars"], keep_cued=("DEEPEST OCEAN",))
v1("D10", "D10 buried 400 km down, the diamonds are safe", 376.95, None)
v1("D12a", "D12a diamond carries heat very well", 386.95, 0.45)
v1("D12b", "D12b could affect the magnetic field", 391.3, None)
v1("D13", "D13 a model, not a measurement", 397.6, None)

# ================================================================ 6:46 WHY SO MUCH METAL?
v1("Y1", "Y1 why is Mercury built like this?", 406.4, 0.8)
v1("P8", "P8 giant impact", 413.95, None)
v1("P9", "P9 born farther out", 419.95, None)
v1("Y2", "Y2 hit-and-run (a glancing hit)", 425.15, None)
v1("Y3a", "Y3a never about violence (calm, by the young Sun)", 428.25, None)
v1("Y3b", "Y3b iron sorted by magnetism", 435.15, None)
globe("Y5a remember the hollows (surface)", 442.05, None,
      {"cx": 760, "cy": 1560, "radiusPx": {"from": 1300, "to": 1420, "ease": "linear"}, "yaw": {"base": 255, "rate": -2.0},
       "tilt": 30, "roll": 4, "sun": [0.68, 0.42, 0.6], "relief": 5, "expo": 0.9},
      sky=sky(0.33, 0.47, -8, 0.35, 5), vignette=0.55)
still("Y5b MESSENGER found another clue (Sean Solomon, 2014)", 445.85, None,
      "nasa_201411200004hq_solomon_national_medal_of_science.jpg", [3840, 2866], {"from": 1.0, "to": 1.16, "ease": "linear"},
      [0.38, 0.38], credit="Image courtesy of NASA/Bill Ingalls")
globe("Y6 potassium against thorium", 448.0, None,
      {"cx": 640, "cy": 560, "radiusPx": {"from": 320, "to": 352, "ease": "linear"}, "yaw": {"base": 250, "rate": 3}, "tilt": 8,
       "sun": [-0.7, 0.3, 0.62]},
      sky=sky(0.58, 0.55, 22, 0.25, -4), vignette=0.5,
      title={"text": "POTASSIUM VS THORIUM", "at": C("potassium")},
      labels=[lab("NOT HIGHLY DEPLETED", 1060, 560, 44, C("mix"), box=True)])
v1("Y7", "Y7 rules out some hot, violent stories", 456.0, None,
   labels=[lab("SOME HOT, VIOLENT IDEAS: RULED OUT", 110, 560, 40, C("rules"), box=True)])
v1("P10", "P10 MESSENGER departing (PIA11412), nobody knows yet", 464.6, None, playbackRate=0.6)

# ================================================================ 7:48 TWO SPACECRAFT, AND THE PAYOFF
still("E1a we may soon know a lot more (students at the 2016 transit)", 467.6, None,
      "nhq201605090004_student_views_mercury_transit_2016.jpg", [3840, 2698], {"from": 1.0, "to": 1.16, "ease": "linear"},
      [0.56, 0.5], credit="Image courtesy of NASA/Bill Ingalls")
v1("E1", "E1b spacecraft orbiting Mercury again", 470.2, None)
add({"id": "E2 BepiColombo: launched Oct 2018, eight years getting there (timeline)", "type": "chart", "start": B(475.05),
     "kind": "range", "min": 0, "max": 9, "ticks": [0, 2, 4, 6, 8], "zoom": tw(1.0, 1.08),
     "axisLabel": "YEARS AFTER LAUNCH", "title": {"text": "BEPICOLOMBO", "at": C("bepi")},
     "bars": populated([{"name": "LAUNCH, ESA AND JAXA", "value": 0.02, "valueText": "20 OCT 2018"},
                        {"name": "THE JOURNEY", "min": 0, "max": 8.1, "at": C("spent", "-0.2"), "highlight": True,
                         "valueText": "8 YEARS"}], keep_cued=("THE JOURNEY",))})
v1("E3", "E3 in orbit 21 Nov, split in two 9 Dec", 482.05, None)
still("E4a the second mission ever to orbit: MESSENGER was the first (KSC 04PD-0433)", 491.4, None,
      "ksc_04pd0433_messenger_cleanroom_reveal.jpg", [1995, 3000], {"from": 1.0, "to": 1.16, "ease": "linear"}, [0.45, 0.42],
      labels=[lab("THE FIRST: MESSENGER", 80, 990, 44, C("second2"), box=True)])
v1("E4", "E4b the first with two spacecraft", 494.7, None,
   labels=[lab("ESA · MPO", 1250, 700, 34), lab("JAXA · MIO", 420, 330, 34),
           lab("1ST WITH TWO SPACECRAFT AT ONCE", 110, 965, 40, C("first3"), box=True)])
still("E5a from April, MPO picks up where MESSENGER left off (KSC 04PD-1437)", 497.3, None,
      "ksc_04pd1437_messenger_propellant_loading.jpg", [3008, 2000], {"from": 1.0, "to": 1.18, "ease": "linear"}, [0.42, 0.45],
      labels=[lab("SCIENCE FROM APRIL 2027", 80, 990, 44, C("april"), box=True)])
v1("E5", "E5b MPO maps the gravity in far more detail", 500.65, None,
   labels=[lab("ESA · MPO", 1400, 330, 38, "@start+0.3")])
v1("E6", "E6 and the wobble in its spin", 507.2, None)
add({"id": "E7 how big is the solid core? the measured range (sections)", "type": "sections", "start": B(511.1),
     "stars": {"dx": {"rate": -4}, "fade": 0.5}, "cy": 470, "r": 230, "zoom": tw(1.0, 1.06),
     "discs": [{"look": {"core": 0.85, "inner": 0.255, "mantle": ["#2b2420", "#40362f", "#5a4f46"]}, "cx": 420,
                "labels": [{"text": "30%", "dy": 80, "size": 48}]},
               {"look": {"core": 0.85, "inner": 0.425, "mantle": ["#2b2420", "#40362f", "#5a4f46"]}, "cx": 960,
                "labels": [{"text": "50%", "dy": 80, "size": 48}]},
               {"look": {"core": 0.85, "inner": 0.595, "mantle": ["#2b2420", "#40362f", "#5a4f46"]}, "cx": 1500,
                "labels": [{"text": "70%", "dy": 80, "size": 48}]}],
     "title": {"text": "SOLID CORE: HOW BIG?", "at": "@start+0.1"},
     "note": "Solid inner core as a share of the core's radius: today's measured range", "tag": True})
v1("E8", "E8 sharper diamond estimate", 516.25, 0.33)
clip("E9 which story is true? (SDO 2019, AIA 171)", 519.8, None, "sdo_mercury_transit_2019_svs4763_aia171.mp4", 1.0, 1.0, 1080, 1080,
     credit="Video courtesy of NASA/SDO",
     labels=[lab("A GIANT IMPACT?", 40, 420, 34, C("real2"), box=True),
             lab("BORN FARTHER OUT?", 40, 640, 34, C("real2", "+0.3"), box=True),
             lab("HIT-AND-RUN?", 1530, 420, 34, C("real2", "+0.6"), box=True),
             lab("MAGNETIC SORTING?", 1530, 640, 34, C("real2", "+0.9"), box=True)])
v1("E10", "E10 bookend: back to the crescent", 523.65, 0.3)
# after the last word: placed by its end ("bet" + 1.08 s) so a re-voiced take moves it too
SPEC_LINES["bet_end"] = word_ref(len(WORDS) - 1)
add({"id": "end: fade to black (to the end of the v4 mix)", "type": "black", "start": f"bet_end.end+{532.6 - WORDS[-1][1]:.2f}",
     "dissolveIn": 1.4})

# ---------------------------------------------------------------- checks of the rules this pass is about
GLOBE = {"globe"}  # orbit and field-line diagrams count as diagrams (the A8 checker did the same)
REAL_SRC = ("dc02_mercury/", "dc02_hero/")
for s in shots:
    for k in ("labels",):
        for l in s.get(k, []) or []:
            assert "\u2014" not in l["text"] and "\u2013" not in l["text"], l["text"]


def kind(s):
    t = s["type"]
    if t == "globe":
        if s.get("cutaway", {}).get("mode", "none") != "none":
            return "cutaway"
        v = s.get("view", {})
        r = v.get("radiusPx", 380)
        r = r if isinstance(r, (int, float)) else max(r.get("from", 0), r.get("to", 0), *[k[1] for k in r.get("keys", [])])
        return "surface view" if r >= 1000 else "globe"
    if t == "clip":
        return "hero 3D" if "dc02_hero/" in s["src"] else "real footage or NASA animation"
    if t == "still":
        people = ("ksc_", "nhq", "nasa_2014", "nsf_")
        return "photo of people or hardware" if any(p in s["src"] for p in people) else "NASA image or visualisation"
    return {"scale": "scale comparison", "map": "map", "chart": "chart", "sections": "cross-sections", "orbits": "orbit diagram",
            "fieldLines": "field-line diagram", "scenarioImpact": "simulation", "scenarioMigrate": "simulation",
            "black": "black"}[t]


doc = {
    "_about": ("DC-02 picture v2 (2026-12-18), composition DC-Episode. Built by studio/scripts/build_dc02_episode_v2_shots.py "
               f"(hero clips {'ON' if USE_HERO else 'OFF: globe fallback'}, globe map {A.map}). Starts and pops are word cues "
               "(dc02_episode_v2_cues.txt, word#n) so a re-voiced take re-times it with make_shot_cues.py. durationS is the v4 "
               "soundtrack (536.69 s)."),
    "_colab_assets": ["spacerace_assets/textures/nasa_svs4851_starmap_2020_4k_gal.jpg"],
    "_colab_assets_why": "The NASA starmap is named only in code (Cinematic.tsx); listed here so the Colab packer includes it.",
    "_kinds": [kind(s) for s in shots],
    "shots": shots,
}
old = {}
if os.path.exists(OUT):
    old = json.load(open(OUT, encoding="utf-8"))
doc["cues"] = old.get("cues", {})
doc["durationS"] = old.get("durationS", 536.69)
json.dump(doc, open(OUT, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
with open(SPEC, "w", encoding="utf-8") as f:
    f.write("# DC-02 picture v2 cue spec, written by studio/scripts/build_dc02_episode_v2_shots.py. word#n = the n-th word with\n"
            "# that spelling in the take, so a re-voiced take keeps the same spec. b<i>: the word after a shot's pause.\n")
    for k, v in SPEC_LINES.items():
        f.write(f"{k:14} = {v}\n")
print(len(shots), "shots ->", OUT, "| hero", "ON" if USE_HERO else "OFF (fallback)", "| map", A.map)
print(len(SPEC_LINES), "cues ->", SPEC)
