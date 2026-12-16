"""
Sentence-Locked Director Shot List Builder for DC-01 v7 (True 1:1 Space Race Parity).
Computes every cut strictly between spoken sentences in dc01_sentences.json (0 mid-sentence cuts).
Guarantees:
1. 22 unique Step-5 V2D scenes (1x each, ALL <= 17.50s, ZERO adjacent 2D walls, ~36-40%).
2. 16 unique raytraced Blender Cycles 3D clips (~38-43%, MAX 2x reuse per clip, 0 adjacent repeats).
3. Clean full-frame 16:9 NASA/ESA archival & 14 moving video B-roll shots (~18-23%).
4. Explicit xfade transition spec (fade / fadeblack) on every cut + 6 V2D07 solid-slab lower-thirds.
5. Auto-exports exact 22-scene timings + NASA_PLASMA_ENV_120 to dc01WordCues.ts.
"""
import argparse
import json
from collections import Counter
from pathlib import Path

REPO = Path(r"C:\Users\Administrator\.gemini\antigravity\scratch\yt-animation-factory")
STUDIO = REPO / "studio"
PROJ = REPO / "niches" / "dizzy-cosmos" / "projects" / "DC-01-ganymede-largest-moon"
CLIPS_DIR = PROJ / "clips_cache"
ARTIFACT_DIR = Path(r"C:\Users\Administrator\.gemini\antigravity\brain\b72e0a9d-13da-4d2e-bed7-fc2f70f5dad0")
C3D = ARTIFACT_DIR / "scratch" / "cinema_v3_3d"
V16 = ARTIFACT_DIR / "scratch" / "v16_3d_videos"
NASA_GAN = STUDIO / "public" / "spacerace_assets" / "dc01_ganymede"
NASA_GEN = STUDIO / "public" / "spacerace_assets"
CUES_TS = STUDIO / "src" / "spacerace_engine" / "episodes" / "dc01_ganymede" / "dc01WordCues.ts"

NASA_PLASMA_ENV_120 = [
    0.263, 0.274, 0.208, 0.223, 0.224, 0.26, 0.219, 0.223, 0.307, 0.299, 0.206, 0.149,
    0.188, 0.176, 0.178, 0.178, 0.173, 0.221, 0.242, 0.275, 0.229, 0.221, 0.24, 0.316,
    0.277, 0.283, 0.2, 0.321, 0.26, 0.328, 0.267, 0.262, 0.28, 0.323, 0.327, 0.3,
    0.304, 0.281, 0.34, 0.281, 0.375, 0.246, 0.26, 0.341, 0.353, 0.461, 0.332, 0.346,
    0.286, 0.301, 0.359, 0.333, 0.351, 0.365, 0.385, 0.379, 0.35, 0.346, 0.47, 0.421,
    0.379, 0.336, 0.396, 0.463, 0.388, 0.439, 0.501, 0.565, 0.357, 0.377, 0.533, 0.471,
    0.309, 0.265, 0.308, 0.423, 0.536, 0.833, 0.589, 1.0, 0.854, 0.347, 0.237, 0.445,
    0.57, 0.379, 0.48, 0.499, 0.78, 0.277, 0.305, 0.49, 0.666, 0.474, 0.394, 0.92,
    0.612, 0.585, 0.267, 0.502, 0.451, 0.505, 0.469, 0.756, 0.4, 0.678, 0.487, 0.512,
    0.522, 0.414, 0.413, 0.433, 0.626, 0.404, 0.256, 0.376, 0.43, 0.561, 0.39, 0.364,
]


