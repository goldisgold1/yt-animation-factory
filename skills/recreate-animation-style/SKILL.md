---
name: recreate-animation-style
description: >-
  Clean, channel-agnostic universal foundation skill for reverse-engineering any YouTube animation or documentary channel style from real market videos and turning it into 100% original videos or permanent channel production skills. Built strictly on the 26-page Flodit Ultra Guide sequential discipline (Step 1 Full-Channel Study -> Step 2 4-Pass Measurement & Single Style Sheet -> Step 3 Per-Layer Tech & Empty Scene -> Step 4A 1 Hardest Still -> Step 4B 1 Isolated Motion Test -> Step 5 Single-Topic 1:1 Side-by-Side Approval Stop -> Steps 6-12 Production, Mastering & Holistic Blind QA). Zero earlier-channel hardcoding, zero rule contradictions.
---

# Universal Channel & Animation Style Recreator (`recreate-animation-style` v4.0 - Clean Foundations)

> ### **5 PERMANENT ANTI-DEVIATION FOUNDATION LAWS (NEVER VIOLATE!)**
>
> **LAW #1 - ZERO CROSS-CHANNEL RULE LEAKAGE (MEASURE EVERYTHING FRESH):**
> Never import cut speeds, WPM, color palettes, fonts, or visual mediums from an earlier channel into a new target style. Measure EVERY parameter fresh from the active benchmark in Step 2 (`extract_negative_style_budget.py`, `ffmpeg` cut count, exact shot lengths, medium % split, exact pixel Hex swatches, and audio telemetry). Always separate **Hard Cuts** (measured directly from the target, e.g. `0-2` cuts per 30s in long-take documentaries) from **Internal Motion inside a held shot** (smooth camera zoom, live-rescaling axes, drawing paths, word-synced highlights). Never force fast cuts onto a calm documentary.
>
> **LAW #2 - PER-LAYER FOUNDATION GATE (`1 Still -> 1 Motion Test -> User Approval`):**
> Every distinct visual medium in a channel (for example: Layer 1 = 3D Cinema, Layer 2 = 2D Vector Explainers, Layer 3 = Mixed Editing & Pacing) MUST independently pass:
> 1. **Step 4A (1 Single 1080p Still 1:1 Side-by-Side):** Match shapes, depth, light, exact Hex colors, line weights, typography, and empty space in Color, B&W, and 100% zoom.
> 2. **Step 4B (1 Single Unbroken 5-18s Motion Test 1:1 Side-by-Side):** Match exact camera velocity, easing, internal graphic animation, and hold length with zero random cuts.
> 3. **Step 5 (Explicit User Approval Stop):** Stop and show the user the 1:1 side-by-side for that layer. Do NOT batch-build 10 templates or assemble mixed multi-layer 30s reels until every required layer has individually passed Step 4A, Step 4B, and User Approval!
>
> **LAW #3 - SINGLE SOURCE OF TRUTH WIPE ON BENCHMARK PIVOT (ZERO RECYCLING):**
> Whenever targeting a new benchmark channel or pivoting a channel's style:
> 1. Start 100% clean in a brand-new folder (`src/<target_style_slug>/`) with **ZERO imports** from any prior style.
> 2. **Immediately wipe or archive all stale previous-benchmark files** (`STYLE_SHEET.md`, `studio-bible.json`, `channel-os.json`, `STYLE_STUDIO.html`, dead legacy `src/` folders, and obsolete proof artifacts) BEFORE writing new code so old specs can never silently hijack later sessions.
> 3. Keep ONE live `STYLE_SHEET.md` per channel as the single source of truth.
>
> **LAW #4 - HOLISTIC ANTI-GOODHART STEP 5 BLIND JUDGING (TRUE 50/50 UNBIASED PROTOCOL):**
> Never grade a blind test only on the last bug fix (e.g., "zero boxes" or "zero flashes"), and never leak identity via fixed Left/Right placement, one-sided audio, or one-sided 360px sheets. ALWAYS run `python tools/run_unbiased_blind_prep.py --ours <ours.mp4> --comp <comp.mp4> --out-dir <dir>` FIRST (~2s deterministic stream/cut/flash/budget/LUFS gate + true 50/50 coin-flip randomization into `LEFT: STUDIO 1` vs `RIGHT: STUDIO 2` with muted visual SBS and symmetric 360px phone sheets for BOTH studios, storing the mapping privately in `blind_key_DO_NOT_READ.json`). Then spawn ONE fast blind judge (`Model: "flash"`, max 250-word scorecard, `<= 60s`) with a neutral symmetric prompt: *"Studio 1 (Left) and Studio 2 (Right) are two muted space documentary clips. Do they feel like the same production tier? Rank Studio 1 vs Studio 2 out of 10 on Lighting/Craft, Pacing/Motion, Cleanliness, and 360px Legibility, and list at most 2 concrete visual differences."* Enforce Law #2 strict layer scope (never pad a 2D test with unrelated placeholder 3D clips) and a **Hard 2-Strike Cap** (at most 1 targeted polish pass before uploading to Google Drive for CEO review).
> Enforce 4 Hard Auto-FAIL Traps measured directly against the benchmark beside it:
> 1. **Unprompted Widget / SaaS-Box Auto-FAIL (`<= 5.5/10`):** Any rounded dark HUD rectangle, telemetry card, alert pill, sidebar progress bar, fake reticle, or bordered credit box that does not exist in the competitor's frames (`long_h_lines` violation).
> 2. **Medium Mismatch Auto-FAIL (`<= 5.5/10`):** Putting 2D charts/text into a pure 3D/cinema zone, or stuffing static archival photos into a pure 2D vector explainer zone.
> 3. **Cut-Count & Random-Footage-Stuffing Auto-FAIL (`<= 6.5/10`):** Exceeding `competitor_cuts + 2` in 30s, OR cramming disconnected short clips where the competitor holds continuous `10-20s` animated 2D vector or 3D camera choreography.
> 4. **Technical Seam Auto-FAIL (`<= 6.5/10`):** Any slanted crop corner, frozen tail frame (`> 0.3s`), pre-cut brightness/color-range flash (always normalize via BT.709 `tv` filtergraph concat and `-framerate 24` before `-loop 1`), or clipped/unreadable `<32px` mobile text.
>
> **LAW #5 - SINGLE-TOPIC MATCH TESTS ONLY:**
> Every 15-30s Match Test MUST explain **ONE single coherent topic** matching the competitor's exact cut count and shot lengths. Never cram 5-6 unrelated sub-topics or try to showcase 10 assets inside one 30-second test.

