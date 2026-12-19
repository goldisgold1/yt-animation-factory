> **ARCHIVED 2026-12-19. History only, do not follow.** The current operating manual is `YOUTUBE_OS.md` at the repo root (its decisions log lists what replaced the rules and numbers in this file).

# The `$200,000/Month` Pure-AdSense YouTube Factory: Macro & Micro Playbook

> **Superseded in part by v6 (2026-12-16).** For style recreation, checking and approval, `skills/recreate-animation-style/` and each channel's `STYLE_SHEET.md` win over this file. No model score or script is a pass gate; the owner approves match tests, the pilot and every episode by watching ours and the reference back to back with sound. Business, niche and topic methods here still apply where they don't conflict.

> **Honest Status Check (2026-12-11):**
> - **7 of 10 subsystems** are built, verified against real `1M+` market videos, and locked into our skills today.
> - **3 remaining build pieces** (reusable 20-minute scene builder, full-episode auto-checker, and live YouTube Studio OAuth hookup) are scheduled as active milestones to forge live while shipping `DC-01`.
> - **Goal:** 100% Pure YouTube AdSense (`$0` sponsor dependency, `$0` B2B funnels, `$0` spam Shorts).

---

## 1. The `$200,000/Month` Math (Portfolio Pure-AdSense Model)

- **Portfolio Target:** **`6` to `8` winning channels** earning **`$25,000` to `$35,000/month`** each.
- **Per Winning Channel Math:** At **`~$10` to `$13` real Western RPM** (adult US/UK/CA/AU audience watching `20-30 minute` videos with mid-roll ads), one channel needs **`2.3M` to `3.0M` monthly long-form views** (`8` to `12` videos/month plus evergreen back-catalog binge views).
- **Venture Attrition Funnel:** Launch **`16` to `20` validated channels** over 12 to 18 months through this exact same factory, **kill the ~60% that stay flat by Video 15**, and scale the **`6` to `8` winners**.
- **Live Market Proof (NexLev Dec 2026):** `172` `<1-year-old` monetized English faceless long-form channels already earn `$20K` to `$541K/month` est. across our 4 visual tracks (`Baseplate` `$541K/mo`, `Red File` `$95K/mo`, `Soren Speaks` `$60K/mo`, `Calm Space` `$58K/mo`, `Lost American Memories` `$43K/mo`, `The Cosmographer` `$38K/mo`, `Mr Space Explainer` `$29K-$31K/mo`).

---

## 2. Visual Map of the 10-Subsystem Machine

```mermaid
flowchart TD
    subgraph P1["PHASE 1: ONE-TIME CHANNEL SETUP (3-5 Days Per New Niche)"]
        S1["1. Niche Validator\n(Monetized newcomers, Western RPM, 0 copyright)"]
        S2["2. Visual Style & 4-Track R&D Sprint\n(Pick Track 1-4 + Negative Space + Match Test)"]
        S3["3. Script & Hook Reverse-Engineer\n(Dissect 6+ real 1M+ transcripts & WPM)"]
        S1 --> S2 --> S3
    end

    subgraph P2["PHASE 2: WEEKLY VIDEO FACTORY (Every Episode)"]
        S4["4. Topic & Outlier Hunter\n(4-source demand, never guess)"]
        S5["5. Fact Researcher + Human Scriptwriter\n(Verified facts + Claude Opus + 0 AI tells)"]
        S6["6. Click Packaging\n(Title + 3 Volumetric Thumbnails)"]
        S7["7. Voice, Audio & Reusable Asset Vault\n(192 WPM voice + -14 LUFS + Scene Builder)"]
        S8["8. 4-Gate Market Quality Filter\n(Unlabeled Blind Tests vs Real 1M+ Videos)"]
        S4 --> S5 --> S6 --> S7 --> S8
    end

    subgraph P3["PHASE 3: SCALE & COMPOUND TO $200K/MO"]
        S9["9. Pure-AdSense Distribution & Brand Armor\n(Test & Compare, Binge End-Screen, Entity Caps)"]
        S10["10. Continuous Channel Doctor\n(Live Market + Real YouTube Studio Weekly Loop)"]
        S9 --> S10
    end

    S3 --> S4
    S8 --> S9
    S10 -->|"Weekly winning rules + Double Down sequels"| S4
    S10 -->|"Every 4-5 videos: 1-variable upgrade or auto-rollback"| S2
    S10 -->|"Every 4-5 videos: 1-variable script upgrade"| S3
```

