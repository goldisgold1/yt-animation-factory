"""Writes studio/props/dc02_episode.shots.json (shots only; cues and durationS come from make_shot_cues.py).

Shot starts are numbers in the final mix's timeline, placed in silences measured on the voice stem; pops use cues.
"""
import copy
import json
import sys

REPO = sys.argv[1]
OUT = f"{REPO}/studio/props/dc02_episode.shots.json"
PILOT = json.load(open(f"{REPO}/studio/props/dc02_pilot_r4.shots.json", encoding="utf-8"))
P = {s["id"].split(" ")[0]: s for s in PILOT["shots"]}

MAP = "spacerace_assets/textures/mercury_messenger_pia17386_orig.jpg"
CUT_SUN = [-0.5, 0.42, 0.75]
CREDIT = "Image courtesy of NASA/JHU APL/Carnegie Institution of Washington"
CREDIT_LONG = "Image courtesy of NASA/Johns Hopkins University Applied Physics Laboratory/Carnegie Institution of Washington"
D2 = "spacerace_assets/dc02_mercury/"
ARECIBO = D2 + "nsf_arecibo_dish_2013.jpg"
SVS4312 = D2 + "svs4312_measuring_mercurys_magnetism.png"
PIA18151 = D2 + "pia18151_incredible_shrinking_mercury.png"
PIA16426 = D2 + "pia16426_hollowed_hills.png"
SCARPS2016 = D2 + "nasa2016_mercury_small_fault_scarps.jpg"
# Ho1 (278.74) to the end of Ho2's dissolve out (290.22 + 0.46): one linear push, identical in both shots
HOLLOWS_PUSH = {"from": 0.80, "to": 0.96, "t0": 278.74, "t1": 290.68, "ease": "linear"}
EARTH_IMG = "spacerace_assets/textures/planet_t1_earth.png"
MARS_IMG = "spacerace_assets/textures/planet_t1_mars.png"
MOON_MAP = "spacerace_assets/textures/nasa_lroc_color_2k.jpg"
DARK2D = "radial-gradient(ellipse at 40% 70%, #08080B 0%, #050507 45%, #020203 100%)"

shots = []


def add(s):
    shots.append(s)
    return s


def sky(u, v, roll, op=0.28, rate=-6, zoom=2.4):
    return {"u": u, "v": v, "zoom": zoom, "roll": roll, "opacity": op, "dx": {"rate": rate}}


def globe(id_, start, diss, view, **kw):
    s = {"id": id_, "type": "globe", "start": start}
    if diss:
        s["dissolveIn"] = diss
    s.update({"map": MAP, "section": "mercury", "view": view})
    s.update(kw)
    return add(s)


def black(id_, start, diss):
    return add({"id": id_, "type": "black", "start": start, "dissolveIn": diss})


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


def pilot(key, id_, start, diss):
    s = copy.deepcopy(P[key])
    s["id"] = id_
    s["start"] = start
    if diss:
        s["dissolveIn"] = diss
    else:
        s.pop("dissolveIn", None)
    return add(s)


# ---------------------------------------------------------------- 0:00 hook (pilot round 4, H1 to H6)
pilot("H1", "H1 crescent out of darkness", 0, None)
pilot("H2", "H2 water ice (PIA19411)", 5.1, 0.42)
pilot("H3", "H3 long push in", 11.64, 0.46)
pilot("H4", "H4 sunrise on the music drop (hard cut)", 17.77, None)
pilot("H5", "H5 mostly metal (cut open)", 22.3, 0.45)
pilot("H6", "H6 BepiColombo", 29.42, 0.44)
black("fade to black after the hook", 37.15, 0.4)

# ---------------------------------------------------------------- 0:37 tease
globe("T1 tease: dive to the core boundary, diamond glint", 37.65, 0.6,
      {"cx": {"keys": [["@start", 940], ["diamond1-0.2", 1040]], "ease": "inOutQuad"},
       "cy": {"keys": [["@start", 600], ["diamond1-0.2", 1150]], "ease": "inOutQuad"},
       "radiusPx": {"keys": [["@start", 520], ["diamond1-0.2", 1080]], "ease": "inOutQuad"},
       "yaw": {"from": -48, "to": -40}, "tilt": 12, "sun": [-0.38, 0.42, 0.82]},
      sky=sky(0.62, 0.5, 8, 0.25), vignette=0.5, cutaway={"mode": "open"},
      diamondBand={"width": 0.03, "show": tw(0, 1, "diamond1-0.9", "diamond1-0.1"),
                   "glow": {"keys": [["diamond1", 0], ["diamond1+0.3", 0.8], ["@end", 0.4]]}, "sparkleAt": "diamond1"})
black("fade to black after the tease", 43.45, 0.4)

# ---------------------------------------------------------------- 0:44 the ice
globe("I1 day side, 430 C", 43.95, 0.6,
      {"cx": {"from": 1180, "to": 1120}, "cy": 560, "radiusPx": {"from": 470, "to": 560, "ease": "inOutQuad"},
       "yaw": {"base": 200, "rate": 2.5}, "tilt": 6, "roll": 4, "sun": [0.78, 0.3, 0.55]},
      sky=sky(0.35, 0.52, -6, 0.22), vignette=0.5, glare=0.35,
      flare={"x": 1860, "y": 150, "strength": {"from": 0.35, "to": 0.6}, "size": 44},
      labels=[lab("DAYTIME: ~430 °C", 120, 870, 56, "c430", box=True)])
globe("I2 north pole, permanent shadow", 53.2, 0.5,
      {"cx": 960, "cy": 560, "radiusPx": {"from": 420, "to": 480, "ease": "inOutQuad"},
       "yaw": {"base": 30, "rate": 5}, "tilt": 72, "roll": 0, "sun": [-0.96, 0.08, 0.26], "relief": 9},
      sky=sky(0.7, 0.45, 20, 0.25), vignette=0.5,
      labels=[lab("PERMANENT SHADOW", 1330, 250, 40, "permanent", box=True, pointer={"from": [1320, 262], "to": [990, 455]})])
add({"id": "I3 Arecibo radar, 1991 (NSF dish photo)", "type": "still", "start": 59.0, "dissolveIn": 0.42,
     "src": ARECIBO, "size": [3264, 2448], "fit": "width",
     "push": {"from": 1.0, "to": 1.3, "ease": "inOutQuad"}, "focus": [0.6, 0.7],
     "title": {"text": "ARECIBO RADAR, 1991", "at": "y1991"},
     "labels": [lab("RADAR-BRIGHT PATCHES AT THE POLES", 80, 990, 36, "bright", box=True)],
     "credit": "Photo: Karen Pearce, NSF"})
add({"id": "I4 MESSENGER confirms the ice (PIA19411, closer)", "type": "still", "start": 66.44, "dissolveIn": 0.5,
     "src": "spacerace_assets/dc02_mercury/pia19411_water_ice_mercury.jpg", "size": [4000, 2179], "fit": "width",
     "push": {"from": 1.25, "to": 2.1, "ease": "inOutQuad"}, "focus": [0.44, 0.545],
     "labels": [lab("NEARLY PURE WATER ICE", 1150, 330, 44, "buried1", box=True, pointer={"from": [1140, 342], "to": [845, 588]})],
     "credit": CREDIT})
add({"id": "I5 more than 2 miles thick over D.C. (scale bar stand-in)", "type": "chart", "start": 74.4, "dissolveIn": 0.46,
     "kind": "bars", "area": [710, 290, 500, 520], "max": 3, "ticks": [0, 1, 2, 3], "grow": 2.6,
     "axisLabel": "ICE THICKNESS (MILES)",
     "title": {"text": "MERCURY'S POLAR ICE", "at": "@start+0.25"},
     "bars": [{"name": "IF SPREAD OVER WASHINGTON, D.C.", "value": 2, "at": "city", "highlight": True, "valueText": ""}],
     "labels": [lab("MORE THAN 2 MILES THICK", 960, 425, 44, "two_mi", anchor="middle")]})

