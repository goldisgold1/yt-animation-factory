# Dizzy Cosmos (`@DizzyCosmos`) - Clean-Slate Master Style Sheet (Single Source of Truth)

> **Status (2026-12-15 - Clean-Slate Engine-1 v4.1 Active):**
> All legacy pre-pivot Carter Studios / wireframe specs, V2 widget slices, and V3.3 rapid-cut montage slices have been purged. This file is the ONE active visual & audio spec for `niche/dizzy-cosmos`.
> - **Layer 1 (3D Space Cinema - `40%`):** **DONE & VERIFIED (`V20b` Colab Cycles GPU OptiX, 10 `.mp4` shots `A1-D4` saved locally; Colab disconnected at `0` idle CU).**
> - **Layer 2 (Continuous 2D Vector Explainers - `40%`):** **ACTIVE (Engine-1 v4.1 Zero-Widget Law, official `.glb` / 3D cutouts / real GeoJSON escalation enforced).**
> - **Layer 3 (Archival + Calm Long-Take Edit Pacing - `20%`):** **LOCKED SPEC (Engine-1 v4.1 calibrated).**

---

## 1. Core Technical & Broadcast Format
- **Resolution & FPS:** `1920x1080`, `24.000 fps` (`16:9`), H.264 `yuv420p`, strict `BT.709 tv` limited range (normalized via filtergraph concat; `-framerate 24` before `-loop 1`).
- **Audio Master:** `48 kHz` stereo AAC `256 kbps`, `-14.0 +/- 0.5 LUFS`, `True Peak <= -1.0 dBTP` (single-pass `192 kHz` oversampled `alimiter`), `>250 Hz` voice clarity `>= +18 dB` per sentence and `>= +14 dB` per `0.05s` active speech slice.
- **Narration:** Exclusive US conversational documentary narrator (`ElevenLabs` `Mark - Natural Conversations`, `voice_id: "UgBBYS2sOqTuMpoF3BR0"`, `model_id: "eleven_v4"`, `1.00x` native, `0` `atempo`), `160-185 WPM`, `0%` on-camera host over dark analog synth thriller score (`05_anomaly_tension_sub_drone` + `02_orbital_mystery_analog_pad` + `03_engineering_pulse_minimal` + `06_cosmic_revelation_outro_lift`).

---

## 2. Measured Step 2 Benchmarks (Zero Guessing - Real Pixel & Cut Data)

| Documentary Zone | Benchmark Cut Count (`30s`) | Avg Shot Hold | `dominant_bg_pct` | `edge_density_pct` | `long_h_lines` (Boxes) | Medium & Choreography |
| :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| **Opening Hook (`0:00-0:30`)** | **`0-2` hard cuts** (`3` soft dissolves) | `9-12s` | `76.7%` | `1.38%` | **`0.0`** | ONE unbroken dark 3D planetary world. Zero 2D charts or random photo collages. |
| **2D Vector Science Explainer** | **`0-1` hard cut** | `10-19s` | `63-96%` | `0.6% - 9.4%` | **`0.0`** | Continuous animated 2D vector canvas (virtual camera pan/zoom, live-drawing orbits, flat cross-sections, zooming timelines, word-synced bare values). |
| **Hybrid Scale & Aerospace** | **`2-3` hard cuts** | `15-18s` vector + `6-8s` 3D | `51-82%` | `3.0% - 6.5%` | `0.0-1.0` | Live-rescaling `0M-22M -> 0M-50M` 2D ruler camera choreography + unbroken 3D shot + clean vector physics. |

---

## 3. The 5 Most Important Style Traits
1. **Unmistakable Clean 2D Vector Restraint:** `63-96%` calm open canvas, razor-thin `1-2px` vector strokes, bare floating typography (`0` dark HUD boxes, `0` alert pills, `0` telemetry sidebars).
2. **Continuous Motion Inside Long Takes (Never Rapid Hard-Cut Spam):** Hold ONE visual world/diagram for `10-19s` while the virtual camera zooms/pans and vector elements animate on the exact spoken word (`words.json`).
3. **Single-Topic Focus:** Stay on ONE coherent physical mechanism per `30-90s` beat so viewers absorb complex science effortlessly.
4. **Cinematic Cycles 3D Lighting (`V20b` Standard):** Pure `RGB(0,0,0)` vacuum black, single physical solar angle across planets and moons, JunoCam cool teal-slate shadows (`Hue ~0.488`) against unclipped terracotta cores, whisper cyan sunlit Rayleigh rim, real NASA 8K-14K albedo + 16-bit DEMs + official `.glb` hardware.
5. **Invisible Seamless Soundscape:** ONE continuous warm ambient documentary bed crossing chapter cuts (`bed_mid_to_sub_db >= -18 dB`), subtle peak-aligned SFX, and deliberate `0.5-2.0s` silence drops before twists or real NASA audio.

---

## 4. Verified Pixel Hex Swatches & `Dizzy Cosmos` Brand Skin (`tokens.ts`)
- **`Dizzy Cosmos` Custom 4-World Brand Skin (Default for Original Episodes `DC-01+` & Showcase):**
  - Space Void `#03050A`, Cosmic Indigo Blueprint `#06132B` (grid `rgba(88, 166, 255, 0.36)`), Deep Electric Ultramarine Scale Stage `#1E38E8` / `#12229E`, Solar Amber Gold `#FFB800`, Cerenkov Cyan `#18E0FF`, Supernova Crimson `#FF2A54`, Warm Museum Parchment `#EAE4D7`, Ink `#181512`, Pure White `#FFFFFF`.
- **1:1 `@TheSpaceRaceYT` Reference Calibration Mode (`spacerace_benchmark`):**
  - Space Void `#04060A`, Deep Blueprint Navy `#04162E`, Physics Purple `#722AF6` / `#4E2ABA`, Signal Yellow `#EFEA1C`, Crimson `#F51946`, Vintage Archival Paper `#E6E2D8`, Pure White `#FFFFFF`.
- **Typography:** Crisp bold condensed display (`Oswald` / `Barlow Condensed`) or clean humanist sans (`Space Grotesk`), `>= 36px` key labels, `>= 96px` safe margin, verified legible at `360px` phone width.

---

## 5. The 5 Hard Forbidden Elements
1. **Zero SaaS HUD Boxes & Sloppy Widgets:** No rounded rectangles around labels, no alert badges (`SIGNAL DETECTED` / `ANOMALY`), no sidebar progress bars, no fake radar reticles, no bordered credit cards.
2. **Zero Static 4-Second PowerPoint 2D Slides:** Never drop a static chart with mild scale drift where a real `12-18s` animated vector choreography belongs.
3. **Zero Rapid Footage Stuffing (`> competitor_cuts + 2`):** Never jam 5-7 random NASA stills or unrelated 3D shots into 30 seconds.
4. **Zero Recycled Legacy Wireframes or Fake Quotes:** Never import `dizzy_cosmos_3d` / Carter wireframes and never fabricate synthetic journal quotes.
5. **Zero Em-Dashes (`\u2014`), En-Dashes (`\u2013`), Watermarks, Frozen Tails, or Color-Range Flashes.**