---

## 3. All 10 Subsystems: Macro (Business Job) & Micro (Exact Mechanics + Anti-Bug Lock)

### PHASE 1: ONE-TIME CHANNEL SETUP

1. **Niche Validator (`skills/skill-niche-validator/SKILL.md`)**
   - **Macro:** Blocks wasted months in dead, low-RPM, demonetized, or copyright-trap niches.
   - **Micro:** Scans NexLev for `<90-day` monetized English long-form (`>=8 min`) faceless winners (`<50K` subs, `>=100K/mo` views), verifies live peer monetization, checks 10f10 competition sweet spot, and hard-rejects kids/IP traps.

2. **Visual Style, Sound & 4-Track Animation R&D Sprint (`skills/recreate-animation-style/SKILL.md`)**
   - **Macro:** Reverse-engineers what makes `1M+` videos trustworthy and watchable, routes into the right visual engine, and upgrades craft 1 tier above cheap clones.
   - **Micro:**
     - Routes into **4 Proven 2026 Faceless Tracks**:
       - **Track 1 (2D Motion Graphics & Code Diagrams):** Remotion + Canvas + Three.js (`1-2 days` R&D).
       - **Track 2 (2.5D Illustrated Stills & Depth-Parallax Documentary — `74%` of new `$10K+/mo` winners):** `0`-credit **Nano Banana 3** + `still-to-film` depth parallax + `Veo 3.1 Lite` hooks (`1 day` R&D).
       - **Track 3 (2D Character Storytelling):** `0`-credit **Nano Banana 3** character sheets + 2D/2.5D rooms (`1-2 days` R&D).
       - **Track 4 (Full 3D Animation — `$100K-$541K/mo` moat):** Blender 5.2 Python + Three.js (`2-4 days` R&D).
     - Runs `skills/recreate-animation-style/tools/extract_negative_style_budget.py` BEFORE coding to measure what the competitor **refuses** to draw (empty background %, visual edge density %, `0` HUD boxes, `0` channel watermarks, and the Thumbnail vs. Video Body visual horsepower gap).
     - Runs a `5-13s` Match Test (2-Strike tool switch rule), flips into original Brand Skin (`100%` restraint grammar kept, `100%` palette/identity original), and freezes R&D once Gate C passes.

3. **Script & Hook Reverse-Engineer (`skills/skill-script-humanizer/SKILL.md` + `niches/<slug>/NICHE_WINNERS_STUDY.md`)**
   - **Macro:** Captures the exact spoken pace and curiosity structure that drives Ring 1 (`0-30s`) and Ring 2-3 (`20m`) retention.
   - **Micro:** Dissects `6+` real `300K-1.3M` transcripts BEFORE writing Episode #1 (exact WPM like `185-198 WPM`, `0:00-0:30` myth-shatter + 3-question stack, sentence rhythm, short punchline %, `"you"` pulls, concrete numbers, outro binge bridge) and locks them into `/kich-ban-<slug>`.

### PHASE 2: WEEKLY VIDEO FACTORY (EVERY EPISODE)

4. **Topic & Outlier Hunter (`skills/skill-topic-hunter/SKILL.md`)**
   - **Macro:** Guarantees every upload rides proven mass viewer demand.
   - **Micro (4-Source Mix):** `40-50%` fresh competitor outliers (`>=3x`), `20-30%` Sweat Steal from neighboring niches, `10-20%` top viewer comments, plus immediate `3-5` Double-Down sequels on our own first breakout (`>=1K-10K+`).

5. **Fact Researcher + Human Scriptwriter (`skills/skill-researcher/SKILL.md` + Claude Opus Swarm)**
   - **Macro:** Protects viewer trust with verified real facts and natural human voiceover rhythm.
   - **Micro:** Fact Researcher writes `00-RESEARCH-PACK` first; Claude Opus drafts the script obeying Subsystem 3; `skills/skill-script-humanizer/tools/script_human_audit.py` auto-fails on **any em-dash/en-dash**, banned AI clichés, flat rhythm, or low concrete number density.

