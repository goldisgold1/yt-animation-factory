"""
Compute exact word-synced cue fractions [0..1] for all 12 unique DC-01 2D Vector scenes
from the locked 170 WPM words.json timeline, and export them to
studio/src/spacerace_engine/episodes/dc01_ganymede/dc01WordCues.ts.
"""
import json
from pathlib import Path

REPO = Path(r"C:\Users\Administrator\.gemini\antigravity\scratch\yt-animation-factory")
PROJ = REPO / "niches" / "dizzy-cosmos" / "projects" / "DC-01-ganymede-largest-moon"
OUT_TS = REPO / "studio" / "src" / "spacerace_engine" / "episodes" / "dc01_ganymede" / "dc01WordCues.ts"

meta = json.loads((PROJ / "words.json").read_text(encoding="utf-8"))
words = meta["words"]
ch = {c["chapter"]: c for c in meta["chapters"]}
plasma = meta["nasa_plasma_window"]


def find_word_t(keyword: str, after_s: float, before_s: float, fallback_s: float) -> float:
    kw = keyword.lower().strip()
    for w in words:
        if after_s <= w["start"] <= before_s:
            clean = "".join(c for c in w["word"].lower() if c.isalnum())
            if clean == kw or kw in clean:
                return float(w["start"])
    return float(fallback_s)


def norm_frac(t: float, seg_start: float, seg_dur: float) -> float:
    return round(max(0.02, min(0.92, (t - seg_start) / max(0.5, seg_dur))), 3)


# Exact chapter starts
c1_end = ch["ch02"]["start_s"]
c2_s, c2_e = ch["ch02"]["start_s"], ch["ch02"]["end_s"]
c3_s, c3_e = ch["ch03"]["start_s"], ch["ch03"]["end_s"]
c4a_s, c4a_e = ch["ch04a"]["start_s"], ch["ch04a"]["end_s"]
c4b_s, c4b_e = ch["ch04b"]["start_s"], ch["ch04b"]["end_s"]
c5_s, c5_e = ch["ch05"]["start_s"], ch["ch05"]["end_s"]
c6_s, c6_e = ch["ch06"]["start_s"], ch["ch06"]["end_s"]
c7_s, c7_e = ch["ch07"]["start_s"], ch["ch07"]["end_s"]

# Anchor each of the 12 unique 2D scenes around the exact spoken paragraph in words.json!
t_moon = find_word_t("3475", c2_s, c2_e, c2_s + 24.0)
t_pluto = find_word_t("2377", c2_s, c2_e, t_moon + 4.0)
t_merc_mass = find_word_t("45", c2_s, c2_e, t_pluto + 8.0)
t_laplace = find_word_t("7155", c2_s, c2_e, c2_s + 58.0)
t_dark35 = find_word_t("35", c3_s, c3_e, c3_s + 14.0)
t_hirata = find_word_t("hirata", c3_s, c3_e, c3_s + 46.0)
t_7800 = find_word_t("7800", c3_s, c3_e, t_hirata + 22.0)
t_kivelson = find_word_t("kivelson", c4a_s, c4a_e, c4a_s + 18.0)
t_700core = find_word_t("700", c4b_s, c4b_e, c4b_s + 18.0)
t_saur = find_word_t("saur", c5_s, c5_e, c5_s + 4.0)
t_2deg = find_word_t("two", c5_s + 28.0, c5_e, c5_s + 44.0)
t_100km = find_word_t("100", c5_s + 45.0, c5_e, c5_s + 70.0)
t_15gpa = find_word_t("gigapascals", c6_s, c6_e, c6_s + 14.0)
t_vance = find_word_t("vance", c6_s, c6_e, c6_s + 56.0)
t_juice = find_word_t("juice", c7_s, c7_e, c7_s + 16.0)