# ---------------------------------------------------------------- 1:22 weighing Mercury
add({"id": "W1 weigh Mercury: small beside Earth (scale stand-in)", "type": "fieldLines", "start": 82.2, "dissolveIn": 0.46,
     "background": DARK2D, "zoom": tw(1.0, 1.03),
     "planets": [
         {"kind": "globe", "map": MAP,
          "cx": {"from": 960, "to": 1390, "t0": "mercury_is", "t1": "mercury_is+1.1", "ease": "inOutCubic"},
          "cy": {"from": 540, "to": 610, "t0": "mercury_is", "t1": "mercury_is+1.1", "ease": "inOutCubic"},
          "r": {"from": 300, "to": 126, "t0": "mercury_is", "t1": "mercury_is+1.1", "ease": "inOutCubic"},
          "view": {"yaw": {"base": 40, "rate": 4}, "tilt": 0, "sun": [-0.6, 0.3, 0.75]},
          "labels": [{"text": "MERCURY", "dy": 200, "size": 40, "at": "small"},
                     {"text": "RADIUS 2,440 KM", "dy": 248, "size": 30, "at": "small+0.2"}]},
         {"kind": "image", "map": EARTH_IMG,
          "cx": {"from": -400, "to": 620, "t0": "mercury_is", "t1": "mercury_is+1.1", "ease": "inOutCubic"},
          "cy": 480, "r": 330,
          "labels": [{"text": "EARTH", "dy": 400, "size": 40, "at": "small"},
                     {"text": "RADIUS 6,371 KM", "dy": 448, "size": 30, "at": "small+0.2"}]}],
     "note": "Shown to scale"})
add({"id": "W2 density of the 8 planets", "type": "chart", "start": 89.05, "dissolveIn": 0.45, "kind": "bars",
     "axisLabel": "DENSITY, KG/M³", "stagger": 0.25,
     "title": {"text": "DENSITY", "at": "@start+0.2"},
     "bars": [
         {"name": "MERCURY", "value": 5429, "at": "yet+0.3", "highlightAt": "second"},
         {"name": "VENUS", "value": 5243, "at": "yet+0.55"},
         {"name": "EARTH", "value": 5513, "at": "yet+0.8", "highlightAt": "only_earth"},
         {"name": "MARS", "value": 3934, "at": "yet+1.05"},
         {"name": "JUPITER", "value": 1326, "at": "yet+1.3"},
         {"name": "SATURN", "value": 687, "at": "yet+1.55"},
         {"name": "URANUS", "value": 1270, "at": "yet+1.8"},
         {"name": "NEPTUNE", "value": 1638, "at": "yet+2.05"}],
     "note": "NASA planetary fact sheet"})
globe("W3 something heavy hiding inside", 97.4, 0.5,
      {"cx": 960, "cy": 545, "radiusPx": {"from": 360, "to": 470, "ease": "inQuad"},
       "yaw": {"base": 140, "rate": 3}, "tilt": 10, "roll": -4, "sun": [-0.75, 0.32, 0.58]},
      sky=sky(0.52, 0.5, 14, 0.3, -7), vignette=0.55,
      labels=[lab("SOMETHING HEAVY INSIDE?", 960, 960, 44, "heavy", anchor="middle", box=True)])
add({"id": "W4 MESSENGER's long orbit, tugs on every pass", "type": "orbits", "start": 101.75, "dissolveIn": 0.55,
     "map": MAP, "section": "mercury", "stars": {"dx": {"rate": -4}},
     "planet": {"cx": 700, "cy": 610, "radiusPx": 170, "yaw": {"base": 100, "rate": 5}, "tilt": 8, "sun": [-0.45, 0.35, 0.82]},
     "rot": -18,
     "orbits": [{"a": 2.9, "flat": 0.34, "c": 1.85, "phase": {"base": 3.9, "rate": 0.42}, "glow": "#9fd0ff", "drawAt": "orbit2"}],
     "tugs": {"orbit": 0, "phases": [5.9, 0.25, 0.6, 0.95, 1.3], "at": "pulled1", "every": 0.3, "hold": 1.6, "len": 40},
     "title": {"text": "MESSENGER", "at": "messenger2"}})
add({"id": "W5 tiny tugs map the weight inside", "type": "orbits", "start": 110.5, "dissolveIn": 0.4,
     "map": MAP, "section": "mercury", "stars": {"dx": {"rate": -4}},
     "planet": {"cx": 820, "cy": 580, "radiusPx": {"from": 230, "to": 250}, "yaw": {"base": 40, "rate": 5}, "tilt": 8,
                "sun": [-0.45, 0.35, 0.82]},
     "rot": -24,
     "orbits": [{"a": 2.2, "flat": 0.45, "c": 0.95, "phase": {"base": 5.2, "rate": 0.5}, "glow": "#9fd0ff", "drawAt": "@start+0.1"}],
     "tugs": {"orbit": 0, "phases": [5.75, 0.2, 0.75, 1.3, 1.85], "at": "tiny-0.2", "every": 0.3, "hold": 2.5},
     "gravity": {"t0": "tiny", "t1": "world", "detail": 1},
     "labels": [lab("TINY TUGS", 1540, 480, 40, "tiny", box=True), lab("GRAVITY MAP", 1540, 545, 34, "tugs+0.5", box=True)]})
black("fade to black before the reveal", 116.7, 0.4)

# ---------------------------------------------------------------- 1:58 the reveal (pilot P1 to P7)
pilot("P1", "P1 slice and ruler", 117.3, 0.6)
p3 = pilot("P3", "P3 core vs Moon", 128.66, 0.46)
p3["bodies"][1]["x"]["t0"] = "bigger-0.7"
p3["bodies"][1]["x"]["t1"] = "bigger+0.1"
p3["bodies"][1]["labels"][0]["at"] = "bigger-0.1"
p3["bodies"][1]["labels"][1]["at"] = "bigger+0.1"
p3["bodies"][0]["labels"][1]["at"] = "bigger-0.2"
pilot("P4", "P4 rocky shell", 132.98, 0.46)
pilot("P5", "P5 LA to Vegas", 140.82, 0.42)
pilot("P6", "P6 Earth vs Mercury sections", 143.58, 0.5)
pilot("P7", "P7 cannonball (slice flies back)", 147.5, 0.46)
black("fade to black after the reveal", 152.4, 0.4)

# ---------------------------------------------------------------- 2:33 the solid heart
globe("HT1 spin wobbles", 152.95, 0.6,
      {"cx": 960, "cy": 520, "radiusPx": {"from": 350, "to": 385, "ease": "linear"},
       "yaw": {"base": 20, "rate": 1.2}, "tilt": 8, "sun": [-0.7, 0.3, 0.65]},
      sky=sky(0.4, 0.5, -12, 0.3, -5), vignette=0.5,
      libration={"amp": 12, "period": 2.4, "since": "y2019"},
      labels=[lab("SPIN WOBBLES (EXAGGERATED)", 960, 975, 40, "tiny2-0.4", anchor="middle")])
globe("HT2 solid inner core lights up", 161.45, 0.4,
      {"cx": {"from": 900, "to": 870, "ease": "linear"}, "cy": 560, "radiusPx": {"from": 400, "to": 450, "ease": "inOutQuad"},
       "yaw": {"from": -48, "to": -38, "ease": "inOutQuad"}, "tilt": 12, "sun": [-0.38, 0.42, 0.82]},
      sky=sky(0.6, 0.5, 8, 0.25), vignette=0.5, cutaway={"mode": "open"},
      innerCore={"frac": 0.5, "show": tw(0, 1, "solid1-0.2", "solid1+0.6"),
                 "glow": {"keys": [["solid1", 0], ["solid1+0.4", 1], ["k2000+1.6", 0.35]]}, "sparkleAt": "k2000"},
      labels=[lab("SOLID INNER CORE?", 1380, 650, 40, "solid1+0.3", box=True, pointer={"from": [1370, 628], "to": [963, 515]}),
              lab("~2,000 KM WIDE", 1380, 705, 34, "k2000", box=True)])
add({"id": "HT3 two inner cores side by side", "type": "scale", "start": 168.1, "dissolveIn": 0.46,
     "stars": {"dx": {"rate": -5}, "fade": 0.6}, "cy": 500, "largestPx": 270, "spin": {"base": 1.2, "rate": 0.08}, "tag": True,
     "bodies": [
         {"kind": "molten", "radiusKm": 1000, "x": {"from": 960, "to": 640, "t0": "nearly-0.3", "t1": "nearly+0.6", "ease": "snap"},
          "tiltX": 0.25, "spinMul": 1.6,
          "labels": [{"text": "MERCURY'S INNER CORE", "dy": 80, "size": 36, "at": "@start+0.4"},
                     {"text": "~2,000 KM WIDE", "dy": 126, "size": 30, "at": "@start+0.6"}]},
         {"kind": "molten", "radiusKm": 1221, "x": {"from": 2400, "to": 1310, "t0": "nearly-0.3", "t1": "nearly+0.7", "ease": "snap"},
          "tiltX": 0.12, "spinMul": 1.1,
          "labels": [{"text": "EARTH'S INNER CORE", "dy": 80, "size": 36, "at": "earths2"},
                     {"text": "~2,400 KM WIDE", "dy": 126, "size": 30, "at": "earths2+0.25"}]}],
     "note": "Shown to scale"})
