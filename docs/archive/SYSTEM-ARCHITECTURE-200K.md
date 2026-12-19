> **ARCHIVED 2026-12-19. History only, do not follow.** The current operating manual is `YOUTUBE_OS.md` at the repo root (its decisions log lists what replaced the rules and numbers in this file).

# $200,000/Month Pure-AdSense YouTube Media System Architecture

> **Superseded in part by v6 (2026-12-16).** For style recreation, checking and approval, `skills/recreate-animation-style/` and each channel's `STYLE_SHEET.md` win over this file. No model score or script is a pass gate; the owner approves match tests, the pilot and every episode by watching ours and the reference back to back with sound. Business, niche and topic methods here still apply where they don't conflict.

> **LAW #0 — CONTINUOUS DUAL-STREAM LEARNING (ZERO INVENTED FORMULAS)**
> Every Conversion Sub-System (`#1` through `#5`) is an **empty, data-driven engine**, never a hardcoded guru or B2B recipe. From Video #1 to Video #500, every niche branch (`niche/<slug>`) learns from **two parallel live streams every single week** inside `niches/<slug>/dna.json`:
> - **Stream A — Live External Market Stream (`Exploration` via NexLev):** Fresh `3x+` competitor outliers, winning `get_video_ab_tests` thumbnail swaps, verbatim outlier transcripts & `fps=2` visual frame audits, `<90d` newcomer velocity, and peer monetization/RPM shifts.
> - **Stream B — Live Own-Channel Studio Stream (`Exploitation` via YouTube Studio):** Our actual Browse CTR, `0:00–0:30` hook curve, full retention cliffs, `Watch Minutes per Impression`, Returning Viewers %, actual AdSense RPM, Tier-1 Geo %, and Smart-TV vs. Mobile device split.

---

## 1. Macro Equation & Honest $200,000/Month Pure-AdSense Math

- **Business Model:** **100% Pure YouTube AdSense** (`0%` sponsor dependency, `0%` B2B funnels, `0%` podcast/Shorts distractions).
- **Macro Equation:**
  `Viewer (Latent Browse Curiosity) + Stimuli Chain (5-Station Code Factory) = Watch Minutes × AdSense RPM = Net Cash $$$ (+ Telemetry)`
- **Portfolio Math to `$200,000/Month` (`$2.4M/Year`):**
  `Monthly AdSense = Active Monetized Channels × Monthly Long-Form Views/Channel × Real RPM / 1,000`
  - **Live Market Proof (`2026-12-11` NexLev Audit):**
    - `431` young (`< 12 months old`) monetized English long-form faceless channels currently clear **`>= $15,000/month`** est. AdSense (`Nebula Prophecy` `248K` subs est. `$69,334/mo`, `Mr Space Explainer` `27.9K` subs est. `$31,132/mo` @ `~$13.07` RPM, `NULL HOUR` `67.1K` subs est. `$30,094/mo`, `Moxie` `49.2K` subs est. `$26,206/mo`).
    - Established animated/visual faceless peers clear **`$29K–$585K/mo`** (`StoryBox Animated` `$38,269/mo`, `PolyFilms` `$28,977/mo`, `Baseplate` `$585,221/mo`).
  - **Target Portfolio Shape & Honest Venture Attrition Math (`35–40%` Graduation Rate):**
    - Real venture truth: **not every validated channel hits `$30K/mo`**. Expect ~`35–40%` of launched channels to graduate into `$25K–$45K/mo` winners, ~`25%` to plateau at `$5K–$12K/mo` base-hits, and ~`35–40%` to get killed at the Video #12–#15 Keep/Drop Gate.
    - Therefore, reaching **`$200,000/Month` (`6–8` live `$25K–$35K/mo` winners)** requires launching **`16–20` validated niches in waves of `3–4` channels per quarter**, ruthlessly cutting losers at Video #12, and compounding the `6–8` winners (where **Dynamic High-RPM Back-Catalog End-Screen Chains** drive `50%+` of monthly AdSense once a winner passes `40+` evergreen videos).

---

## 1.5 Six Hard Engineering Guardrails Required So the System Doesn't Stall at `$40K/Mo`

