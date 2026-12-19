"""DC-02 picture v3: the sound effects plan for the full episode (studio/props/dc02_episode_v3.sfx.json).

Why (2026-12-18): a copy of build_dc02_v2_sfx.py (same rules: about 3 effects a minute on the picture's big moments
only, studio vault effects, nothing inside the held silence before "Honestly", mix_sfx.py ducks every effect under the
voice) with events moved to picture v3's shots: the hook's sunrise and cut-open planet, MESSENGER's launch into the
Blender orbit clip, the gravity map label, the reveal's slices, the solid core, the field growing, the full-frame
molten metal, the light cards sliding in, the hot giant impact and the glancing hit-and-run, BepiColombo arriving and
splitting, the MESSENGER flyover clip, the bookend.

Each event is tied to a word cue ("slammed+0.1") or to a shot's start ({"shot": "HT5", "off": -1.45}); shot starts
are resolved to the shot list's own cue names, so the plan follows any re-timing of the shot list.
Usage (repo root): python studio/scripts/build_dc02_v3_sfx.py [--shots studio/props/dc02_episode_v3.shots.json]
Then: python skills/recreate-animation-style/tools/mix_sfx.py MIX.wav VOICE_STEM.wav studio/props/dc02_episode_v3.sfx.json SHOTS.json OUT.wav
"""
import argparse
import json
import os
import re

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SFX_DIR = f"{REPO}/studio/public/spacerace_assets/audio_library/sfx".replace("\\", "/")

# (at, file, gain_db, extra, why); at = "cue+off" or ("SHOT_ID_PREFIX", offset)
EVENTS = [
    # hook
    ("when-0.06", "sub_boom_soft.wav", -18, {"max_len": 3.0, "fade_out": 1.0}, "weight under the cut to the sunrise on the music drop"),
    ("mostly1+0.1", "caliper_snap_soft.wav", -18, {}, "the planet is cut open"),
    ("mostly1+0.25", "rock_thud_low.wav", -17, {"max_len": 1.4, "fade_out": 0.5}, "the slice lifts out"),
    ("two-1.45", "orbital_riser_1_5s.wav", -15, {}, "rises into the two spacecraft"),
    ("diamond1-0.15", "ui_analog_tick.wav", -22, {}, "the glint on the dive toward the core"),
    # weigh
    ("orbit2-0.9", "lunar_thruster_rumble.wav", -15, {"max_len": 3.0, "fade_out": 1.2}, "MESSENGER's liftoff"),
    (("W4b", 0.05), "sub_boom_soft.wav", -22, {"max_len": 2.5, "fade_out": 1.2}, "from the launch to MESSENGER in orbit"),
    ("map1", "ui_analog_tick.wav", -22, {}, "GRAVITY MAP label"),
    # reveal
    ("slice+0.1", "caliper_snap_soft.wav", -18, {}, "the cut opens"),
    ("slice+0.25", "rock_thud_low.wav", -16, {"max_len": 1.6, "fade_out": 0.5}, "the slice lifts out"),
    ("pct85", "ui_analog_tick.wav", -22, {}, "IRON CORE label"),
    ("km400-0.8", "ui_analog_tick.wav", -22, {}, "ROCKY SHELL label"),
    ("vegas-2.2", "highlighter_marker_sweep.wav", -20, {"max_len": 2.6, "fade_out": 0.6}, "the route draws across the map"),
    ("jacket.end+0.15", "rock_thud_low.wav", -16, {"max_len": 1.4, "fade_out": 0.5}, "the slice locks back in"),
    # heart and field
    ("solid1", "sub_boom_soft.wav", -20, {"max_len": 2.5, "fade_out": 1.0}, "the push into NASA's solid inner core"),
    (("HT5", -1.45), "orbital_riser_1_5s.wav", -17, {}, "rises into the magnetic field growing out of Mercury"),
    (("F2", 0.05), "lunar_thruster_rumble.wav", -23, {"max_len": 3.0, "fade_out": 1.5}, "low churn under the full-frame molten metal"),
    (("F4b", 0.05), "paper_slide_warm.wav", -23, {"max_len": 1.2, "fade_out": 0.4}, "the north-south card slides in"),
    # shrinking
    ("tightened", "rock_thud_low.wav", -15, {"max_len": 2.0, "fade_out": 0.8}, "the whole planet tightens"),
    (("S3", 0.1), "paper_slide_warm.wav", -22, {"max_len": 1.2, "fade_out": 0.4}, "the estimates chart slides in"),
    # diamond
    (("D1", -1.45), "orbital_riser_1_5s.wav", -20, {}, "rises into MESSENGER's final low passes"),
    (("D4", 0.05), "paper_slide_warm.wav", -22, {"max_len": 1.2, "fade_out": 0.4}, "the 2024 study card slides in"),
    ("diamond3-1.5", "orbital_riser_1_5s.wav", -16, {}, "rises into diamond coming out of the metal"),
    (("D8", 0.1), "paper_slide_warm.wav", -22, {"max_len": 1.2, "fade_out": 0.4}, "the two-model chart slides in"),
    # why
    ("slammed+0.1", "rock_thud_low.wav", -11, {"max_len": 2.4, "fade_out": 0.8}, "the giant impact"),
    ("slammed+0.1", "sub_boom_soft.wav", -14, {"max_len": 3.5, "fade_out": 1.5}, "impact weight"),
    ("knocked", "caliper_snap_soft.wav", -18, {}, "the planet is knocked inward"),
    ("hit+0.05", "rock_thud_low.wav", -15, {"max_len": 1.4, "fade_out": 0.5}, "the glancing hit-and-run"),
    ("hit+0.1", "sub_boom_soft.wav", -19, {"max_len": 2.0, "fade_out": 1.0}, "the impactor flies on"),
    ("whatever+0.3", "rock_thud_low.wav", -15, {"max_len": 1.8, "fade_out": 0.6}, "v3.1: the violent story shown once more, then ruled out"),
    # BepiColombo and MESSENGER
    (("E3", -1.45), "orbital_riser_1_5s.wav", -16, {}, "rises into BepiColombo arriving in orbit"),
    ("slipped", "sub_boom_soft.wav", -21, {"max_len": 2.5, "fade_out": 1.0}, "BepiColombo slips into orbit"),
    ("split", "caliper_snap_soft.wav", -17, {}, "the spacecraft splits in two"),
    (("E4a", 0.05), "sub_boom_soft.wav", -22, {"max_len": 2.0, "fade_out": 1.0}, "cut to MESSENGER flying over"),
    (("E10", 0.0), "sub_boom_soft.wav", -22, {"max_len": 4.0, "fade_out": 2.5}, "bookend: back to the crescent"),
]