globe("HT4 three layers", 175.04, 0.46,
      {"cx": {"from": 890, "to": 880, "ease": "linear"}, "cy": 560, "radiusPx": {"from": 420, "to": 436, "ease": "linear"},
       "yaw": {"from": -44, "to": -40, "ease": "linear"}, "tilt": 12, "sun": [-0.38, 0.42, 0.82]},
      sky=sky(0.66, 0.48, 4, 0.25), vignette=0.5, cutaway={"mode": "open"},
      innerCore={"frac": 0.5, "glow": {"keys": [["solid2", 0.2], ["solid2+0.4", 0.9], ["wrapped1", 0.4]]}},
      labels=[lab("SOLID IRON HEART", 1400, 700, 38, "solid2", box=True, pointer={"from": [1390, 680], "to": [960, 520]}),
              lab("MOLTEN METAL", 1400, 520, 38, "wrapped1", box=True, pointer={"from": [1390, 505], "to": [1100, 430]}),
              lab("THIN SKIN OF ROCK", 1400, 330, 38, "wrapped2", box=True, pointer={"from": [1390, 318], "to": [1225, 330]})])
add({"id": "HT5 a magnetic field grows out of Mercury", "type": "fieldLines", "start": 181.72, "dissolveIn": 0.5,
     "planets": [{"kind": "globe", "map": MAP, "cx": 960, "cy": 540, "r": 190,
                  "view": {"yaw": {"base": 60, "rate": 4}, "tilt": 0, "sun": [-0.6, 0.3, 0.75]},
                  "field": {"lines": 4, "inner": 1.4, "reach": 2.6, "planes": 3, "opacity": 0.85, "drawAt": "magnetic1-0.3", "drawDur": 1.0}}]})

# ---------------------------------------------------------------- 3:06 the lopsided field
add({"id": "F1 only two rocky planets with a global field", "type": "fieldLines", "start": 186.36, "dissolveIn": 0.42,
     "planets": [
         {"kind": "image", "map": EARTH_IMG, "cx": 590, "cy": 520, "r": 170,
          "field": {"lines": 5, "inner": 1.35, "reach": 2.5, "planes": 3, "opacity": 0.95, "drawAt": "two2", "axisTilt": 11},
          "labels": [{"text": "EARTH", "dy": 255, "size": 44, "at": "rocky"}]},
         {"kind": "globe", "map": MAP, "cx": 1400, "cy": 520, "r": 110,
          "view": {"yaw": {"base": 30, "rate": 4}, "tilt": 0, "sun": [-0.6, 0.3, 0.75]},
          "field": {"lines": 4, "inner": 1.4, "reach": 2.3, "planes": 3, "opacity": 0.85, "drawAt": "own"},
          "labels": [{"text": "MERCURY", "dy": 255, "size": 44, "at": "rocky+0.2"}]}],
     "note": "Not to scale"})
globe("F2 powered by churning molten metal", 193.3, 0.44,
      {"cx": 960, "cy": 555, "radiusPx": {"from": 380, "to": 420, "ease": "linear"},
       "yaw": {"from": -62, "to": -34, "ease": "inOutQuad"}, "tilt": {"from": 18, "to": 10}, "sun": CUT_SUN},
      sky=sky(0.47, 0.5, -16, 0.28, 6), vignette=0.5, stars={"dx": {"rate": 6}}, cutaway={"mode": "open"},
      innerCore={"frac": 0.5, "glow": 0.3})
add({"id": "F3 weak: about 1% of Earth's", "type": "fieldLines", "start": 197.2, "dissolveIn": 0.42,
     "zoom": 1.0,
     "planets": [
         {"kind": "image", "map": EARTH_IMG, "cx": {"from": 590, "to": 470}, "cy": 520, "r": {"from": 170, "to": 185},
          "field": {"lines": 5, "inner": 1.35, "reach": 2.5, "planes": 3, "axisTilt": 11,
                    "opacity": {"from": 0.95, "to": 0.3, "t0": "weak", "t1": "weak+0.9"}},
          "labels": [{"text": "EARTH", "dy": 255, "size": 44}]},
         {"kind": "globe", "map": MAP, "cx": {"from": 1400, "to": 1300}, "cy": 520, "r": {"from": 110, "to": 150},
          "view": {"yaw": {"base": 60, "rate": 4}, "tilt": 0, "sun": [-0.6, 0.3, 0.75]},
          "field": {"lines": 3, "inner": 1.4, "reach": 2.3, "planes": 3, "width": 2.2,
                    "opacity": {"from": 0.85, "to": 0.42, "t0": "weak", "t1": "weak+0.9"}},
          "labels": [{"text": "MERCURY", "dy": 255, "size": 44},
                     {"text": "ABOUT 1% AS STRONG", "dy": 310, "size": 34, "at": "pct1"}]}],
     "note": "Not to scale"})
add({"id": "F4a lopsided: magnetic equator 484 km north", "type": "fieldLines", "start": 203.2, "dissolveIn": 0.42,
     "planets": [{"kind": "globe", "map": MAP, "cx": 760, "cy": 560, "r": 210,
                  "view": {"yaw": {"base": 60, "rate": 4}, "tilt": 0, "sun": [-0.6, 0.3, 0.75]},
                  "field": {"lines": 5, "inner": 1.35, "reach": 2.9, "planes": 3, "opacity": 0.85,
                            "offset": {"from": 0, "to": 0.2, "t0": "k500", "t1": "k500+1.2"},
                            "equator": {"real": True, "magnetic": True, "at": "equator", "span": 2.9}},
                  "labels": [{"text": "484 KM NORTH", "dx": 640, "dy": -126, "size": 40, "anchor": "start", "at": "k500+1.3"},
                             {"text": "ABOUT 1/5 OF THE RADIUS", "dx": 640, "dy": -84, "size": 26, "anchor": "start", "at": "k500+1.5"},
                             {"text": "MAGNETIC EQUATOR", "dx": 640, "dy": -32, "size": 30, "anchor": "start", "at": "k500+1.1"},
                             {"text": "EQUATOR", "dx": 640, "dy": 10, "size": 30, "anchor": "start", "at": "equator"}]}]})
add({"id": "F4b north 3.4x stronger than south", "type": "fieldLines", "start": 211.25, "dissolveIn": 0.4,
     "zoom": tw(1.0, 1.05),
     "planets": [{"kind": "globe", "map": MAP, "cx": 960, "cy": 600, "r": 200,
                  "view": {"yaw": {"base": 80, "rate": 4}, "tilt": 0, "sun": [-0.6, 0.3, 0.75]},
                  "field": {"lines": 4, "inner": 1.35, "reach": 2.6, "planes": 3, "opacity": 0.6, "offset": 0.2,
                            "equator": {"real": True, "magnetic": True, "span": 2.6},
                            "poles": {"north": 8, "south": 3, "at": "@start+0.3"}},
                  "labels": [{"text": "NORTH: 3.4× STRONGER", "dx": 0, "dy": -430, "size": 40, "at": "three"},
                             {"text": "SOUTH", "dx": 0, "dy": 430, "size": 34, "at": "@start+0.6"}]}]})
# portrait 2800x3600 still: fit to the height, then a push above 2.29 fills the width; the focus picks the 16:9 band
# with MESSENGER's three low-pass traces over the limb (image rows about 0.17 to 0.61)
add({"id": "F5 old: magnetized crust (SVS 4312 still)", "type": "still", "start": 215.5, "dissolveIn": 0.5,
     "src": SVS4312, "size": [2800, 3600], "fit": "height",
     "push": {"from": 2.3, "to": 2.6, "ease": "inOutQuad"}, "focus": [0.5, 0.303],
     "labels": [lab("MAGNETIZED CRUST", 90, 190, 44, "magnetized", box=True),
                lab("FIELD ALREADY THERE", 90, 280, 36, "already", box=True),
                lab("3.7 TO 3.9 BILLION YEARS AGO", 90, 334, 36, "already+0.25", box=True)],
     "credit": "Image courtesy of NASA's Scientific Visualization Studio"})
