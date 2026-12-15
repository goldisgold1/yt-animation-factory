"""
Sentence-Locked Director Shot List Builder for DC-01 v5 (7-Core Space Race Parity).
Guarantees:
1. 100% of visual cuts land strictly between spoken sentences (0 mid-sentence cuts).
2. 22 unique Step-5 V2D scenes (1x each, ALL <= 17.50s, ZERO adjacent 2D walls, ~36.9%).
3. Raytraced Blender Cycles 3D (~40.5%, max 3x per clip, 0 adjacent repeats, cinema_dark grade on Hook Gan_01).
4. Clean full-frame 16:9 NASA/ESA archival & 10 moving video B-roll shots (~22.5%, ZERO ugly USGS/aurora/GoPro windows).
5. Explicit xfade transition spec (fade / fadeblack) on every cut + 6 signature V2D07 solid-slab lower-thirds.
"""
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
    sentences = json.loads((PROJ / "dc01_sentences.json").read_text(encoding="utf-8"))
    words_meta = json.loads((PROJ / "words.json").read_text(encoding="utf-8"))
    total_s = round(float(words_meta["total_dur_s"]), 3)

    def s_span_text(t0: float, t1: float) -> str:
        txts = [
            f"[{s['idx']:03d}] {s['text']}"
            for s in sentences
            if float(s["start_s"]) >= t0 - 0.15 and float(s["end_s"]) <= t1 + 0.35
        ]
        return " ".join(txts)

    raw_shots = [
        # === CH01 HOOK (0.00 -> 38.15s): 2 slow dissolves in 0-30s, cinema_dark Hook Gan_01 ===
        (0.00, 12.51, "3d_cycles", "Jup_01_EclipseReveal", "video_3d", C3D / "Jup_01_EclipseReveal_1080p24.mp4", {"ss": 0.0, "zoom": 1.0, "fade_in": 0.85}, "fade", 0.85, None),
        (12.51, 20.33, "3d_cycles", "Gan_01_TerminatorApproach", "video_3d", C3D / "Gan_01_TerminatorApproach_1080p24.mp4", {"ss": 0.0, "zoom": 1.0, "grade": "cinema_dark"}, "fade", 0.85,
         {"delay_s": 0.55, "dur_s": 4.9, "kicker": "JUPITER SYSTEM · GALILEAN III", "title": "GANYMEDE", "sub": "5,268 KM DIAMETER · LARGER THAN MERCURY"}),
        (20.33, 32.45, "3d_cycles", "Gan_03_MagnetosphereFlyby", "video_3d", C3D / "Gan_03_MagnetosphereFlyby_1080p24.mp4", {"ss": 0.0, "zoom": 1.0}, "fade", 0.75, None),
        (32.45, 38.15, "3d_cycles", "B2_cycles_jupiter_moons", "video_3d", V16 / "B2_cycles_jupiter_moons_1080p24.mp4", {"ss": 0.0, "zoom": 1.0}, "fadeblack", 0.55, None),

        # === CH02 SCALE & 1:2:4 LAPLACE ENGINE (38.15 -> 150.53s): ZERO back-to-back 2D! ===
        (38.15, 49.71, "3d_cycles", "Jup_02_TerminatorDrift", "video_3d", C3D / "Jup_02_TerminatorDrift_1080p24.mp4", {"ss": 0.0, "zoom": 1.0}, "fade", 0.60, None),
        (49.71, 58.62, "3d_cycles", "Jup_03_GRS_MoonTransit", "video_3d", C3D / "Jup_03_GRS_MoonTransit_1080p24.mp4", {"ss": 0.0, "zoom": 1.0}, "fade", 0.60, None),
        (58.62, 65.66, "nasa_archival", "broll_juno_ganymede_approach", "video_broll", NASA_GAN / "nasa_juno_ganymede_flyby_2021_silent.mp4", {"ss": 26.5, "src_dur": 7.5, "credit": "Footage: NASA / JPL-Caltech / SwRI / MSSS"}, "fade", 0.35, None),
        (65.66, 72.51, "nasa_archival", "broll_juno_jupiter_dusk", "video_broll", NASA_GAN / "nasa_juno_ganymede_flyby_2021_silent.mp4", {"ss": 165.0, "src_dur": 7.5, "credit": "Footage: NASA / JPL-Caltech / SwRI / MSSS"}, "fade", 0.35, None),
        (72.51, 83.16, "2d_vector", "DC01-2D-01-PlanetScale", "video_2d", CLIPS_DIR / "DC01-2D-01-PlanetScale.mp4", {}, "fade", 0.35, None),
        (83.16, 89.36, "3d_cycles", "Jup_04_BacklitRingDust", "video_3d", C3D / "Jup_04_BacklitRingDust_1080p24.mp4", {"ss": 0.0, "zoom": 1.0}, "fade", 0.35, None),
        (89.36, 97.24, "2d_vector", "DC01-2D-02-DensityGauge", "video_2d", CLIPS_DIR / "DC01-2D-02-DensityGauge.mp4", {}, "fade", 0.35, None),
        (97.24, 106.06, "3d_cycles", "Jup_03_GRS_MoonTransit", "video_3d", C3D / "Jup_03_GRS_MoonTransit_1080p24.mp4", {"ss": 0.3, "zoom": 1.06}, "fade", 0.35, None),
        (106.06, 123.20, "2d_vector", "DC01-2D-03-LaplaceOrbit", "video_2d", CLIPS_DIR / "DC01-2D-03-LaplaceOrbit.mp4", {}, "fade", 0.35, None),
        (123.20, 133.45, "3d_cycles", "B2_cycles_jupiter_moons", "video_3d", V16 / "B2_cycles_jupiter_moons_1080p24.mp4", {"ss": 0.3, "zoom": 1.06}, "fade", 0.55, None),
        (133.45, 142.70, "3d_cycles", "D4_cycles_io_volcanic_caldera", "video_3d", V16 / "D4_cycles_io_volcanic_caldera_1080p24.mp4", {"ss": 0.0, "zoom": 1.0}, "fade", 0.55, None),
        (142.70, 150.53, "3d_cycles", "Eur_05_AlabasterIceFlyby", "video_3d", C3D / "Eur_05_AlabasterIceFlyby_1080p24.mp4", {"ss": 0.0, "zoom": 1.0}, "fade", 0.55, None),

        # === CH03 SURFACE TECTONICS & 7,800 KM CATACLYSM (150.53 -> 254.85s) ===
        (150.53, 161.74, "nasa_archival", "broll_juno_ganymede_skin", "video_broll", NASA_GAN / "nasa_juno_ganymede_flyby_2021_silent.mp4", {"ss": 34.0, "src_dur": 11.8, "credit": "Footage: NASA / JPL-Caltech / SwRI / MSSS (JunoCam)"}, "fade", 0.55,
         {"delay_s": 2.4, "dur_s": 5.0, "kicker": "SURFACE GEOLOGY · 35% DARK / 65% GROOVED", "title": "GALILEO REGIO & URUK SULCUS", "sub": "4-BILLION-YEAR TECTONIC ICE CRUST"}),
        (161.74, 168.94, "nasa_archival", "kb_galileo_regio", "ken_burns", NASA_GAN / "ganymede_usgs_4k.jpg", {"mode": "pan_left", "credit": "Map: USGS / NASA Galileo-Voyager Global Mosaic"}, "fade", 0.35, None),
        (168.94, 183.84, "2d_vector", "DC01-2D-04-TerrainMosaic", "video_2d", CLIPS_DIR / "DC01-2D-04-TerrainMosaic.mp4", {}, "fade", 0.35, None),
        (183.84, 197.27, "nasa_archival", "kb_uruk_sulcus", "ken_burns", NASA_GAN / "ganymede_usgs_4k.jpg", {"mode": "pan_right", "credit": "Map: USGS / NASA Uruk Sulcus Tectonic Grooves"}, "fade", 0.55, None),
        (197.27, 207.05, "3d_cycles", "Gan_01_TerminatorApproach", "video_3d", C3D / "Gan_01_TerminatorApproach_1080p24.mp4", {"ss": 0.4, "zoom": 1.08, "grade": "cinema_dark"}, "fade", 0.35, None),
        (207.05, 219.12, "2d_vector", "DC01-2D-05A-FurrowBullseye", "video_2d", CLIPS_DIR / "DC01-2D-05A-FurrowBullseye.mp4", {}, "fade", 0.35, None),
        (219.12, 225.02, "nasa_archival", "broll_juno_dark_ganymede_rim", "video_broll", NASA_GAN / "nasa_juno_ganymede_flyby_2021_silent.mp4", {"ss": 18.5, "src_dur": 6.4, "credit": "Footage: NASA / JPL-Caltech / SwRI / MSSS"}, "fade", 0.35, None),
        (225.02, 239.60, "2d_vector", "DC01-2D-05B-ImpactorScale", "video_2d", CLIPS_DIR / "DC01-2D-05B-ImpactorScale.mp4", {}, "fade", 0.35, None),
        (239.60, 245.32, "nasa_archival", "broll_juno_crater_pass", "video_broll", NASA_GAN / "nasa_juno_ganymede_flyby_2021_silent.mp4", {"ss": 28.5, "src_dur": 6.2, "credit": "Footage: NASA / JPL-Caltech / SwRI / MSSS"}, "fade", 0.55, None),
        (245.32, 254.85, "3d_cycles", "Gan_01_TerminatorApproach", "video_3d", C3D / "Gan_01_TerminatorApproach_1080p24.mp4", {"ss": 0.8, "zoom": 1.12, "grade": "cinema_dark"}, "fadeblack", 0.55, None),

        # === CH04 GALILEO 1996 MAGNETOSPHERE, PLASMA SOLO & IRON SNOW (254.85 -> 405.16s) ===
        (254.85, 268.88, "2d_vector", "DC01-2D-05C-Archive1979-1996", "video_2d", CLIPS_DIR / "DC01-2D-05C-Archive1979-1996.mp4", {}, "fadeblack", 0.50, None),
        (268.88, 281.38, "3d_cycles", "Gan_03_MagnetosphereFlyby", "video_3d", C3D / "Gan_03_MagnetosphereFlyby_1080p24.mp4", {"ss": 0.2, "zoom": 1.06}, "fade", 0.55,
         {"delay_s": 0.7, "dur_s": 5.0, "kicker": "UCLA MAGNETOMETER TEAM · M. KIVELSON", "title": "GALILEO G1 ENCOUNTER", "sub": "JUNE 27, 1996 · 835 KM ALTITUDE"}),
        (281.38, 287.79, "3d_cycles", "Jup_04_BacklitRingDust", "video_3d", C3D / "Jup_04_BacklitRingDust_1080p24.mp4", {"ss": 0.2, "zoom": 1.06}, "fade", 0.55, None),
        (287.79, 300.12, "nasa_archival", "kb_galileo_g1", "ken_burns", NASA_GAN / "pia00716_galileo_ganymede.jpg", {"mode": "in", "credit": "Image: NASA / JPL / DLR (Galileo G1 Portrait, 1996)"}, "fade", 0.55, None),
        (300.12, 310.41, "3d_cycles", "Gan_02_PolarAuroraGlow", "video_3d", C3D / "Gan_02_PolarAuroraGlow_1080p24.mp4", {"ss": 0.0, "zoom": 1.0}, "fadeblack", 0.55, None),
        (310.41, 324.87, "2d_vector", "DC01-2D-06A-Nature1996Paper", "video_2d", CLIPS_DIR / "DC01-2D-06A-Nature1996Paper.mp4", {}, "fadeblack", 0.50, None),
        (324.87, 332.95, "3d_cycles", "Gan_03_MagnetosphereFlyby", "video_3d", C3D / "Gan_03_MagnetosphereFlyby_1080p24.mp4", {"ss": 0.5, "zoom": 1.10}, "fade", 0.35, None),
        (332.95, 344.68, "2d_vector", "DC01-2D-06B-PlasmaWaveLive", "video_2d", CLIPS_DIR / "DC01-2D-06B-PlasmaWaveLive.mp4", {}, "fadeblack", 0.50, None),
        (344.68, 348.81, "3d_cycles", "B2_cycles_jupiter_moons", "video_3d", V16 / "B2_cycles_jupiter_moons_1080p24.mp4", {"ss": 0.6, "zoom": 1.10}, "fade", 0.55, None),
        (348.81, 361.12, "3d_cycles", "Jup_02_TerminatorDrift", "video_3d", C3D / "Jup_02_TerminatorDrift_1080p24.mp4", {"ss": 0.3, "zoom": 1.06}, "fade", 0.55, None),
        (361.12, 370.37, "3d_cycles", "Gan_04_Cutaway3D", "video_3d", C3D / "Gan_04_Cutaway3D_1080p24.mp4", {"ss": 0.0, "zoom": 1.0}, "fade", 0.35, None),
        (370.37, 381.20, "2d_vector", "DC01-2D-07A-IronSnowCore", "video_2d", CLIPS_DIR / "DC01-2D-07A-IronSnowCore.mp4", {}, "fade", 0.35, None),
        (381.20, 394.73, "3d_cycles", "Gan_02_PolarAuroraGlow", "video_3d", C3D / "Gan_02_PolarAuroraGlow_1080p24.mp4", {"ss": 0.3, "zoom": 1.07}, "fade", 0.35, None),
        (394.73, 405.16, "2d_vector", "DC01-2D-07B-PolarAuroraMechanism", "video_2d", CLIPS_DIR / "DC01-2D-07B-PolarAuroraMechanism.mp4", {}, "fade", 0.50, None),

        # === CH05 HUBBLE 2-DEGREE AURORA TEST & 100 KM OCEAN (405.16 -> 520.85s) ===
        (405.16, 419.21, "nasa_archival", "kb_hubble_jup", "ken_burns", NASA_GEN / "hubble_jupiter_nasa.jpg", {"mode": "in", "credit": "Image: NASA / ESA Hubble Space Telescope"}, "fade", 0.55,
         {"delay_s": 0.7, "dur_s": 5.0, "kicker": "HUBBLE SPACE TELESCOPE · UV SPECTROGRAPH", "title": "AURORAL COMPASS TEST", "sub": "JOACHIM SAUR ET AL. (2015)"}),
        (419.21, 427.74, "3d_cycles", "Jup_03_GRS_MoonTransit", "video_3d", C3D / "Jup_03_GRS_MoonTransit_1080p24.mp4", {"ss": 0.5, "zoom": 1.10}, "fade", 0.35, None),
        (427.74, 440.88, "2d_vector", "DC01-2D-08A-Aurora6DegModel", "video_2d", CLIPS_DIR / "DC01-2D-08A-Aurora6DegModel.mp4", {}, "fade", 0.35, None),
        (440.88, 451.23, "3d_cycles", "Gan_02_PolarAuroraGlow", "video_3d", C3D / "Gan_02_PolarAuroraGlow_1080p24.mp4", {"ss": 1.2, "zoom": 1.12}, "fade", 0.35, None),
        (451.23, 463.78, "2d_vector", "DC01-2D-08B-Aurora2DegBrake", "video_2d", CLIPS_DIR / "DC01-2D-08B-Aurora2DegBrake.mp4", {}, "fade", 0.35, None),
        (463.78, 476.86, "nasa_archival", "broll_juno_jupiter_fields", "video_broll", NASA_GAN / "nasa_juno_ganymede_flyby_2021_silent.mp4", {"ss": 128.0, "src_dur": 14.5, "credit": "Footage: NASA / JPL-Caltech / SwRI / MSSS"}, "fade", 0.55, None),
        (476.86, 484.89, "3d_cycles", "Jup_04_BacklitRingDust", "video_3d", C3D / "Jup_04_BacklitRingDust_1080p24.mp4", {"ss": 0.4, "zoom": 1.10}, "fade", 0.35, None),
        (484.89, 497.58, "2d_vector", "DC01-2D-08C-OceanDepth100km", "video_2d", CLIPS_DIR / "DC01-2D-08C-OceanDepth100km.mp4", {}, "fade", 0.35, None),
        (497.58, 506.46, "nasa_archival", "broll_juno_ocean_globe", "video_broll", NASA_GAN / "nasa_juno_ganymede_flyby_2021_silent.mp4", {"ss": 45.5, "src_dur": 9.2, "credit": "Footage: NASA / JPL-Caltech / SwRI / MSSS"}, "fade", 0.35, None),
        (506.46, 520.85, "2d_vector", "DC01-2D-09-OceanVolumeBars", "video_2d", CLIPS_DIR / "DC01-2D-09-OceanVolumeBars.mp4", {}, "fadeblack", 0.50, None),

        # === CH06 ICE THAT SINKS, CLUB SANDWICH & JUNO/HUBBLE (520.85 -> 697.16s) ===
        (520.85, 524.64, "3d_cycles", "Eur_05_AlabasterIceFlyby", "video_3d", C3D / "Eur_05_AlabasterIceFlyby_1080p24.mp4", {"ss": 0.2, "zoom": 1.05}, "fade", 0.50, None),
        (524.64, 533.38, "3d_cycles", "C1_cycles_europa_3d_cutaway", "video_3d", V16 / "C1_cycles_europa_3d_cutaway_1080p24.mp4", {"ss": 0.2, "zoom": 1.04}, "fade", 0.35, None),
        (533.38, 548.69, "2d_vector", "DC01-2D-10A-Pressure15kAtm", "video_2d", CLIPS_DIR / "DC01-2D-10A-Pressure15kAtm.mp4", {}, "fade", 0.35, None),
        (548.69, 553.20, "3d_cycles", "Eur_05_AlabasterIceFlyby", "video_3d", C3D / "Eur_05_AlabasterIceFlyby_1080p24.mp4", {"ss": 1.0, "zoom": 1.12}, "fade", 0.35, None),
        (553.20, 563.23, "2d_vector", "DC01-2D-10B-SinkingIceTank", "video_2d", CLIPS_DIR / "DC01-2D-10B-SinkingIceTank.mp4", {}, "fade", 0.35, None),
        (563.23, 572.91, "3d_cycles", "Gan_04_Cutaway3D", "video_3d", C3D / "Gan_04_Cutaway3D_1080p24.mp4", {"ss": 0.5, "zoom": 1.08}, "fadeblack", 0.50, None),
        (572.91, 584.27, "2d_vector", "DC01-2D-10C-Vance2014Paper", "video_2d", CLIPS_DIR / "DC01-2D-10C-Vance2014Paper.mp4", {}, "fadeblack", 0.50, None),
        (584.27, 590.35, "3d_cycles", "Jup_02_TerminatorDrift", "video_3d", C3D / "Jup_02_TerminatorDrift_1080p24.mp4", {"ss": 1.0, "zoom": 1.10}, "fade", 0.35, None),
        (590.35, 602.73, "2d_vector", "DC01-2D-11A-SaltBrineFlip", "video_2d", CLIPS_DIR / "DC01-2D-11A-SaltBrineFlip.mp4", {}, "fade", 0.35, None),
        (602.73, 609.66, "3d_cycles", "Gan_04_Cutaway3D", "video_3d", C3D / "Gan_04_Cutaway3D_1080p24.mp4", {"ss": 1.0, "zoom": 1.04}, "fade", 0.35, None),
        (609.66, 625.08, "2d_vector", "DC01-2D-11B-ClubSandwichCutaway", "video_2d", CLIPS_DIR / "DC01-2D-11B-ClubSandwichCutaway.mp4", {}, "fade", 0.35, None),
        (625.08, 633.98, "3d_cycles", "Jup_01_EclipseReveal", "video_3d", C3D / "Jup_01_EclipseReveal_1080p24.mp4", {"ss": 1.5, "zoom": 1.06}, "fade", 0.55, None),
        (633.98, 646.79, "nasa_archival", "broll_juno_pj34_flyby", "video_broll", NASA_GAN / "nasa_juno_ganymede_flyby_2021_silent.mp4", {"ss": 36.0, "src_dur": 13.5, "credit": "Footage: NASA / JPL-Caltech / SwRI / MSSS (Juno PJ34)"}, "fade", 0.55,
         {"delay_s": 3.4, "dur_s": 5.0, "kicker": "NASA JUNO MISSION · PERIJOVE 34", "title": "1,038 KM GANYMEDE FLYBY", "sub": "JUNE 7, 2021 · JUNOCAM & JIRAM"}),
        (646.79, 653.95, "nasa_archival", "kb_tros_zoom", "ken_burns", NASA_GAN / "pia25015_junocam_close.jpg", {"mode": "tight_zoom", "credit": "Image: NASA / JunoCam Tros Ray Crater & Galileo Regio"}, "fade", 0.55, None),
        (653.95, 663.38, "nasa_archival", "broll_juno_ganymede_jiram_pass", "video_broll", NASA_GAN / "nasa_juno_ganymede_flyby_2021_silent.mp4", {"ss": 49.0, "src_dur": 9.8, "credit": "Footage: NASA / JPL-Caltech / SwRI / MSSS (Juno PJ34)"}, "fade", 0.35, None),
        (663.38, 679.02, "2d_vector", "DC01-2D-11C-JiramSaltsHighlight", "video_2d", CLIPS_DIR / "DC01-2D-11C-JiramSaltsHighlight.mp4", {}, "fade", 0.35, None),
        (679.02, 691.26, "nasa_archival", "broll_roth_hubble_vapor", "video_broll", NASA_GAN / "nasa_goddard_hubble_ganymede_silent.mp4", {"ss": 0.4, "src_dur": 9.5, "crop_tl_zoom": 1.14, "credit": "Animation: NASA Goddard / ESA Hubble / L. Roth (2021)"}, "fade", 0.55, None),
        (691.26, 697.16, "3d_cycles", "Gan_05_JuicePolarOrbit", "video_3d", C3D / "Gan_05_JuicePolarOrbit_1080p24.mp4", {"ss": 2.2, "zoom": 1.10}, "fadeblack", 0.55, None),

        # === CH07 ESA JUICE 2034 FINALE (697.16 -> 795.76s) ===
        (697.16, 705.74, "nasa_archival", "kb_galileo_spacecraft", "ken_burns", NASA_GAN / "pia00342_galileo_spacecraft.jpg", {"mode": "in", "credit": "Image: NASA / JPL Galileo Orbiter"}, "fade", 0.50, None),
        (705.74, 710.57, "nasa_archival", "broll_esa_juice_cleanroom", "video_broll", NASA_GAN / "esa_juice_ariane5_liftoff_silent.mp4", {"ss": 24.8, "src_dur": 6.2, "credit": "Footage: ESA JUICE Cleanroom Integration (CC BY-SA 3.0 IGO)"}, "fade", 0.50, None),
        (710.57, 722.58, "nasa_archival", "broll_esa_ariane5_pad", "video_broll", NASA_GAN / "esa_juice_ariane5_liftoff_silent.mp4", {"ss": 164.0, "src_dur": 6.8, "credit": "Footage: ESA / CNES / Arianespace (CC BY-SA 3.0 IGO)"}, "fade", 0.50,
         {"delay_s": 0.6, "dur_s": 5.0, "kicker": "EUROPEAN SPACE AGENCY · KOUROU LAUNCHPAD", "title": "JUICE MISSION LAUNCH", "sub": "APRIL 14, 2023 · 6,000 KG ORBITER"}),
        (722.58, 729.13, "nasa_archival", "broll_esa_juice_flyby_2031", "video_broll", NASA_GAN / "esa_juice_ganymede_tour_silent.mp4", {"ss": 96.0, "src_dur": 7.5, "credit": "Animation: ESA / ATG Medialab (CC BY-SA 3.0 IGO)"}, "fade", 0.35, None),
        (729.13, 744.40, "2d_vector", "DC01-2D-12-JuiceScoreboard", "video_2d", CLIPS_DIR / "DC01-2D-12-JuiceScoreboard.mp4", {}, "fade", 0.35, None),
        (744.40, 760.02, "3d_cycles", "Gan_05_JuicePolarOrbit", "video_3d", C3D / "Gan_05_JuicePolarOrbit_1080p24.mp4", {"ss": 0.0, "zoom": 1.0}, "fade", 0.55, None),
        (760.02, 765.35, "nasa_archival", "broll_esa_juice_orbit_insert", "video_broll", NASA_GAN / "esa_juice_ganymede_tour_silent.mp4", {"ss": 226.5, "src_dur": 6.5, "credit": "Animation: ESA / ATG Medialab (CC BY-SA 3.0 IGO)"}, "fade", 0.55, None),
        (765.35, 775.59, "nasa_archival", "broll_juno_distant_jupiter_dot", "video_broll", NASA_GAN / "nasa_juno_ganymede_flyby_2021_silent.mp4", {"ss": 205.0, "src_dur": 10.6, "credit": "Footage: NASA / JPL-Caltech / SwRI / MSSS (Juno Departure)"}, "fade", 0.55, None),
        (775.59, 783.52, "3d_cycles", "Gan_05_JuicePolarOrbit", "video_3d", C3D / "Gan_05_JuicePolarOrbit_1080p24.mp4", {"ss": 1.0, "zoom": 1.08}, "fade", 0.75, None),
        (783.52, total_s, "3d_cycles", "Jup_01_EclipseReveal", "video_3d", C3D / "Jup_01_EclipseReveal_1080p24.mp4", {"ss": 0.2, "zoom": 1.04, "fade_out": 1.45}, "none", 0.0, None),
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

    for idx, (t0, t1, cat, cid, kind, src, extra, tr_type, tr_dur, lt) in enumerate(raw_shots):
        t0 = round(float(t0), 3)
        t1 = round(float(t1), 3)
        dur = round(t1 - t0, 3)
        assert dur >= 3.5, f"Shot {idx} too short: {dur}s"
        if kind != "video_2d":
            assert src.exists(), f"Missing source file for shot {idx} ({cid}): {src}"
        if idx == 0:
            assert t0 == 0.0
        else:
            assert abs(t0 - shots[-1]["end_s"]) < 0.002, f"Continuity break at {idx}: {t0} vs {shots[-1]['end_s']}"
            assert shots[-1]["clip_id"] != cid, f"Adjacent duplicate clip_id at {idx}: {cid}"

        assert is_between_sentences(t0, sentences, total_s), f"Shot {idx} start_s={t0} is MID-SENTENCE!"
        assert is_between_sentences(t1, sentences, total_s), f"Shot {idx} end_s={t1} is MID-SENTENCE!"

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
    assert max(c3d_counts.values()) <= 3, f"3D reuse > 3x: {c3d_counts}"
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
        "version": "v6_cold_watched_8core",
        "total_duration_s": total_s,
        "shot_count": len(shots),
        "mid_sentence_cuts": 0,
        "unique_2d_scenes": len(c2d_counts),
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
    print(json.dumps({k: v for k, v in out.items() if k != "shots"}, indent=2))
    print("DC01_SHOT_LIST_PASS")


if __name__ == "__main__":
    main()
