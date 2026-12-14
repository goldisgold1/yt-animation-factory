# MASTER SOP v4.0: Universal 12-Step Animation & Documentary Style Recreator (Clean Foundations + Full 26-Page Flodit Ultra Guide)

> [!IMPORTANT]
> **Universal Channel-Agnostic Foundation Manual:**
> This manual contains ZERO rules hardcoded to any earlier channel. Every channel's medium split, cut count, shot hold, color palette, typography, and WPM MUST be measured fresh from its own active benchmark in Steps 1 and 2.

---

## The 10 Core Principles From the 26-Page Flodit Ultra Guide (Merged With Full-Channel Market R&D)

1. **Match the True Visual Medium (`Flodit Page 6`):** Identify how each layer was genuinely built (True 3D Blender Cycles + real DEMs/`.glb`, Clean Continuous 2D Vector Motion Graphics, 2D-in-3D lit rooms, or Real Public-Domain Archival) and build that exact medium from scratch.
2. **Per-Layer Gate (`1 Still -> 1 Motion Test -> User Approval`):** Never mix an unproven layer into a multi-layer montage. Each visual layer (3D, 2D Vector, Edit/Pacing) independently passes Still Gate -> Motion Gate -> User Approval.
3. **Empty Scene First (`Page 12`):** For 3D rooms/environments, build and inspect the empty space across `3-4` camera angles with grounded objects and a named physical light source before adding subjects.
4. **Character / Subject Sheet in 2 Lights (`Page 11`):** Whenever a channel uses recurring characters or hero 3D props, lock multi-angle views under both neutral white light and scene light before animating.
5. **1 Hardest Still Gate (`Pages 7 & 11`):** Lock ONE hardest still BEFORE animating, matching in strict order: **Shapes & Depth -> Light -> Main Colors -> Surfaces & Edges -> Small Details -> Finishing Effects**. Inspect side-by-side in **Color, B&W, 100% Native Zoom, and 360px Phone Width**.
6. **2-Strike Method Switch (`Pages 3 & 7`):** If adjusting the same approach fails twice, ban Strike 3 tweaks and switch tools/methods immediately.
7. **Single-Topic 1:1 Side-by-Side Match Test & Hard User Stop (`Pages 3 & 7`):** Build ONE single-topic `5-30s` match test matching the competitor's exact cut count and shot length, place it 1:1 side-by-side (`hstack`), and **STOP for explicit user confirmation** before starting Episode 1. Never publish Match Test footage.
8. **Micro Visual-Voice Grammar (`Pages 8-9, 13-14`):** Map every spoken line (`Line | Key Word | What We See | Action | Camera | Sound`). Named list items appear on cue; physical cause precedes reaction; changed states stay changed; zero duplicate words on screen; `>= 96px` margin (`1920x1080`); `>= 32-36px` mobile/Smart-TV text floor.
9. **GPU Verification & Broadcast Audio (`Pages 10, 15-16`):** Verify real GPU rendering (never `SwiftShader`), `-b:v 12M` on hardware encoders, uniform BT.709 `tv` `yuv420p` filtergraph concat, `>250 Hz` voice clarity (`>= 18 dB` sentence / `>= 14 dB` `0.05s` slice), single-pass `192 kHz` oversampled limiter to `-14 LUFS / <= -1.0 dBTP`, and `1.2-1.5s` clean tail fade.
10. **9 Holistic Context-Stripped Blind Checkers (`Pages 19-21`):** Independent checkers receive only `STYLE_SHEET.md + Reference + Draft` (zero author notes), inspect native video & `100%` zoom frames, and verify holistic same-studio parity (never Goodharting on a single prior bug fix).

---

## Mandatory 12-Step Sequential Flow