add({"id": "F6a an engine like Earth's? (sections)", "type": "sections", "start": 222.1, "dissolveIn": 0.42,
     "stars": {"dx": {"rate": 4}, "fade": 0.5}, "cy": 490, "r": 270, "zoom": tw(1.04, 1.0, ease="linear"),
     "discs": [
         {"look": "earth", "cx": 600, "labels": [{"text": "EARTH", "dy": 80, "size": 44},
                                               {"text": "STRONG FIELD", "dy": 128, "size": 30, "at": "@start+0.3"}]},
         {"look": "mercury", "cx": 1320, "labels": [{"text": "MERCURY", "dy": 80, "size": 44},
                                                  {"text": "WEAK FIELD", "dy": 128, "size": 30, "at": "weak2"}]}],
     "note": "Shown at the same size"})
globe("F6b still molten, still moving (dive to the liquid core)", 228.05, 0.41,
      {"cx": {"from": 1040, "to": 980, "ease": "linear"}, "cy": {"from": 980, "to": 1060, "ease": "linear"},
       "radiusPx": {"from": 760, "to": 1000, "ease": "inOutQuad"}, "yaw": -42, "tilt": 12, "sun": [-0.38, 0.42, 0.82]},
      sky=sky(0.58, 0.48, 6, 0.25), vignette=0.55, cutaway={"mode": "open"},
      innerCore={"frac": 0.5, "glow": {"keys": [["@start", 0.2], ["@end", 0.6]]}})
black("fade to black after the field", 234.62, 0.45)

# ---------------------------------------------------------------- 3:55 a shrinking planet
globe("S1a heat leaking away (inner glow drains)", 235.2, 0.6,
      {"cx": 960, "cy": 560, "radiusPx": {"from": 470, "to": 410, "ease": "inOutQuad"},
       "yaw": {"from": -40, "to": -50}, "tilt": 14, "sun": CUT_SUN},
      sky=sky(0.36, 0.52, 10, 0.25, -5), vignette=0.55, cutaway={"mode": "open"},
      innerCore={"frac": 0.5, "glow": {"keys": [["@start", 1.3], ["leaking", 1.1], ["@end", 0.05]]}})
globe("S1b the whole planet tightens (exaggerated)", 239.2, 0.55,
      {"cx": 960, "cy": 545, "radiusPx": {"keys": [["@start", 440], ["slowly1", 440], ["shrinking+0.3", 400]], "ease": "inOutQuad"},
       "yaw": {"base": 300, "rate": 3}, "tilt": 8, "roll": 6, "sun": [-0.8, 0.3, 0.52]},
      sky=sky(0.56, 0.5, 18, 0.3, -3), vignette=0.55,
      labels=[lab("SHRINKING (EXAGGERATED)", 960, 975, 40, "tightened", anchor="middle")])
# PIA18151 is a white-background map (1100x703): shown below 1x on black so it stays sharp and the white credit line
# sits on a black band at the top; the pointer lands on the dark-blue (largest) scarp that runs into Rembrandt basin
add({"id": "S2 cliffs up to a mile high (PIA18151)", "type": "still", "start": 245.6, "dissolveIn": 0.42,
     "src": PIA18151, "size": [1100, 703], "fit": "height",
     "push": {"from": 0.84, "to": 0.96, "ease": "inOutQuad"}, "focus": [0.5, 0.7037],
     "labels": [lab("CLIFFS UP TO 1 MILE HIGH", 1180, 335, 44, "mile1", box=True, pointer={"from": [1300, 352], "to": [1306, 592]}),
                lab("HUNDREDS OF MILES LONG", 1180, 256, 34, "hundreds", box=True)],
     "credit": CREDIT_LONG})
add({"id": "S3 how much smaller? (estimates)", "type": "chart", "start": 253.3, "dissolveIn": 0.38, "kind": "range", "unit": " KM",
     "axisLabel": "HOW MUCH MERCURY'S RADIUS SHRANK (KM)",
     "title": {"text": "HOW MUCH SMALLER?", "at": "@start+0.2"},
     "bars": [
         {"name": "WATTERS 2021", "min": 1, "max": 2, "at": "kilometer"},
         {"name": "LOVELESS AND KLIMCZAK 2025", "min": 2.7, "max": 5.6, "at": "radius1-0.3"},
         {"name": "BYRNE ET AL. 2014 (AS CITED BY WATTERS)", "min": 4, "max": 7, "at": "radius1+0.25"},
         {"name": "NISHIYAMA ET AL. 2026", "value": 11.6, "was": 8.3, "at": "twelve", "highlight": True, "valueText": "11.6 KM"}],
     "note": "Ranges as published; the 2026 estimate was raised from 8.3 km"})
globe("S4 rough terrain hides some of it", 261.66, 0.5,
      {"cx": 900, "cy": 1560, "radiusPx": 1320, "yaw": {"base": 75, "rate": 2.0}, "tilt": 34, "roll": -6,
       "sun": [-0.95, 0.18, 0.2], "relief": 11},
      sky=sky(0.4, 0.4, -10, 0.35, -5), vignette=0.5,
      labels=[lab("ROUGH TERRAIN HIDES SOME SHRINKING", 960, 160, 40, "rough", anchor="middle", box=True)])
add({"id": "S5a small young cliffs, still contracting (NASA 2016 image)", "type": "still", "start": 265.86, "dissolveIn": 0.42,
     "src": SCARPS2016, "size": [1500, 1500], "fit": "height",
     "push": {"from": 0.84, "to": 0.96, "ease": "inOutQuad"}, "focus": [0.5, 0.741],
     "labels": [lab("SMALL, YOUNG CLIFFS", 24, 560, 34, "small2", box=True, pointer={"from": [428, 552], "to": [776, 805]}),
                lab("(2016)", 24, 605, 30, "small2+0.2", box=True),
                lab("STILL CONTRACTING", 24, 730, 34, "suggest", box=True),
                lab("TODAY?", 24, 775, 34, "suggest+0.15", box=True)],
     "credit": "Image courtesy of NASA/JHUAPL/Carnegie Institution of Washington/Smithsonian Institution"})
add({"id": "S5b like Earth, still on the move", "type": "fieldLines", "start": 274.45, "dissolveIn": 0.43,
     "background": DARK2D, "zoom": tw(1.0, 1.04),
     "planets": [
         {"kind": "image", "map": EARTH_IMG, "cx": 640, "cy": 500, "r": 230, "labels": [{"text": "EARTH", "dy": 300, "size": 40}]},
         {"kind": "globe", "map": MAP, "cx": 1300, "cy": 500, "r": 160,
          "view": {"yaw": {"base": 110, "rate": 4}, "tilt": 0, "sun": [-0.6, 0.3, 0.75]},
          "labels": [{"text": "MERCURY", "dy": 300, "size": 40}]}],
     "labels": [lab("BOTH TECTONICALLY ACTIVE?", 960, 140, 44, "like_earth", anchor="middle", box=True)],
     "note": "Not to scale"})

# ---------------------------------------------------------------- 4:39 the hollows
# Ho1 and Ho2: one continuous push on PIA16426 (29 m per pixel): the same absolute-time tween in both shots, so the
# dissolve between them is invisible. Shown below 1x on black (sharp, credit on a black band). The pointer lands on
# real bright hollows; the size labels are not pinned to single hollows (a 60 ft hollow is under one pixel here).
add({"id": "Ho1 the hollows (PIA16426)", "type": "still", "start": 278.74, "dissolveIn": 0.42,
     "src": PIA16426, "size": [1020, 1024], "fit": "height", "push": HOLLOWS_PUSH, "focus": [0.469, 0.7037],
     "labels": [lab("HOLLOWS", 60, 520, 60, "hollows", box=True, pointer={"from": [330, 500], "to": [878, 702]}),
                lab("SHALLOW, BRIGHT PITS", 60, 580, 30, "hollows+0.4", box=True)],
     "credit": CREDIT_LONG})
