"""DC-02 picture v3.2: writes studio/props/dc02_episode_v32.shots.json and its cue spec studio/props/dc02_episode_v32_cues.txt,
then fills the cues and durationS with scripts/make_shot_cues.py. A copy of build_dc02_episode_v3_shots.py (v3.1 list,
kept untouched) plus one v3.2 pass at the end ("v3.2: movement and one dark look").

Why v3.2 (2026-12-18): the blind in-motion side-by-side against The Space Race (Videos/spacerace_study/dc02_sbs_v3/
verdict_pair1_hook.txt, verdict_pair2_2d.txt, verdict_pair3_mixed.txt) scored ours 3 where theirs scored 4 to 5, and all
three named the same two problems: (1) nothing moves (charts frozen for 10 s, a static Earth and Mercury layout, Ken
Burns-only photos, a 6 s still orb after an impact, a rigid cutaway) and (2) no one look (blinding white clean-room and
pad photos, purple slides read as an infographic deck, letterbox bars on the SDO 2016 transit, a busy Milky Way, a mix of
cuts and dissolves in the hook). Shot starts, the cues and the soundtrack are final and unchanged; only the picture
inside each shot and the transitions change.

Why v3 (2026-12-18): a fresh Gemini scored the v2 stills sheet against the three Space Race references
(Videos/spacerace_study/market_check_a8_v2_verdict.txt): 2 of 5 for variety, real imagery, polish and eye-hold, 1 of 5
for repetition, not on par. Its fixes, in its order, and what this list does about each:
1. Repetition: the orange octant cutaway is capped at 6 beats (hook "mostly metal", reveal P1, P4, P7, the solid inner
   core, the diamond layer) and the plain grey globe (whole disc in frame, or orbit rings) at 5. The rest became other
   kinds: Blender clips, full-bleed MESSENGER mosaics and NASA stills, the restored Earth vs Mercury sections, full-frame
   molten metal, the real Earth and Mars discs, light cards and charts, a 2D cross-section, hot impacts.
2. Spacecraft: the MESSENGER beats use the Blender clips (orbit for "you can orbit it", low pass for "final low
   passes", flyover for "the second mission ever to orbit"); the giant impact and the hit-and-run are full frame
   ("hot" look: fireball, glowing debris, shock ring, push and shake) and differ (head-on strip vs glancing fly-by).
   BepiColombo stays orbit graphics, closer and fuller in frame. hero_horizon_glide is not used (coordinator,
   2026-12-18: its terrain reads as snow dunes); the cliffs beat uses the real PIA18151 map.
3. Real imagery 25% or more, full bleed with a graded push; the Washington transit gets a push to Mercury and a reticle;
   the TV-camera photo (KSC 04PD-1472) is replaced by the clean-room solar array photo (KSC 04PD-1369).
4. 2D kit: a light card theme (light background, dark text) for at least a third of the charts, planet discs over the
   density bars, Everest and the Challenger Deep beside the diamond layer, headings and source lines drawn in the
   theme's colours (no orphan footnotes), no dissolve between the two lopsided-field shots (the v2 ghost).
5. Eye-hold: 3D cameras pushed tight (lit surface fills the frame where the line allows), no tiny ball on blank navy,
   and no more than 2 dark-void shots in a row (checked on the rendered stills, not here).
Kept: the reveal P1 to P7, no hook text, dissolves only between related shots, cuts in pauses, the clean clip windows,
no file used twice, short labels.

v3.1 (2026-12-18, Videos/spacerace_study/market_check_a8_v3_verdict.txt, still 2 of 5; the coordinator's list of
concrete defects, not the judge's style opinions; the v3 list is kept as studio/props/dc02_episode_v3_pre31.shots.json):
- the students-at-a-telescope and Solomon medal photos are gone: E1 is MESSENGER on its Delta II (KSC 04PD-1622), Y5 the
  spacecraft in the clean room (KSC 04PD-0433); the night liftoff (04PD-1628) holds the launch beat for 3.5 s with a
  strong push; NASA KSC 2004 clean-room footage is a framed inset over its own blurred copy at I4a, tagged 2004;
- no text caught mid-wipe or cut by the frame: early titles, headings and labels are complete from the first frame;
- duplicates gone: the second spin-wobble globe (now part of E5b), the second blue field layout (D12 is a close crop on
  dark), the second diamond-thickness chart (E7 carries the sharper-estimate line), the two D5a arcs (D5b is a chart);
- the scarp figure is cropped clean inside the mosaic; the PIA18151 map is inverted to a dark map;
- light cream cards became the purple accent style; "WHY SO MUCH METAL?" sits on a real colour mosaic;
- the molten texture is detailed (convection cells with dark cooled seams) and used 3 times (P3, F2, D3); HT3 became a chart;
- grey Mercury globes and horizon curves: 8 beats (H3, T1, HT1, D10, E10 and the three BepiColombo orbits);
- small subjects alone in black scaled up (W1, P10, the orbits).

Timing: the re-voiced take (soundtrack v5). Dissolves sit inside the measured pauses (the v5 pauses are shorter than
v2's, so some dissolves are 0.25 to 0.4 s). Word times come from studio/props/dc02_episode_v5_words.json, which counts
from the first word; the v5 mix starts the voice 3.0 s in (dc02_mix/v5/parts.json "lead"), so this adds LEAD and writes
the mix-time words to studio/props/dc02_episode_v5_words_mix.json for make_shot_cues.py. Shot starts are "b<i>-<offset>"
(offset before the word after a pause, word#n in the spec), chosen in pauses measured on dc02_mix/v5/full/voice_stem.wav.
Pop cues reuse the v1 names from studio/props/dc02_episode_v2_cues_v5.txt (checked against v5: same words, 8 only
spelled differently).

Usage (repo root): python studio/scripts/build_dc02_episode_v3_shots.py [--hero auto|on|off] [--no-cues]
--hero: each Blender clip (spacerace_assets/dc02_hero/) is used when its file exists (auto, default), always (on) or
never (off); a missing clip falls back to a stand-in shot so the list renders before the clips land.
"""
from __future__ import annotations

import argparse
import copy
import json
import os
import re
import subprocess
import sys

