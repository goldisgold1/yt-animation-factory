"""DC-02 v8 line plan (03-HINH-DC-02.md made runnable), 2026-12-18.

One entry per picture, in script order. "at" is the script phrase the shot starts on (the shot starts `lead` seconds
before it). "use" reuses a proven v35 design by the first word of its id; "set" replaces top-level keys, "strip"
drops keys (stale labels), "cues" pins a cue name to a v8 phrase. "spec" is a new design. Cue names inside a spec
that appear in "cues" are placed on those phrases.

Run (from studio/): python scripts/make_dc02_v8_plan.py  -> props/dc02_v8_plan.json
Then: python scripts/build_dc02_v8_shots.py --plan props/dc02_v8_plan.json --v8-words <radio cut words> --report
"""
import json

BG = "radial-gradient(ellipse at 45% 40%, #10284a 0%, #0a1a33 50%, #050c1a 100%)"
MERC = "spacerace_assets/textures/mercury_messenger_pia17386_orig.jpg"
EARTH = "spacerace_assets/textures/earth_bluemarble_nasa_4k.jpg"
SUNH = [-0.85, 0.25, 0.45]   # hook round 2: side light, deep shadows (the references' moody terminators)
EARTH_SAT = 0.55   # round 1 judges: the Blue Marble at 0.9 read as garish
EARTH_HALO = [0.5, 0.72, 1.0]   # a thin blue atmosphere at the limb
APL = "Image courtesy of NASA/Johns Hopkins University Applied Physics Laboratory/Carnegie Institution of Washington"


# BepiColombo's orbit picture (v3): one planet and one pair of polar orbits on one clock across H6, E3 and E5b
ORB_PLANET = {"cx": 1250, "cy": 600, "radiusPx": {"base": 235, "rate": 0.8, "since": "s69"},
              "yaw": {"base": 200, "rate": 5, "since": "s69"}, "tilt": 8, "sun": [-0.5, 0.35, 0.8], "expo": 1.05, "halo": 0.3}
ORB_MPO = {"a": 1.41, "flat": 0.3, "c": 0.21, "phase": {"base": 3.6, "rate": 0.9, "since": "s69"}, "glow": "#9fd0ff"}
ORB_MIO = {"a": 3.5, "flat": 0.3, "c": 2.26, "phase": {"base": 2.0, "rate": 0.11, "since": "s69"}, "glow": "#ffd59a"}
ORB_NOTE = "Orbits to scale, seen nearly edge-on"


def ORB_LABELS(mpo_at, mio_at):
    return [{"text": "MPO (ESA)", "x": 1250, "y": 165, "size": 34, "at": mpo_at, "anchor": "middle", "box": True},
            {"text": "MIO (JAXA)", "x": 1560, "y": 310, "size": 34, "at": mio_at, "box": True}]


def lab(text, at, x=110, y=980, size=44, **kw):
    d = {"text": text, "x": x, "y": y, "size": size, "at": at, "box": True}
    d.update(kw)
    return d


def globe(view, labels=None, **kw):
    s = {"type": "globe", "map": MERC, "section": "mercury",
         "sky": {"u": 0.58, "v": 0.48, "zoom": 2.4, "roll": -10, "opacity": 0.08, "dx": {"rate": -6}},
         "vignette": 0.55, "view": view, "dissolveIn": 0.5}
    if labels:
        s["labels"] = labels
    s.update(kw)
    return s


def card(heading, sub=None, sub_at=None, source=None):
    s = {"type": "chart", "theme": "blueprint", "bars": [], "zoom": {"from": 1.0, "to": 1.1, "ease": "linear"},
         "heading": heading, "headingAt": "@start-0.4", "settle": 0.85, "sweep": True, "dissolveIn": 0.5}
    if sub:
        s["subheading"], s["subheadingAt"] = sub, sub_at
    if source:
        s["source"] = source
    return s