add({"id": "Ho2 house-sized to over a mile (PIA16426, push continues)", "type": "still", "start": 285.88, "dissolveIn": 0.4,
     "src": PIA16426, "size": [1020, 1024], "fit": "height", "push": HOLLOWS_PUSH, "focus": [0.469, 0.7037],
     "labels": [lab("HOLLOWS", 60, 520, 60, None, box=True, pointer={"from": [330, 500], "to": [878, 702]}),
                lab("~60 FT ACROSS", 1500, 330, 40, "some1", box=True),
                lab("OVER 1 MILE ACROSS", 1500, 400, 34, "some2-0.25", box=True)],
     "credit": CREDIT_LONG})
add({"id": "Ho3 not seen on any other world visited", "type": "fieldLines", "start": 290.22, "dissolveIn": 0.46,
     "background": DARK2D, "zoom": tw(1.0, 1.04),
     "planets": [
         {"kind": "textured", "map": MOON_MAP, "cx": 420, "cy": 500, "r": 160, "spin": {"base": 0.4, "rate": 0.06},
          "labels": [{"text": "THE MOON", "dy": 235, "size": 40}, {"text": "NO HOLLOWS SEEN", "dy": 285, "size": 28, "at": "seen"}]},
         {"kind": "image", "map": MARS_IMG, "cx": 960, "cy": 500, "r": 160,
          "labels": [{"text": "MARS", "dy": 235, "size": 40}, {"text": "NO HOLLOWS SEEN", "dy": 285, "size": 28, "at": "seen+0.2"}]},
         {"kind": "globe", "map": MAP, "cx": 1500, "cy": 500, "r": 160,
          "view": {"yaw": {"base": 20, "rate": 4}, "tilt": 0, "sun": [-0.6, 0.3, 0.75]},
          "labels": [{"text": "MERCURY", "dy": 235, "size": 40}, {"text": "HOLLOWS", "dy": 285, "size": 28}]}],
     "note": "Not to scale"})
globe("Ho4 young, something evaporating", 293.85, 0.5,
      {"cx": 1120, "cy": 880, "radiusPx": {"from": 720, "to": 800, "ease": "inOutQuad"},
       "yaw": {"base": 60, "rate": 2.5}, "tilt": 16, "roll": -3, "sun": [-0.7, 0.35, 0.6], "relief": 6, "expo": 0.9},
      sky=sky(0.44, 0.52, 10, 0.3, -5), vignette=0.55,
      labels=[lab("AMONG THE YOUNGEST FEATURES", 90, 180, 40, "youngest", box=True, outAt="something_ev-0.4"),
              lab("ROCK SLOWLY EVAPORATING?", 90, 180, 40, "something_ev", box=True)])
globe("Ho5 that's odd (? badge)", 302.5, 0.48,
      {"cx": 960, "cy": 1300, "radiusPx": {"from": 1080, "to": 1180, "ease": "linear"},
       "yaw": {"base": 140, "rate": 2.0}, "tilt": 26, "roll": -2, "sun": [-0.85, 0.32, 0.42], "relief": 5, "expo": 0.88},
      sky=sky(0.74, 0.46, -6, 0.35, -4), vignette=0.55,
      labels=[lab("?", 1730, 300, 190, "odd", anchor="middle")])
black("fade to black after the hollows", 310.08, 0.45)

# ---------------------------------------------------------------- 5:11 the diamond layer
globe("D0 now, about that diamond (dark fade up)", 310.6, None,
      {"cx": 960, "cy": 545, "radiusPx": {"from": 380, "to": 430, "ease": "linear"},
       "yaw": {"base": 200, "rate": 2.5}, "tilt": 8, "sun": [-0.85, 0.28, 0.45],
       "expo": {"from": 0, "to": 0.85, "t0": "@start+0.2", "t1": "@start+2.6", "ease": "outQuad"}},
      sky=sky(0.5, 0.48, -20, {"from": 0, "to": 0.3, "t0": "@start+0.2", "t1": "@start+2.6"}, -4), vignette=0.6)
add({"id": "D1 unusually dark (PIA17386 enhanced colour map)", "type": "still", "start": 316.4, "dissolveIn": 0.44,
     "src": MAP, "size": [4096, 2048], "fit": "width",
     "push": {"from": 2.0, "to": 2.5, "ease": "inOutQuad"}, "focus": [0.52, 0.8],
     "note": "Enhanced color", "credit": CREDIT})
globe("D2 graphite, as in a pencil", 323.45, 0.43,
      {"cx": {"from": 1300, "to": 1260}, "cy": 640, "radiusPx": {"from": 720, "to": 790, "ease": "linear"},
       "yaw": {"base": 240, "rate": 2.5}, "tilt": 6, "sun": [-0.62, 0.3, 0.7], "expo": 0.85, "relief": 7},
      sky=sky(0.28, 0.5, 6, 0.3, -5), vignette=0.55,
      labels=[lab("GRAPHITE", 110, 420, 76, "graphite", box=True), lab("THE STUFF IN A PENCIL", 110, 500, 36, "graphite+0.4", box=True)])
add({"id": "D3 crust on a magma ocean (magma ocean stand-in)", "type": "scale", "start": 326.38, "dissolveIn": 0.48,
     "stars": {"dx": {"rate": -5}, "fade": 0.6}, "cy": 490, "largestPx": 300, "spin": {"base": 2.0, "rate": 0.1}, "tag": True,
     "bodies": [{"kind": "molten", "radiusKm": 2440, "x": {"from": 980, "to": 940}, "tiltX": 0.2, "spinMul": 1.2,
                 "labels": [{"text": "ANCIENT GRAPHITE CRUST", "dy": 80, "size": 38, "at": "crust2"},
                            {"text": "FLOATED ON A MAGMA OCEAN", "dy": 128, "size": 32, "at": "ocean"}]}],
     "title": {"text": "YOUNG MERCURY", "at": "@start+0.2"}})
globe("D4 carbon in the molten core, where rock meets metal", 331.66, 0.4,
      {"cx": {"keys": [["@start", 920], ["right_where-0.6", 1000]], "ease": "inOutQuad"},
       "cy": {"keys": [["@start", 560], ["right_where-0.6", 760]], "ease": "inOutQuad"},
       "radiusPx": {"keys": [["@start", 420], ["right_where-0.6", 680], ["@end", 694]], "ease": "inOutQuad"},
       "yaw": {"keys": [["@start", -52], ["right_where-0.6", -42]], "ease": "inOutQuad"}, "tilt": 12, "sun": [-0.38, 0.42, 0.82]},
      sky=sky(0.6, 0.52, 10, 0.25), vignette=0.5, cutaway={"mode": "open"},
      title={"text": "A 2024 STUDY", "at": "y2024"},
      labels=[lab("WHERE ROCK MEETS METAL", 110, 312, 40, "right_where-0.3", box=True, pointer={"from": [700, 300], "to": [962, 206]})])
globe("D5 over 50,000 times the air pressure", 340.28, 0.44,
      {"cx": {"from": 1100, "to": 1020, "ease": "linear"}, "cy": {"from": 1100, "to": 1180, "ease": "linear"},
       "radiusPx": {"from": 950, "to": 1150, "ease": "inOutQuad"}, "yaw": -40, "tilt": 12, "sun": [-0.38, 0.42, 0.82]},
      sky=sky(0.62, 0.5, 8, 0.25), vignette=0.55, cutaway={"mode": "open"},
      labels=[lab("OVER 50,000× AIR PRESSURE", 90, 130, 44, "k50000", box=True),
              lab("5.4 TO 5.8 GPA", 90, 190, 32, "k50000+0.3", box=True),
              lab("RECREATED IN THE LAB", 90, 265, 40, "recreated", box=True)])
globe("D6 diamond comes out of the metal", 348.9, 0.5,
      {"cx": {"from": 900, "to": 870, "ease": "linear"}, "cy": 560, "radiusPx": {"from": 400, "to": 440, "ease": "linear"},
       "yaw": {"from": -50, "to": -36, "ease": "inOutQuad"}, "tilt": 12, "sun": [-0.38, 0.42, 0.82]},
      sky=sky(0.6, 0.5, 8, 0.25), vignette=0.5, cutaway={"mode": "open"},
      innerCore={"frac": 0.5, "show": tw(0, 1, "solid3", "grew"), "glow": {"keys": [["solid3", 0], ["grew", 0.9], ["diamond3", 0.3]]}},
      diamondBand={"width": 0.03, "show": tw(0, 1, "diamond3-0.6", "diamond3"),
                   "glow": {"keys": [["diamond3", 0], ["diamond3+0.3", 0.7], ["@end", 0.35]]}, "sparkleAt": "diamond3"},
      labels=[lab("SOLID HEART GROWS", 1380, 650, 40, "grew", box=True, outAt="diamond3-0.4", pointer={"from": [1370, 628], "to": [963, 515]}),
              lab("DIAMOND LAYER?", 1380, 205, 40, "diamond3+0.2", box=True, pointer={"from": [1370, 215], "to": [1022, 272]})],
      note="Layer thickness exaggerated")
