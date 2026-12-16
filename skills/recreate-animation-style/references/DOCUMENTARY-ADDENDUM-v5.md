# Documentary & YouTube Automation Addendum (v5.0)

> **Core Rule (Read-Only Base):** This addendum **adds onto** the untouched original 26-page [flodit-animation-guide-ultra.pdf](./flodit-animation-guide-ultra.pdf). It NEVER deletes, weakens, or overrides any Flodit rule (Match True Medium, 2-Strike Method Switch, Empty Scene First, 1 Hardest Still Gate, Hard User Stop on Side-by-Side, or Independent Blind Checkers). Always read the relevant pages of `flodit-animation-guide-ultra.pdf` directly via `read_file` instead of relying on memory.

---

## Why This Addendum Exists
The original Flodit Ultra Guide was written for visual animation styles, where visuals come first (Steps 3 to 5) and audio comes later (Steps 8 to 10). For long-form YouTube documentaries (e.g., `@TheSpaceRaceYT`), **Audio Soul (hook curiosity, human voice cadence, and score mood)** is 50%+ of the viewer's gut-feel. Waiting until Step 8 to test audio, or running muted-only blind judges, guarantees wasted renders.

---

## 5 Additive Upgrades Layered Onto the Original Flodit PDF

### Upgrade 1 (Added to Flodit Step 2 - Measurement): Measure Audio Soul, Transition Split & Lighting Cohesion
In addition to Flodit's Step 2 visual measurements, always measure and lock in `STYLE_SHEET.md`:
1. **Audio Soul Profile:**
   - Opening silence-to-voice delay (e.g., 4 to 6.5s atmospheric score swell before first word vs instant voice).
   - Hook writing pattern (curiosity mystery vs raw stat dump; never open with decimal trivia if the benchmark opens with mystery).
   - Narrator personality, warmth, pitch variety, and conversational pauses (not just WPM/LUFS).
   - Exact music mood & instrumentation (e.g., sparse eerie space synth ambience vs bright piano loop).
2. **Transition Type Split (`% Hard Cuts` vs `% Crossfades` by Act):**
   - Measure hard cuts vs dissolves separately for Hook, 2D Explainers, and Hybrid Body. Never extrapolate a hook dissolve into `100% xfade` across an entire episode.
3. **Cross-Shot Color & Lighting Cohesion:**
   - Lock one shared contrast/color grade across 3D, 2D, and archival B-roll so cuts feel like ONE film.
4. **Negative Style Budget = Advisory Only:**
   - `extract_negative_style_budget.py` (`dom_bg`, `long_h_lines`, `edge_density`) is an **advisory clutter check**, NEVER a hard pass/fail gate that starves 2D art direction into sterile dark-mode code dashboards.

### Upgrade 2 (Added as Step 3.5 - Layer 0): Audio Soul Lock BEFORE Any Visual Rendering
Before building 3D scenes, 2D graphics, or full scripts:
1. Produce ONE **30-second Hook Audio Proof** (final curiosity-gap hook script + locked voice + locked music bed).
2. Spawn an isolated **Sound-On Adversarial Auditor (`Model: "inherit"`, NEVER `flash`)** to listen to our 30s Hook Audio Proof **eyes-closed, back-to-back** against the benchmark's real 30s hook audio.
3. Must score **`>= 8.0 / 10`** on hook tension, voice naturalness, and music mood before rendering visuals.

### Upgrade 3 (Added to Flodit Step 5 - Match Test): 60-Second Sound-On "Soul Pilot" Replaces Muted `flash` Judging
Never run muted-only (`-an`) `Model: "flash"` blind judges as a final gate.
1. After each individual visual layer passes Flodit's Step 4A (1 Hardest Still) and Step 4B (1 Isolated Motion Test), assemble **ONE 60-Second Sound-On Soul Pilot** (30s Hook + 30s Illustrated 2D Explainer with real cuts and unified color grade).
2. Spawn an isolated **Adversarial Creative Director (`Model: "inherit"`)** to watch AND listen to our 60s Soul Pilot **back-to-back** against real benchmark clips.
3. The Creative Director is **explicitly forbidden** from citing Python metrics (LUFS, WPM, bg%, JSON passes) to excuse weak feel.
4. **Hard Floor:** Must score **`>= 8.0 / 10` on Viewer Gut-Feel** AND pass **explicit CEO watch approval** BEFORE any full 12-16 min episode is ever rendered.

### Upgrade 4 (Added to Flodit Step 11 - Final QA): Hard Upload Block on ALL Episodes (`EP-01+`) + Technical Hygiene Separation
1. **Separate Python From Creative Sign-Off:** `audit_episode_16vars.py` checks **Technical Hygiene Only** (1080p24, BT.709 `tv`, -14.0 +/- 0.5 LUFS, `<= -1.0 dBTP`, 0 clipping, 0 A/V drift, 0 em/en-dashes). Python can NEVER claim or certify benchmark creative parity.
2. **Zero `EP-01+` Exemption (Hard Upload Block):** Never upload any episode (`EP-01+`) to Google Drive or claim "ready to publish" until an isolated **Adversarial Creative Director (`Model: "inherit"`)** watches & listens to **3 paired 30s slices** from the final rendered MP4 (Hook, 2D Explainer, Hybrid Edit) **back-to-back** against 3 real benchmark clips and signs off **`>= 8.0 / 10`**. Any score `< 7.5 / 10` is an automatic hard stop.

### Upgrade 5 (Operational Hygiene): Subagent Context Isolation
Delegate heavy `cua-driver` Colab clicking/screenshot loops, raw PDF multi-page inspections, and multimodal video Cold Watch / Creative Director audits to dedicated subagents so heavy media tokens disappear when they return concise defect reports, keeping the main coordinator thread fast.