1. **Venture Attrition Funnel (`16–20` Launches → `6–8` Winners):** Never assume `6` launches = `6` `$30K/mo` hits. Launch in quarterly waves of `3–4` channels and kill flat channels at Video #12–#15.
2. **Declarative `timeline.json` Scene Compiler (Kills `.tsx` Coding & Token Bottleneck at `60 Videos/Mo`):** Never hand-code `2,500`-line bespoke `.tsx` files for every `22-min` video. `85–90%` of beats compile deterministically from `timeline.json` → `12–18` parameterized LEGO scenes; `.tsx` coding is restricted strictly to the `2–4` missing Gap Props per episode.
3. **`2-Minute` (`3,600`-Frame) Chunked GPU Rendering (Kills Chromium/WebGL VRAM Crashes on `25-Min` Videos):** Never render `40,000` Three.js frames in one monolithic browser pass. Render `3,600`-frame chunks and stitch losslessly via `ffmpeg -f concat -c copy` (`~55 min` local GPU per `22-min` episode = `2` full episodes/day on 1 GPU).
4. **3-Tier Voice Prosody (`25-Min` Retention Protection):** Tier 0 `$0` `edge-tts` for 35s Stress Tests; Tier 1 `~$2/ep` expressive `ElevenLabs` locked voice for `20–30m` uploads so flat prosody doesn't bleed minute-10 AVD; Tier 2 `$80–$120` human voice tested *only* in 30% Petri Dish on `$10K+/mo` whales or on policy alert.
5. **Dynamic Back-Catalog End-Screen Multiplier:** Route every upload's End-Screen & Pinned Comment to the channel's highest-`Watch-Min/Imp × Real RPM` evergreen video in that topic cluster so back-catalog drives `50%+` of monthly AdSense.
6. **Automated `verify_episode_gates.py` + CEO Exit Post-Video #5:** Programmatically verify all `40,000` frames (zero black/freeze >3s, 100% Whisper transcript parity vs. `01-SCRIPT`, zero text bounding-box collisions, `>250Hz` `+18dB` voice gap, `-14 LUFS`) *before* human review. Vincent approves **Gate 0 (Niche Birth)** + **Videos #1–#5** + **Weekly 15-min Portfolio P&L/Kill calls**; branch partners / Channel Operators run routine Gate 1/2 & uploads post-Polaris so CEO bandwidth never caps scale.

---

## 2. The 8 Pure-AdSense Sub-Systems (Cross-Checked Against Live Market Data)

### Layer A — The 5 Viewer-to-AdSense Conversion Sub-Systems
*(Linear throughput funnel — multiply any stage by `0` and revenue is `$0`.)*