globe("D7 15 to 18 km thick, give or take 10", 356.98, 0.46,
      {"cx": {"from": 1100, "to": 1000, "ease": "linear"}, "cy": {"from": 1100, "to": 1180, "ease": "linear"},
       "radiusPx": {"from": 950, "to": 1150, "ease": "inOutQuad"}, "yaw": -40, "tilt": 12, "sun": [-0.38, 0.42, 0.82]},
      sky=sky(0.62, 0.5, 8, 0.25), vignette=0.55, cutaway={"mode": "open"},
      innerCore={"frac": 0.5},
      diamondBand={"width": 0.03, "glow": 0.4, "sparkleAt": "k15"},
      labels=[lab("~15 TO 18 KM THICK", 90, 130, 46, "k15", box=True), lab("(± 10.6 KM)", 90, 195, 34, "k15+0.3", box=True),
              lab("LAYER THICKNESS EXAGGERATED", 90, 255, 26, "k15+0.5", box=True)])
add({"id": "D8 a few km to nearly 30 (two models)", "type": "chart", "start": 362.66, "dissolveIn": 0.44, "kind": "range",
     "max": 30, "ticks": [0, 10, 20, 30],
     "axisLabel": "DIAMOND LAYER THICKNESS (KM)",
     "title": {"text": "HOW THICK?", "at": "@start+0.2"},
     "bars": [
         {"name": "MASS MODEL A", "min": 4.3, "max": 25.5, "at": "numbers", "valueText": "14.9 ± 10.6 KM"},
         {"name": "MASS MODEL B", "min": 7.7, "max": 28.9, "at": "different", "valueText": "18.3 ± 10.6 KM"},
         {"name": "EITHER WAY", "min": 4.3, "max": 28.9, "at": "layer2", "highlight": True, "valueText": "~4 TO 29 KM"}],
     "note": "Xu et al. 2024, Nature Communications"})
add({"id": "D9 thicker than the ocean is deep (scale bar stand-in)", "type": "chart", "start": 372.26, "dissolveIn": 0.5, "kind": "bars",
     "area": [420, 280, 1080, 540], "max": 20, "ticks": [0, 5, 10, 15, 20], "axisLabel": "KM",
     "bars": [
         {"name": "MODEL A", "sub": "DIAMOND LAYER", "value": 14.9, "at": "on_middle", "highlight": True, "valueText": "~15 KM"},
         {"name": "MODEL B", "sub": "DIAMOND LAYER", "value": 18.3, "at": "on_middle+0.3", "highlight": True, "valueText": "~18 KM"},
         {"name": "DEEPEST OCEAN", "sub": "EARTH, 10,935 M", "value": 10.935, "at": "thicker", "valueText": "10.9 KM"}],
     "note": "Ocean depth: NOAA"})
globe("D10 buried 400 km down, the diamonds are safe", 376.9, 0.5,
      {"cx": {"keys": [["@start", 1060], ["buried2", 1040], ["under+0.3", 940]], "ease": "inOutCubic"},
       "cy": {"keys": [["@start", 1120], ["buried2", 1150], ["under+0.3", 560]], "ease": "inOutCubic"},
       "radiusPx": {"keys": [["@start", 1050], ["buried2", 1120], ["under+0.3", 330], ["@end", 300]], "ease": "inOutCubic"},
       "yaw": {"from": -40, "to": -28}, "tilt": 12, "sun": [-0.38, 0.42, 0.82]},
      sky=sky(0.45, 0.5, -10, 0.25, -5), vignette=0.55,
      cutaway={"mode": "close-at", "at": "planet_closest", "until": "sun2+0.5"},
      diamondBand={"width": 0.03, "glow": 0.4},
      glare={"from": 0, "to": 0.45, "t0": "planet_closest", "t1": "sun2+0.6"},
      flare={"x": 1690, "y": 170, "strength": {"from": 0, "to": 0.75, "t0": "planet_closest", "t1": "sun2+0.6"}, "size": 50},
      labels=[lab("BURIED ~400 KM DOWN", 90, 130, 44, "k400b", box=True, outAt="planet_closest-0.3")])
globe("D12a diamond carries heat very well", 386.9, 0.5,
      {"cx": 900, "cy": 560, "radiusPx": {"from": 420, "to": 450, "ease": "linear"},
       "yaw": {"from": -46, "to": -36, "ease": "inOutQuad"}, "tilt": 14, "sun": [-0.38, 0.42, 0.82]},
      sky=sky(0.64, 0.5, 6, 0.25), vignette=0.5, cutaway={"mode": "open"},
      innerCore={"frac": 0.5, "glow": 0.5},
      diamondBand={"width": 0.03, "glow": {"keys": [["@start", 0.3], ["heat2", 1.3], ["@end", 0.9]]}, "sparkleAt": "heat2"},
      labels=[lab("DIAMOND CARRIES HEAT VERY WELL", 960, 975, 40, "carries-0.3", anchor="middle", box=True)],
      note=None)
add({"id": "D12b could affect the magnetic field", "type": "fieldLines", "start": 391.25, "dissolveIn": 0.43,
     "planets": [{"kind": "globe", "map": MAP, "cx": 960, "cy": 540, "r": 180,
                  "view": {"yaw": {"base": 150, "rate": 4}, "tilt": 0, "sun": [-0.6, 0.3, 0.75]},
                  "field": {"lines": 4, "inner": 1.4, "reach": 2.6, "planes": 3, "offset": 0.2, "drawAt": "@start+0.3", "drawDur": 1.6,
                            "opacity": {"keys": [["@start", 0.5], ["affect", 0.5], ["affect+0.15", 1.0], ["affect+0.35", 0.3],
                                                 ["magnetic3", 1.0], ["magnetic3+0.25", 0.45], ["@end", 0.9]], "ease": "linear"}}}]})
globe("D13 a model, not a measurement", 397.56, 0.5,
      {"cx": 900, "cy": 560, "radiusPx": {"from": 460, "to": 400, "ease": "inOutQuad"},
       "yaw": {"from": -36, "to": -48, "ease": "inOutQuad"}, "tilt": 12, "sun": [-0.38, 0.42, 0.82]},
      sky=sky(0.6, 0.5, 8, 0.25, 5), vignette=0.55, cutaway={"mode": "open"},
      innerCore={"frac": 0.5},
      diamondBand={"width": 0.03, "show": {"keys": [["@start", 1], ["model", 1], ["model+1.5", 0.25]]}, "glow": 0.3},
      labels=[lab("A MODEL, NOT A MEASUREMENT", 960, 975, 44, "model", anchor="middle", box=True)])
black("fade to black after the diamond", 405.78, 0.45)

# ---------------------------------------------------------------- 6:47 why so much metal?
globe("Y1 why is Mercury built like this?", 406.4, 0.6,
      {"cx": 940, "cy": 570, "radiusPx": {"from": 360, "to": 400, "ease": "linear"},
       "yaw": {"base": -70, "rate": 4}, "tilt": 14, "sun": CUT_SUN},
      sky=sky(0.42, 0.5, -10, 0.3, -6), vignette=0.5, cutaway={"mode": "open"},
      title={"text": "WHY SO MUCH METAL?", "at": "why"})
p8 = pilot("P8", "P8 giant impact", 413.9, 0.48)
p9 = pilot("P9", "P9 born farther out", 419.9, 0.5)
add({"id": "Y2 hit-and-run (scenarioGlance stand-in: a glancing hit)", "type": "scenarioImpact", "start": 425.12, "dissolveIn": 0.48,
     "stars": {"fade": 0.5, "dx": {"rate": -6}}, "cx": 760, "cy": 600, "r": 250, "coreR": 182,
     "hit": "hit", "blast": "collisions", "impactor": {"from": [1980, 40], "r": 80, "aim": [0.98, -0.35]}, "chunks": 60,
     "labels": [lab("YOUNG MERCURY", 760, 960, 36, "@start+0.15", anchor="middle")],
     "title": {"text": "HIT-AND-RUN?", "at": "@start+0.08"}})