```mermaid
flowchart TD
    S1["1. Full-Channel Audit (10-20+ Full Videos)\nSeparate Channel DNA vs Episode Variables"] --> S2
    S2["2. 4-Pass Measurement & Single STYLE_SHEET.md\n(Hex, Cuts/30s, Shot Holds, Negative Budget, Audio)\nWipe All Stale Prior-Benchmark Files"] --> S3
    S3["3. Match Medium Per Layer & Empty Scene First\n(4-Tier 3D Asset Pull / Clean 2D Vector Engine)"] --> S4
    S4["4A. 1 Hardest Still (Color + B&W + 100% Zoom)\n4B. 1 Isolated Motion Test (5-18s Unbroken)\nRepeat Independently For Each Visual Layer"] --> S5
    S5["5. Single-Topic 1:1 Side-by-Side Match Test\nHARD STOP: Wait For User Confirmation"] --> S6
    S6["6. Lock Shared Tokens & Channel Skills"] --> S7
    S7["7. Packaging First + Original Script + Line Plan\n(Gate A Thumbs -> 4-Unit Spine -> Opus -> Human Audit)"] --> S8
    S8["8. Radio Cut Lock & Deterministic words.json"] --> S9
    S9["9. 0:00-0:30 Mini-Pilot First -> Modular GPU Render"] --> S10
    S10["10. Broadcast Sound (>250Hz & -14 LUFS 192kHz)"] --> S11
    S11["11. Cold Watch + 9 Holistic Blind Checkers"] --> S12
    S12["12. Final ffprobe + Study/Temp Cleanup + Delivery"]
```

---

## Motion Timing Baseline (Flodit Page 13, Section 10)
Always prioritize exact timing measured from the target channel in Step 2. When no explicit value is measured yet, start with this baseline:

| Motion Type | Clean Starting Baseline |
| :--- | :--- |
| Object Enter (`Enter`) | `0.3 - 0.5s`, fast start smooth settle (`power3.out`) |
| Move Across Frame (`Move`) | `0.5 - 0.8s`, smooth both ends (`power2.inOut`) |
| Object Exit (`Leave`) | `0.2 - 0.35s`, gentle acceleration out |
| Anticipation | `5 - 10%` opposite lead for `0.1 - 0.15s` before major physical action |
| Overshoot Bounce | `10 - 15%` max for light pops ONLY; **NEVER on text** |
| Landing Squash | `2 - 3` frames (~`12%` wider / `15%` shorter) for physical props ONLY; **NEVER on text** |
| Group Stagger | `0.06 - 0.10s` per item |
| Post-Change Breathing Hold | `~0.6s` visual beat, `~1.0s` key number or phrase |
| Held Long-Take Shots | Keep subtle continuous camera drift or internal vector animation so held shots feel alive without forcing rapid hard cuts |

---

## Unbiased 50/50 Fast Blind Checker Protocol (Holistic Anti-Goodhart)
ALWAYS run `python tools/run_unbiased_blind_prep.py --ours <ours.mp4> --comp <comp.mp4> --out-dir <dir>` first (~2s deterministic `ffprobe`, cut-count, flash, negative-budget, and LUFS/dBTP gate + true 50/50 randomized muted `LEFT: STUDIO 1` vs `RIGHT: STUDIO 2` + symmetric 360px phone sheets for BOTH studios, saving the key privately to `blind_key_DO_NOT_READ.json`). Then run ONE neutral symmetric `Model: "flash"` blind judge (`<= 60s`, max 250-word scorecard, Hard 2-Strike Cap: at most 1 polish pass before CEO Drive review). Never leak identity via fixed Left/Right placement, one-sided audio, or one-sided mobile sheets.