Communicate with the user in plain, everyday language without technical jargon. Always provide clickable `file:///` links. Never use em-dashes or en-dashes anywhere.

Read [FLODIT-ULTRA-MERGED-MANUAL.md](./references/FLODIT-ULTRA-MERGED-MANUAL.md) for the full 12-step Flodit execution guide, tech-identification matrix, exact FFmpeg/GPU commands, audio clarity math, and 9 blind sub-agent checker prompts.

---

## Mandatory 12-Step Execution Order (Never Skip a Gate)

1. **Step 1 - Full-Channel Multi-Video Study (`>= 10` Videos Channel Floor; `20+` Full Videos Target):**
   - Only model proven channels with **`>= 10` published long-form videos**. Pull `100%` of the catalog (`yt-dlp --flat-playlist`).
   - Watch **all videos if `10-19` total, or `20+` full-runtime videos (`0:00` to final second: Top 10 Outliers + Latest 10 Uploads)** in sequential 3-minute chapters (`480p` + audio) until `0` new visual/motion/audio variables appear for `3` consecutive videos. Delete temporary video downloads immediately after saving structured JSON + native `1080p/4K` stills.
   - Audit `2-3` winning peer channels so there is zero single-creator blindspot.
   - Measure the channel's exact **Medium Ratio** (e.g., `40%` 3D / `40%` 2D Vector / `20%` Archival) and save `NICHE_WINNERS_STUDY.md`.