globe("Y3a never about violence (calm, by the young Sun)", 428.18, 0.42,
      {"cx": 1150, "cy": 560, "radiusPx": {"from": 330, "to": 360, "ease": "linear"},
       "yaw": {"base": 170, "rate": 2.0}, "tilt": 8, "roll": -6, "sun": [-0.95, 0.2, 0.2]},
      sky=sky(0.55, 0.52, -14, 0.3, -4), vignette=0.55,
      flare={"x": -60, "y": 320, "strength": {"from": 0.4, "to": 0.6}, "size": 60})
add({"id": "Y3b iron sorted by magnetism (scenarioDisk stand-in)", "type": "scenarioMigrate", "start": 435.1, "dissolveIn": 0.32,
     "stars": {"fade": 0.5, "dx": {"rate": -3}},
     "sun": [300, 560], "inner": [400, 140], "outer": [1180, 380], "knock": "pulled2", "settle": "@end-0.3",
     "phase": {"base": -0.5, "rate": 0.2}, "innerPhaseOffset": 0.4, "planetR": 13, "planetColor": "#E2EA2C", "tag": True,
     "labels": [lab("YOUNG SUN", 300, 900, 32, "@start+0.2", anchor="middle"),
                lab("IRON GRAINS PULLED INWARD", 760, 200, 36, "pulled2", box=True),
                lab("MORE METAL CLOSE TO THE SUN", 760, 1000, 36, "closest2", box=True)],
     "title": {"text": "MAGNETIC SORTING?", "at": "@start+0.08"}})
add({"id": "Y5 remember the hollows (PIA16426, third framing)", "type": "still", "start": 442.0, "dissolveIn": 0.44,
     "src": PIA16426, "size": [1020, 1024], "fit": "height",
     "push": {"from": 0.78, "to": 0.88, "ease": "inOutQuad"}, "focus": [0.677, 0.648],
     "labels": [lab("HOLLOWS", 90, 330, 52, "hollows2", box=True), lab("SOMETHING EVAPORATING?", 90, 400, 32, "hollows2+0.4", box=True),
                lab("?", 330, 660, 150, "@end-2.6", anchor="middle")],
     "credit": CREDIT_LONG})
globe("Y6 potassium vs thorium (PIA14852 stand-in)", 447.95, 0.45,
      {"cx": 520, "cy": 560, "radiusPx": {"from": 310, "to": 340, "ease": "linear"},
       "yaw": {"base": 250, "rate": 3}, "tilt": 8, "sun": [-0.7, 0.3, 0.62]},
      sky=sky(0.58, 0.55, 22, 0.25, -4), vignette=0.5,
      labels=[lab("POTASSIUM", 960, 330, 48, "potassium", box=True), lab("BOILS AWAY EASILY", 960, 385, 30, "potassium+0.3", box=True),
              lab("THORIUM", 960, 510, 48, "thorium", box=True), lab("DOESN'T", 960, 565, 30, "thorium+0.3", box=True),
              lab("MIX: LIKE THE OTHER ROCKY PLANETS", 960, 720, 36, "mix", box=True),
              lab("NOT HIGHLY DEPLETED", 960, 775, 30, "mix+0.3", box=True)])
globe("Y7 rules out some hot, violent stories (scenario cards stand-in)", 455.9, 0.5,
      {"cx": 1280, "cy": 560, "radiusPx": {"from": 340, "to": 380, "ease": "linear"},
       "yaw": {"base": 40, "rate": 3}, "tilt": 10, "sun": [-0.85, 0.3, 0.45]},
      sky=sky(0.5, 0.45, 4, 0.25, -5), vignette=0.55, glare={"from": 0.1, "to": 0.4},
      labels=[lab("A GIANT IMPACT?", 110, 300, 36, "whatever"), lab("BORN FARTHER OUT?", 110, 360, 36, "whatever+0.25"),
              lab("HIT-AND-RUN?", 110, 420, 36, "whatever+0.5"), lab("MAGNETIC SORTING?", 110, 480, 36, "whatever+0.75"),
              lab("SOME HOT, VIOLENT IDEAS: RULED OUT", 110, 640, 40, "rules", box=True)])
add({"id": "P10 MESSENGER departing (PIA11412), nobody knows yet", "type": "clip", "start": 464.6,
     "src": "spacerace_assets/dc02_mercury/pia11412_messenger_departing_1080.mp4", "startFromS": 2.3, "playbackRate": 0.72,
     "width": 1080, "height": 1080, "credit": "Video courtesy of NASA/JHU APL/Carnegie Institution of Washington"})
black("fade to black before the payoff", 466.9, 0.5)

# ---------------------------------------------------------------- 7:48 two spacecraft, and the payoff
add({"id": "E1 spacecraft orbiting Mercury again", "type": "orbits", "start": 467.5, "dissolveIn": 0.6,
     "map": MAP, "section": "mercury", "stars": {"dx": {"rate": -4}},
     "planet": {"cx": 900, "cy": 580, "radiusPx": {"from": 200, "to": 220}, "yaw": {"base": 200, "rate": 5}, "tilt": 10,
                "sun": [-0.45, 0.35, 0.82]},
     "rot": -28,
     "orbits": [{"a": 1.45, "flat": 0.42, "c": 0, "phase": {"base": 0.6, "rate": 1.2}, "glow": "#9fd0ff", "drawAt": "@start+0.9"},
                {"a": 2.6, "flat": 0.42, "c": 1.6, "phase": {"base": 2.0, "rate": 0.3}, "glow": "#ffd59a", "drawAt": "@start+1.3"}],
     "labels": [lab("FIRST ORBITERS SINCE 2015", 1840, 980, 40, "first2", anchor="end")]})
add({"id": "E2 BepiColombo's journey (journey path stand-in)", "type": "scenarioMigrate", "start": 474.98, "dissolveIn": 0.5,
     "stars": {"fade": 0.5, "dx": {"rate": -3}},
     "sun": [330, 540], "inner": [360, 120], "outer": [1160, 330], "knock": "launched", "settle": "@end-0.15",
     "phase": {"base": -0.6, "rate": 0.12}, "innerPhaseOffset": 0.9, "planetR": 11, "planetColor": "#FFFFFF", "tag": True,
     "labels": [lab("EARTH'S ORBIT", 1515, 555, 30, "@start+0.3"), lab("MERCURY'S ORBIT", 120, 400, 30, "@start+0.3"),
                lab("ESA + JAXA", 1180, 850, 36, "europe", box=True),
                lab("LAUNCHED 20 OCT 2018", 1180, 910, 36, "launched", box=True),
                lab("8 YEARS TO GET THERE", 1180, 970, 36, "launched+0.6", box=True)],
     "title": {"text": "BEPICOLOMBO", "at": "bepi"}})
add({"id": "E3 in orbit 21 Nov, split in two 9 Dec", "type": "orbits", "start": 481.95, "dissolveIn": 0.4,
     "map": MAP, "section": "mercury", "stars": {"dx": {"rate": -5}},
     "planet": {"cx": 760, "cy": 600, "radiusPx": {"from": 190, "to": 210}, "yaw": {"base": 60, "rate": 6}, "tilt": 8,
                "sun": [-0.45, 0.35, 0.82]},
     "rot": -32,
     "orbits": [{"a": 1.42, "flat": 0.42, "c": 0, "phase": {"base": 1.2, "rate": 1.4}, "glow": "#9fd0ff", "drawAt": "slipped"},
                {"a": 2.6, "flat": 0.42, "c": 1.6, "phase": {"base": 2.6, "rate": 0.32}, "glow": "#ffd59a", "drawAt": "split"}],
     "labels": [lab("IN ORBIT SINCE 21 NOV 2026", 1840, 940, 36, "nov21", anchor="end", outAt="dec9-0.3"),
                lab("SEPARATED 9 DEC 2026", 1840, 940, 36, "dec9", anchor="end"),
                lab("ESA · MPO", 1000, 860, 38, "mpo", box=True),
                lab("JAXA · MIO", 1380, 240, 38, "mpo+0.4", box=True)]})