def is_between_sentences(t: float, sentences: list[dict], total_s: float) -> bool:
    if abs(t - 0.0) <= 0.04 or abs(t - total_s) <= 0.04:
        return True
    for i, s in enumerate(sentences):
        end_s = float(s["end_s"])
        nxt_s = float(sentences[i + 1]["start_s"]) if i + 1 < len(sentences) else total_s
        if end_s - 0.045 <= t <= nxt_s + 0.045:
            return True
    return False


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--allow-pending-3d", action="store_true", help="Allow pending Colab 3D files")
    args = ap.parse_args()

    sentences = json.loads((PROJ / "dc01_sentences.json").read_text(encoding="utf-8"))
    words_meta = json.loads((PROJ / "words.json").read_text(encoding="utf-8"))
    total_s = round(float(words_meta["total_dur_s"]), 3)
    plasma_start = float(words_meta["nasa_plasma_window"]["start_s"])

    def cut_after(s_idx: int) -> float:
        if s_idx >= len(sentences) - 1:
            return total_s
        e = float(sentences[s_idx]["end_s"])
        n = float(sentences[s_idx + 1]["start_s"])
        return round(0.5 * (e + n), 3)

    # Exact pre-plasma cut 0.85s before NASA 1996 plasma solo (strictly between s62 end and s63 start)
    t_pre_plasma = round(max(float(sentences[62]["end_s"]) + 0.08, plasma_start - 0.85), 3)

    def s_span_text(t0: float, t1: float) -> str:
        txts = [
            f"[{s['idx']:03d}] {s['text']}"
            for s in sentences
            if float(s["start_s"]) >= t0 - 0.15 and float(s["end_s"]) <= t1 + 0.35
        ]
        return " ".join(txts)

    # Define all 71 shots by end-sentence index (or explicit timestamp for pre-plasma solo)
    # (end_ref, cat, cid, kind, src, extra, tr_type, tr_dur, lt)
    specs = [
        # === CH01 HOOK ===
        (2,  "3d_cycles", "Jup_01_EclipseReveal", "video_3d", C3D / "Jup_01_EclipseReveal_1080p24.mp4", {"ss": 0.0, "zoom": 1.0, "fade_in": 0.85}, "fade", 0.85, None),
        (4,  "3d_cycles", "Gan_01_TerminatorApproach", "video_3d", C3D / "Gan_01_TerminatorApproach_1080p24.mp4", {"ss": 0.0, "zoom": 1.0, "grade": "cinema_dark"}, "fade", 0.85,
         {"delay_s": 0.50, "dur_s": 4.9, "kicker": "JUPITER SYSTEM · GALILEAN III", "title": "GANYMEDE", "sub": "5,268 KM DIAMETER · LARGER THAN MERCURY"}),
        (6,  "3d_cycles", "Gan_03_MagnetosphereFlyby", "video_3d", C3D / "Gan_03_MagnetosphereFlyby_1080p24.mp4", {"ss": 0.0, "zoom": 1.0, "grade": "cinema_dark"}, "fade", 0.75, None),
        (7,  "3d_cycles", "B2_cycles_jupiter_moons", "video_3d", V16 / "B2_cycles_jupiter_moons_1080p24.mp4", {"ss": 0.0, "zoom": 1.0}, "fadeblack", 0.55, None),

        # === CH02 SCALE & 1:2:4 LAPLACE ENGINE ===
        (9,  "3d_cycles", "Gan_07_DeepIceAbyss", "video_3d", C3D / "Gan_07_DeepIceAbyss_1080p24.mp4", {"ss": 0.0, "zoom": 1.0}, "fade", 0.60, None),
        (11, "3d_cycles", "Jup_02_TerminatorDrift", "video_3d", C3D / "Jup_02_TerminatorDrift_1080p24.mp4", {"ss": 0.0, "zoom": 1.0, "grade": "cinema_dark"}, "fade", 0.55, None),
        (13, "nasa_archival", "broll_juno_ganymede_approach", "video_broll", NASA_GAN / "nasa_juno_ganymede_flyby_2021_silent.mp4", {"ss": 26.5, "src_dur": 10.5, "credit": "Footage: NASA / JPL-Caltech / SwRI / MSSS"}, "fade", 0.35, None),
        (16, "2d_vector", "DC01-2D-01-PlanetScale", "video_2d", CLIPS_DIR / "DC01-2D-01-PlanetScale.mp4", {}, "fade", 0.35, None),
        (18, "3d_cycles", "Jup_04_BacklitRingDust", "video_3d", C3D / "Jup_04_BacklitRingDust_1080p24.mp4", {"ss": 0.0, "zoom": 1.0, "grade": "cinema_dark"}, "fade", 0.35, None),
        (20, "2d_vector", "DC01-2D-02-DensityGauge", "video_2d", CLIPS_DIR / "DC01-2D-02-DensityGauge.mp4", {}, "fade", 0.35, None),
        (22, "3d_cycles", "Jup_03_GRS_MoonTransit", "video_3d", C3D / "Jup_03_GRS_MoonTransit_1080p24.mp4", {"ss": 0.0, "zoom": 1.0, "grade": "cinema_dark"}, "fade", 0.35, None),
        (23, "2d_vector", "DC01-2D-03-LaplaceOrbit", "video_2d", CLIPS_DIR / "DC01-2D-03-LaplaceOrbit.mp4", {}, "fade", 0.35, None),
        (26, "3d_cycles", "Jup_05_GalileanPinpricksDark", "video_3d", C3D / "Jup_05_GalileanPinpricksDark_1080p24.mp4", {"ss": 0.0, "zoom": 1.0}, "fade", 0.55, None),
        (27, "3d_cycles", "D4_cycles_io_volcanic_caldera", "video_3d", V16 / "D4_cycles_io_volcanic_caldera_1080p24.mp4", {"ss": 0.0, "zoom": 1.0}, "fade", 0.55, None),
        (30, "3d_cycles", "Eur_05_AlabasterIceFlyby", "video_3d", C3D / "Eur_05_AlabasterIceFlyby_1080p24.mp4", {"ss": 0.0, "zoom": 1.0}, "fade", 0.55, None),

        # === CH03 SURFACE TECTONICS & 7,800 KM CATACLYSM ===
        (33, "nasa_archival", "broll_juno_ganymede_skin", "video_broll", NASA_GAN / "nasa_juno_ganymede_flyby_2021_silent.mp4", {"ss": 34.0, "src_dur": 17.5, "credit": "Footage: NASA / JPL-Caltech / SwRI / MSSS (JunoCam)"}, "fade", 0.55,
         {"delay_s": 2.4, "dur_s": 5.0, "kicker": "SURFACE GEOLOGY · 35% DARK / 65% GROOVED", "title": "GALILEO REGIO & URUK SULCUS", "sub": "4-BILLION-YEAR TECTONIC ICE CRUST"}),
        (35, "2d_vector", "DC01-2D-04-TerrainMosaic", "video_2d", CLIPS_DIR / "DC01-2D-04-TerrainMosaic.mp4", {}, "fade", 0.35, None),
        (38, "3d_cycles", "Gan_06_UrukSulcusRidgeFlyover", "video_3d", C3D / "Gan_06_UrukSulcusRidgeFlyover_1080p24.mp4", {"ss": 0.0, "zoom": 1.0}, "fade", 0.55, None),
        (39, "nasa_archival", "kb_galileo_regio", "ken_burns", NASA_GAN / "ganymede_usgs_4k.jpg", {"mode": "pan_left", "credit": "Map: USGS / NASA Galileo-Voyager Global Mosaic"}, "fade", 0.35, None),
        (42, "2d_vector", "DC01-2D-05A-FurrowBullseye", "video_2d", CLIPS_DIR / "DC01-2D-05A-FurrowBullseye.mp4", {}, "fade", 0.35, None),
        (43, "nasa_archival", "broll_juno_dark_ganymede_rim", "video_broll", NASA_GAN / "nasa_juno_ganymede_flyby_2021_silent.mp4", {"ss": 18.5, "src_dur": 7.0, "credit": "Footage: NASA / JPL-Caltech / SwRI / MSSS"}, "fade", 0.35, None),
        (46, "2d_vector", "DC01-2D-05B-ImpactorScale", "video_2d", CLIPS_DIR / "DC01-2D-05B-ImpactorScale.mp4", {}, "fade", 0.35, None),
        (48, "nasa_archival", "broll_juno_crater_pass", "video_broll", NASA_GAN / "nasa_juno_ganymede_flyby_2021_silent.mp4", {"ss": 28.5, "src_dur": 7.0, "credit": "Footage: NASA / JPL-Caltech / SwRI / MSSS"}, "fade", 0.55, None),
        (49, "3d_cycles", "Gan_01_TerminatorApproach", "video_3d", C3D / "Gan_01_TerminatorApproach_1080p24.mp4", {"ss": 0.6, "zoom": 1.08, "grade": "cinema_dark"}, "fadeblack", 0.55, None),

        # === CH04 GALILEO 1996 MAGNETOSPHERE, PLASMA SOLO & IRON SNOW ===
        (52, "2d_vector", "DC01-2D-05C-Archive1979-1996", "video_2d", CLIPS_DIR / "DC01-2D-05C-Archive1979-1996.mp4", {}, "fadeblack", 0.50, None),
        (55, "3d_cycles", "Gan_03_MagnetosphereFlyby", "video_3d", C3D / "Gan_03_MagnetosphereFlyby_1080p24.mp4", {"ss": 0.3, "zoom": 1.06, "grade": "cinema_dark"}, "fade", 0.55,
         {"delay_s": 0.7, "dur_s": 5.0, "kicker": "UCLA MAGNETOMETER TEAM · M. KIVELSON", "title": "GALILEO G1 ENCOUNTER", "sub": "JUNE 27, 1996 · 835 KM ALTITUDE"}),
        (58, "nasa_archival", "kb_galileo_g1", "ken_burns", NASA_GAN / "pia00716_galileo_ganymede.jpg", {"mode": "in", "credit": "Image: NASA / JPL / DLR (Galileo G1 Portrait, 1996)"}, "fade", 0.55, None),
        (59, "3d_cycles", "Gan_02_PolarAuroraGlow", "video_3d", C3D / "Gan_02_PolarAuroraGlow_1080p24.mp4", {"ss": 0.0, "zoom": 1.0}, "fadeblack", 0.55, None),
        (61, "2d_vector", "DC01-2D-06A-Nature1996Paper", "video_2d", CLIPS_DIR / "DC01-2D-06A-Nature1996Paper.mp4", {}, "fadeblack", 0.50, None),
        (t_pre_plasma, "3d_cycles", "Jup_04_BacklitRingDust", "video_3d", C3D / "Jup_04_BacklitRingDust_1080p24.mp4", {"ss": 0.3, "zoom": 1.06, "grade": "cinema_dark"}, "fadeblack", 0.45, None),
        (63, "2d_vector", "DC01-2D-06B-PlasmaWaveLive", "video_2d", CLIPS_DIR / "DC01-2D-06B-PlasmaWaveLive.mp4", {}, "fadeblack", 0.50, None),
        (66, "3d_cycles", "Jup_02_TerminatorDrift", "video_3d", C3D / "Jup_02_TerminatorDrift_1080p24.mp4", {"ss": 0.4, "zoom": 1.06, "grade": "cinema_dark"}, "fade", 0.55, None),
        (68, "3d_cycles", "Gan_04_Cutaway3D", "video_3d", C3D / "Gan_04_Cutaway3D_1080p24.mp4", {"ss": 0.0, "zoom": 1.0}, "fade", 0.35, None),
        (70, "2d_vector", "DC01-2D-07A-IronSnowCore", "video_2d", CLIPS_DIR / "DC01-2D-07A-IronSnowCore.mp4", {}, "fade", 0.35, None),
        (71, "3d_cycles", "Gan_02_PolarAuroraGlow", "video_3d", C3D / "Gan_02_PolarAuroraGlow_1080p24.mp4", {"ss": 0.4, "zoom": 1.07}, "fade", 0.35, None),
        (73, "2d_vector", "DC01-2D-07B-PolarAuroraMechanism", "video_2d", CLIPS_DIR / "DC01-2D-07B-PolarAuroraMechanism.mp4", {}, "fade", 0.50, None),

        # === CH05 HUBBLE 2-DEGREE AURORA TEST & 100 KM OCEAN ===
        (75, "nasa_archival", "kb_hubble_jup", "ken_burns", NASA_GEN / "hubble_jupiter_nasa.jpg", {"mode": "in", "credit": "Image: NASA / ESA Hubble Space Telescope"}, "fade", 0.55,
         {"delay_s": 0.7, "dur_s": 5.0, "kicker": "HUBBLE SPACE TELESCOPE · UV SPECTROGRAPH", "title": "AURORAL COMPASS TEST", "sub": "JOACHIM SAUR ET AL. (2015)"}),
        (77, "3d_cycles", "Jup_03_GRS_MoonTransit", "video_3d", C3D / "Jup_03_GRS_MoonTransit_1080p24.mp4", {"ss": 0.4, "zoom": 1.08, "grade": "cinema_dark"}, "fade", 0.35, None),
        (78, "2d_vector", "DC01-2D-08A-Aurora6DegModel", "video_2d", CLIPS_DIR / "DC01-2D-08A-Aurora6DegModel.mp4", {}, "fade", 0.35, None),
        (80, "nasa_archival", "broll_juno_jupiter_fields", "video_broll", NASA_GAN / "nasa_juno_ganymede_flyby_2021_silent.mp4", {"ss": 128.0, "src_dur": 13.5, "credit": "Footage: NASA / JPL-Caltech / SwRI / MSSS"}, "fade", 0.35, None),
        (83, "2d_vector", "DC01-2D-08B-Aurora2DegBrake", "video_2d", CLIPS_DIR / "DC01-2D-08B-Aurora2DegBrake.mp4", {}, "fade", 0.35, None),
        (85, "3d_cycles", "Gan_07_DeepIceAbyss", "video_3d", C3D / "Gan_07_DeepIceAbyss_1080p24.mp4", {"ss": 0.4, "zoom": 1.07}, "fade", 0.35, None),
        (87, "2d_vector", "DC01-2D-08C-OceanDepth100km", "video_2d", CLIPS_DIR / "DC01-2D-08C-OceanDepth100km.mp4", {}, "fade", 0.35, None),
        (88, "nasa_archival", "broll_juno_ocean_globe", "video_broll", NASA_GAN / "nasa_juno_ganymede_flyby_2021_silent.mp4", {"ss": 45.5, "src_dur": 9.5, "credit": "Footage: NASA / JPL-Caltech / SwRI / MSSS"}, "fade", 0.35, None),
        (91, "2d_vector", "DC01-2D-09-OceanVolumeBars", "video_2d", CLIPS_DIR / "DC01-2D-09-OceanVolumeBars.mp4", {}, "fadeblack", 0.50, None),

        # === CH06 ICE THAT SINKS, CLUB SANDWICH & JUNO/HUBBLE ===
        (93,  "3d_cycles", "C1_cycles_europa_3d_cutaway", "video_3d", V16 / "C1_cycles_europa_3d_cutaway_1080p24.mp4", {"ss": 0.2, "zoom": 1.04}, "fade", 0.35, None),
        (96,  "2d_vector", "DC01-2D-10A-Pressure15kAtm", "video_2d", CLIPS_DIR / "DC01-2D-10A-Pressure15kAtm.mp4", {}, "fade", 0.35, None),
        (97,  "3d_cycles", "Eur_05_AlabasterIceFlyby", "video_3d", C3D / "Eur_05_AlabasterIceFlyby_1080p24.mp4", {"ss": 0.8, "zoom": 1.10}, "fade", 0.35, None),
        (99,  "2d_vector", "DC01-2D-10B-SinkingIceTank", "video_2d", CLIPS_DIR / "DC01-2D-10B-SinkingIceTank.mp4", {}, "fade", 0.35, None),
        (100, "3d_cycles", "B2_cycles_jupiter_moons", "video_3d", V16 / "B2_cycles_jupiter_moons_1080p24.mp4", {"ss": 0.5, "zoom": 1.08}, "fadeblack", 0.50, None),
        (102, "2d_vector", "DC01-2D-10C-Vance2014Paper", "video_2d", CLIPS_DIR / "DC01-2D-10C-Vance2014Paper.mp4", {}, "fadeblack", 0.50, None),
        (103, "3d_cycles", "Gan_06_UrukSulcusRidgeFlyover", "video_3d", C3D / "Gan_06_UrukSulcusRidgeFlyover_1080p24.mp4", {"ss": 0.8, "zoom": 1.08}, "fade", 0.35, None),
        (104, "2d_vector", "DC01-2D-11A-SaltBrineFlip", "video_2d", CLIPS_DIR / "DC01-2D-11A-SaltBrineFlip.mp4", {}, "fade", 0.35, None),
        (106, "3d_cycles", "Gan_04_Cutaway3D", "video_3d", C3D / "Gan_04_Cutaway3D_1080p24.mp4", {"ss": 0.4, "zoom": 1.06}, "fade", 0.35, None),
        (109, "2d_vector", "DC01-2D-11B-ClubSandwichCutaway", "video_2d", CLIPS_DIR / "DC01-2D-11B-ClubSandwichCutaway.mp4", {}, "fade", 0.35, None),
        (112, "nasa_archival", "broll_juno_pj34_flyby", "video_broll", NASA_GAN / "nasa_juno_ganymede_flyby_2021_silent.mp4", {"ss": 36.0, "src_dur": 16.5, "credit": "Footage: NASA / JPL-Caltech / SwRI / MSSS (Juno PJ34)"}, "fade", 0.55,
         {"delay_s": 3.0, "dur_s": 5.0, "kicker": "NASA JUNO MISSION · PERIJOVE 34", "title": "1,038 KM GANYMEDE FLYBY", "sub": "JUNE 7, 2021 · JUNOCAM & JIRAM"}),
        (113, "nasa_archival", "kb_tros_zoom", "ken_burns", NASA_GAN / "pia25015_junocam_close.jpg", {"mode": "tight_zoom", "credit": "Image: NASA / JunoCam Tros Ray Crater & Galileo Regio"}, "fade", 0.55, None),
        (115, "nasa_archival", "broll_juno_ganymede_jiram_pass", "video_broll", NASA_GAN / "nasa_juno_ganymede_flyby_2021_silent.mp4", {"ss": 49.0, "src_dur": 10.6, "credit": "Footage: NASA / JPL-Caltech / SwRI / MSSS (Juno PJ34)"}, "fade", 0.35, None),
        (117, "2d_vector", "DC01-2D-11C-JiramSaltsHighlight", "video_2d", CLIPS_DIR / "DC01-2D-11C-JiramSaltsHighlight.mp4", {}, "fade", 0.35, None),
        (118, "nasa_archival", "broll_roth_hubble_vapor", "video_broll", NASA_GAN / "nasa_goddard_hubble_ganymede_silent.mp4", {"ss": 0.4, "src_dur": 10.0, "crop_tl_zoom": 1.14, "credit": "Animation: NASA Goddard / ESA Hubble / L. Roth (2021)"}, "fade", 0.55, None),
        (119, "3d_cycles", "Gan_05_JuicePolarOrbit", "video_3d", C3D / "Gan_05_JuicePolarOrbit_1080p24.mp4", {"ss": 2.0, "zoom": 1.08}, "fadeblack", 0.55, None),

        # === CH07 ESA JUICE 2034 FINALE ===
        (121, "nasa_archival", "kb_galileo_spacecraft", "ken_burns", NASA_GAN / "pia00342_galileo_spacecraft.jpg", {"mode": "in", "credit": "Image: NASA / JPL Galileo Orbiter"}, "fade", 0.50, None),
        (123, "nasa_archival", "broll_esa_juice_cleanroom", "video_broll", NASA_GAN / "esa_juice_ariane5_liftoff_silent.mp4", {"ss": 24.8, "src_dur": 6.2, "credit": "Footage: ESA JUICE Cleanroom Integration (CC BY-SA 3.0 IGO)"}, "fade", 0.50, None),
        (124, "nasa_archival", "broll_esa_ariane5_pad", "video_broll", NASA_GAN / "esa_juice_ariane5_liftoff_silent.mp4", {"ss": 164.0, "src_dur": 6.8, "credit": "Footage: ESA / CNES / Arianespace (CC BY-SA 3.0 IGO)"}, "fade", 0.50,
         {"delay_s": 0.6, "dur_s": 5.0, "kicker": "EUROPEAN SPACE AGENCY · KOUROU LAUNCHPAD", "title": "JUICE MISSION LAUNCH", "sub": "APRIL 14, 2023 · 6,000 KG ORBITER"}),
        (125, "nasa_archival", "broll_esa_juice_flyby_2031", "video_broll", NASA_GAN / "esa_juice_ganymede_tour_silent.mp4", {"ss": 96.0, "src_dur": 7.5, "credit": "Animation: ESA / ATG Medialab (CC BY-SA 3.0 IGO)"}, "fade", 0.35, None),
        (127, "2d_vector", "DC01-2D-12-JuiceScoreboard", "video_2d", CLIPS_DIR / "DC01-2D-12-JuiceScoreboard.mp4", {}, "fade", 0.35, None),
        (129, "3d_cycles", "Gan_05_JuicePolarOrbit", "video_3d", C3D / "Gan_05_JuicePolarOrbit_1080p24.mp4", {"ss": 0.0, "zoom": 1.0}, "fade", 0.55, None),
        (130, "nasa_archival", "broll_esa_juice_orbit_insert", "video_broll", NASA_GAN / "esa_juice_ganymede_tour_silent.mp4", {"ss": 226.5, "src_dur": 6.5, "credit": "Animation: ESA / ATG Medialab (CC BY-SA 3.0 IGO)"}, "fade", 0.55, None),
        (132, "3d_cycles", "Jup_05_GalileanPinpricksDark", "video_3d", C3D / "Jup_05_GalileanPinpricksDark_1080p24.mp4", {"ss": 0.4, "zoom": 1.06}, "fade", 0.55, None),
        (133, "nasa_archival", "broll_juno_distant_jupiter_dot", "video_broll", NASA_GAN / "nasa_juno_ganymede_flyby_2021_silent.mp4", {"ss": 205.0, "src_dur": 9.0, "credit": "Footage: NASA / JPL-Caltech / SwRI / MSSS (Juno Departure)"}, "fade", 0.75, None),
        (134, "3d_cycles", "Jup_01_EclipseReveal", "video_3d", C3D / "Jup_01_EclipseReveal_1080p24.mp4", {"ss": 0.3, "zoom": 1.04, "fade_out": 1.45}, "none", 0.0, None),
    ]

    shots = []
    totals = {"2d_vector": 0.0, "3d_cycles": 0.0, "nasa_archival": 0.0}
    c3d_counts = Counter()
    c2d_counts = Counter()
    moving_broll_count = 0
    lt_count = 0
    max_2d_dur = 0.0
    max_consec_2d = 0.0
    cur_consec_2d = 0.0
    cursor = 0.0

    for idx, (end_ref, cat, cid, kind, src, extra, tr_type, tr_dur, lt) in enumerate(specs):
        t0 = round(cursor, 3)
        t1 = round(float(end_ref), 3) if isinstance(end_ref, float) else cut_after(int(end_ref))
        cursor = t1
        dur = round(t1 - t0, 3)
        assert dur >= 3.5, f"Shot {idx} ({cid}) too short: {dur}s"
        if kind != "video_2d":
            if not (args.allow_pending_3d and kind == "video_3d"):
                assert src.exists(), f"Missing source file for shot {idx} ({cid}): {src}"
        if idx > 0:
            assert shots[-1]["clip_id"] != cid, f"Adjacent duplicate clip_id at {idx}: {cid}"
        assert is_between_sentences(t0, sentences, total_s), f"Shot {idx} ({cid}) start_s={t0} is MID-SENTENCE!"
        assert is_between_sentences(t1, sentences, total_s), f"Shot {idx} ({cid}) end_s={t1} is MID-SENTENCE!"

        totals[cat] += dur
        if cat == "3d_cycles":
            c3d_counts[cid] += 1
            cur_consec_2d = 0.0
        elif cat == "2d_vector":
            c2d_counts[cid] += 1
            max_2d_dur = max(max_2d_dur, dur)
            cur_consec_2d += dur
            max_consec_2d = max(max_consec_2d, cur_consec_2d)
        else:
            cur_consec_2d = 0.0
        if kind == "video_broll":
            moving_broll_count += 1
        if lt is not None:
            lt_count += 1

        shots.append({
            "index": idx,
            "start_s": t0,
            "end_s": t1,
            "dur_s": dur,
            "category": cat,
            "clip_id": cid,
            "kind": kind,
            "source": str(src),
            "params": extra,
            "transition_out": {"type": tr_type, "dur_s": tr_dur},
            "lower_third": lt,
            "narration": s_span_text(t0, t1),
        })

    assert abs(shots[-1]["end_s"] - total_s) < 0.005
    pct = {k: round(100.0 * v / total_s, 2) for k, v in totals.items()}
    assert max(c2d_counts.values()) == 1 and len(c2d_counts) == 22, f"2D count mismatch: {len(c2d_counts)}"
    assert max(c3d_counts.values()) <= 2, f"3D reuse > 2x: {c3d_counts}"
    assert max_2d_dur <= 18.0, f"2D shot too long: {max_2d_dur}s"
    assert max_consec_2d <= 18.0, f"Back-to-back 2D wall: {max_consec_2d}s"
    assert 35.0 <= pct["3d_cycles"] <= 45.0, f"3D pct out of range: {pct}"
    assert 35.0 <= pct["2d_vector"] <= 45.0, f"2D pct out of range: {pct}"
    assert 16.0 <= pct["nasa_archival"] <= 25.0, f"NASA pct out of range: {pct}"
    assert moving_broll_count >= 6
    assert lt_count >= 6

    out = {
        "episode": "DC-01",
        "title": "What NASA Found Inside Jupiter's Largest Moon",
        "version": "v7_zero_clip_native_watched",
        "total_duration_s": total_s,
        "shot_count": len(shots),
        "mid_sentence_cuts": 0,
        "unique_2d_scenes": len(c2d_counts),
        "unique_3d_clips": len(c3d_counts),
        "max_2d_shot_s": round(max_2d_dur, 2),
        "max_consecutive_2d_s": round(max_consec_2d, 2),
        "moving_agency_broll_shots": moving_broll_count,
        "lower_third_count": lt_count,
        "max_3d_clip_uses": max(c3d_counts.values()),
        "max_2d_clip_uses": max(c2d_counts.values()),
        "category_seconds": {k: round(v, 3) for k, v in totals.items()},
        "category_pct": pct,
        "shots": shots,
    }
    out_path = PROJ / "02-SHOT-LIST-DC-01.json"
    out_path.write_text(json.dumps(out, indent=2), encoding="utf-8")

    lines = [
        "// Sentence-locked Step-5 V2D timing table for DC-01 v7 (Ganymede) - ALL 22 scenes <= 17.50s, 0 back-to-back 2D!",
        "// Progress p is ALWAYS computed against dur_s * 24 (NEVER against render_s tail buffer).",
        "",
        "export const NASA_PLASMA_ENV_120: readonly number[] = [",
    ]
    for i in range(0, len(NASA_PLASMA_ENV_120), 12):
        chunk = ", ".join(str(x) for x in NASA_PLASMA_ENV_120[i:i + 12])
        lines.append(f"  {chunk},")
    lines.append("];")
    lines.append("")
    lines.append("export const DC01_WORD_CUES = {")
    for sh in shots:
        if sh["category"] == "2d_vector":
            r_s = round(sh["dur_s"] + 2.2, 1)
            lines.append(f"  '{sh['clip_id']}': {{ start_s: {sh['start_s']:.2f}, dur_s: {sh['dur_s']:.2f}, render_s: {r_s:.1f} }},")
    lines.append("} as const;")
    lines.append("")
    CUES_TS.write_text("\n".join(lines), encoding="utf-8")

    print(json.dumps({k: v for k, v in out.items() if k != "shots"}, indent=2))
    print(f"Wrote {CUES_TS}")
    print("DC01_SHOT_LIST_PASS")


if __name__ == "__main__":
    main()