| # | Blind Checker Role | Native 100% Full-Res & Video Audit Scope |
| :-: | :--- | :--- |
| **1** | **Holistic Studio & Style Parity Checker** | Watch muted randomized Studio 1 vs Studio 2 side-by-side natively: same studio feel, medium ratio, cut count, Hex palette, lighting, B&W value hierarchy, and 5 core traits. |
| **2** | **Subjects, 3D Craft & Grounding Checker** | Inspect hero objects/planets/characters at `100%` zoom across all angles: proportions, shaders, lighting direction, zero floating props, zero clipping. |
| **3** | **Motion, Camera & Cut-Count Checker** | Measure exact hard-cut count vs competitor, camera velocity/easing, continuous vector choreography, zero accidental dead freezes (`> 0.3s` tail), zero stutter. |
| **4** | **Framing, Composition & Seam Checker** | Headroom, margins, zero slanted crop corners, zero pre-cut brightness/color-range flashes, zero black/blank frames at cuts. |
| **5** | **Typography & 360px Mobile Checker** | Spelling, factual math consistency, `>= 32-36px` legibility on downscaled `360px` phone frame, `>= 96px` margins, `>= 28px` clearance, zero duplicate words, zero boxes (`long_h_lines`). |
| **6** | **Sound & `>250 Hz` Clarity Checker** | No clipped syllables, SFX peaks aligned to visual actions, continuous warm bed, deliberate silence drops, `>250 Hz` clarity (`-18 dB` / `-14 dB`) verified AFTER `-14 LUFS / <= -1.0 dBTP` limiter. |
| **7** | **Story, Single-Topic Flow & Fact Checker** | Immediate hook curiosity, zero double-intro reset, cause before reaction, persistent object states, every number verified from primary sources, estimates labeled `"about"`. |
| **8** | **Originality & License Compliance Checker** | `Originality == 5/5` (zero copied frames, zero cloned brand marks, zero synthetic paper quotes), complete `06-LICENSE-MANIFEST.json` with commercial license verification. |
| **9** | **Final File (`ffprobe`) & Cleanup Checker** | Inspect `final.mp4` directly: `1920x1080`, exact FPS, `yuv420p` BT.709 `tv`, non-blank frame 0, clean `1.2-1.5s` end fade, temporary study downloads cleaned up, honest human-listen note. |

---

## 12-Symptom Diagnostic Table (Flodit Page 21, Section 16)

| Visual / Audio Defect | Root Cause | Correct Fix |
| :--- | :--- | :--- |
| Looks like a PowerPoint slideshow | Static frames not reacting to spoken meaning | Build continuous camera + internal vector motion synchronized to `words.json` |
| Looks cluttered / AI-widget slop | Boxes, HUD cards, or too many elements at once | Enforce `extract_negative_style_budget.py` (`long_h_lines == 0`, bare text, 1 idea per frame) |
| Looks like random crammed stock footage | Too many hard cuts (`5-7/30s`) or multi-topic scripts | Lock 1 single topic per 30s and match competitor's measured cut count & shot hold |
| 3D looks cheap or plastic | Default flat lights or ungrounded primitives | Return to Step 4A still gate: physical key light, AgX grade, real DEM / `.glb` assets |
| Thin lines flicker or shimmer | Sub-pixel lines or unseeded randomness | Lock deterministic frame math, simplify micro-detail, verify shadow bounds |
| Pre-cut 2-frame brightness flash | Concatenating `yuvj420p (pc)` with `yuv420p (tv)` | Always normalize all clips via BT.709 `tv` filtergraph concat (`-framerate 24` before `-loop 1`) |
| Text clipped or unreadable on mobile | Undersized font (`< 32px`) or tight margins | Enforce `>= 96px` margin, `>= 36px` key labels, inspect `360px` phone render |
| Voice muffled or buried | Music/SFX colliding above `250 Hz` | Duck or shift competing audio and re-measure AFTER `-14 LUFS` limiter |
| Voice and visuals out of sync | Guessing shot durations instead of word clock | Drive beats strictly from Whisper `words.json` timestamps |
| Looks too close to one competitor video | Copied framing, layout, or shot order | Keep Restraint Grammar; change topic, angle, story sequence, and Brand Skin (`Originality == 5/5`) |
| Render too slow | Oversized hidden geometry or stacked GPU jobs | Run 1 GPU job at a time, preview at 540p, reuse verified assets, immediately `runtime.unassign()` on Colab |
| Blind checker biased or too slow | Fixed Left/Right identity leak, asymmetric audio/360px sheets, or heavy critic prompts | Run `run_unbiased_blind_prep.py` (50/50 randomized muted `STUDIO 1` vs `STUDIO 2`, symmetric 360px sheets) + 1 neutral `Model: "flash"` judge (`<= 60s`) + Hard 2-Strike Cap |