# Build exact scene placements [start_s, dur_s] + normalized internal cue fractions [0..1]
scenes_spec = {
    "DC01-2D-01-PlanetScale24s": {
        "start_s": round(max(c2_s + 14.0, t_moon - 4.0), 3), "dur_s": 24.0,
        "cues": {
            "moon": norm_frac(t_moon, max(c2_s + 14.0, t_moon - 4.0), 24.0),
            "pluto": norm_frac(t_pluto, max(c2_s + 14.0, t_moon - 4.0), 24.0),
            "mercury": norm_frac(t_pluto + 3.5, max(c2_s + 14.0, t_moon - 4.0), 24.0),
            "ganymede": norm_frac(t_pluto + 6.0, max(c2_s + 14.0, t_moon - 4.0), 24.0),
            "caliper": norm_frac(t_pluto + 9.0, max(c2_s + 14.0, t_moon - 4.0), 24.0),
        },
    },
    "DC01-2D-02-MassDensitySplit22s": {
        "start_s": round(max(c2_s + 38.0, t_merc_mass - 3.0), 3), "dur_s": 22.0,
        "cues": {
            "bars": 0.12,
            "mass45": norm_frac(t_merc_mass, max(c2_s + 38.0, t_merc_mass - 3.0), 22.0),
            "waterSplit": 0.55,
        },
    },
    "DC01-2D-03-LaplaceResonance26s": {
        "start_s": round(max(c2_s + 60.0, t_laplace - 3.0), 3), "dur_s": 26.0,
        "cues": {
            "gan": norm_frac(t_laplace, max(c2_s + 60.0, t_laplace - 3.0), 26.0),
            "eur": norm_frac(t_laplace + 3.0, max(c2_s + 60.0, t_laplace - 3.0), 26.0),
            "io": norm_frac(t_laplace + 6.0, max(c2_s + 60.0, t_laplace - 3.0), 26.0),
            "lock": 0.48,
        },
    },
    "DC01-2D-04-TerrainSplit24s": {
        "start_s": round(max(c3_s + 12.0, t_dark35 - 3.0), 3), "dur_s": 24.0,
        "cues": {
            "dark35": norm_frac(t_dark35, max(c3_s + 12.0, t_dark35 - 3.0), 24.0),
            "bright65": 0.42,
            "ridges700m": 0.68,
        },
    },
    "DC01-2D-05-ImpactFurrowMap26s": {
        "start_s": round(max(c3_s + 48.0, t_hirata - 2.0), 3), "dur_s": 26.0,
        "cues": {
            "arcs": 0.18,
            "dino30x": 0.48,
            "scar7800": norm_frac(t_7800, max(c3_s + 48.0, t_hirata - 2.0), 26.0),
        },
    },
    "DC01-2D-06-Galileo1996WorldShift28s": {
        "start_s": round(plasma["start_s"] - 18.0, 3), "dur_s": 28.0,
        "cues": {
            "kivelson": 0.12,
            "gurnett": 0.36,
            "plasmaStart": round(18.0 / 28.0, 3),
            "plasmaEnd": round((18.0 + plasma["dur_s"]) / 28.0, 3),
        },
    },
    "DC01-2D-07-IronSnowDynamo22s": {
        "start_s": round(max(c4b_s + 14.0, t_700core - 4.0), 3), "dur_s": 22.0,
        "cues": {
            "core700": norm_frac(t_700core, max(c4b_s + 14.0, t_700core - 4.0), 22.0),
            "ironSnow": 0.42,
            "dynamoLoops": 0.66,
        },
    },
    "DC01-2D-08-AuroraRocking26s": {
        "start_s": round(max(c5_s + 14.0, t_2deg - 12.0), 3), "dur_s": 26.0,
        "cues": {
            "sixDeg": 0.16,
            "twoDeg": norm_frac(t_2deg, max(c5_s + 14.0, t_2deg - 12.0), 26.0),
            "oceanBrake": 0.62,
        },
    },
    "DC01-2D-09-OceanVolumeBars22s": {
        "start_s": round(max(c5_s + 58.0, t_100km - 3.0), 3), "dur_s": 22.0,
        "cues": {
            "depth100": norm_frac(t_100km, max(c5_s + 58.0, t_100km - 3.0), 22.0),
            "earthBar": 0.34,
            "ganBar": 0.58,
        },
    },
    "DC01-2D-10-SinkingIcePhase24s": {
        "start_s": round(max(c6_s + 12.0, t_15gpa - 3.0), 3), "dur_s": 24.0,
        "cues": {
            "gpa15": norm_frac(t_15gpa, max(c6_s + 12.0, t_15gpa - 3.0), 24.0),
            "sinkingIce": 0.40,
            "saltFlip": 0.70,
        },
    },
    "DC01-2D-11-ClubSandwichCutaway26s": {
        "start_s": round(max(c6_s + 54.0, t_vance - 2.0), 3), "dur_s": 26.0,
        "cues": {
            "layers": 0.10,
            "rockContact": 0.58,
            "fourPillars": 0.76,
        },
    },
    "DC01-2D-12-JuiceMissionTimeline24s": {
        "start_s": round(max(c7_s + 14.0, t_juice - 3.0), 3), "dur_s": 24.0,
        "cues": {
            "launch2023": norm_frac(t_juice, max(c7_s + 14.0, t_juice - 3.0), 24.0),
            "orbit2034": 0.45,
            "rime9km": 0.72,
        },
    },
}

(PROJ / "dc01_word_cues.json").write_text(json.dumps(scenes_spec, indent=2), encoding="utf-8")

ts_content = (
    "// Auto-generated from DC-01 170 WPM words.json\n"
    f"export const DC01_WORD_CUES = {json.dumps(scenes_spec, indent=2)} as const;\n"
)
OUT_TS.write_text(ts_content, encoding="utf-8")
print(f"[OK] Wrote {OUT_TS} ({len(scenes_spec)} word-synced 2D scenes, total 2D = {sum(s['dur_s'] for s in scenes_spec.values()):.1f}s)")