| # | Sub-System | Input → Output | Continuous Dual-Stream Learning (`Stream A: Market` + `Stream B: Own Data`) | Live Market Cross-Check (`N=59` `100K–106M` Outliers + `431` `<1yr` `$15K+/mo` Channels) | Polaris KPI |
|---|---|---|---|---|---|
| **1** | **Broad-TAM Niche & Topic Demand** | Latent Curiosity → Qualified Browse Impressions | **Market:** `10f10` validation + `$25K+/mo` peer ceiling + weekly `3x+` outliers, adjacent Sweat Steals, & top comments. **Own:** Double-Down `3–5` sequels immediately whenever any own topic breaks `>= 2x–3x` channel median. | `59/59` (`100%`) mega-outliers use Broad-TAM Home-Feed curiosity (Myth-Break, Superlative Stakes, Concrete Curiosity Gap, Hidden Mechanism, Complete-Map). `0/59` (`0.0%`) use B2B `"How-To / Self-Help"`. | 72h/7d Browse Impression velocity + Tier-1 Geo `>= 50%` |
| **2** | **Pure-YouTube Click Packaging ("The Shell")** | Impressions → Clicks | **Market:** Top-50 outlier swipe bank + weekly `get_video_ab_tests` (steal competitors' winning A/B thumbs). **Own:** Native YouTube 3-Thumb Test & Compare (`>= 5K` imps) locks winning visual ancestor. | Avg outlier title = `43.3` chars (`72.9% <= 49c`; front-load hook `<45c`); numbers appear in only `28.8%` (optional). Thumb = **1 Visual Anomaly (`0–3` words, never repeats title)** readable in `0.5s` at `320×180`. | **Browse CTR `>= 6–8%`** at `>= 5K` impressions |
| **3** | **30-Second Hook Engine** | Clicks → Retained Viewer (`0:30`) | **Market:** Dissect `0:00–0:45` verbatim transcripts + `fps=2` frames of top `5–10` niche outliers (never invent generic hook scripts). **Own:** `get_my_audience_retention` `0:00–0:30` curve across `n >= 4` videos promotes highest-hold hook DNA (`70%`) and tests 1-variable mutations (`30%`). | `0%` of faceless mega-outliers use channel/self-intros. `Carter` (`1.22M`) uses Everyday Prop → Myth-Break → 3-Question Stack; `Mr Space` (`1.30M`) drops at `0:00` into `"16. Hooke's Law"`. | **30s Retention `>= 70–75%`** |
| **4** | **Deep Watch & Binge Session Engine** | Retained Viewer → Total Watch Minutes & Binge | **Market:** Measure exact empirical runtime band, WPM, re-hook spacing, `100%-zoom` visual craft, & audio mix of niche's top `10–20` outliers. **Own:** Full Studio retention curves + Returning Viewers % dictate runtime/pacing mutations. | `53/59` (`89.8%`) outliers are `>= 15m` (avg `27.9m`: `Carter` `21.7m`, `Mr Space` `30.7m`, `Fern` `28.7m`, `Neo` `18.8m`) because Browse optimizes **total minutes watched** and `20–30m` doubles mid-roll ad density. | **Video Polaris = `Watch Minutes / Impression` (`CTR × AVD_min`)** + Returning Viewers % |
| **5** | **Pure-AdSense Yield & Multi-Entity Armor** | Watch Minutes → Protected Net Cash (`$200K/mo`) | **Market:** Monthly `check_channel_monetization` + `editingVoice:["ai"]` peer check + `<90d` clone density (`minScore >= 0.73`). **Own:** `get_my_revenue_report` (real RPM by pillar/length), `get_my_geography_report`, & `get_my_device_report` (TV vs. Mobile share). | `9+` AI-voice physics peers are verified monetized live (`Mr Space` est. `$13.07` RPM / `$31.1K/mo`), proving `$0` AI voice prints when paired with `5/5` original code visuals, `0` spam Shorts, Mute/Title-Swap diversity, and **max 2 channels per isolated AdSense entity**. | **Channel Polaris = Net Monthly AdSense (`Views × RPM`)**, `0` strikes |

---

### Layer B — The 3 Engine Sub-Systems

6. **Sub-System 6 — 5-Station Quality-Gated Production Factory (`Idea → Approved Upload`)**
   - **Market-Proven Cadence:** YouTube punishes weak low-CTR/low-AVD uploads, NOT skipped days (`Fern` `5.1M` avg posts `2–3x/mo`; `Carter` posts `1–2x/wk`). Target **`4–6` elite long-form videos/month/channel** with a **2-video safety buffer**.
   - **5 Specialist Agent Stations:**
     1. **Station 1 — Dual-Stream Radar & Doctor** (`skill-niche-validator` + `skill-topic-hunter` + `skill-channel-doctor`)
     2. **Station 2 — Fact Researcher** (`skill-researcher` → `00-RESEARCH-PACK.md`, zero hallucinated numbers)
     3. **Station 3 — Lead Scriptwriter** (`/swarm` `Claude Opus 5.5 High` + `skill-script-humanizer` reading `dna.json` → `script_human_audit.py` PASS)
     4. **Station 4 — Vault Forger & GPU Renderer** (`lam-video-<slug>`: Asset Gap Diff → 5-Axis Asset Audit → `1080p 30fps` + `>250Hz / -14 LUFS` mix + 3 Concept Thumbs; `0` idle Colab CU)
     5. **Station 5 — Context-Stripped Blind QA** (`research` subagents + `skill-brand-armor`: `Craft >= 4.0`, `Originality == 5/5`, `320×180` phone check, Mute/Title-Swap check)

7. **Sub-System 7 — 3-Clock Darwinian Evolution Loop (`Telemetry → 1-Variable Ceteris Paribus Upgrade`)**
   - **Fast Clock (`48h–72h` per video — Shell Only):** Evaluate Native 3-Thumb A/B at `>= 2K–5K` impressions. Swap Title/Thumb in place *only* if Browse CTR `< 4–5%` (never delete/re-upload).
   - **Weekly Clock (Every Sunday — Parallel Dual-Stream Sync):** Run Stream A (NexLev `3x+` outliers, `get_video_ab_tests`, clone/monetization radar) + Stream B (T+7d Studio retention cliff log into `experiments.json`). *Never mutate channel SOP off `n = 1` video.*
   - **Slow Clock (Every `4–5` Videos / Monthly — Channel `Ceteris Paribus` Mutation):** Across `n >= 4` uploads (28d latency respected), compute the 5-stage sub-conversion funnel → isolate **THE ONE tightest bottleneck** → mutate **ONE needle-mover variable** (`Slight / Moderate / Complete`) in `dna.json` / channel Skill while holding all other variables constant → maintain **70% Proven Genotype Reproduction / 30% Petri Dish** → **auto-backtrack** to `V(x-1)` if Polaris regresses.

8. **Sub-System 8 — Fractal Portfolio Scaling, Conjugation & 24/7 `YT-Bots` Graduation (`1 → 8 Channels = $200K/mo`)**
   - **Cross-Niche Bacterial Conjugation (`genome/winning_genes.json` on `main`):** Any gene proven over `n >= 4` uploads / `>= 5K` impressions on any branch (yours or friends' branches) is PR'd into `main/genome/` and spliced across active channels.
   - **10–15 Video Keep/Fix/Drop Gate:** Kill flat niches fast; double down on breakouts.
   - **Bot Automation & Human Delegation Gate:**
     - **Phase 0–1 (Channels #1–#2):** Run Stations 1–5 via **Antigravity Subagents + `/swarm` + `/schedule`**.
     - **Phase 2 (`$50K → $200K/mo`, Channels #3–#8):** Once Channels #1–#2 prove Polaris fitness across `10–15` videos + unlock YPP, deploy dedicated 24/7 **`YT-Bots`** on an isolated YouTube VPS + assign human channel operators onto frozen, proven SOPs.


---

## Addendum V2.2 (2026-12-11) — 4-Track Animation R&D Router & Complete 10-Subsystem Market Validation

Validated against live NexLev `<1-year-old` monetized English long-form winners (`>=$10K/mo` est.), Imperium Guru PDFs (`02-12`, B2B traps stripped), and Top 1% channels:

### The 4 Validated Faceless Visual Tracks (Always Run a Time-Boxed R&D Sprint Before Video #1)
1. **Track 1 (2D Motion Graphics & Pure-Code Diagrams):** `Carter Studios`, `Mr Space Explainer` (`$29K/mo` est.), `Boring Apocalypse` (`$25K/mo` est.) -> Remotion + Canvas 2D + Three.js (`1-2 days` R&D).
2. **Track 2 (2.5D Illustrated Stills & Depth-Parallax Documentary — `26/35` = `74%` of tagged `<1-yr` `$10K+/mo` winners!):** `Soren Speaks` (`$60K/mo` est.), `The Cosmographer` (`$38K/mo` est.), `Deep Made Simple` (`$19K/mo` est.) -> `0`-credit Nano Banana 3 + `still-to-film` depth parallax + `Veo 3.1 Lite` hero hooks (`1 day` R&D).
3. **Track 3 (2D Character Storytelling):** `Apefully` (`$18K/mo` est.), `Owens Bible` (`$14K/mo` est.), `Murph` (`$11K/mo` est.) -> `0`-credit Nano Banana 3 T00 sheets + Remotion 2D/2.5D rooms (`1-2 days` R&D).
4. **Track 4 (Full 3D Animation — Highest `$100K-$541K/mo` Moat):** `Baseplate` (`$541K/mo` est.), `Sleep On Astrophysics` (`$16K/mo` est.), `Fern` -> Blender 5.2 Python + Three.js (`2-4 days` R&D).

### Complete 10-Subsystem Unabbreviated Map (Phase 1 Setup -> Phase 2 Weekly Factory -> Phase 3 Scale)
1. **Niche Validator** (`skill-niche-validator`)
2. **Visual Style, Sound & 4-Track Animation R&D Sprint** (`recreate-animation-style` + `extract_negative_style_budget.py`)
3. **Script & Hook Reverse-Engineer** (`NICHE_WINNERS_STUDY.md` + `skill-script-humanizer`)
4. **Topic & Outlier Hunter** (`skill-topic-hunter`)
5. **Deep Fact Researcher + Human Scriptwriter** (`skill-researcher` + Claude Opus Swarm + `script_human_audit.py`)
6. **Click Packaging (Title + 3 Volumetric Thumbnails + Test & Compare)**
7. **Voice, Audio & Reusable Scene/Asset Vault** (`lam-video-<slug>` + `layoutGuards.ts` + `universal_anti_slop_audit.py`)
8. **4-Gate Market-Relative Quality Filter** (`Gate A` 9-Card Feed, `Gate B` Blind Script, `Gate C` 6-Axis `0:00-0:30` Ring 1 vs 1M+ winners, `Gate D` Full Episode Hold)
9. **Pure-AdSense Distribution & Brand Armor** (`skill-brand-armor` + End-Screen Highest-RPM Binge Chain + Hour-1 Pinned Curiosity Comment + Max 2 channels per verified entity; `0` B2B/podcast/spam Shorts)
10. **Continuous Dual-Stream Channel Doctor** (`skill-channel-doctor` + `dna.json` + `experiments.json`, `70/30` 1-variable weekly evolution, Video 10-15 Keep/Scale/Kill across `16-20` launches -> `6-8` winners = `$200K/mo`)