ap = argparse.ArgumentParser()
ap.add_argument("--repo", default=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
ap.add_argument("--hero", choices=["auto", "on", "off"], default="auto")
ap.add_argument("--no-cues", action="store_true", help="do not run make_shot_cues.py afterwards")
A = ap.parse_args()
REPO = A.repo
PUB = f"{REPO}/studio/public/"
OUT = f"{REPO}/studio/props/dc02_episode_v32.shots.json"
SPEC = f"{REPO}/studio/props/dc02_episode_v32_cues.txt"
WORDS_SRC = f"{REPO}/studio/props/dc02_episode_v5_words.json"
WORDS_MIX = f"{REPO}/studio/props/dc02_episode_v5_words_mix.json"
V1 = json.load(open(f"{REPO}/studio/props/dc02_episode.shots.json", encoding="utf-8"))
V5SPEC = f"{REPO}/studio/props/dc02_episode_v2_cues_v5.txt"
LEAD = 3.0  # dc02_mix/v5/parts.json "lead": the voice starts 3.0 s into the mix
DURATION = 534.9  # the v5 mix (parts body_05 end 529.9 + 5.0 s)

WORDS = [[round(a + LEAD, 3), round(b + LEAD, 3), w] for a, b, w in json.load(open(WORDS_SRC, encoding="utf-8"))]
json.dump(WORDS, open(WORDS_MIX, "w", encoding="utf-8"))

D2 = "spacerace_assets/dc02_mercury/"
TEX = "spacerace_assets/textures/"
MAP = TEX + "mercury_messenger_pia17386_orig.jpg"
EARTH_DISC = TEX + "earth_apollo17_as17-148-22727_disc.png"
MARS_DISC = TEX + "mars_viking_pia00407_disc.png"
HERO = {
    "crescent": "spacerace_assets/dc02_hero/hero_crescent_rise.mp4",  # 8 s
    "sunrise": "spacerace_assets/dc02_hero/hero_sunrise_limb.mp4",  # 7.5 s, sun contact at 2.5 s
    "orbit": "spacerace_assets/dc02_hero/hero_messenger_orbit.mp4",  # 8 s
    "lowpass": "spacerace_assets/dc02_hero/hero_messenger_lowpass.mp4",  # 6 s
    "flyover": "spacerace_assets/dc02_hero/hero_messenger_flyover.mp4",  # 8 s
}


def hero(name: str) -> bool:
    return A.hero == "on" or (A.hero == "auto" and os.path.isfile(PUB + HERO[name]))


CREDIT_APL = "Image courtesy of NASA/JHU APL/Carnegie Institution of Washington"
CREDIT_NASA = "Image courtesy of NASA"
CREDIT_MOSAIC = "Image: NASA/JHU APL/Carnegie Institution of Washington, ASU, USGS"
GRADE = "contrast(1.18) brightness(1.04)"
GRADE_GREY = "contrast(1.3) brightness(1.06)"
LIGHT_BG = "radial-gradient(ellipse at 30% 25%, #fbf8f1 0%, #f1ece1 55%, #e4ddcf 100%)"  # unused since v3.1
# v3.1: the saturated accent card (deep purple, white and yellow text), as ChartShot's "accent" theme draws it
ACCENT_BG = "radial-gradient(ellipse at 30% 25%, #5b3cd8 0%, #3b20a0 55%, #22106a 100%)"
ARCHIVE = "ksc_04s00216_messenger_preview_2004.mp4"  # 320x212, 12 fps; real-footage windows only (coordinator, 2026-12-18)
# a mid blue for the field-line and orbit-shift diagrams (echoes NASA's SVS magnetosphere): not a dark void, lines still read
FIELD_BG = "radial-gradient(ellipse at 50% 45%, #2a5e9e 0%, #1a467c 50%, #0f2e57 100%)"

# ---------------------------------------------------------------- word cues


def norm(w: str) -> str:  # as scripts/make_shot_cues.py
    return re.sub(r"[^a-z0-9']", "", w.lower().replace("’", "'"))


def word_ref(i: int) -> str:
    t = norm(WORDS[i][2])
    n = sum(1 for k in range(i + 1) if norm(WORDS[k][2]) == t)
    return f"{t}#{n}"


def ref_index(ref: str) -> int:
    m = re.fullmatch(r"(.+?)(?:#(\d+))?", ref)
    t, n = norm(m[1]), int(m[2] or 1)
    hits = [i for i, w in enumerate(WORDS) if norm(w[2]) == t]
    assert len(hits) >= n, ref
    return hits[n - 1]


SPEC_LINES: dict[str, str] = {}
for line in open(V5SPEC, encoding="utf-8"):  # the v1 pop names, already checked against the v5 take
    m = re.match(r"\s*([A-Za-z_]\w*)\s*=\s*(\S+)", line)
    if m and not line.lstrip().startswith("#") and not re.fullmatch(r"b\d+", m[1]):
        SPEC_LINES[m[1]] = m[2]


def B(t: float) -> str:
    """A shot start at t (mix seconds) as 'b<i>-<offset>': offset before the first word that starts after t."""
    i = next(k for k, w in enumerate(WORDS) if w[0] > t + 0.005 and norm(w[2]))
    name = f"b{i}"
    SPEC_LINES[name] = word_ref(i)
    return f"{name}-{WORDS[i][0] - t:.2f}"


def C(cue: str, extra: str = "") -> str:
    assert cue in SPEC_LINES, cue
    return cue + extra


def cue_at(name: str, word: str, near: float) -> str:
    """A new pop cue on the occurrence of `word` nearest to `near` seconds."""
    hits = [i for i, w in enumerate(WORDS) if norm(w[2]) == norm(word)]
    i = min(hits, key=lambda k: abs(WORDS[k][0] - near))
    assert abs(WORDS[i][0] - near) < 3.0, (word, near, WORDS[i])
    SPEC_LINES[name] = word_ref(i)
    return name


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


def swap_textures(o):
    """Real NASA discs replace the illustrated planet_t1 Earth and Mars everywhere."""
    if isinstance(o, dict):
        for k, v in o.items():
            if isinstance(v, str) and v.endswith("planet_t1_earth.png"):
                o[k] = EARTH_DISC
            elif isinstance(v, str) and v.endswith("planet_t1_mars.png"):
                o[k] = MARS_DISC
            else:
                swap_textures(v)
    elif isinstance(o, list):
        for v in o:
            swap_textures(v)


def v1(key: str, id_: str, t: float, diss: float | None, **over):
    s = copy.deepcopy(V1S[key])
    s["id"] = id_
    start_fields(s, t, diss)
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
    s.update({"src": src if src.startswith("spacerace_assets/") else D2 + src, "size": size, "fit": fit, "push": push,
              "focus": focus})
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


def chart(id_, t, diss, **kw):
    s = {"id": id_, "type": "chart"}
    start_fields(s, t, diss)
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


def molten(id_, t, diss, cy, px, spin_rate=0.1, spin_mul=1.4, tilt=0.25, x=960, **kw):
    """Full-frame molten metal (ScaleShot's makeMolten texture on one big ball). For a close horizon, tilt the ball's pole
    away from the camera (negative tilt) or off the frame: the texture pinches into a star at the pole."""
    s = {"id": id_, "type": "scale"}
    start_fields(s, t, diss)
    s.update({"stars": {"dx": {"rate": -3}, "fade": 0.6}, "cy": cy, "largestPx": px, "spin": {"base": 0.5, "rate": spin_rate},
              "tag": True, "bodies": [{"kind": "molten", "radiusKm": 2020, "x": x, "tiltX": tilt, "spinMul": spin_mul}]})
    s.update(kw)
    return add(s)


# ================================================================ 0:00 HOOK: one cinematic look, no text (times as v2)
if hero("crescent"):
    clip("H1 crescent rises out of the dark (hero)", 0.0, None, HERO["crescent"], 0.0)
else:
    v1("H1", "H1 crescent out of darkness (fallback for hero_crescent_rise)", 0.0, None)
still("H2 water ice, full frame (PIA19411)", 5.22, 0.26, "pia19411_water_ice_mercury.jpg", [4000, 2179],
      tw(1.0, 1.35, ease="inOutQuad"), [0.47, 0.53], filter=GRADE)
h3 = v1("H3", "H3 long push in, tight", 11.64, 0.46)
h3["view"].update({"cy": 600, "radiusPx": {"from": 560, "to": 960, "ease": "inQuad"}})
if hero("sunrise"):
    # 7.5 s at full speed; sun contact (2.5 s in) on the music drop at "When" (17.78 s): starts 1.85 s in, ends 22.81 s
    clip("H4 sunrise over the limb (hero), contact on the drop", 17.16, 0.5, HERO["sunrise"], 1.85, 1.0)
else:
    v1("H4", "H4 sunrise on the drop (fallback for hero_sunrise_limb)", 17.16, 0.5)
# a cut (not v2's dissolve) from the sunrise: the A8 v2 check saw a ghost double planet in that dissolve
v1("H5", "H5 mostly metal (cut open)", 22.45, None, tag=False)
clip("H6 two spacecraft: Mercury crossing the Sun (SDO 2016, BepiColombo stand-in)", 29.42, 0.44,
     "sdo_mercury_transit_2016_gsfc_m12268_4k_1080p.mp4", 34.0)
globe("T1 tease: down toward the core, a glint where the rock meets the metal (no text)", 37.2, 1.0,
      {"cx": 960, "cy": {"from": 1560, "to": 2700, "ease": "inQuad"}, "radiusPx": {"from": 1150, "to": 2550, "ease": "inQuad"},
       "yaw": {"base": 200, "rate": 1.5}, "tilt": 14, "roll": {"from": -3, "to": 2}, "sun": [0.55, 0.45, 0.7], "relief": 4,
       "expo": 0.95},
      sky=sky(0.5, 0.48, -6, 0.35, -4), vignette=0.5,
      flare={"x": 1180, "y": 610, "size": 70,
             "strength": {"keys": [["@start", 0], ["diamond1-0.35", 0], ["diamond1+0.15", 1.3], ["@end", 0.5]], "ease": "outQuad"}})

# ================================================================ 0:44 THE ICE
clip("I1 by day 430 C: Mercury crosses the Sun (SDO 2019 HMI), full frame", 44.0, None,
     "sdo_mercury_transit_2019_svs4763_hmi_visible.mp4", 1.0, 1.0, 1600, 1600, credit="Video courtesy of NASA/SDO",
     labels=[lab("~430 °C BY DAY", 80, 560, 48, C("c430"), box=True)])
clip("I2 permanent shadow at the north pole (SVS 11184)", 53.3, None, "svs11184_mercury_north_pole_shadowed_craters_540p.mp4",
     15.5, 0.95, credit="Video courtesy of NASA's Goddard Space Flight Center Scientific Visualization Studio",
     labels=[lab("PERMANENT SHADOW", 90, 980, 40, C("permanent"), box=True)])
v1("I3", "I3 Arecibo radar, 1991 (NSF dish photo)", 59.08, None, filter=GRADE)
# NASA KSC 2004 feature footage, clean-room window 62.1 to 65.8 s (its own cut at 63.7 s), slowed to 0.9 to fill the line
clip("I4a MESSENGER took a closer look: the spacecraft in the clean room, 2004 (KSC archival, framed inset)", 66.45, None,
     ARCHIVE, 62.1, 0.9, 1056, 700, backdrop="blur", frame=True, crop=1.12, filter="contrast(1.08) saturate(0.9)",
     credit="Video courtesy of NASA/KSC",
     labels=[lab("2004", 1488 - 20, 190 + 70, 40, "@start-0.4", anchor="end", box=True),
             lab("MESSENGER", 80, 990, 44, C("messenger1"), box=True)])
still("I4b nearly pure water ice: MESSENGER with its solar array open (KSC 04PD-1369)", 70.6, None,
      "ksc_04pd1369_messenger_solar_array_test.jpg", [3008, 2000], tw(1.04, 1.2, ease="inOutQuad"), [0.62, 0.45],
      labels=[lab("NEARLY PURE WATER ICE", 80, 990, 40, C("buried1"), box=True)])
# Mercury is a 2-pixel speck at (1157, 952) of 2507: on screen (886, 309) at the cover fit; the push holds it there
still("I5 Washington, D.C.: more than 2 miles thick (Mercury transit 2019, pushed in with a reticle)", 74.45, None,
      "nhq201911110002_mercury_transit_2019_washington_monument.jpg", [2507, 2507], tw(1.0, 2.4, ease="inOutQuad"),
      [886 / 1920, 309 / 1080], credit="Image courtesy of NASA/Bill Ingalls",
      labels=[lab("MERCURY", 1200, 228, 40, "@start+1.4", box=True, pointer={"from": [1190, 222], "to": [886, 309], "ring": 26}),
              lab("MORE THAN 2 MILES THICK", 960, 990, 48, C("two_mi"), anchor="middle", box=True)])

# ================================================================ 1:22 WEIGHING MERCURY
w1 = v1("W1", "W1 weigh Mercury: small beside Earth (to scale, real Apollo 17 Earth, filling the frame)", 82.0, None)
w1["planets"][0].update({"r": 199, "cx": 1470, "cy": 600})
w1["planets"][0]["labels"] = [
    {"text": "MERCURY", "dy": 276, "size": 44, "at": C("small"), "box": True},
    {"text": "RADIUS 2,440 KM", "dy": 330, "size": 32, "at": C("small", "+0.2"), "box": True}]
w1["planets"][1].update({"r": 520, "cy": 520, "cx": 640})
w1["planets"][1]["labels"] = []
w1.pop("note", None)
w1["labels"] = [lab("SHOWN TO SCALE", 1840, 80, 34, "@start-0.4", anchor="end", box=True),
                lab("EARTH", 40, 950, 44, C("small"), box=True),
                lab("RADIUS 6,371 KM", 40, 1005, 32, C("small", "+0.2"), box=True)]
w2 = v1("W2", "W2 density of the 8 planets, then something heavy inside? (accent card, planet discs)", 88.62, 0.35,
        zoom=tw(1.0, 1.08))
for k in ("title", "note", "stagger"):
    w2.pop(k, None)
DISC = {"MERCURY": "#9b9a98", "VENUS": "#e4c88e", "EARTH": "#3f7fd8", "MARS": "#c4532f", "JUPITER": "#d6b089",
        "SATURN": "#e8d39c", "URANUS": "#9fd7e0", "NEPTUNE": "#4a6fd8"}
for b in w2["bars"]:
    b["marker"] = {"kind": "disc", "color": DISC[b["name"]], "r": 30}
populated(w2["bars"])
w2.pop("axisLabel", None)
w2.update({"theme": "accent", "heading": "DENSITY, KG/M³", "headingAt": "@start-0.4", "max": 6000,
           "ticks": [0, 2000, 4000, 6000], "source": "NASA planetary fact sheet",
           "labels": [lab("SOMETHING HEAVY INSIDE?", 1840, 150, 44, C("heavy", "-0.5"), anchor="end", box=True)]})
still("W4a you can't drill into a planet, but you can orbit it: MESSENGER's night liftoff (KSC 04PD-1628), strong push",
      99.42, None, "ksc_04pd1628_messenger_liftoff.jpg", [2185, 3000], tw(2.44, 3.3, ease="inQuad"), [0.5, 0.86], fit="height",
      credit=CREDIT_NASA, filter=GRADE, labels=[lab("MESSENGER, 2004", 80, 990, 40, C("drill"), box=True)])
if hero("orbit"):
    clip("W4b MESSENGER circles Mercury (hero orbit)", 102.93, None, HERO["orbit"], 0.0,
         title={"text": "MESSENGER", "at": C("messenger2")})
else:
    w4 = v1("W4", "W4b MESSENGER's long orbit, tugs on every pass (fallback for hero_messenger_orbit)", 102.93, None)
    w4["planet"].update({"cx": 720, "cy": 600, "radiusPx": 230, "expo": 1.1})
    w4["orbits"][0].update({"a": 2.5, "c": 1.5})
still("W6 add up the tiny tugs: MESSENGER's gravity map (SVS 4258), full frame", 110.81, None, "svs4258_mercury_gravity_mascons.jpg",
      [2400, 3000], tw(1.05, 1.22, ease="linear"), [0.55, 0.45], filter=GRADE,
      credit="Image courtesy of NASA's Scientific Visualization Studio",
      labels=[lab("GRAVITY MAP", 1460, 540, 44, C("map1"), box=True)])

# ================================================================ 1:56 THE REVEAL (approved pilot shots, unchanged)
v1("P1", "P1 slice and ruler", 115.5, 0.5)
p3 = v1("P3", "P3 core vs Moon (detailed molten texture)", 126.92, 0.36, moltenDetail=True)
p3["bodies"][0]["tiltX"] = 0.0  # the texture's pole on the top limb, edge-on (it pinches into a star when seen)
v1("P4", "P4 rocky shell", 130.94, 0.38)
v1("P5", "P5 LA to Vegas", 138.64, 0.3)
v1("P6", "P6 Earth vs Mercury sections", 141.24, 0.26)
v1("P7", "P7 cannonball (slice flies back)", 144.92, 0.34)

# ================================================================ 2:30 THE SOLID HEART
ht1 = v1("HT1", "HT1 that cannonball has layers? tracking data and spin wobbles (tight)", 150.3, 0.6)
ht1["view"].update({"cy": 640, "radiusPx": {"from": 600, "to": 650, "ease": "linear"}})
ht1["labels"] = [lab("SPIN WOBBLES (EXAGGERATED)", 960, 1000, 40, C("tiny2", "-0.4"), anchor="middle", box=True)]
# v3.1: NASA's own 2019 cutaway carries "something solid in the very middle" (frees a cutaway beat for F6b)
still("HT2 something solid in the very middle: NASA's 2019 cutaway (GSFC), pushing into the inner core", 158.94, None,
      "gsfc2019_mercury_interior_sliced.png", [1600, 1610], tw(1.1, 1.38, ease="inOutQuad"), [0.46, 0.55], fit="height",
      credit="Image courtesy of NASA/GSFC",
      labels=[lab("~2,000 KM ACROSS", 1840, 990, 44, C("k2000"), anchor="end", box=True)])
chart("HT3 nearly the size of Earth's solid core, in a planet a third as wide (accent card)", 165.22, None, kind="bars",
      theme="accent", area=[420, 300, 1080, 500], max=5000, ticks=[0, 1000, 2000, 3000, 4000, 5000], zoom=tw(1.0, 1.06),
      heading="SOLID INNER CORES, KM ACROSS", headingAt="@start-0.4", source="NASA; Genova et al. 2019",
      bars=populated([{"name": "MERCURY'S", "sub": "SOLID CORE", "value": 2000, "valueText": "~2,000", "highlight": True,
                       "marker": {"kind": "disc", "color": "#ffb347", "r": 34}},
                      {"name": "EARTH'S", "sub": "SOLID CORE", "value": 2440, "valueText": "~2,400",
                       "marker": {"kind": "disc", "color": "#ffb347", "r": 40}},
                      {"name": "MERCURY", "sub": "WHOLE PLANET", "value": 4880, "valueText": "4,880",
                       "marker": {"kind": "disc", "color": DISC["MERCURY"], "r": 44}}]))
# 2D cross-section, Mercury's look (core 0.85, solid inner core 0.42 of the radius): the three layers with pointers
add({"id": "HT4 solid iron heart, molten metal, thin skin of rock (2D cross-section, three layers)", "type": "sections",
     "start": B(172.1), "dissolveIn": 0.4, "stars": {"dx": {"rate": -4}, "fade": 0.5}, "cy": 540, "r": 440,
     "zoom": tw(1.0, 1.05), "discs": [{"look": "mercury", "cx": 1260}], "tag": True,
     "labels": [lab("SOLID IRON HEART", 90, 300, 44, C("solid2"), box=True, pointer={"from": [560, 292], "to": [1260, 540]}),
                lab("WRAPPED IN MOLTEN METAL", 90, 560, 40, C("wrapped1"), box=True, pointer={"from": [690, 552], "to": [1060, 736]}),
                lab("THIN SKIN OF ROCK", 90, 820, 40, C("wrapped2"), box=True, pointer={"from": [530, 812], "to": [944, 856]})]})
ht5 = v1("HT5", "HT5 a magnetic field grows out of Mercury (bigger, lines from the start)", 178.54, 0.32)
ht5["planets"][0].update({"r": 330})
ht5["planets"][0]["field"].update({"lines": 5, "reach": 3.0, "opacity": 1.0, "width": 3.4, "drawAt": "@start-0.4", "drawDur": 1.8})

# ================================================================ 3:03 THE LOPSIDED FIELD
clip("F1 only two make their own field: Mercury's magnetosphere (SVS 4954)", 183.36, None,
     "svs4954_mercury_magnetosphere_solar_wind_noulf.mp4", 22.0, credit="Video courtesy of NASA's Scientific Visualization Studio")
molten("F2 powered by churning molten metal (full-frame molten, detailed)", 190.29, None, 540, 760, 0.12, 1.5, 0.3,
       moltenDetail=True)
chart("F3 weak: about 1% of Earth's (planet discs, opens populated)", 194.12, None, kind="bars",
      area=[520, 250, 880, 600], max=160, ticks=[0, 50, 100, 150], zoom=tw(1.0, 1.06),
      axisLabel="FIELD STRENGTH, % OF EARTH'S", title={"text": "A WEAK FIELD", "at": "@start+0.2"},
      bars=populated([{"name": "EARTH", "value": 100, "valueText": "100%", "marker": {"kind": "disc", "color": DISC["EARTH"], "r": 56}},
                      {"name": "MERCURY", "value": 1, "valueText": "~1%", "highlightAt": C("pct1"),
                       "marker": {"kind": "disc", "color": DISC["MERCURY"], "r": 56}}]))
f4a = v1("F4a", "F4a lopsided: magnetic equator 484 km north (bigger, boxed labels, cut not dissolve)", 198.63, None)
f4a["planets"][0].update({"cx": 700, "r": 250})
f4a["background"] = FIELD_BG
for l in f4a["planets"][0]["labels"]:
    l["box"] = True
    l["dx"] = 660
chart("F4b north 3.4x stronger than south (accent card)", 208.14, None, kind="bars", theme="accent",
      area=[560, 300, 800, 520], max=4, ticks=[0, 1, 2, 3, 4], zoom=tw(1.0, 1.06),
      heading="NORTH: 3.4× STRONGER", headingAt="@start-0.4", axisLabel="SURFACE FIELD (SOUTH POLE = 1)",
      source="Anderson et al. 2011, Science",
      bars=populated([{"name": "NORTH POLE", "value": 3.4, "valueText": "3.4×", "highlightAt": C("three")},
                      {"name": "SOUTH POLE", "value": 1, "valueText": "1×"}]))
v1("F5", "F5 old: magnetized crust (SVS 4312 still)", 212.43, None,
   labels=[lab("MAGNETIZED CRUST", 90, 190, 44, C("magnetized"), box=True),
           lab("3.7 TO 3.9 BILLION YEARS AGO", 90, 260, 36, C("already"), box=True)])
v1("F6a", "F6a an engine like Earth's? (Earth vs Mercury sections, restored from v1)", 219.27, None, r=300, cy=470)
v1("F6b", "F6b still molten, still moving (cutaway dive to the liquid core)", 225.12, 0.28)

# ================================================================ 3:53 A SHRINKING PLANET
still("S1a heat leaking away, insides cooled (MESSENGER global mosaic, grey)", 232.64, 0.8, "usgs_mdis_global_665m_4k_grey.jpg",
      [4096, 2048], tw(2.2, 2.45, ease="linear"), [0.5, 0.8], filter=GRADE_GREY, credit=CREDIT_MOSAIC)
still("S1b the whole planet tightens: Mariner 10's Mercury, pulling back (PIA03104)", 238.76, None,
      "pia03104_mariner10_mercury_outbound_mosaic.jpg", [2209, 3303], tw(0.96, 0.82, ease="inOutQuad"),
      [0.5, 0.95], fit="height", credit="Image courtesy of NASA/JPL")
s2 = v1("S2", "S2 cliffs up to a mile high; scientists still argue (PIA18151 contraction map, full frame)", 242.99, None,
        fit="cover", push=tw(1.45, 1.6, ease="inOutQuad"), focus=[0.5, 0.1],
        filter="invert(1) hue-rotate(180deg) saturate(1.7) contrast(1.15)")  # v3.1: a dark map, not a white PDF
s2["labels"] = [lab("CLIFFS UP TO 1 MILE HIGH", 90, 150, 44, C("mile1"), box=True),
                lab("HUNDREDS OF MILES LONG", 90, 215, 36, C("hundreds"), box=True)]
# v3.1: the accent card, so the inverted (dark) PIA18151 map is not followed by a third dark frame
s3 = v1("S3", "S3 how much smaller? (estimates, opens populated, accent card)", 250.46, None, zoom=tw(1.0, 1.06), theme="accent")
s3.pop("dissolveIn", None)
populated(s3["bars"], keep_cued=("NISHIYAMA ET AL. 2026",))
still("S4 rough terrain hides some of it (SVS 30820 topography)", 256.4, None, "svs30820_mercury_global_topography_color.png",
      [3840, 2160], tw(1.04, 1.24, ease="inOutQuad"), [0.55, 0.5], fit="width", credit=CREDIT_NASA,
      labels=[lab("ROUGH TERRAIN HIDES SOME SHRINKING", 960, 1000, 40, C("rough"), anchor="middle", box=True)])
# S5a (v3.1): cropped clean inside the figure's sharp inset, picture x 0.57 to 0.97, y 0.12 to 0.345: the young scarp and
# NASA's two arrows whole, no paper border, no context box (focus = the screen point that stays put, at push 2.5).
s5a = v1("S5a", "S5a small young cliffs, still contracting (NASA 2016 image, full frame)", 263.38, None,
         fit="cover", push=tw(2.5, 2.56, ease="linear"), focus=[0.95, -0.293], filter="contrast(1.25) brightness(1.04)")
s5a["labels"] = [lab("SMALL, YOUNG CLIFFS (2016)", 90, 905, 44, C("small2"), box=True),
                 lab("STILL CONTRACTING TODAY?", 90, 970, 36, C("suggest"), box=True)]
still("S5b like Earth, a surface still on the move (USGS MESSENGER elevation model as relief, full frame)", 272.23, None,
      "usgs_mercury_dem_665m_v2_4k_16bit_lon0center.png", [4096, 2048], tw(1.7, 1.9, ease="linear"), [0.62, 0.72],
      filter="contrast(1.45) brightness(0.92) sepia(0.25)", credit="Elevation: USGS Astrogeology; NASA/JHU APL/Carnegie",
      labels=[lab("STILL ON THE MOVE", 90, 980, 44, C("like_earth", "+0.6"), box=True)])

# ================================================================ 4:37 THE HOLLOWS
# the hollows v2 pointed at: (0.424, 0.65) of the picture = (814, 829) on screen at the cover fit
still("Ho1 the hollows, house-sized to over a mile (PIA16426, full frame)", 276.61, None, "pia16426_hollowed_hills.png",
      [1020, 1024], tw(1.0, 1.18, ease="linear"), [0.62, 0.5], filter="contrast(1.22) brightness(1.08)", credit=CREDIT_APL,
      labels=[lab("HOLLOWS", 60, 520, 60, C("hollows"), box=True, pointer={"from": [330, 540], "to": [814, 829], "ring": 46}),
              lab("~60 FT ACROSS", 1500, 330, 40, C("some1"), box=True),
              lab("OVER 1 MILE ACROSS", 1500, 400, 34, C("some2", "-0.25"), box=True)])
ho3 = v1("Ho3", "Ho3 not seen on any other world visited (real Moon, Mars, Mercury; bigger)", 288.59, None)
for p, cx in zip(ho3["planets"], (400, 960, 1520)):
    p.update({"cx": cx, "cy": 460, "r": 200})
    for l in p.get("labels", []):
        l["box"] = True
        l["dy"] = {235: 278, 285: 330}.get(l["dy"], l["dy"])
still("Ho4 among the youngest features (USGS MESSENGER colour mosaic, full frame)", 292.47, None,
      "usgs_mdis_global_color_665m_8k.jpg", [8192, 4096], tw(2.2, 2.6, ease="linear"), [0.3, 0.75],
      filter="contrast(1.15) saturate(1.35)", credit=CREDIT_MOSAIC,
      labels=[lab("AMONG THE YOUNGEST FEATURES", 90, 180, 40, C("youngest"), box=True, outAt=C("something_ev", "-0.4")),
              lab("ROCK SLOWLY EVAPORATING?", 90, 180, 40, C("something_ev"), box=True)])
clip("Ho5 that's odd: the Sun's heat, close by (SDO 2019, AIA 193), with the ? badge", 301.09, None,
     "sdo_mercury_transit_2019_svs4763_aia193.mp4", 0.15, 1.0, 1700, 1700, credit="Video courtesy of NASA/SDO",
     filter="brightness(1.9) contrast(1.1) saturate(1.15)",
     labels=[lab("?", 1730, 300, 190, C("odd"), anchor="middle")])

# ================================================================ 5:09 THE DIAMOND LAYER
dark = cue_at("unusually_d0", "unusually", 313.6)
v1("D1", "D0 unusually dark (PIA17386 enhanced colour map)", 309.48, None,
   labels=[lab("UNUSUALLY DARK", 90, 980, 44, C(dark), box=True)])
if hero("lowpass"):
    clip("D1 MESSENGER's final low passes (hero low pass)", 315.2, None, HERO["lowpass"], 0.0,
         labels=[lab("FINAL LOW PASSES, 2015", 90, 980, 40, "@start+0.5", box=True)])
else:
    globe("D1 MESSENGER's final low passes (fallback for hero_messenger_lowpass: low surface pass)", 315.2, None,
          {"cx": 960, "cy": 2900, "radiusPx": 2600, "yaw": {"base": 300, "rate": -2.5}, "tilt": 4, "roll": {"from": 2, "to": -2},
           "sun": [0.85, 0.35, 0.35], "relief": 6, "expo": 0.9},
          sky=sky(0.66, 0.46, 6, 0.4, 5), vignette=0.5,
          labels=[lab("FINAL LOW PASSES, 2015", 90, 980, 40, "@start+0.5", box=True)])
molten("D3 graphite, the stuff in a pencil; a crust on a magma ocean (molten horizon, detailed)", 320.99, None, 1650, 1350,
       0.06, 1.0, -1.2, moltenDetail=True, title={"text": "YOUNG MERCURY", "at": C("crust2", "-0.3")},
       labels=[lab("GRAPHITE", 90, 150, 60, C("graphite"), box=True, outAt=C("crust2", "-0.5")),
               lab("AS IN A PENCIL", 90, 225, 36, C("graphite", "+0.4"), box=True, outAt=C("crust2", "-0.5")),
               lab("ANCIENT GRAPHITE CRUST", 90, 150, 40, C("crust2"), box=True),
               lab("FLOATED ON A MAGMA OCEAN", 90, 215, 36, C("ocean"), box=True)])
chart("D4 the 2024 study (accent card)", 332.09, None, theme="accent", bars=[], zoom=tw(1.0, 1.05),
      heading="THE 2024 STUDY", headingAt="@start-0.4",
      subheading="A DIAMOND-BEARING CORE-MANTLE BOUNDARY ON MERCURY", subheadingAt="@start-0.4",
      source="Xu et al., Nature Communications 15, 5061 (2024)")
# a close-up of the same painted cross-section: radius 900, so the core boundary (0.85 R) arcs across the frame
add({"id": "D5a where the rock meets the metal: 50,000x the air pressure, recreated in the lab (2D cross-section, close)",
     "type": "sections", "start": B(336.89), "stars": {"dx": {"rate": -4}, "fade": 0.5}, "cy": 1000, "r": 900,
     "zoom": tw(1.0, 1.06), "discs": [{"look": "mercury", "cx": 1450}], "tag": True,
     "labels": [lab("WHERE ROCK MEETS METAL", 90, 220, 40, C("right_where"), box=True,
                    pointer={"from": [690, 212], "to": [909, 459]}),
                lab("OVER 50,000× AIR PRESSURE", 90, 880, 44, C("k50000"), box=True),
                lab("5.4 TO 5.8 GPA", 90, 945, 34, C("k50000", "+0.3"), box=True)]})
# v3.1: a card, not v2's two dots on an axis (the A8 v2 check)
chart("D5b recreated in the lab and modeled the rest (accent card)", 343.71, None, theme="accent", bars=[],
      zoom=tw(1.0, 1.06), heading="RECREATED IN THE LAB", headingAt="@start-0.4",
      subheading="THEN MODELED THE REST", subheadingAt=C("recreated", "+1.2"), source="Xu et al. 2024, Nature Communications")
d6 = v1("D6", "D6 diamond comes out of the metal, then down to the layer (one cutaway beat)", 347.02, 0.42)
d6["view"].update({
    "cx": {"keys": [["@start", 900], ["diamond3+0.6", 880], ["k15-0.3", 1000]], "ease": "inOutQuad"},
    "cy": {"keys": [["@start", 560], ["diamond3+0.6", 560], ["k15-0.3", 1180]], "ease": "inOutQuad"},
    "radiusPx": {"keys": [["@start", 440], ["diamond3+0.6", 470], ["k15-0.3", 1150]], "ease": "inOutQuad"},
    "yaw": {"keys": [["@start", -50], ["diamond3+0.6", -40], ["k15-0.3", -40]], "ease": "inOutQuad"}})
d6["diamondBand"]["sparkleAt"] = [C("diamond3"), C("k15")]
d6["labels"][1]["outAt"] = C("k15", "-1.0")
d6["labels"] += [lab("~15 TO 18 KM THICK", 90, 130, 46, C("k15"), box=True),
                 lab("(± 10.6 KM)", 90, 195, 34, C("k15", "+0.3"), box=True)]
d8 = v1("D8", "D8 a few km to nearly 30 (two models, opens populated)", 360.95, None, zoom=tw(1.0, 1.06))
d8.pop("dissolveIn", None)
populated(d8["bars"], keep_cued=("EITHER WAY",))
chart("D9 thicker than the ocean is deep: Everest and the Challenger Deep beside the layer (accent card)", 370.56, None,
      kind="bars", theme="accent", area=[420, 300, 1080, 500], max=20, ticks=[0, 5, 10, 15, 20], axisLabel="KM",
      zoom=tw(1.0, 1.06), heading="THICKER THAN THE OCEAN IS DEEP", headingAt="@start-0.4",
      source="Diamond layer: Xu et al. 2024 · ocean depth: NOAA · Everest: 8,849 m",
      bars=populated([{"name": "DIAMOND LAYER", "sub": "MODEL A", "value": 14.9, "highlight": True, "valueText": "~15 KM"},
                      {"name": "DIAMOND LAYER", "sub": "MODEL B", "value": 18.3, "highlight": True, "valueText": "~18 KM"},
                      {"name": "DEEPEST OCEAN", "sub": "CHALLENGER DEEP", "value": 10.935, "valueText": "10.9 KM",
                       "marker": {"kind": "trench", "color": "#9fd0ff", "r": 34}},
                      {"name": "EVEREST", "sub": "HEIGHT", "value": 8.849, "valueText": "8.8 KM",
                       "marker": {"kind": "mountain", "color": "#c9c3d8", "r": 34}}]))
globe("D10 buried 400 km down, on the planet closest to the Sun (sunlit surface)", 375.02, None,
      {"cx": 960, "cy": 1650, "radiusPx": {"from": 1350, "to": 1420, "ease": "linear"}, "yaw": {"base": 120, "rate": 1.2},
       "tilt": 10, "roll": -2, "sun": [0.35, 0.55, 0.75], "relief": 5, "expo": 0.95},
      sky=sky(0.52, 0.47, 10, 0.35, -5), vignette=0.45,
      glare=tw(0.0, 0.4, C("planet_closest"), C("sun2", "+0.6")),
      flare={"x": 1640, "y": 170, "size": 70, "strength": tw(0.25, 0.95, C("planet_closest"), C("sun2", "+0.6"))},
      labels=[lab("BURIED ~400 KM DOWN", 90, 150, 44, C("k400b"), box=True),
              lab("UNDER SOLID ROCK", 90, 215, 36, C("under"), box=True),
              lab("THE DIAMONDS ARE SAFE", 90, 980, 40, C("diamonds", "-0.3"), box=True)])
# v3.1: not the v3 blue layout again (the check saw F4a twice): a close crop, the planet half out of frame on the left,
# the lines sweeping across the dark frame
d12 = v1("D12b", "D12 diamond carries heat; could affect the magnetic field (close crop, field sweeping across)", 384.85, None)
d12["planets"][0].update({"r": 560, "cx": 170, "cy": 600})
d12["planets"][0]["field"].update({"lines": 6, "inner": 1.25, "reach": 2.6, "planes": 1, "width": 3.6, "opacity": 0.95,
                                   "drawAt": "@start-2.5", "drawDur": 1.2})
d12["labels"] = [lab("DIAMOND CARRIES HEAT VERY WELL", 1840, 150, 40, C("carries", "-0.3"), anchor="end", box=True),
                 lab("COULD AFFECT THE MAGNETIC FIELD", 1840, 990, 40, C("affect", "-0.4"), anchor="end", box=True)]
chart("D13 a model, not a measurement (accent card)", 395.41, None, theme="accent", bars=[], zoom=tw(1.0, 1.06),
      heading="A MODEL, NOT A MEASUREMENT", headingAt="@start-0.4",
      subheading="LAB EXPERIMENTS AND CAREFUL ASSUMPTIONS", subheadingAt=C("model", "+0.6"),
      source="Xu et al. 2024, Nature Communications")

# ================================================================ 6:44 WHY SO MUCH METAL?
planets_y1 = cue_at("planets_y1", "planets", 410.1)
# v3.1: a real picture carries the chapter title (the USGS colour mosaic, 4K file, a region away from Ho4's)
still("Y1 why is Mercury built like this? (USGS MESSENGER colour mosaic, southern hemisphere, bold title)", 404.18, 0.6,
      "usgs_mdis_global_color_665m_4k.jpg", [4096, 2048], tw(2.4, 2.6, ease="linear"), [0.774, 0.77],
      filter="saturate(1.7) contrast(1.15)", credit="Image: NASA/JHUAPL/CIW, USGS",
      title={"text": "WHY SO MUCH METAL?", "at": "@start-0.4"},
      labels=[lab("PLANETS AREN'T SUPPOSED TO COME OUT THIS WAY", 960, 990, 40, C(planets_y1), anchor="middle", box=True)])
add({"id": "P8 a giant impact? (hot, full frame: head-on, the mantle stripped)", "type": "scenarioImpact", "look": "hot",
     "start": B(412.19), "stars": {"fade": 0.5}, "cx": 960, "cy": 600, "r": 400, "coreR": 225,
     "hit": C("slammed", "+0.1"), "blast": C("blasted"),
     "impactor": {"from": [2150, -180], "r": 175, "aim": [0.62, -0.55]}, "chunks": 180, "spray": [-0.9, 1.9],
     "zoom": tw(1.0, 1.12), "shake": 16,
     "labels": [lab("YOUNG MERCURY", 960, 1045, 36, "@start+0.15", anchor="middle", box=True, outAt=C("blasted")),
                lab("MOSTLY IRON LEFT", 960, 1045, 36, C("blasted", "+0.1"), anchor="middle", box=True)],
     "title": {"text": "A GIANT IMPACT?", "at": "@start-0.4"}})
v1("P9", "P9 born farther out (blue ground)", 418.24, None, background=FIELD_BG)
# glancing: the impactor comes in along the tangent at the upper-right limb and flies on to the top left
add({"id": "Y2 hit-and-run? (hot, full frame: a glancing hit, the impactor flies on with a plume)", "type": "scenarioImpact",
     "look": "hot", "start": B(423.45), "stars": {"fade": 0.5, "dx": {"rate": -6}}, "cx": 820, "cy": 560, "r": 330,
     "coreR": 245, "hit": C("hit", "+0.05"), "blast": C("collisions"),
     "impactor": {"from": [2243, 1137], "r": 120, "aim": [0.566, -0.824]},
     "run": {"to": [-147, -504], "r": 105, "dur": 1.6}, "chunks": 150, "spray": [2.1, 3.0], "zoom": tw(1.0, 1.08), "shake": 10,
     "labels": [lab("YOUNG MERCURY", 820, 1000, 36, "@start+0.15", anchor="middle", box=True)],
     "title": {"text": "HIT-AND-RUN?", "at": "@start-0.4"}})
clip("Y3a never about violence: the Sun, calm (SDO 2019, AIA 304), full frame", 426.55, None,
     "sdo_mercury_transit_2019_svs4763_aia304.mp4", 1.0, 1.0, 1700, 1700, credit="Video courtesy of NASA/SDO",
     filter="brightness(2.6) contrast(1.15) saturate(1.2)")
v1("Y3b", "Y3b iron sorted by magnetism (blue ground)", 433.35, None, background=FIELD_BG)
clue = cue_at("messenger_clue", "messenger", 444.24)
still("Y5 remember the hollows? MESSENGER found another clue (the spacecraft in the clean room, KSC 04PD-0433)", 440.18, None,
      "ksc_04pd0433_messenger_cleanroom_reveal.jpg", [1995, 3000], tw(1.0, 1.16, ease="linear"), [0.45, 0.42], filter=GRADE,
      labels=[lab("ANOTHER CLUE", 80, 990, 44, C(clue), box=True)])
add({"id": "Y6 potassium against thorium: a mix like the other rocky planets (accent lineup, real discs)", "type": "fieldLines",
     "start": B(446.17), "background": ACCENT_BG, "zoom": tw(1.0, 1.04),
     "planets": [{"kind": "globe", "map": MAP, "cx": 420, "cy": 520, "r": 230,
                  "view": {"yaw": {"base": 30, "rate": 4}, "tilt": 0, "sun": [-0.35, 0.3, 0.88]},
                  "labels": [{"text": "MERCURY", "dy": 300, "size": 40, "at": "@start-0.4", "box": True}]},
                 {"kind": "image", "map": EARTH_DISC, "cx": 960, "cy": 520, "r": 230,
                  "labels": [{"text": "EARTH", "dy": 300, "size": 40, "at": "@start-0.4", "box": True}]},
                 {"kind": "image", "map": MARS_DISC, "cx": 1500, "cy": 520, "r": 230,
                  "labels": [{"text": "MARS", "dy": 300, "size": 40, "at": "@start-0.4", "box": True}]}],
     "labels": [lab("POTASSIUM VS THORIUM", 960, 130, 56, C("potassium"), anchor="middle", box=True),
                lab("NOT HIGHLY DEPLETED", 960, 960, 44, C("mix"), anchor="middle", box=True),
                lab("NOT TO SCALE", 1840, 1040, 24, "@start+0.3", anchor="end", box=True)]})
# v3.1: the violent story shown once more, from the other side, and ruled out (a third impact, not a copy of P8 or Y2)
add({"id": "Y7 rules out some of the hottest, most violent stories (hot impact from the lower left, labelled ruled out)",
     "type": "scenarioImpact", "look": "hot", "start": B(454.09), "stars": {"fade": 0.5, "dx": {"rate": 5}},
     "cx": 1240, "cy": 560, "r": 360, "coreR": 220, "hit": C("whatever", "+0.3"), "blast": C("held"),
     "impactor": {"from": [140, 1160], "r": 150, "aim": [-0.72, 0.5]}, "chunks": 170, "spray": [3.0, 4.5],
     "zoom": tw(1.05, 1.15), "shake": 12,
     "labels": [lab("SOME HOT, VIOLENT IDEAS", 90, 150, 44, C("rules", "-0.6"), box=True),
                lab("RULED OUT", 90, 225, 60, C("rules"), box=True)]})
v1("P10", "P10 MESSENGER departing (PIA11412), nobody knows yet (scaled up, lifted)", 462.38, None, playbackRate=0.6,
   width=2600, height=1462, filter="brightness(1.4) contrast(1.08)")

# ================================================================ 7:45 TWO SPACECRAFT, AND THE PAYOFF
still("E1 we may soon know a lot more; first orbiters since 2015 (MESSENGER on its Delta II, KSC 04PD-1622)", 465.39, None,
      "ksc_04pd1622_delta2_messenger_on_pad_17b.jpg", [3008, 2000], tw(1.0, 1.2, ease="linear"), [0.5, 0.42], filter=GRADE,
      labels=[lab("FIRST ORBITERS SINCE 2015", 80, 990, 40, C("first2"), box=True)])
chart("E2 BepiColombo: launched Oct 2018, eight years getting there (accent timeline)", 473.01, None,
      kind="range", theme="accent", min=0, max=9, ticks=[0, 2, 4, 6, 8], zoom=tw(1.0, 1.06),
      axisLabel="YEARS AFTER LAUNCH", heading="BEPICOLOMBO", headingAt=C("bepi"),
      subheading="ESA AND JAXA", subheadingAt=C("europe"), source="ESA / JAXA",
      bars=populated([{"name": "LAUNCH", "value": 0.02, "valueText": "20 OCT 2018"},
                      {"name": "THE JOURNEY", "min": 0, "max": 8.1, "at": C("spent", "-0.2"), "highlight": True,
                       "valueText": "8 YEARS"}], keep_cued=("THE JOURNEY",)))
e3 = v1("E3", "E3 in orbit 21 Nov, split in two 9 Dec (closer, brighter)", 479.98, None)
e3["planet"].update({"cx": 800, "cy": 560, "radiusPx": {"from": 390, "to": 410}, "sun": [-0.35, 0.35, 0.87], "expo": 1.15})
e3["orbits"][0].update({"a": 1.3})
e3["orbits"][1].update({"a": 1.85, "c": 0.7})
e3["labels"] = [lab("IN ORBIT SINCE 21 NOV 2026", 1840, 960, 36, C("nov21"), anchor="end", box=True, outAt=C("dec9", "-0.3")),
                lab("SEPARATED 9 DEC 2026", 1840, 960, 36, C("dec9"), anchor="end", box=True),
                lab("ESA · MPO", 1240, 880, 38, C("mpo"), box=True),
                lab("JAXA · MIO", 1440, 200, 38, C("mpo", "+0.4"), box=True)]
if hero("flyover"):
    clip("E4a the second mission ever to orbit: MESSENGER was the first (hero flyover)", 489.5, None, HERO["flyover"], 0.0,
         labels=[lab("THE FIRST: MESSENGER", 80, 990, 44, C("second2"), box=True)])
else:
    still("E4a the second mission ever to orbit: MESSENGER was the first (KSC 04PD-0433, fallback for the flyover)", 489.5,
          None, "ksc_04pd0433_messenger_cleanroom_reveal.jpg", [1995, 3000], tw(1.0, 1.16, ease="linear"), [0.45, 0.42],
          labels=[lab("THE FIRST: MESSENGER", 80, 990, 44, C("second2"), box=True)])
e4 = v1("E4", "E4b the first with two spacecraft (closer, brighter)", 492.5, None)
e4["planet"].update({"cx": 1040, "cy": 540, "radiusPx": {"from": 360, "to": 345}, "expo": 1.15})
e4["orbits"][0].update({"a": 1.35})
e4["orbits"][1].update({"a": 1.95, "c": -0.8})
e4["labels"] = [lab("ESA · MPO", 1300, 800, 34, "@start+0.2", box=True), lab("JAXA · MIO", 260, 300, 34, "@start+0.4", box=True),
                lab("1ST WITH TWO SPACECRAFT AT ONCE", 110, 990, 40, C("first3"), box=True)]
still("E5a from April, MPO picks up where MESSENGER left off (KSC 04PD-1437)", 495.37, None,
      "ksc_04pd1437_messenger_propellant_loading.jpg", [3008, 2000], tw(1.0, 1.18, ease="linear"), [0.42, 0.45],
      labels=[lab("SCIENCE FROM APRIL 2027", 80, 990, 44, C("april"), box=True)])
e5 = v1("E5", "E5b MPO maps the gravity in far more detail, and the wobble in its spin (closer, brighter)", 498.74, None)
e5["planet"].update({"cx": 900, "cy": 560, "radiusPx": {"from": 420, "to": 450}, "expo": 1.1})
e5["labels"] = [lab("ESA · MPO", 1500, 260, 38, "@start-0.4", box=True),
                lab("GRAVITY IN FAR MORE DETAIL", 960, 1000, 40, C("map2"), anchor="middle", box=True, outAt=C("measure", "-0.9")),
                lab("AND THE WOBBLE IN ITS SPIN", 960, 1000, 40, C("measure", "-0.5"), anchor="middle", box=True)]
add({"id": "E7 how big is the solid core? the measured range; sharper core, sharper diamond estimate (sections)",
     "type": "sections", "start": B(509.39),
     "stars": {"dx": {"rate": -4}, "fade": 0.5}, "cy": 470, "r": 230, "zoom": tw(1.0, 1.06),
     "discs": [{"look": {"core": 0.85, "inner": 0.255, "mantle": ["#2b2420", "#40362f", "#5a4f46"]}, "cx": 420,
                "labels": [{"text": "30%", "dy": 80, "size": 48}]},
               {"look": {"core": 0.85, "inner": 0.425, "mantle": ["#2b2420", "#40362f", "#5a4f46"]}, "cx": 960,
                "labels": [{"text": "50%", "dy": 80, "size": 48}]},
               {"look": {"core": 0.85, "inner": 0.595, "mantle": ["#2b2420", "#40362f", "#5a4f46"]}, "cx": 1500,
                "labels": [{"text": "70%", "dy": 80, "size": 48}]}],
     "title": {"text": "SOLID CORE: HOW BIG?", "at": "@start-0.4"},
     "labels": [lab("SHARPER CORE, SHARPER DIAMOND ESTIMATE", 960, 900, 40, C("sharper"), anchor="middle", box=True)],
     "note": "Solid inner core as a share of the core's radius: today's measured range", "tag": True})
clip("E9 which story is true? (SDO 2019, AIA 171)", 518.55, None, "sdo_mercury_transit_2019_svs4763_aia171.mp4", 1.0, 0.95,
     1300, 1300, credit="Video courtesy of NASA/SDO",
     labels=[lab("A GIANT IMPACT?", 40, 420, 34, C("real2"), box=True),
             lab("BORN FARTHER OUT?", 40, 640, 34, C("real2", "+0.3"), box=True),
             lab("HIT-AND-RUN?", 1530, 420, 34, C("real2", "+0.6"), box=True),
             lab("MAGNETIC SORTING?", 1530, 640, 34, C("real2", "+0.9"), box=True)])
e10 = v1("E10", "E10 bookend: back to the crescent (close)", 525.9, 0.3)
e10["view"]["radiusPx"] = {"from": 660, "to": 580, "ease": "inOutQuad"}
e10["view"]["sun"] = [-0.8, 0.3, 0.2]  # v3.1: a wider lit crescent
SPEC_LINES["bet_end"] = word_ref(len(WORDS) - 1)
add({"id": "end: fade to black (to the end of the v5 mix)", "type": "black", "start": "bet_end.end+1.30", "dissolveIn": 1.4})

swap_textures(shots)


def settle_early_pops(o, key=""):
    """v3.1: no text caught mid-wipe or mid-pop on a shot's first frame. A title, heading or label that pops within
    0.8 s of its shot's start is shown complete from the start instead ("@start-0.4"); pops on spoken words stay."""
    if isinstance(o, dict):
        for k, v in list(o.items()):
            if k in ("at", "headingAt", "subheadingAt") and isinstance(v, str):
                m = re.fullmatch(r"@start(?:\+([0-9.]+))?", v.replace(" ", ""))
                if m and float(m[1] or 0) < 0.8:
                    o[k] = "@start-0.4"
            else:
                settle_early_pops(v, k)
    elif isinstance(o, list):
        for v in o:
            settle_early_pops(v, key)


for s_ in shots:
    settle_early_pops(s_)

# ================================================================ v3.2: movement and one dark look (a pass over every shot)
BLUEPRINT_BG = "radial-gradient(ellipse at 45% 40%, #10284a 0%, #0a1a33 50%, #050c1a 100%)"
CHAPTER_OPENERS = {"I1", "W1", "P1", "HT1", "F1", "S1a", "Ho1", "D0", "Y1", "E1"}  # cuts stay on these chapter changes
HOOK_DISSOLVE = {"H2": 0.9, "H3": 0.9, "H4": 0.9, "H6": 0.9, "T1": 1.0}  # the hook: slow dissolves only
CLIP_LEN = {"hero_crescent_rise.mp4": 8.0, "hero_sunrise_limb.mp4": 7.5, "hero_messenger_orbit.mp4": 8.0,
            "hero_messenger_lowpass.mp4": 6.0, "hero_messenger_flyover.mp4": 8.0,
            "sdo_mercury_transit_2016_gsfc_m12268_4k_1080p.mp4": 58.0, "sdo_mercury_transit_2019_svs4763_hmi_visible.mp4": 13.7,
            "svs11184_mercury_north_pole_shadowed_craters_540p.mp4": 26.0, "svs4954_mercury_magnetosphere_solar_wind_noulf.mp4": 30.0,
            "sdo_mercury_transit_2019_svs4763_aia304.mp4": 8.6, "sdo_mercury_transit_2019_svs4763_aia193.mp4": 8.6,
            "sdo_mercury_transit_2019_svs4763_aia171.mp4": 8.6, "pia11412_messenger_departing_1080.mp4": 4.13, ARCHIVE: 94.9}
STILL_MOVES = [(-0.8, 0.4, -28, 0), (0.7, -0.4, 28, 0), (0.5, -0.6, 0, -22), (-0.4, 0.7, 0, 22)]  # rotate from/to, dx, dy


def sid(s_):
    return s_["id"].split(" ")[0]


def t_of(start):
    """A shot start ("b<i>-<off>") in mix seconds (b<i> names WORDS[i])."""
    m = re.fullmatch(r"b(\d+)-([0-9.]+)", start)
    return WORDS[int(m[1])][0] - float(m[2]) if m else None


def min_push(s_):
    """The push at which a full-bleed still covers the frame with 8% to spare (room to turn and drift)."""
    iw, ih = s_["size"]
    a = iw / ih
    fit = s_.get("fit", "width")
    bw, bh = (1920, 1920 / a) if fit == "width" else (1080 * a, 1080) if fit == "height" else \
        ((1080 * a, 1080) if a > 1920 / 1080 else (1920, 1920 / a))
    return max(1920 / bw, 1080 / bh) * 1.08, (bw, bh)


def ensure_tween(v, lo_gain):
    """A number or a from/to tween that moves by at least lo_gain (e.g. 0.08 = 8%), keeping its direction."""
    if isinstance(v, (int, float)):
        return {"from": v, "to": round(v * (1 + lo_gain), 3), "ease": "linear"}
    if isinstance(v, dict) and "from" in v and "to" in v:
        a, b = v["from"], v["to"]
        if a and abs(b / a - 1) < lo_gain:
            v = dict(v)
            v["to"] = round(a / (1 + lo_gain), 3) if b < a else round(a * (1 + lo_gain), 3)
        return v
    return v


def scale_num(v, k):
    if isinstance(v, (int, float)):
        return round(v * k, 3)
    if isinstance(v, dict):
        return {kk: (round(vv * k, 3) if kk in ("from", "to", "base") and isinstance(vv, (int, float)) else vv) for kk, vv in v.items()}
    return v


still_i = 0
for n_, s_ in enumerate(shots):
    k = sid(s_)
    t = s_["type"]
    # --- 2. one look: every real photo and clip in the same dark space grade
    if t == "still" or (t == "clip" and "dc02_hero/" not in s_["src"]):
        s_["grade"] = "space"
    # --- 1. photos: 2.5D (a slow turn and drift, a dust layer), directions varied shot to shot, room kept to move
    if t == "still":
        need, (bw, bh) = min_push(s_)
        push = s_["push"] if isinstance(s_["push"], dict) else {"from": s_["push"], "to": s_["push"]}
        lo = min(push["from"], push["to"])
        full = max(push["from"], push["to"]) * min(bw / 1920, bh / 1080) >= 1.0  # meant to fill the frame
        if full and lo < need:
            f = need / lo
            s_["push"] = {**push, "from": round(push["from"] * f, 3), "to": round(push["to"] * f, 3)}
        r0, r1, dx, dy = STILL_MOVES[still_i % len(STILL_MOVES)]
        still_i += 1
        s_["motion"] = {"rotate": tw(r0, r1, ease="inOutQuad"), "dx": tw(0, dx, ease="inOutQuad"), "dy": tw(0, dy, ease="inOutQuad"),
                        "dust": 34}
    # --- 2. cards and charts: the dark navy blueprint world, purple and yellow as accents only; 1. they keep moving
    if t == "chart":
        s_["theme"] = "blueprint"
        s_["settle"] = 0.85
        s_["sweep"] = True
        s_["zoom"] = {"from": 1.0, "to": 1.1, "ease": "linear"}
    if t in ("fieldLines", "scenarioMigrate", "sections"):
        s_["background"] = BLUEPRINT_BG
        s_["grid"] = True
    if t == "fieldLines":
        z = s_.get("zoom")
        s_["zoom"] = ensure_tween(z if z is not None else 1.0, 0.1)
        for j, p in enumerate(s_["planets"]):
            if p.get("kind") == "image" and isinstance(p["cx"], (int, float)):
                p["cx"] = tw(p["cx"], p["cx"] + (24 if j % 2 else -24), ease="inOutQuad")
            if p.get("kind", "globe") == "globe":
                vw = p.setdefault("view", {})
                if not isinstance(vw.get("yaw"), dict):
                    vw["yaw"] = {"base": vw.get("yaw", 30), "rate": 5}
    if t == "sections":
        s_["zoom"] = ensure_tween(s_.get("zoom", 1.0), 0.08)
        s_["pan"] = tw(0, -36 if n_ % 2 else 36, ease="inOutQuad")
    # --- 1. globes and planets: rotation plus a camera move; 2. the Milky Way toned down where it competes
    if t == "globe":
        vw = s_["view"]
        if isinstance(vw.get("yaw"), (int, float)):
            vw["yaw"] = {"base": vw["yaw"], "rate": 2.5}
        vw["radiusPx"] = ensure_tween(vw.get("radiusPx", 380), 0.08)
        if "sky" in s_:
            s_["sky"]["opacity"] = scale_num(s_["sky"].get("opacity", 0.3), 0.45)
    if t == "orbits":
        s_["planet"]["radiusPx"] = ensure_tween(s_["planet"].get("radiusPx", 300), 0.08)
    if t == "map":
        s_["zoom"] = ensure_tween(s_.get("zoom", 1.0), 0.1)
    if t == "scenarioMigrate":
        s_["zoom"] = tw(1.0, 1.1, ease="linear")
    if t == "clip" and "sdo_mercury_transit" in s_["src"]:  # the motion check found the SDO discs near-still: a slow push
        s_["push"] = tw(1.0, 1.1, ease="linear")
    # --- 2. the hook: one look, slow dissolves; the SDO 2016 transit scaled so its letterbox bars (34 px) never show
    if k in HOOK_DISSOLVE:
        s_["dissolveIn"] = HOOK_DISSOLVE[k]
    if k == "H6":
        s_["width"], s_["height"] = 2070, 1164
    if k in ("H1", "H4") and t == "clip":  # the Blender hook clips: the Milky Way band muted so it no longer competes
        s_["filter"] = "brightness(0.78) saturate(0.55) contrast(1.12)"
    if k == "T1":
        s_["view"]["yaw"] = {"base": 330, "rate": 1.5}  # away from the mosaic seam the hook judge saw
    # --- 1. the impacts keep moving after the hit: a push, the debris lives longer; Y7 hits later so no still orb
    if t == "scenarioImpact":
        s_["debrisLife"] = 1.6 if k == "Y7" else 1.3
        if k == "Y7":
            s_["hit"] = C("held", "+0.3")
            s_["blast"] = C("rules", "-1.0")
            s_["zoom"] = tw(1.0, 1.22)
    # --- 2. dissolves between related shots across the body; cuts only on chapter changes
    if n_ and k not in HOOK_DISSOLVE and k not in CHAPTER_OPENERS and t != "black" and not s_.get("dissolveIn"):
        s_["dissolveIn"] = 0.5

# cuts, not dissolves, where two titles would cross-fade into one garbled word (P8 into P9 read "BORN FARMER ACT?") and
# between unrelated pictures (a chart into a map, a lineup into a map, a map into the Sun, a lineup into an impact)
UNRELATED_CUTS = {"S4", "Ho4", "Ho5", "Y7"}
for n_ in range(1, len(shots)):
    prev, cur = shots[n_ - 1], shots[n_]
    if (prev.get("title") and cur.get("title")) or sid(cur) in UNRELATED_CUTS:
        cur.pop("dissolveIn", None)

# a dissolve never outlasts the clip it leaves (a finished clip would freeze or go black under it)
for n_ in range(1, len(shots)):
    prev, cur = shots[n_ - 1], shots[n_]
    if prev["type"] == "clip" and cur.get("dissolveIn"):
        t0, t1 = t_of(prev["start"]), t_of(cur["start"])
        if t0 is not None and t1 is not None:
            left = (CLIP_LEN[prev["src"].split("/")[-1]] - prev.get("startFromS", 0)) / prev.get("playbackRate", 1) - (t1 - t0)
            if cur["dissolveIn"] > left - 0.04:
                cur["dissolveIn"] = max(0.0, round(left - 0.05, 2))
                if cur["dissolveIn"] < 0.15:
                    cur.pop("dissolveIn")

# ---------------------------------------------------------------- rules this pass is about
for s in shots:
    blob = json.dumps(s, ensure_ascii=False)
    assert "\u2014" not in blob and "\u2013" not in blob, s["id"]
    assert "planet_t1_earth" not in blob and "planet_t1_mars" not in blob, s["id"]


def r_max(r):
    if isinstance(r, (int, float)):
        return r, r
    vals = [r[k] for k in ("from", "to") if k in r] + [k[1] for k in r.get("keys", [])]
    return min(vals), max(vals)


def kind(s):
    t = s["type"]
    if t == "globe":
        if s.get("cutaway", {}).get("mode", "none") != "none":
            return "cutaway"
        lo, hi = r_max(s.get("view", {}).get("radiusPx", 380))
        if hi >= 1000:
            return "surface view"
        return "globe (whole)" if lo < 540 else "close globe"
    if t == "clip":
        if "dc02_hero/" in s["src"]:
            return "hero 3D clip"
        return "archival inset" if s.get("frame") else "real footage"
    if t == "still":
        if any(p in s["src"] for p in ("ksc_", "nhq", "nasa_2014", "nsf_")):
            return "photo of people or hardware"
        if any(p in s["src"] for p in ("usgs_", "pia17386", "pia03104")):
            return "MESSENGER or Mariner mosaic"
        return "NASA image or visualisation"
    if t == "chart":
        style = {"light": "light", "accent": "accent"}.get(s.get("theme"), "dark")
        return f"{style} card" if not s.get("bars") else f"{style} chart"
    if t == "scale":
        return "molten metal" if all(b["kind"] == "molten" for b in s["bodies"]) and len(s["bodies"]) == 1 else "scale comparison"
    if t == "fieldLines":
        return "field-line diagram" if any(p.get("field") for p in s["planets"]) else "planet lineup"
    return {"map": "map", "sections": "cross-sections", "orbits": "orbit diagram (whole globe)",
            "scenarioImpact": "impact simulation", "scenarioMigrate": "orbit-shift simulation", "black": "black"}[t]


doc = {
    "_about": ("DC-02 picture v3.2 (2026-12-18), composition DC-Episode. Built by studio/scripts/build_dc02_episode_v32_shots.py "
               "on the re-voiced take (soundtrack v5, 534.9 s). Hero clips used: "
               + ", ".join(k for k in HERO if hero(k)) + "; fallbacks for: " + (", ".join(k for k in HERO if not hero(k)) or "none")
               + ". Starts and pops are word cues (dc02_episode_v3_cues.txt, word#n on the v5 words in mix time)."),
    "_colab_assets": ["spacerace_assets/textures/nasa_svs4851_starmap_2020_4k_gal.jpg"],
    "_colab_assets_why": "The NASA starmap is named only in code (Cinematic.tsx); listed here so the Colab packer includes it.",
    "_kinds": [kind(s) for s in shots],
    "shots": shots,
}
old = json.load(open(OUT, encoding="utf-8")) if os.path.exists(OUT) else {}
doc["cues"] = old.get("cues", {})
doc["durationS"] = DURATION
json.dump(doc, open(OUT, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
with open(SPEC, "w", encoding="utf-8") as f:
    f.write("# DC-02 picture v3 cue spec, written by studio/scripts/build_dc02_episode_v3_shots.py. word#n = the n-th word with\n"
            "# that spelling in the v5 take (mix time = words + 3.0 s lead). b<i>: the word after a shot's pause.\n")
    for k, v in SPEC_LINES.items():
        f.write(f"{k:14} = {v}\n")
print(len(shots), "shots ->", OUT, "| hero:", {k: hero(k) for k in HERO})
print(len(SPEC_LINES), "cues ->", SPEC)
if not A.no_cues:
    r = subprocess.run([sys.executable, f"{REPO}/scripts/make_shot_cues.py", "--words", WORDS_MIX, "--spec", SPEC,
                        "--shots", OUT, "--duration", str(DURATION)], cwd=REPO)
    sys.exit(r.returncode)