def shift(ref: str, off: float) -> str:
    """'b182-0.28' + 0.1 -> 'b182-0.18' (one offset, as mix_sfx expects)."""
    m = re.fullmatch(r"\s*([A-Za-z0-9_]+)(\.end)?\s*([+-]\s*[0-9.]+)?\s*", ref)
    if not m:
        raise SystemExit(f"cannot shift {ref!r}")
    total = (float(m.group(3).replace(" ", "")) if m.group(3) else 0.0) + off
    return f"{m.group(1)}{m.group(2) or ''}{'+' if total >= 0 else '-'}{abs(total):.2f}"


ap = argparse.ArgumentParser()
ap.add_argument("--shots", default=f"{REPO}/studio/props/dc02_episode_v3.shots.json")
ap.add_argument("--out", default=f"{REPO}/studio/props/dc02_episode_v3.sfx.json")
a = ap.parse_args()
shots = json.load(open(a.shots, encoding="utf-8"))
cues = shots["cues"]

events = []
for at, f, g, extra, why in EVENTS:
    if isinstance(at, tuple):
        prefix, off = at
        hits = [s for s in shots["shots"] if s["id"].split(" ")[0] == prefix]
        if len(hits) != 1:
            raise SystemExit(f"shot {prefix!r}: {len(hits)} matches")
        at = shift(hits[0]["start"], off)
    name = re.match(r"\s*([A-Za-z0-9_]+)", at).group(1)
    if name not in cues:
        raise SystemExit(f"cue {name!r} not in the shot list")
    events.append({"at": at, "file": f, "gain_db": g, **extra, "why": why})

plan = {"_about": __doc__.split("\n\n")[1].replace("\n", " "), "sfx_dir": SFX_DIR, "events": events}
json.dump(plan, open(a.out, "w", encoding="utf-8"), indent=1)
print(len(events), "events ->", a.out)