add({"id": "E4 second mission ever, first with two", "type": "orbits", "start": 491.3, "dissolveIn": 0.5,
     "map": MAP, "section": "mercury", "stars": {"dx": {"rate": 5}},
     "planet": {"cx": 1060, "cy": 520, "radiusPx": {"from": 165, "to": 150}, "yaw": {"base": 120, "rate": 6}, "tilt": 12,
                "sun": [-0.5, 0.35, 0.8]},
     "rot": 18,
     "orbits": [{"a": 1.45, "flat": 0.36, "c": 0, "phase": {"base": 3.5, "rate": 1.5}, "glow": "#9fd0ff", "drawAt": "@start+0.1"},
                {"a": 3.1, "flat": 0.36, "c": -1.9, "phase": {"base": 0.8, "rate": 0.35}, "glow": "#ffd59a", "drawAt": "@start+0.2"}],
     "labels": [lab("ESA · MPO", 1250, 700, 34), lab("JAXA · MIO", 420, 330, 34),
                lab("2ND MISSION EVER TO ORBIT MERCURY", 110, 900, 40, "second2", box=True),
                lab("1ST WITH TWO SPACECRAFT AT ONCE", 110, 965, 40, "first3", box=True)]})
add({"id": "E5 MPO maps the gravity in far more detail", "type": "orbits", "start": 497.24, "dissolveIn": 0.42,
     "map": MAP, "section": "mercury", "stars": {"dx": {"rate": -4}},
     "planet": {"cx": 880, "cy": 560, "radiusPx": {"from": 300, "to": 330}, "yaw": {"base": 300, "rate": 4}, "tilt": 10,
                "sun": [-0.45, 0.35, 0.82]},
     "rot": -20,
     "orbits": [{"a": 1.5, "flat": 0.42, "c": 0.1, "phase": {"base": 4.6, "rate": 0.9}, "glow": "#9fd0ff", "drawAt": "@start+0.2"}],
     "tugs": {"orbit": 0, "phases": [5.6, 6.1, 0.3, 0.8, 1.3, 1.8, 2.3], "at": "radio", "every": 0.3, "hold": 2.0, "len": 40},
     "gravity": {"t0": "map2", "t1": "underneath", "detail": 2.5, "sweep": "east", "lon0": 200, "seed": 2},
     "labels": [lab("ESA · MPO", 1400, 330, 38, "@start+0.3"),
                lab("SCIENCE FROM APRIL 2027", 1840, 990, 38, "april", anchor="end", box=True)]})
globe("E6 and the wobble in its spin", 507.15, 0.45,
      {"cx": 760, "cy": 540, "radiusPx": {"from": 330, "to": 350, "ease": "linear"},
       "yaw": {"base": 75, "rate": 1.0}, "tilt": 10, "sun": [-0.7, 0.3, 0.65]},
      sky=sky(0.56, 0.48, 16, 0.3, -5), vignette=0.5,
      libration={"amp": 12, "period": 2.4, "since": "@start+0.2"},
      labels=[lab("SPIN WOBBLES (EXAGGERATED)", 1200, 540, 38, "measure-0.5", box=True)])
globe("E7 how big is the core, how much is liquid", 511.06, 0.44,
      {"cx": {"from": 900, "to": 880}, "cy": 560, "radiusPx": {"from": 360, "to": 420, "ease": "inOutQuad"},
       "yaw": {"from": -58, "to": -32, "ease": "inOutQuad"}, "tilt": 14, "sun": CUT_SUN},
      sky=sky(0.48, 0.52, -6, 0.28, -6), vignette=0.5,
      cutaway={"mode": "open-at", "at": "big-0.2", "dur": 1.6},
      innerCore={"frac": 0.5, "show": tw(0, 1, "and_how", "and_how+0.8"), "glow": {"keys": [["and_how", 0], ["and_how+0.5", 0.8], ["@end", 0.4]]}},
      labels=[lab("HOW BIG IS THE CORE?", 1340, 330, 36, "big", box=True),
              lab("HOW MUCH IS STILL LIQUID?", 1340, 390, 36, "and_how-0.3", box=True)])
globe("E8 sharper diamond estimate", 516.2, 0.4,
      {"cx": {"from": 1080, "to": 1020, "ease": "linear"}, "cy": {"from": 1120, "to": 1170, "ease": "linear"},
       "radiusPx": {"from": 980, "to": 1100, "ease": "inOutQuad"}, "yaw": -38, "tilt": 12, "sun": [-0.38, 0.42, 0.82]},
      sky=sky(0.6, 0.48, 8, 0.25), vignette=0.55, cutaway={"mode": "open"},
      innerCore={"frac": 0.5},
      diamondBand={"width": 0.03, "show": {"keys": [["@start", 0.25], ["diamond5-0.4", 0.3], ["diamond5+0.5", 1]]},
                   "glow": {"keys": [["@start", 0], ["diamond5", 0], ["diamond5+0.4", 0.7], ["@end", 0.45]]}, "sparkleAt": "diamond5+0.2"},
      labels=[lab("DIAMOND LAYER?", 90, 130, 44, "sharper", box=True),
              lab("THICKNESS EXAGGERATED", 90, 185, 26, "sharper+0.2", box=True)])
globe("E9 which story is true? (scenario cards ring stand-in)", 519.76, 0.42,
      {"cx": 960, "cy": 545, "radiusPx": {"from": 270, "to": 235, "ease": "linear"},
       "yaw": {"base": 100, "rate": 4}, "tilt": 10, "sun": [-0.7, 0.32, 0.62]},
      sky=sky(0.5, 0.5, 0, 0.3, -5), vignette=0.55,
      labels=[lab("A GIANT IMPACT?", 330, 230, 38, "real2", anchor="middle", box=True),
              lab("BORN FARTHER OUT?", 1590, 230, 38, "real2+0.3", anchor="middle", box=True),
              lab("HIT-AND-RUN?", 330, 890, 38, "real2+0.6", anchor="middle", box=True),
              lab("MAGNETIC SORTING?", 1590, 890, 38, "real2+0.9", anchor="middle", box=True)])
e10 = pilot("H1", "E10 bookend: back to the crescent", 523.56, 0.4)
e10["view"]["radiusPx"] = {"from": 430, "to": 340, "ease": "inOutQuad"}
e10["view"]["expo"] = 1
e10["sky"]["opacity"] = 0.35
e10["flare"]["strength"] = {"from": 0.35, "to": 0.6}
black("end: fade to black (runs to the end of the v4 mix, 536.69 s)", 532.6, 1.4)

# "≈" has no glyph in the label font's loaded subsets (stills 2026-12-17: it fell back to a thin serif glyph): use "~"
def fix_text(o):
    if isinstance(o, dict):
        return {k: fix_text(v) for k, v in o.items()}
    if isinstance(o, list):
        return [fix_text(v) for v in o]
    if isinstance(o, str):
        return o.replace("≈ ", "~").replace("≈", "~")
    return o


shots[:] = [fix_text(s) for s in shots]
# strip helper None notes
for s in shots:
    if "note" in s and s["note"] is None:
        del s["note"]

doc = {
    "_about": ("DC-02 full episode (2026-12-17), composition DC-Episode. Voice timing from the v2 mix (voice from 3.0 s, words "
               "in dc02_episode_words.json); durationS is the v4 soundtrack, 536.69 s (same voice timing, 5 s music tail). "
               "Built from 03-HINH-DC-02.md; hook H1 to H6 and reveal P1 to P10 reuse the approved pilot round 4 shots with new cues. "
               "Shot starts sit in silences measured on the voice stem; dissolves by default, hard cuts only on the music drop (H4) "
               "and into archival (P10); fades through black at chapter breaks with long pauses. Stand-ins for planned NEW kinds and "
               "missing assets are named in each shot id; real archival stills (Arecibo, SVS 4312, PIA18151, PIA16426, NASA 2016 "
               "scarps) replaced five stand-ins on 2026-12-17. Regenerate: python studio/scripts/build_dc02_episode_shots.py <repo>, "
               "then make_shot_cues.py --spec studio/props/dc02_episode_cues.txt --duration 536.69."),
    "_colab_assets": ["spacerace_assets/textures/nasa_svs4851_starmap_2020_4k_gal.jpg"],
    "_colab_assets_why": ("The NASA starmap behind every shot with 'sky' is named only in code (Cinematic.tsx); listing it here "
                          "lets pack_remotion_colab_job.py --props pick it up (runbook lesson 15). The engine ignores this key."),
    "shots": shots,
}
old = {}
try:
    old = json.load(open(OUT, encoding="utf-8"))
except FileNotFoundError:
    pass
if "cues" in old:
    doc["cues"] = old["cues"]
    doc["durationS"] = old["durationS"]
json.dump(doc, open(OUT, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print(len(shots), "shots ->", OUT)