PLAN = [
    # ---------------- HOOK (the approved hookB take) ----------------
    # Hook look pilot (2026-12-18, SOP v2 Gate 4a). The Gate 4 judges scored the old hook 2 to 3 of 5 on picture: a
    # near-black crescent opening, a cartoon lava core, a lens flare, Earth on a flat blue grid. Now one bright 3D
    # world: the sunlit ball of rock opens on "metal", slides aside for a 3D Moon, Earth is a real 3D globe that opens too.
    # Hook round 2 (2026-12-18, Gate 4a round 1: 2/2/2/3 against 5/4/4/5 and 5/5/5/5). The judges named: the cut-away
    # wedge flying off as a flat slab, flat front light, a garish Earth, four text styles, no wordless open, long ghosting
    # dissolves, a 10 s hold. Now: a 3 s cold open (lead 3.0) out of the dark, side light with deep shadows, the cut side
    # turning into view instead of a flying wedge, a muted Earth with a thin blue limb, one label per shot at most.
    {"start0": True, "spec": globe(                                  # (dark) Mercury looks like a ball of rock. But it's mostly metal.
        {"cx": 960, "cy": 560, "radiusPx": {"from": 330, "to": 470, "ease": "inOutQuad"},
         "yaw": {"keys": [["@start", 150], ["metal-0.6", 62], ["metal+0.9", -28], ["@end", -34]], "ease": "inOutQuad"},
         "tilt": {"from": 2, "to": 10}, "roll": 0, "sun": SUNH, "halo": 0.35,
         "expo": {"keys": [["@start", 0.0], ["@start+2.6", 1.0]], "ease": "inOutQuad"}},
        cutaway={"mode": "open"}, tag=False, dissolveIn=0.0, vignette=0.6, id="H1 out of the dark; the cut side turns into view on 'metal'"),
     "cues": {"metal": "mostly metal"}},
    {"at": "Its iron core is bigger", "lead": 0.1, "cues": {"core": "Its iron core", "moon": "bigger than our entire Moon"}, "spec": {
        "id": "P3 the open planet slides aside for a 3D Moon", "type": "fieldLines", "background": "#000",
        "stars": {"dx": {"rate": -5}}, "zoom": {"from": 1.0, "to": 1.05, "ease": "linear"}, "dissolveIn": 0.2,
        "planets": [
            {"kind": "globe", "map": MERC, "section": "mercury", "cutaway": {"mode": "open"},
             "cx": {"from": 960, "to": 640, "t0": "core", "t1": "moon+0.3", "ease": "inOutQuad"}, "cy": {"from": 560, "to": 520, "t0": "core", "t1": "moon+0.3", "ease": "inOutQuad"},
             "r": {"from": 470, "to": 380, "t0": "core", "t1": "moon+0.3", "ease": "inOutQuad"},
             "view": {"yaw": {"from": -34, "to": -24, "ease": "linear"}, "tilt": 10, "sun": SUNH, "halo": 0.35}},
            {"kind": "globe", "map": "spacerace_assets/textures/nasa_lroc_color_2k.jpg",
             "cx": {"from": 2300, "to": 1380, "t0": "moon-0.7", "t1": "moon+0.2", "ease": "outCubic"}, "cy": 520, "r": 271,
             "view": {"yaw": {"from": 20, "to": 32, "ease": "linear"}, "tilt": 6, "sun": SUNH, "halo": 0.2},
             "labels": [{"text": "THE WHOLE MOON", "dy": 340, "size": 38, "box": True, "at": "moon+0.1"}]}]}},
    {"at": "No other planet in our solar system", "use": "T1", "cues": {"diamond1": "nobody knows why"}, "strip": ["flare"],
     "set": {"dissolveIn": 0.4}},   # dive toward the surface, no flare
    {"at": "Whatever happened to Mercury could tell us", "cues": {"earthcore": "how Earth got its iron core"}, "spec": {
        "id": "W1 Earth turns its cut side into view: its own iron core", "type": "fieldLines", "background": "#000",
        "stars": {"dx": {"rate": -6}}, "zoom": {"from": 1.0, "to": 1.08, "ease": "inOutQuad"}, "dissolveIn": 0.3,
        "planets": [
            {"kind": "globe", "map": EARTH, "section": "earth", "cutaway": {"mode": "open"},
             "cx": {"from": 720, "to": 690, "ease": "linear"}, "cy": 540, "r": 400,
             "view": {"yaw": {"from": -58, "to": -42, "ease": "linear"},
                      "tilt": 18, "sun": SUNH, "sat": EARTH_SAT, "relief": 0, "halo": 1.2, "haloColor": EARTH_HALO}},
            {"kind": "globe", "map": MERC, "section": "mercury", "cutaway": {"mode": "open"},
             "cx": {"from": 1520, "to": 1460, "ease": "linear"}, "cy": 600, "r": 153,
             "view": {"yaw": {"from": -40, "to": -20, "ease": "linear"}, "tilt": 10, "sun": SUNH, "halo": 0.35}}]}},

    # ---------------- REVEAL ----------------
    {"at": "Mercury's core reaches about eighty-five percent", "use": "P1", "cues": {"slice": "Mercury's core reaches", "pct85": "eighty-five percent"},
     "set": {"cutaway": {"mode": "open"}, "dissolveIn": 0.3,   # already open: round 1 judges called the second opening redundant
             "view": {"cx": {"from": 930, "to": 900, "ease": "linear"}, "cy": 560, "radiusPx": {"from": 330, "to": 400, "ease": "inOutQuad"},
                      "yaw": {"from": -54, "to": -26, "ease": "inOutQuad"}, "tilt": 12, "roll": 0, "sun": SUNH, "halo": 0.35}}},
    {"at": "And the rock we think of as Mercury", "use": "P4", "cues": {"km400": "four hundred kilometers"},
     "set": {"dissolveIn": 0.3,
             "view": {"cx": {"from": 820, "to": 640, "ease": "inOutQuad"}, "cy": {"from": 560, "to": 780, "ease": "inOutQuad"},
                      "radiusPx": {"from": 420, "to": 700, "ease": "inOutQuad"}, "yaw": {"from": -22, "to": -30}, "tilt": 12, "roll": 0,
                      "sun": SUNH, "halo": 0.35}}},
    # the LA to Las Vegas line on Earth from orbit (round 1: the shell shot held 10 s); it leads into the Earth comparison
    {"at": "Roughly the drive from Los Angeles", "cues": {"vegas": "to Las Vegas"}, "spec": globe(
        {"cx": 960, "cy": {"from": 820, "to": 760, "ease": "linear"}, "radiusPx": {"from": 820, "to": 960, "ease": "inOutQuad"},
         "yaw": {"from": 113, "to": 106, "ease": "linear"}, "tilt": 34, "roll": 0, "sun": [-0.6, 0.45, 0.66],
         "sat": EARTH_SAT, "relief": 0, "halo": 1.2, "haloColor": EARTH_HALO},
        [lab("LOS ANGELES TO LAS VEGAS: ~400 KM", "@start+0.2", x=960, y=120, size=42, anchor="middle")],
        map=EARTH, section="earth", tag=False, dissolveIn=0.3, id="P5 Earth from orbit: the drive from LA to Las Vegas")},
    {"at": "Earth's core, for comparison", "lead": -0.25, "cues": {"earth2": "Earth's core", "half": "a little past halfway out"}, "spec": {
        "id": "P6 Earth and Mercury cut open at the same size", "type": "fieldLines", "background": "#000",
        "stars": {"dx": {"rate": -4}}, "zoom": {"from": 1.0, "to": 1.06, "ease": "linear"}, "dissolveIn": 0.3,
        "planets": [
            {"kind": "globe", "map": EARTH, "section": "earth", "cutaway": {"mode": "open"}, "cx": 580, "cy": 500, "r": 300,
             "view": {"yaw": {"from": -52, "to": -40, "ease": "linear"}, "tilt": 18, "sun": SUNH, "sat": EARTH_SAT, "relief": 0, "halo": 1.2, "haloColor": EARTH_HALO},
             "labels": [{"text": "EARTH: CORE 55% OF THE WAY OUT", "dy": 380, "size": 34, "box": True, "at": "half-0.4"}]},
            {"kind": "globe", "map": MERC, "section": "mercury", "cutaway": {"mode": "open"}, "cx": 1340, "cy": 500, "r": 300,
             "view": {"yaw": {"from": -52, "to": -40, "ease": "linear"}, "tilt": 18, "sun": SUNH, "halo": 0.35},
             "labels": [{"text": "MERCURY: 85%", "dy": 380, "size": 34, "box": True, "at": "@start+0.3"}]}],
        "note": "Shown at the same size"}},
    {"at": "So the smallest planet is basically", "use": "P7",
     "set": {"view": {"cx": 960, "cy": 575, "radiusPx": {"from": 360, "to": 430, "ease": "linear"}, "yaw": {"from": -12, "to": 30, "ease": "linear"},
                      "tilt": {"from": 26, "to": 14}, "roll": 0, "sun": SUNH, "halo": 0.35}}},
    {"at": "Planets aren't supposed to come out", "use": "Y1"},
    {"at": "Maybe something huge slammed", "use": "P8",   # chunk check: the two labels swapped on top of each other
     "set": {"labels": [{"text": "YOUNG MERCURY", "x": 960, "y": 1045, "size": 36, "at": "@start-0.4", "anchor": "middle", "box": True, "outAt": "blasted-0.5"},
                        {"text": "MOSTLY IRON LEFT", "x": 960, "y": 1045, "size": 36, "at": "blasted+0.1", "anchor": "middle", "box": True}]}},
    {"at": "Or maybe it was a hit-and-run.", "use": "Y2",
     "cues": {"hit": "in a glancing blow", "collisions": "loses a big part"},
     # chunk check: the bigger planet slid across Mercury's core; now it grazes the right flank and carries on (graze)
     "set": {"impactor": {"from": [1834, 1603], "r": 430, "aim": [0.954, -0.301], "graze": 0.75},
             "run": {"to": [990, -1067], "r": 420, "dur": 2.2},
             "labels": [{"text": "YOUNG MERCURY", "x": 820, "y": 1000, "size": 36, "at": "@start-0.4", "anchor": "middle", "box": True},
                        {"text": "A BIGGER YOUNG PLANET", "x": 1500, "y": 1000, "size": 36, "at": "clips", "anchor": "middle", "box": True, "outAt": "hit+1.2"},
                        ]},
     "cues_extra": {"clips": "clips a bigger planet", "once": "Do that once or twice"}},
    # "Do that once or twice": the result, not a frozen diagram (chunk check: 6 s of nothing moving)
    {"at": "Do that once or twice", "cues": {"once": "Do that once"}, "spec": globe(
        {"cx": 960, "cy": 560, "radiusPx": {"from": 360, "to": 430, "ease": "inOutQuad"}, "yaw": {"from": -52, "to": -34, "ease": "linear"},
         "tilt": 12, "roll": 0, "sun": [-0.5, 0.42, 0.75], "halo": 0.3},
        [lab("ONCE OR TWICE: MOSTLY METAL", "once", x=960, y=1000, size=42, anchor="middle")],
        cutaway={"mode": "open-at", "at": "@start+0.4"}, dissolveIn=0.5, id="Y2b a ball of mostly metal")},
    {"at": "And the missing rock?", "spec": {
        "type": "fieldLines", "background": BG, "zoom": {"from": 1.0, "to": 1.1},
        "planets": [
            {"kind": "image", "map": "spacerace_assets/textures/venus_mariner10_pia23791_disc.png", "cx": 620, "cy": 500, "r": 230,
             "labels": [{"text": "VENUS?", "dy": 310, "size": 44, "box": True, "at": "venus"}]},
            {"kind": "image", "map": "spacerace_assets/textures/earth_dscovr_epic_2015_disc.png", "cx": 1300, "cy": 500, "r": 240,
             "labels": [{"text": "EARTH?", "dy": 310, "size": 44, "box": True, "at": "earth"}]}],
        "title": {"text": "THE MISSING ROCK", "at": "@start"}, "credit": "NASA/JPL-Caltech · NASA DSCOVR"},
     "cues": {"venus": "inside Venus or Earth", "earth": "or Earth today"}},
    {"at": "To test those stories", "use": "H3", "lead": -0.2},

    # ---------------- WEIGHT AND SPIN ----------------
    {"at": "You can't drill into a planet.", "use": "W4a"},
    {"at": "MESSENGER circled Mercury for years", "use": "W4b", "set": {"filter": "brightness(1.35) contrast(1.06)"}},   # chunk check: the craft read as a dark silhouette
    {"at": "helped map the weight inside", "use": "W6", "lead": 0.2},
    {"at": "Then there's the spin.", "lead": 0.1, "spec": {
        "type": "spinOrbit", "period": 1.6, "drawAt": "@start", "counter": {"at": "@start+0.5"},
        "labels": [lab("SPINS ONCE EVERY 59 EARTH DAYS", "@start+0.3", x=960, y=110, size=40, anchor="middle")]},
     "cues": {"slowly": "turns so slowly"}},
    {"at": "one day there, from sunrise to sunrise", "spec": {
        "type": "dayYear", "heading": {"text": "ONE DAY, TWO YEARS", "at": "@start+0.1"},
        "rows": [{"text": "ONE MERCURY YEAR", "days": 88, "at": "@start+0.3"},
                 {"text": "ONE MERCURY DAY (SUNRISE TO SUNRISE)", "days": 176, "at": "@start+1.0", "highlight": True, "value": "176 EARTH DAYS"}],
        "bracket": {"at": "two", "row": 1, "every": 88, "text": "= 2 MERCURY YEARS"}},
     "cues": {"two": "about two of its years"}},
    {"at": "If you lived there", "use": "H4"},
    {"at": "And that spin is how you can tell", "spec": globe(
        {"cx": 960, "cy": 560, "radiusPx": {"from": 520, "to": 600, "ease": "inOutQuad"}, "yaw": {"base": 80, "rate": 14},
         "tilt": 6, "sun": [-0.7, 0.3, 0.6], "halo": 0.3},
        [lab("LIQUID INSIDE?", "liquid", x=960, y=980, anchor="middle"),
         lab("LIKE A RAW EGG: WATCH IT SPIN", "egg", x=960, y=150, size=40, anchor="middle")]),
     "cues": {"liquid": "liquid inside", "egg": "a raw egg"}},
    {"at": "Every eighty-eight days", "spec": globe(
        {"cx": 960, "cy": 1330, "radiusPx": 1150,
         "yaw": {"keys": [["@start", 0], ["@start+1.3", 9], ["@start+2.6", 0], ["@start+3.9", 9], ["@start+5.2", 0],
                          ["@start+6.5", 9], ["@start+7.8", 0], ["@start+9.1", 9], ["@start+10.4", 0], ["@start+11.7", 9]], "ease": "inOutQuad"},
         "tilt": 4, "sun": [-0.6, 0.3, 0.7], "halo": 0.3},
        [lab("SPEEDS UP, SLOWS DOWN (EXAGGERATED)", "@start+0.4", x=960, y=150, size=40, anchor="middle"),
         lab("~420 M EITHER WAY AT THE EQUATOR", "meters", x=960, y=1000, anchor="middle")]),
     "cues": {"meters": "four hundred meters"}},
    {"at": "In two thousand seven, a team", "spec": {
        "type": "radarWobble", "dish": {"src": "spacerace_assets/dc02_mercury/pia26150_goldstone_gssr_sunset.jpg"},
        "beamAt": "radar", "planet": {"ampDeg": 16, "period": 2.6, "since": "@start+0.5"},
        "chart": {"at": "twice", "solidText": "SOLID PLANET", "measuredText": "MEASURED: ABOUT 2x"},
        "title": {"text": "RADAR, 2007", "at": "@start+0.2"},
        "credit": "Goldstone dish: NASA/JPL-Caltech", "dissolveIn": 0.5},
     "cues": {"radar": "with radar bounced", "twice": "about twice as big"}},
    {"at": "So the outer core can't be stuck", "use": "F6b", "strip": ["innerCore"],
     "set": {"labels": [lab("LIQUID OUTER CORE", "liquid", x=960, y=150, anchor="middle")]},
     "cues_extra": {"liquid": "the outer core can't"}},

    # ---------------- LAYERS ----------------
    {"at": "And that cannonball seems to have layers.", "use": "HT1", "lead": 0.0, "cues": {"y2019": "In twenty nineteen"},
     "set": {"cutaway": {"mode": "open"}, "dissolveIn": 0.25,
             "view": {"cx": 960, "cy": 600, "radiusPx": {"from": 540, "to": 580, "ease": "linear"}, "yaw": {"base": -55, "rate": 1.2},
                      "tilt": 8, "sun": [-0.7, 0.3, 0.65], "halo": 0.3},
             "labels": [{"text": "SPIN WOBBLES (EXAGGERATED)", "x": 960, "y": 1000, "size": 40, "at": "y2019+0.4", "anchor": "middle", "box": True}]}},
    {"at": "and found evidence of something solid", "use": "HT2", "cues": {"k2000": "two thousand kilometers"},
     "set": {"push": {"from": 0.86, "to": 0.92, "ease": "inOutQuad"}, "focus": [0.5, 0.5]}},
    {"at": "That's very nearly the size", "use": "HT3",   # chunk check: title named the whole planet a core; icons not to scale
     "set": {"heading": "KM ACROSS",
             "bars": [{"name": "MERCURY'S", "sub": "SOLID INNER CORE", "value": 2000, "valueText": "~2,000", "highlight": True, "at": "@start-0.7"},
                      {"name": "EARTH'S", "sub": "SOLID INNER CORE", "value": 2440, "valueText": "~2,400", "at": "@start-0.7"},
                      {"name": "MERCURY", "sub": "WHOLE PLANET", "value": 4880, "valueText": "4,880", "at": "@start-0.7"}]}},
    # chunk check 2026-12-18: the flat section disc showed no edge between the solid heart and the molten metal. Now the
    # cut-open planet with its inner core drawn; then one continuous move: the core cools, the planet closes and shrinks.
    {"at": "If they're right", "cues": {"solid2": "a solid iron heart", "wrapped1": "wrapped in molten metal", "wrapped2": "in a thin skin"}, "spec": globe(
        {"cx": 1240, "cy": 560, "radiusPx": {"from": 415, "to": 440, "ease": "linear"}, "yaw": {"from": -44, "to": -36, "ease": "linear"},
         "tilt": 12, "roll": 0, "sun": [-0.5, 0.42, 0.75], "halo": 0.3},
        [{"text": "SOLID IRON HEART", "x": 90, "y": 500, "size": 44, "at": "solid2", "box": True, "pointer": {"from": [560, 492], "to": [1197, 505]}},
         {"text": "WRAPPED IN MOLTEN METAL", "x": 90, "y": 640, "size": 40, "at": "wrapped1", "box": True, "pointer": {"from": [690, 632], "to": [1052, 556]}},
         {"text": "THIN SKIN OF ROCK", "x": 90, "y": 180, "size": 40, "at": "wrapped2", "box": True, "pointer": {"from": [530, 172], "to": [1184, 174]}}],
        cutaway={"mode": "open"}, innerCore={"frac": 0.5, "show": 1, "glow": 0.45}, dissolveIn=0.4, id="HT4 the layers, in the cut-open planet")},

    # ---------------- SHRINKING ----------------
    # one continuous shot (plan market check: no more than 2 globe shots in a row): the core cools, then the planet closes
    # and shrinks. Was a flat crater photo and a jagged Mariner 10 mosaic.
    {"at": "Mercury's metal core has been losing heat", "cues": {"heat": "losing heat", "shrinks": "the whole planet shrinks"}, "spec": globe(
        {"cx": {"from": 1240, "to": 960, "t1": "shrinks-0.6", "ease": "inOutQuad"}, "cy": 560,
         "radiusPx": {"keys": [["@start", 440], ["shrinks-0.6", 400], ["@end", 330]], "ease": "inOutQuad"},
         "yaw": {"from": -36, "to": -12, "ease": "linear"}, "tilt": 12, "roll": 0, "sun": [-0.5, 0.42, 0.75], "halo": 0.3,
         "expo": {"from": 1.0, "to": 0.9, "ease": "linear"}},
        # v3 (final-file check 2026-12-19): the closing lid flew in from off frame and left a popping seam; the planet now
        # stays open while it cools and shrinks, and the words sit clear of its bright lower rim
        [lab("LOSING HEAT FOR BILLIONS OF YEARS", "heat", x=90, y=150, size=40, outAt="shrinks-0.5"),
         lab("THE WHOLE PLANET SHRINKS", "shrinks", x=90, y=150, size=40)],
        cutaway={"mode": "open"},
        innerCore={"frac": 0.5, "show": 1, "glow": {"from": 0.45, "to": 0.0, "t1": "shrinks-1.4", "ease": "linear"}},
        note="Shrinking exaggerated", dissolveIn=0.3, id="S1 the core cools, the planet closes and shrinks")},
    {"at": "Its crust is one single shell", "use": "S2", "strip": ["labels"]},
    {"at": "The biggest, Enterprise Rupes", "spec": {
        "type": "still", "src": "spacerace_assets/dc02_mercury/pia19243_enterprise_rupes.jpg", "size": [1800, 1461],
        "fit": "height", "push": {"from": 0.93, "to": 1.0, "ease": "inOutQuad"}, "focus": [0.5, 0.5],   # whole photo: no clipped arrows or edge wedges
        "labels": [lab("ENTERPRISE RUPES", "@start+0.2", y=150, size=52),
                   lab("OVER 800 KM LONG", "eight", y=225, size=40),
                   lab("OVER 3 KM TALL", "three", y=290, size=40)],
        "credit": APL, "grade": "space",
        "motion": {"rotate": {"from": 0.5, "to": -0.5, "ease": "inOutQuad"}, "dx": {"from": 0, "to": -20, "ease": "inOutQuad"},
                   "dy": {"from": 0, "to": 0, "ease": "inOutQuad"}, "dust": 30}, "dissolveIn": 0.5},
     "cues": {"eight": "more than eight hundred", "three": "over three kilometers"}},
    {"at": "nearly twice as tall as the Grand Canyon", "lead": 0.2, "spec": {
        "type": "chart", "kind": "bars", "theme": "blueprint", "area": [520, 300, 880, 500], "max": 4, "ticks": [0, 1, 2, 3, 4],
        "axisLabel": "KM", "zoom": {"from": 1.0, "to": 1.1, "ease": "linear"},
        "heading": "NEARLY TWICE AS TALL", "headingAt": "@start-0.4", "source": "NASA PIA19243 · National Park Service",
        "bars": [{"name": "ENTERPRISE RUPES", "sub": "HEIGHT", "value": 3, "valueText": "OVER 3 KM", "highlight": True, "at": "@start-0.7"},
                 {"name": "GRAND CANYON", "sub": "DEPTH", "value": 1.6, "valueText": "~1.6 KM", "at": "@start-0.7"}],
        "settle": 0.85, "sweep": True, "dissolveIn": 0.5}},
    {"at": "because in twenty sixteen", "use": "S5a",   # starts later so the canyon chart holds about 4 s; the photo shown whole
     "set": {"src": "spacerace_assets/dc02_mercury/nasa2016_small_scarps_inset.jpg", "size": [675, 675], "fit": "height",
             "push": {"from": 0.88, "to": 0.95, "ease": "linear"}, "focus": [0.5, 0.5]}},
    {"at": "One estimate says that if the core", "spec": globe(
        {"cx": 960, "cy": 560, "radiusPx": {"from": 470, "to": 415, "t0": "frozen", "t1": "@end-0.3", "ease": "inOutQuad"},
         "yaw": {"base": 150, "rate": 3}, "tilt": 8, "sun": [-0.7, 0.3, 0.6], "halo": 0.3},
        [lab("IF THE CORE FROZE SOLID", "frozen", x=960, y=130, size=44, anchor="middle"),
         lab("~17 KM SMALLER IN RADIUS", "seventeen", x=960, y=1000, anchor="middle")],
        note="Shrinking exaggerated"),
     "cues": {"frozen": "froze solid", "seventeen": "seventeen kilometers"}},
    # "wrinkles" (was a grey DEM; the fault map is already on the "cliffs" line 30 s earlier): low over the terminator,
    # a grazing Sun raking the ground
    {"at": "Mercury may still be, very slowly", "cues": {"unlike": "And unlike us"}, "spec": globe(
        {"cx": 960, "cy": {"from": 1720, "to": 1660, "ease": "linear"}, "radiusPx": {"from": 1300, "to": 1380, "ease": "linear"},
         "yaw": {"base": 200, "rate": 2}, "tilt": 18, "roll": {"from": -4, "to": 2}, "sun": [-0.92, 0.12, 0.35],
         "relief": 5, "reliefSmooth": 4, "expo": 1.15, "halo": 0.2},
        [lab("CLIFFS FROM A SHRINKING PLANET", "unlike", x=960, y=150, size=42, anchor="middle")],
        dissolveIn=0.5, id="S5b the wrinkles under a grazing Sun")},

    # ---------------- THE FIELD ----------------
    {"at": "And yet something down there is still molten", "use": "HT5",   # chunk check: loops ran off both sides of the frame
     "set": {"zoom": {"from": 1.0, "to": 1.05, "ease": "linear"},
             "planets": [{"kind": "globe", "map": MERC, "cx": 960, "cy": 540, "r": 260,
                          "view": {"yaw": {"base": 60, "rate": 4}, "tilt": 0, "sun": [-0.6, 0.3, 0.75], "halo": 0.3},
                          # v3: open lines out of both poles, so the field visibly comes out of the poles, not the sides
                          "field": {"lines": 5, "inner": 1.5, "reach": 3.1, "planes": 3, "opacity": 1.0, "drawAt": "@start-0.4", "drawDur": 1.8, "width": 3.4,
                                    "poles": {"north": 3, "south": 3}}}]}},
    {"at": "Of all the rocky planets", "use": "F1", "set": {"filter": "brightness(1.6) contrast(1.05)"}},
    {"at": "And scientists think Mercury's is powered", "cues": {"churn": "is powered by"}, "spec": globe(   # was the molten Voronoi ball
        {"cx": {"from": 960, "to": 930, "ease": "linear"}, "cy": {"from": 600, "to": 680, "ease": "inOutQuad"},
         "radiusPx": {"from": 470, "to": 640, "ease": "inOutQuad"}, "yaw": {"from": -48, "to": -34, "ease": "linear"},
         "tilt": 12, "roll": 0, "sun": [-0.5, 0.42, 0.75], "halo": 0.3},
        [lab("CHURNING LIQUID METAL", "churn", x=960, y=1000, size=42, anchor="middle")],
        cutaway={"mode": "open"}, innerCore={"frac": 0.5, "show": 1, "glow": 0.3}, dissolveIn=0.5,
        id="F2 the churning liquid core, inside the cut-open planet")},
    {"at": "But it's a strange field.", "use": "F3", "cues": {"pct1": "one percent"}},
    # v3 (final-file check 2026-12-19): the shift now starts on "lopsided", the south pole keeps its (fewer) lines, the
    # north gets more, the outer loop stays inside the frame and the stacked labels get room
    {"at": "And it's lopsided.", "use": "F4a", "cues": {"k500": "five hundred kilometers", "north3": "more than three times stronger"},
     "set": {"planets": [{"kind": "globe", "map": MERC, "cx": 760, "cy": 560, "r": 250,
                          "view": {"yaw": {"base": 60, "rate": 4}, "tilt": 0, "sun": [-0.6, 0.3, 0.75], "halo": 0.3},
                          "field": {"lines": 4, "inner": 1.5, "reach": 2.4, "planes": 3, "opacity": 0.85,
                                    "offset": {"from": 0, "to": 0.2, "t0": "@start+0.5", "t1": "@start+1.7"},
                                    "poles": {"north": 4, "south": 2},
                                    "equator": {"real": True, "magnetic": True, "at": "equator", "span": 2.5}},
                          "labels": [{"text": "484 KM NORTH", "dx": 640, "dy": -178, "size": 40, "anchor": "start", "at": "k500+1.3", "box": True},
                                     {"text": "ABOUT 1/5 OF THE RADIUS", "dx": 640, "dy": -128, "size": 28, "anchor": "start", "at": "k500+1.5", "box": True},
                                     {"text": "MAGNETIC EQUATOR", "dx": 640, "dy": -58, "size": 30, "anchor": "start", "at": "k500+1.1", "box": True},
                                     {"text": "EQUATOR", "dx": 640, "dy": 30, "size": 30, "anchor": "start", "at": "equator", "box": True}]}]},
     "add_labels": [lab("NORTH POLE FIELD: 3.4x THE SOUTH", "north3-0.4", x=1810, y=980, size=40, anchor="end")]},
    {"at": "Explaining a field this weak", "use": "F5", "cues": {"hard": "surprisingly hard"},
     "set": {"labels": [lab("WEAK, AND HARD TO EXPLAIN", "@start+0.6", x=110, y=190, size=44)]}},

    # ---------------- THE DIAMOND ----------------
    {"at": "Part of the answer may start", "use": "E4a", "set": {"labels": []}},
    {"at": "Mercury's surface is unusually dark.", "lead": 0.15, "use": "D0", "cues": {"unusually_d0": "Mercury's surface"}},
    {"at": "MESSENGER's final low passes", "use": "D1"},
    {"at": "helped show why.", "cues": {"graphite": "Graphite. The same", "crust2": "an ancient crust", "ocean": "an ocean of magma"}, "spec": {
        "id": "D3 graphite: the dark ground MESSENGER mapped", "type": "still",
        "src": "spacerace_assets/dc02_mercury/usgs_mdis_global_color_665m_8k.jpg", "size": [8192, 4096], "fit": "cover",
        "push": {"from": 3.7, "to": 4.1, "ease": "linear"}, "focus": [0.903, 0.694], "filter": "saturate(1.4) contrast(1.12)",
        "credit": "Image: NASA/JHU APL/Carnegie Institution of Washington, ASU, USGS", "grade": "space",
        "labels": [lab("GRAPHITE", "graphite", y=150, size=60, outAt="crust2-0.5"),
                   lab("AS IN A PENCIL", "graphite+0.4", y=225, size=36, outAt="crust2-0.5"),
                   lab("REMAINS OF AN ANCIENT CRUST?", "crust2", y=150, size=40),
                   lab("IT FLOATED ON A MAGMA OCEAN", "ocean", y=215, size=36)],
        "motion": {"rotate": {"from": -0.3, "to": 0.4, "ease": "inOutQuad"}, "dx": {"from": 0, "to": 30, "ease": "inOutQuad"},
                   "dy": {"from": 0, "to": 0, "ease": "inOutQuad"}, "dust": 30}, "dissolveIn": 0.4}},
    {"at": "In twenty twenty-four, a team asked", "use": "D5a", "cues": {"k50000": "fifty thousand times", "lab": "high-pressure experiments"},
     "add_labels": [lab("A 2024 STUDY", "@start+0.3", x=1810, y=150, size=40, anchor="end"),
                    lab("LAB EXPERIMENTS, THEN MODELS", "lab", x=1810, y=215, size=36, anchor="end")]},
    {"at": "Their answer: as Mercury's solid iron heart", "use": "D6", "cues": {"k15": "fifteen to eighteen"},
     # chunk check 2026-12-18: the DIAMOND LAYER? pointer landed in the molten core and the thickness labels overlapped the next
     # shot. The pointer now hits the band on the z = 0 face (projected for this view), and the camera holds while it is up.
     "set": {"view": {"cx": {"keys": [["@start", 900], ["diamond3+0.6", 880], ["diamond3+2.4", 880], ["k15-0.3", 1000]], "ease": "inOutQuad"},
                      "cy": {"keys": [["@start", 560], ["diamond3+0.6", 560], ["diamond3+2.4", 560], ["k15-0.3", 1180]], "ease": "inOutQuad"},
                      "radiusPx": {"keys": [["@start", 440], ["diamond3+0.6", 470], ["diamond3+2.4", 470], ["k15-0.3", 1150]], "ease": "inOutQuad"},
                      "yaw": {"keys": [["@start", -50], ["diamond3+0.6", -40], ["diamond3+2.4", -40], ["k15-0.3", -40]], "ease": "inOutQuad"},
                      "tilt": 12, "sun": [-0.38, 0.42, 0.82], "halo": 0.3},
             "labels": [{"text": "SOLID HEART GROWS", "x": 1380, "y": 650, "size": 40, "at": "grew", "box": True, "outAt": "diamond3-0.4",
                         "pointer": {"from": [1370, 628], "to": [880, 560]}},
                        {"text": "DIAMOND LAYER?", "x": 1380, "y": 205, "size": 40, "at": "diamond3+0.2", "box": True,
                         "pointer": {"from": [1370, 215], "to": [1110, 306]}, "outAt": "diamond3+2.3"},
                        {"text": "~15 TO 18 KM THICK", "x": 90, "y": 130, "size": 46, "at": "k15", "box": True, "outAt": "@end-0.7"},
                        {"text": "(\u00b1 10.6 KM)", "x": 90, "y": 195, "size": 34, "at": "k15+0.3", "box": True, "outAt": "@end-0.7"}]}},
    {"at": "On their middle numbers", "use": "D9"},
    {"at": "Before anyone gets ideas", "use": "D10", "cues": {"k400b": "four hundred kilometers down", "rock": "under solid rock",
                                                          "planet_closest": "kilometers down under", "sun2": "under solid rock"},
     "set": {"labels": [lab("BURIED ~400 KM DOWN", "k400b", x=110, y=150), lab("UNDER SOLID ROCK", "rock-0.7", x=110, y=215, size=40)]}},
    {"at": "on the planet closest to the Sun. The diamonds", "lead": 0.0, "use": "I1", "cues": {"safe": "The diamonds are safe"},
     "set": {"filter": "brightness(0.72) contrast(1.15) saturate(1.1)", "labels": [lab("THE DIAMONDS ARE SAFE", "safe", x=110, y=560, size=48)]}},
    {"at": "because diamond carries heat", "use": "D12", "lead": 0.2},

    # ---------------- THE CLUES ----------------
    {"at": "So, back to the crash stories.", "use": "S4",
     "set": {"title": {"text": "THE VIOLENT STORIES", "at": "@start+0.2"}, "labels": [lab("A PROBLEM ON THE SURFACE", "surface", x=960, y=980, anchor="middle")],
             "credit": "Image courtesy of NASA/JHUAPL/CIW"},
     "cues": {"surface": "have a problem"}},
    {"at": "MESSENGER found shallow, bright pits", "use": "Ho1", "cues": {"hollows": "shallow, bright pits"},
     # chunk check 2026-12-18: the old picture was half shadow with a misleading pointer; PIA19267 is a field of hollows
     "set": {"src": "spacerace_assets/dc02_mercury/pia19267_field_of_hollows.jpg", "size": [1024, 1024], "focus": [0.5, 0.45],
             "push": {"from": 1.0, "to": 1.14, "ease": "linear"}, "filter": "contrast(1.12) brightness(1.04)",
             "credit": "Image courtesy of NASA/JHU APL/Carnegie Institution of Washington",
             "labels": [{"text": "HOLLOWS", "x": 90, "y": 520, "size": 60, "at": "hollows", "box": True,
                         "pointer": {"from": [370, 540], "to": [1190, 730], "ring": 60}},
                        {"text": "SOME HOUSE-SIZED", "x": 1500, "y": 330, "size": 40, "at": "some1", "box": True},
                        {"text": "SOME OVER A MILE ACROSS", "x": 1500, "y": 400, "size": 34, "at": "some2-0.25", "box": True}]}},
    {"at": "We haven't seen anything quite like them", "use": "Ho3"},
    {"at": "They're among the youngest features", "use": "Ho4",
     # PIA19246: hollows with almost no craters inside them, which is why they are thought to be young
     "set": {"src": "spacerace_assets/dc02_mercury/pia19246_young_hollows.jpg", "size": [1542, 1487], "focus": [0.53, 0.47],
             "push": {"from": 1.9, "to": 2.05, "ease": "linear"}, "filter": "contrast(1.1)",
             "credit": "Image courtesy of NASA/JHU APL/Carnegie Institution of Washington",
             "labels": [{"text": "AMONG THE YOUNGEST FEATURES", "x": 90, "y": 180, "size": 40, "at": "youngest", "box": True, "outAt": "something_ev-0.4"},
                        {"text": "SOMETHING IN THE ROCK EVAPORATING?", "x": 90, "y": 180, "size": 40, "at": "something_ev", "box": True}]}},
    {"at": "That's odd, because several ideas", "cues": {"odd": "That's odd", "predicted": "predicted it should"}, "spec": globe(
        {"cx": {"from": 1180, "to": 1120, "ease": "linear"}, "cy": 590, "radiusPx": {"from": 380, "to": 430, "ease": "linear"},
         "yaw": {"base": 100, "rate": 3}, "tilt": 6, "roll": 0, "sun": [-0.85, 0.18, 0.45], "halo": 0.5, "expo": 1.1},
        [lab("MADE HOT, CLOSE TO THE SUN?", "odd+0.2", y=150, size=44),
         lab("THEN THIS STUFF SHOULD BE GONE", "predicted", y=222, size=38)],
        glare=1.3, id="Ho5 Mercury in the Sun's glare: the hot-formation ideas")},
    {"at": "MESSENGER found more of the same", "use": "Y6", "cues": {"mix": "their ratio is similar"}},
    {"at": "So whatever happened, Mercury held on", "use": "Y7"},
    {"at": "A glancing hit is still in play", "use": "Y2",
     "cues": {"hit": "still in play", "collisions": "might avoid an intense shock", "match": "could closely match", "shock": "an intense shock"},
     "set": {"impactor": {"from": [1755, 1628], "r": 320, "aim": [0.954, -0.301], "graze": 0.75}, "flashScale": 0.35, "ringScale": 0.3,
             "run": {"to": [912, -1042], "r": 300, "dur": 11.0},
             "title": {"text": "A GLANCING HIT?", "at": "@start-0.4"},
             "labels": [{"text": "YOUNG MERCURY", "x": 820, "y": 1000, "size": 36, "at": "@start-0.4", "anchor": "middle", "box": True},
                        {"text": "MIGHT AVOID AN INTENSE SHOCK", "x": 960, "y": 160, "size": 40, "at": "collisions", "anchor": "middle", "box": True}]},
     "cues_extra": {"match": "could closely match", "shock": "an intense shock"}},
    # final-file check 2026-12-19: 12 s of a still circle under the simulation line. v3 (second check): the two-globe pass
    # used a Moon photo and the bodies never touched; now a mirrored grazing crash of two similar bodies, soft flash, and
    # the mantle strips as the narrator says the result closely matches Mercury
    {"at": "In twenty twenty-five simulations found", "use": "Y2", "cues": {"graze": "a grazing crash", "match2": "could closely match"},
     "set": {"cx": 1100, "cy": 560, "r": 300, "coreR": 225, "hit": "graze+0.15", "blast": "match2-0.4",
             "impactor": {"from": [165, 1628], "r": 290, "aim": [-0.954, -0.301], "graze": 0.75},
             "run": {"to": [1008, -1042], "r": 270, "dur": 11.0}, "spray": [0.14, 1.04], "chunks": 140, "shake": 6,
             "zoom": {"from": 1.04, "to": 1.14}, "stars": {"fade": 0.5, "dx": {"rate": 6}}, "flashScale": 0.35, "ringScale": 0.3,
             "title": {"text": "2025 SIMULATIONS", "at": "@start-0.2"},
             "labels": [{"text": "TWO BODIES OF SIMILAR MASS", "x": 110, "y": 1000, "size": 38, "at": "@start+0.3", "box": True, "outAt": "match2-0.5"},
                        {"text": "A CLOSE MATCH FOR MERCURY", "x": 110, "y": 1000, "size": 40, "at": "match2", "box": True}],
             "note": "Illustration; sizes and path simplified", "dissolveIn": 0.4}},
    {"at": "Or maybe it was never about violence", "use": "Y3a"},
    {"at": "its magnetic field pulled grains", "cues": {"pulled": "pulled grains", "closest": "closest to the"}, "spec": {
        "id": "Y3b the young Sun's magnetic field pulls iron inward", "type": "fieldLines", "background": "#000",
        "stars": {"dx": {"rate": -3}}, "zoom": {"from": 1.0, "to": 1.08, "ease": "linear"}, "dissolveIn": 0.5,
        "planets": [{"kind": "image", "map": "spacerace_assets/dc02_mercury/sdo_aia171_sun_disc.png", "cx": 960, "cy": 560, "r": 170,
                     "field": {"lines": 5, "inner": 1.5, "reach": 2.9, "planes": 3, "opacity": 0.85, "color": "#ffd27a", "drawAt": "@start", "drawDur": 1.6, "width": 3},
                     "labels": [{"text": "THE YOUNG SUN", "dy": 230, "size": 36, "box": True, "at": "@start+0.2"}]}],
        "labels": [lab("ITS FIELD PULLS IRON GRAINS INWARD", "pulled", x=960, y=110, size=40, anchor="middle"),
                   lab("MORE METAL CLOSE TO THE SUN", "closest", x=960, y=1000, size=40, anchor="middle")],
        "title": {"text": "MAGNETIC SORTING?", "at": "@start"},
        "credit": "Sun: NASA/SDO", "tag": True}},

    # ---------------- STAKES ----------------
    {"at": "And the answer won't stay on Mercury.", "spec": {
        "type": "fieldLines", "background": BG, "zoom": {"from": 1.0, "to": 1.08},
        "planets": [
            {"kind": "globe", "map": MERC, "cx": 330, "cy": 520, "r": 95, "view": {"yaw": {"base": 60, "rate": 8}, "tilt": 0, "sun": [-0.6, 0.2, 0.8], "halo": 0.3},
             "labels": [{"text": "MERCURY", "dy": 175, "size": 40, "box": True, "at": "@start"}, {"text": "THE EXTREME END?", "dy": 227, "size": 36, "box": True, "at": "extreme"}]},
            {"kind": "image", "map": "spacerace_assets/textures/venus_mariner10_pia23791_disc.png", "cx": 760, "cy": 520, "r": 170},
            {"kind": "image", "map": "spacerace_assets/textures/earth_dscovr_epic_2015_disc.png", "cx": 1240, "cy": 520, "r": 175,
             "labels": [{"text": "EARTH", "dy": 255, "size": 40, "box": True, "at": "earthcore"}]},
            {"kind": "image", "map": "spacerace_assets/textures/mars_viking_pia00407_disc.png", "cx": 1650, "cy": 520, "r": 132}],
        "title": {"text": "A PATTERN?", "at": "@start-0.2"}, "note": "Not to scale; in order from the Sun",
        "credit": "NASA/JPL-Caltech · NASA DSCOVR · NASA/USGS"},
     "cues": {"extreme": "the extreme end", "earthcore": "a pattern that also"}},
    {"at": "And Mercury may not be the only one", "spec": {
        "type": "still", "src": "spacerace_assets/textures/nasa_svs4851_starmap_2020_4k_gal.jpg", "size": [4096, 2048],
        "fit": "cover", "push": {"from": 1.35, "to": 1.55, "ease": "inOutQuad"}, "focus": [0.5, 0.5],
        "labels": [lab("AROUND OTHER STARS", "stars")], "credit": "NASA/Goddard Space Flight Center Scientific Visualization Studio",
        "grade": "space", "motion": {"rotate": {"from": -0.4, "to": 0.4, "ease": "inOutQuad"}, "dx": {"from": 0, "to": -24, "ease": "inOutQuad"},
                                     "dy": {"from": 0, "to": 0, "ease": "inOutQuad"}, "dust": 20}, "dissolveIn": 0.5},
     "cues": {"stars": "around other stars"}},
    {"at": "planets that look like Mercury, scaled up", "lead": 0.2, "spec": {
        "type": "exoplanetCutaway", "cutaway": {"mode": "open-at", "at": "scaled"}, "planet": {"tint": "sepia(1) saturate(3.4) hue-rotate(-28deg) brightness(1.08) contrast(1.12)", "halo": 0.7, "haloColor": [1.0, 0.42, 0.14]},
        "labels": [lab("A MERCURY-LIKE INSIDE, SCALED UP", "scaled", x=1180, y=1000, size=40, anchor="middle")]},
     "cues": {"scaled": "look like Mercury"}},
    {"at": "One of them is about the size of Earth", "spec": {
        "type": "exoplanetCutaway", "mode": "lineup",
        "planet": {"tint": "sepia(1) saturate(3.4) hue-rotate(-28deg) brightness(1.08) contrast(1.12)", "halo": 0.7, "haloColor": [1.0, 0.42, 0.14],
                   "sun": [-0.25, 0.2, 0.95]},
        "lineup": {"planetKm": 7420, "earthSrc": "spacerace_assets/textures/earth_dscovr_epic_2015_disc.png",
                   "planetText": "K2-229 b", "at": "@start+0.4"},
        "labels": [lab("MOSTLY METAL?", "metal", x=960, y=150, size=44, anchor="middle")],
        "credit": "Santerne et al. 2018 \u00b7 Earth: NASA DSCOVR"},
     "cues": {"metal": "but like Mercury"}},
    {"at": "In another system, two planets", "spec": {
        "type": "chart", "kind": "bars", "theme": "blueprint", "area": [520, 300, 880, 500], "max": 15, "ticks": [0, 5, 10, 15],
        "axisLabel": "DENSITY (G/CM\u00b3)", "zoom": {"from": 1.0, "to": 1.1, "ease": "linear"},
        "heading": "ALMOST THE SAME SIZE, TWICE AS DENSE", "headingAt": "@start+0.2", "source": "Kepler-107, Bonomo et al. 2019",
        "bars": [{"name": "KEPLER-107 b", "value": 5.3, "valueText": "~5.3", "at": "@start-0.7"},
                 {"name": "KEPLER-107 c", "value": 12.6, "valueText": "~12.6", "at": "onemore", "highlightAt": "dense"}],
        "settle": 0.85, "sweep": True, "dissolveIn": 0.5},
     "cues": {"dense": "twice as dense", "onemore": "but one is more"}},
    {"at": "Researchers who studied it say", "use": "P8",
     "cues": {"slammed": "a giant collision", "blasted": "stripped off"},
     "set": {"title": {"text": "A GIANT COLLISION?", "at": "@start-0.2"},
             "impactor": {"from": [2150, 1250], "r": 175, "aim": [0.8, 0.42]}, "stars": {"fade": 0.5, "dx": {"rate": 6}},
             "labels": [{"text": "KEPLER-107 c", "x": 960, "y": 1045, "size": 36, "at": "@start", "anchor": "middle", "box": True, "outAt": "blasted-0.5"},
                        {"text": "ITS ROCKY MANTLE STRIPPED", "x": 960, "y": 1045, "size": 36, "at": "blasted+0.1", "anchor": "middle", "box": True}]}},

    # ---------------- THE MISSION AND THE ENDING ----------------
    # v3 (final-file check 2026-12-19): both orbiters fly polar orbits, MPO close (about 480 by 1,500 km) and Mio far and
    # stretched (about 590 by 11,640 km). The three orbit shots are one continuous picture: the same planet, light and
    # orbits on one clock (since "s69"), so the dissolves between them are invisible and nothing is erased and redrawn.
    # Orbits in planet radii (2,440 km): MPO a 1.41, centre offset 0.21; Mio a 3.5, offset 2.26 (its far end leaves
    # the frame). rot -90: the long axes run up the screen, over the poles; seen nearly edge-on (flat 0.3).
    {"at": "For the first time in more than eleven years", "use": "H6",
     "cues": {"two": "spacecraft are orbiting"},
     "set": {"dissolveIn": 0.6, "planet": ORB_PLANET, "rot": -90,
             "orbits": [dict(ORB_MPO, drawAt="two+0.35", drawDur=1.4), dict(ORB_MIO, drawAt="two+1.15", drawDur=2.2)],
             "labels": [lab("FIRST ORBITERS SINCE 2015", "eleven", y=1000), lab("BEPICOLOMBO: ESA AND JAXA", "bepi", y=130),
                        lab("ARRIVED 2026", "bepi+0.5", y=195)] + ORB_LABELS("two+0.8", "two+1.8"),
             "note": ORB_NOTE},
     "cues_extra": {"eleven": "more than eleven years", "bepi": "BepiColombo, a joint mission", "arrived": "arrived in twenty twenty-six"}},
    {"at": "From April twenty twenty-seven", "use": "E3",
     "cues": {"slipped": "its two orbiters", "split": "are set to start", "mpo": "probing Mercury's insides"},
     "set": {"dissolveIn": 0.3, "planet": ORB_PLANET, "rot": -90,
             "orbits": [dict(ORB_MPO, drawAt="s69"), dict(ORB_MIO, drawAt="s69")],
             "labels": [lab("SCIENCE FROM APRIL 2027", "@start+0.3", y=1000)] + ORB_LABELS("s69", "s69"), "note": ORB_NOTE}},
    {"at": "weighing the core", "lead": 0.4, "use": "E5b", "strip": ["gravity"],
     "set": {"dissolveIn": 0.3, "planet": ORB_PLANET, "rot": -90,
             "orbits": [dict(ORB_MPO, drawAt="s69"), dict(ORB_MIO, drawAt="s69")],
             "labels": [lab("WEIGHS THE CORE", "weigh", x=110, y=200, size=40),
                        lab("TIMES THE ROCKING", "rock", x=110, y=265, size=40),
                        lab("MAPS THE FIELD FROM TWO ORBITS", "field", x=110, y=330, size=40)] + ORB_LABELS("s69", "s69"),
             "note": ORB_NOTE},
     "cues": {"weigh": "weighing the core", "rock": "measuring that rocking", "field": "mapping that weak", "twoplaces": "from two places"}},
    {"at": "Other instruments will read", "spec": {
        "type": "instrumentCards", "heading": {"text": "WHAT THE SURFACE IS MADE OF", "at": "@start+0.1"}, "layout": "grid",
        "cards": [{"icon": "xray", "title": "MIXS (X-RAYS)", "line": "rock-forming elements", "at": "@start+0.5"},
                  {"icon": "gamma", "title": "MGNS (GAMMA RAYS)", "line": "potassium against thorium", "at": "kth-0.3", "highlight": True}],
        "credit": "Both on ESA's MPO; BepiColombo is ESA and JAXA"},
     "cues": {"kth": "potassium and thorium"}},
    {"at": "Their data could finally show", "cues": {"stripped": "stripped by violence", "born": "or born rich"}, "spec": globe(
        {"cx": 960, "cy": 560, "radiusPx": {"from": 380, "to": 430, "ease": "linear"}, "yaw": {"from": -48, "to": -30, "ease": "linear"},
         "tilt": 10, "roll": 0, "sun": [-0.5, 0.42, 0.75], "halo": 0.3},
        [lab("STRIPPED BY VIOLENCE?", "stripped", x=110, y=200, size=40),   # clear of the limb (final-file check)
         lab("BORN RICH IN IRON?", "born-0.6", x=1810, y=700, size=40, anchor="end")],
        cutaway={"mode": "open"}, dissolveIn=0.5, id="E9 which story is true? (was a Sun clip)")},
    {"at": "And whichever it is", "use": "E10", "lead": 0.0, "strip": ["flare"],
     "set": {"view": {"cx": 960, "cy": 560, "radiusPx": {"from": 430, "to": 420, "ease": "inOutQuad"}, "yaw": {"base": 120, "rate": 2.2},
                      "tilt": 8, "roll": -8, "sun": [-0.8, 0.3, 0.2], "expo": 1, "halo": 0.3}}},
    {"at": "the one under your feet", "lead": 0.1, "spec": {
        "type": "fieldLines", "background": "radial-gradient(ellipse at 50% 45%, #0b1830 0%, #050c1a 60%, #02060e 100%)",
        "zoom": {"from": 1.0, "to": 1.14, "t1": "@end+3.2", "ease": "linear"},   # keeps moving through the fade to black
        "planets": [{"kind": "image", "map": "spacerace_assets/textures/earth_apollo17_as17-148-22727_disc.png", "cx": 960, "cy": 560, "r": 420}],
        "credit": "Earth: NASA, Apollo 17", "dissolveIn": 0.6}},
    {"at_end": 0.6, "use": "end:", "set": {"dissolveIn": 3.0}},
]

for e in PLAN:
    if "cues_extra" in e:
        e.setdefault("cues", {}).update(e.pop("cues_extra"))

if __name__ == "__main__":
    json.dump(PLAN, open("props/dc02_v8_plan.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print("props/dc02_v8_plan.json", len(PLAN), "entries")