6. **Click Packaging (Title + 3 Volumetric Thumbnails)**
   - **Macro:** Maximizes Browse CTR and Home Feed scroll-stop.
   - **Micro:** Generates 10 curiosity/paradox titles (`0%` B2B "How-To" wording) and **3 visually distinct edge-to-edge thumbnails** matching the niche's real volumetric thumbnail tier (`0`-credit **Nano Banana 3** plates + crisp typography, `p95_luma >= 230`, ONE visual cue each), uploaded live into YouTube **Test & Compare**.

7. **Voice, Audio & Reusable Asset Vault (`skills/lam-video-<slug>/SKILL.md` + `layoutGuards.ts`)**
   - **Macro:** Turns 3-day manual animation into fast weekly production (`2-3` twenty-minute videos/week per channel).
   - **Micro:**
     - **3-Tier Voice Policy:** `$0` test voice for 30s rough check -> `~$2` ElevenLabs locked narrator at exact market WPM (`~192 WPM`) for full `20-30m` uploads -> optional `$100` human voice test ONLY on `$10K+/mo` whales.
     - **Broadcast Sound:** Exact word timestamps (`words.json`), synced physical SFX + silence drops, `-14.0 LUFS`, voice `>= +18 dB` cleaner than SFX/music above `250 Hz`.
     - **Compounding Asset Vault + `2-Min` GPU Chunks:** Reuse `75-85%` of scenes/props after Ep #1, forge only `2-4` new props/episode, render in 2-min chunks (Colab auto-unassigns immediately).
     - **Hard Runtime Code Blocks:** `universal_anti_slop_audit.py` fails before render (`0` dashes, `0` HUD boxes, `0` watermarks, `0` mid-word text slicing, `0` fake `fbm()` Earth blobs), and `layoutGuards.ts` (`assertSceneClearance`) **aborts the render automatically** if any box is `<28px` apart or any dashed line/arrow enters `24px` of text.

8. **4-Gate Market-Relative Quality Filter (Zero Self-Grading)**
   - **Macro:** Replaces useless isolated AI self-checks with unlabeled head-to-head battles against real `500K-1.3M` market winners.
   - **Micro:**
     - **Gate A (Packaging):** Our 3 thumbnails shuffled unlabeled into 6 real niche winners on a 9-Card Dark-Mode Feed (`320x180`, view counts hidden). Pass = Top 3 blind click + `0` AI flags.
     - **Gate B (Script):** Shuffled unlabeled against 2 real `1M+` transcripts.
     - **Gate C (`0:00-0:30` Ring 1 Stress Test):** Scored 1 to 10 head-to-head against 2 real `1M+` openings across **6 Ring 1 axes** (0-5s payoff, 0-30s open-loop stack, market WPM pace, visual shift rate, unlabeled `"Spot the AI"` craft parity, broadcast audio). Pass = `>= 8.0/10` avg + `0` overlaps.
     - **Gate D (Full Episode Audit):** Automated scan for `0` dead `>3s` frames, `100%` Whisper word match, `0` collisions, `-14 LUFS`, and Outro Binge Bridge.

### PHASE 3: DISTRIBUTION, ARMOR & SELF-IMPROVING SCALE

9. **Pure-AdSense Distribution & Brand Armor (`skills/skill-brand-armor/SKILL.md`)**
   - **Macro:** Keeps 2026 AdSense safe and multiplies revenue per viewer through binge sessions.
   - **Micro:** Distinct non-clone brand look, unique scripts, max **2 channels per verified AdSense/LLC entity**, End Screens dynamically linked to the channel's highest-RPM binge video, Hour-1 pinned curiosity question (`0` spam Shorts / B2B cross-posting).