2. **Step 2 - 4-Pass Quantitative Measurement & Single `STYLE_SHEET.md` Lock:**
   - Perform 4 separate passes on real reference videos (never merge passes or eyeball from thumbnails):
     1. **Pass 1 (Viewer Feel & Story Flow):** What holds attention? How long does each single topic/world stay on screen?
     2. **Pass 2 (Native 1080p/4K 100%-Zoom Stills & Exact Pixel Hex):** Sample exact RGB/Hex swatches, stroke thickness (`px`), font weights, margins, and lighting/shadow contrast (Color + B&W).
     3. **Pass 3 (Frame-by-Frame Motion, Camera & Hard-Cut Count):** Run `ffmpeg` scene-cut detection + manual frame audit to lock exact **hard cuts per 30s**, **average shot hold (`s`)**, **camera curves**, and **internal graphic choreography** (separate from hard cuts!).
     4. **Pass 4 (Audio Spectrum, WPM, SFX & Silence Drops):** Measure `ebur128` LUFS/LRA, spoken WPM, continuous music bed warmth, SFX alignment, and deliberate silence drops.
   - **Mandatory Quantitative Restraint Check:** Run `python skills/recreate-animation-style/tools/extract_negative_style_budget.py <comp1.mp4> [comp2.mp4] --thumbs <thumbs_dir>` BEFORE writing any scene code. Lock measured caps for `dominant_bg_pct`, `edge_density_pct`, `long_h_lines`, `vivid_pct`, and `p95_luma`.
   - **Lock ONE Single Source of Truth:** Write all measured numbers, exact Hex swatches, medium split, per-layer cut budgets, 5 Most Important Style Traits, and 5 Hard Forbidden Elements into `niches/<slug>/STYLE_SHEET.md`. Wipe all stale prior-benchmark files immediately (Law #3).

3. **Step 3 - Match Build Technology Per Layer & Build Empty Space First:**
   - Identify how each layer was genuinely made (True Blender Cycles 3D + official `.glb`/DEMs vs Clean 2D Vector Motion Graphics vs 2.5D/3D Rooms vs Real Public-Domain Archival). Never fake a 3D raytraced layer with flat 2D shaders, and never freehand geography/anatomy when real GeoJSON/NASA/Smithsonian/CC0 assets exist.
   - **4-Tier 3D Asset Hierarchy:** (1) Public Domain / CC0 (`NASA-3D-Resources`, `Smithsonian 3D`, `Poly Haven`, `AmbientCG`, `Quaternius/Kenney`) -> (2) Higgsfield 3D MCP -> (3) Blender `bpy` assembly/lighting/AgX -> (4) Pre-render `blender-asset-qa`.
   - **2-Strike Escalation Rule:** 2 strikes without matching benchmark parity (`gap <= 0.3`, target `>= 8.5-9.0/10`) FORBIDS shipping `6-7/10` output and REQUIRES immediate asset/method escalation (official `.glb`, 3D cutouts, real GeoJSON, or Colab Blender Cycles GPU with immediate `runtime.unassign()`) instead of Strike 3 minor tweaks.
   - For 3D sets/environments, build and verify the empty scene (`3-4` camera views, grounded props, physical light source) before adding subjects.

4. **Step 4 - Per-Layer Still Gate (`4A`) & Isolated Motion Gate (`4B`) (REPEAT FOR EVERY LAYER!):**
   - Pick **3 reference test frames** per layer (main look, hardest frame, hero subject/graphic).
   - **Step 4A (1 Single Hardest Still First):** Match in strict order: *Shapes & Depth -> Light -> Main Colors -> Surfaces & Edges -> Small Details -> Finishing Effects*. Compare 1:1 side-by-side against the competitor's exact frame in **Color, B&W, 100% Native Zoom, and 360px Phone Width**. Fix until `>= 9.0/10` (`<= 0.3` gap).
   - **Step 4B (1 Single Unbroken Motion Test):** Animate THAT ONE scene (`3-5s` minimum for fast styles; `12-18s` unbroken for long-take 2D vector / 3D choreography) matching exact camera speed, easing (`power3.out` enter, `power2.inOut` move, zero bounce/squash on text), internal beat timing, and continuous micro-life. Compare 1:1 side-by-side natively as `.mp4`!
   - **Mandatory Runtime Layout & Anti-Slop Checks:** Run `universal_anti_slop_audit.py` (`0` em/en-dashes, `0` mid-word `text.slice`, `0` unprompted watermarks, `0` unprompted ALL-CAPS dashboard headers) and enforce `assertSceneClearance(..., 28, 24)` at render time for 2D vector scenes.

5. **Step 5 - Single-Topic 1:1 Side-by-Side Match Test & MANDATORY USER APPROVAL STOP:**
   - First get explicit user approval on **each individual layer** (e.g., Layer 1 3D Approved -> Layer 2 2D Vector Approved).
   - Only AFTER every visual layer is approved individually, assemble **ONE calm, single-topic 15-30s Match Test** combining the layers at the competitor's exact measured cut count and medium ratio.
   - Put it 1:1 side-by-side through `run_unbiased_blind_prep.py` (50/50 randomized `LEFT: STUDIO 1` vs `RIGHT: STUDIO 2`, muted visual SBS, symmetric 360px sheets for BOTH studios, native FPS, BT.709 `tv` range) against a matching single-topic clip from the competitor, run ONE neutral symmetric `Model: "flash"` blind judge (`<= 60s`, Hard 2-Strike Cap: at most 1 polish pass), and **STOP for explicit user approval**. Never publish Match Test footage and never start Episode 1 until the user says YES.

6. **Step 6 - Lock Shared Config & Living Channel OS (`1080p` Verified Assets Only):**
   - Lock all approved palette, lighting, typography, camera, and motion settings into one shared token file (`tokens.ts` / `STYLE_SHEET.md`) and package into `/kich-ban-<channel>` + `/lam-video-<channel>`.
   - Build assets Just-In-Time for real episodes (only real `1080p` verified renders enter the vault; zero placeholder doodles).

7. **Step 7 - Backwards Packaging-First Original Script & Shot Plan (`Originality == 5/5`, Lean Certified Episode Mode):**
   - **Batch Topic Queue (`$0` spent):** Pull the next ranked topic from `niches/<slug>/TOPIC_QUEUE.md` (run the full 4-source NexLev hunt once every 5-8 videos, plus a 2-minute `<7d` outlier delta check per episode). Lock Gate A (`1 Title + 3 Thumbnails` checked at `320x180` inside the 9-card dark-mode Home Feed) BEFORE drafting the full script (Human Checkpoint 1).
   - **Primary Fact-Mining + 4-Unit Story Spine:** Benchmark `5-8` real `3M-7M` openings -> write 3 hooks + 4-Unit Story Spine (`0:00-0:30` Hook, `0:30-2:00` First Domino with zero double-intro reset, `4-6` Modular Chapters mapped upfront to reusable assets, and `Last 45s` Payoff/Binge-Bridge).
   - **Direct Scriptwriting & Deterministic Audit:** Draft and run the ruthless editorial cuts (`10-15%` fat cut, zero `0:31` reset, reverse-hook check) in one tight flow without spinning up `/swarm` for 1 writer or running double LLM prose blind judges (reserve `/swarm` strictly for parallel 3-4 worker builds). Pass deterministic `script_human_audit.py == PASS` (`2s`, `0` em/en-dashes, `0` AI cliches).
   - Map every spoken line: `Line | Key Word | What We See | Internal Action | Camera | Sound` enforcing: named items appear on cue, cause before reaction, persistent state, zero duplicate words on screen, `>= 96px` margins, `>= 32-36px` mobile/Smart-TV text floor.

8. **Step 8 - Radio Cut Lock & Deterministic Word Clock:**
   - Generate consistent voiceover in one pass, trim unnatural dead air while keeping deliberate `0.8-1.5s` silence drops, audit eyes-closed as a standalone podcast, and extract `words.json`. Drive 100% of animation deterministically from video `frame` (zero `Date.now()` or unseeded `Math.random()`).

9. **Step 9 - Reuse-First 3D Vault, Internal `0:00-0:30` Mini-Pilot & GPU-Verified Modular Rendering:**
   - **Reuse-First 3D Rule:** Map episodes first to the channel's certified 3D library + 2D vector engine + real public-domain archival (`0 min` Colab). Only boot Colab Pro+ **`A100`** (auto-switched via `cua-driver` + Picture-First still + immediate `runtime.unassign()`) when the thumbnail/hook truly demands `1` brand-new hero 3D object not in the vault.
   - Render and finish **`0:00-0:30` end-to-end FIRST** as a fast 3-minute *internal* sanity check before batch-rendering remaining modular chapters (NOT a human waiting stop).
   - Run **only ONE heavy render at a time** (`--gl=angle --hardware-acceleration=if-possible`, confirm NOT `"SwiftShader"`, `-b:v 12M` on NVENC, uniform BT.709 `tv` `yuv420p` filtergraph concat).
   - **Colab CU Protection:** Immediately run `from google.colab import runtime; runtime.unassign()` after saving Colab outputs to Drive.

10. **Step 10 - Broadcast Sound Clarity (`>250 Hz`) & Single-Pass `192 kHz` Mastering:**
    - Align the **loudest peak** of each SFX with the visual action. Use ONE continuous, warm music bed across chapter boundaries (`bed_mid_to_sub_db >= -18 dB` so it translates on phone/TV speakers).
    - Verify via `highpass=f=250,highpass=f=250,volumedetect`: non-voice audio must stay **`>= 18 dB` below voice per sentence** AND **`>= 14 dB` below voice per `0.05s` active speech slice**.
    - Master once fresh from `draft.mp4` (`aresample=192000,alimiter=limit=0.82:level=false,aresample=48000`, `-b:a 256k -ar 48000`) to **`-14.0 +/- 0.5 LUFS` / `<= -1.0 dBTP`**, re-verify `>250 Hz` clarity AFTER limiting, and hold `1.2-1.5s` clean tail fade after the final word.

11. **Step 11 - Mode-Specific QA (`R&D Match Tests` vs `Post-Step-5 Certified Episodes`):**
    - **Pass 1 (SOP & Deterministic Python Broadcast Gate, ~2s):** Verify zero skipped gates, `06-LICENSE-MANIFEST.json` complete, `universal_anti_slop_audit.py == PASS`, `extract_negative_style_budget.py` within competitor bounds, `-14.0 +/- 0.5 LUFS`, `<= -1.0 dBTP`, `50ms` `>250 Hz` voice clarity (`>= +18 dB` sentence / `>= +14 dB` slice), `BT.709 tv` zero seam flashes, and `0` em/en-dashes.
    - **Pass 2 (Unskipped Cold Watch + 12-Spot `1080p` / `100%` Zoom / `360px` Phone Visual QA):** Watch `0:00` to final second with zero skipping; inspect 12-spot `1080p` frames + `100%` crops + `360px` phone check yourself first.
    - **Pass 3 (Mode Split):**
      - *R&D Mode (New Channel Engine, New Visual Layer, or Step 4B/5 Match Tests):* Keep the full **Unbiased 50/50 Fast Blind Judge (`<= 60s`)** via `run_unbiased_blind_prep.py` (`STUDIO 1` vs `STUDIO 2` + symmetric 360px sheets + ONE neutral `Model: "flash"` judge, Hard 2-Strike Cap) enforcing all 4 Auto-FAIL Traps and Law #4.
      - *Post-Step-5 Certified Episode Mode (Original Episodes `EP-01+`):* Skip competitor side-by-side `Studio 1 vs Studio 2` LLM video blind judging (original topics are not 1:1 timestamp copies). Pass 1 deterministic broadcast/anti-slop telemetry + Pass 2 Cold Watch & 12-Spot visual check serve as the final QA gate before Checkpoint 2 delivery to Google Drive.

12. **Step 12 - Final `ffprobe`, Housekeeping Cleanup & Honest Delivery:**
    - Verify `final.mp4` streams, resolution, exact FPS, `yuv420p` BT.709 `tv`, duration, non-blank start, clean ending, license log, and platform AI-disclosure compliance.
    - **Mandatory Study & Temp Cleanup:** Immediately delete raw downloaded study videos, temporary chapter splits, and abandoned render caches once lightweight JSON/stills/final masters are saved (never delete user-uploaded files). Report honestly what was checked vs what still needs a human headphone/phone listen.