10. **Continuous Channel Doctor (`skills/skill-channel-doctor/SKILL.md`)**
    - **Macro:** Compounds every channel's retention and RPM weekly and cuts dead channels fast.
    - **Micro (2 Live Feeds + 3 Timers):**
      - Combines **Live Market Outliers + Competitor A/B Tests + Peer Monetization** (NexLev) with **Own Real YouTube Studio Telemetry** (`CTR`, `0-30s`, `AVD`, `real RPM`, `US %`, `TV/Mobile`).
      - **48-72h Timer:** Lock Test & Compare winner; swap in place only if `<4.5%` CTR (never delete & re-upload).
      - **Weekly Sunday Timer:** Sync `dna.json` / `experiments.json`; immediately queue `3-5` sequels on any breakout.
      - **Every 4-5 Videos Timer:** Fix the ONE weakest funnel step (`70%` proven winners untouched, `30%` 1-variable test). Promote winners into skills + `genome/winning_genes.json` across sibling channels; **auto-rollback** any drop.
      - **Video 10-15 Hard Gate:** Scale winners to `2-3/wk` (CEO exits routine QA after Video #5); kill flat channels fast.


---

## Addendum — Subsystem #0: Channel Warming, Brand Account & AdSense Infrastructure (H2dev Standard)

Before Phase 1 even uploads Video #1, every channel obeys the clean infrastructure checklist (locked in `skills/skill-brand-armor/SKILL.md`):
1. **Aged/Clean Channel + 3-7 Day Warming:** US country setting, English (US) language, all 3 YouTube verification tiers unlocked (phone + ID for custom thumbnails and Test & Compare), `5-10 min/day` watching real US niche competitors for 3-7 days before uploading Episode #1.
2. **Brand Account Isolation:** Move every channel to a Brand Account so editors/managers never touch the master owner Gmail.
3. **AdSense Safety & Tax Setup:** Strict rule of **1 legal person or 1 LLC = 1 AdSense account** (never duplicate info), **max 2 channels per verified AdSense/entity** (separate entity for `$20K+/mo` whale channels so one strike never risks the `$200K/mo` portfolio), submit **W-8BEN / W-9** immediately upon YPP approval to avoid `24%` global tax withholding, verify PIN address early, and connect clean bank payout rails.


---

## Addendum V3.0 (Complete 98/100 Architecture Lock — 5 Top-1% Revenue Weapons + 4 Scale-Backend Systems)

### 5 Top-1% Audience & Revenue Weapons Locked Into Our Skills:
1. **Packaging-First Before Scripting:** Never write a full script until `[Title + 3 Nano Banana 3 Thumbnails]` beats 6 real niche winners in Top 3 of Gate A (9-Card Dark-Mode Feed).
2. **Manual Cliffhanger Mid-Rolls (`+25% to +40%` RPM):** Place mid-roll cues manually 1 second BEFORE major reveals (around minutes 4, 9, 15) on clean `0.5s` pauses.
3. **US Smart-TV Living-Room Optimization (`40%+` watch time, `1.5x-2x` RPM):** `>= 32px` legible text from 3 meters, smooth non-startling `<= -1.5 dBTP` peaks, OLED-friendly dark canvas, `20-35 min` runtime.
4. **Post-Publish Video CPR + `60-90 Min` TV Compilations:** Rescue low-CTR / high-AVD videos at 24-48h with a fresh Title+3-Thumb swap; trim weak 5-15s intros live in YouTube Studio Editor without deleting; stitch `4-5` proven episodes into `$0`-cost `60-90 min` TV compilations.
5. **Channel Storefront + Weekly Community Polls:** Curated binge Series Playlists on Homepage + weekly Community tab polls so returning viewers vote on upcoming topics before production.

### 4 Scale-Backend Systems Locked Into `skill-brand-armor`:
1. **Per-Episode Copyright Vault (`06-LICENSE-MANIFEST.json`):** Logs voice, font, SFX, music, map, and Nano Banana 3 provenance for 5-minute Content ID / DMCA dispute defense.
2. **Unit Economics & Kill-Budget Caps:** `<= $3-$5/ep` pre-monetization, `$100` human voice tests strictly on `$10K+/mo` whales, mandatory credit checks before paid batches.
3. **Throughput Calendar & `2-4` Episode Content Buffer:** Always keep 2-4 scheduled episodes in reserve + Brand Account Editor-only permissions so CEO exits routine QA after Video #5.
4. **Multi-Channel Isolation & Pre-Warmed Channel Bench:** Separate clean browser/IP per `<= 2 channels + 1 AdSense` pod, `2-3` pre-warmed aged US channels ready on the bench, and `6-8` winners diversified across 3-4 niches and all 4 visual tracks.
