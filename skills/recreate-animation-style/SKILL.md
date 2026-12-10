---
name: recreate-animation-style
description: >-
  Recreates any YouTube animation channel or video style from one video/channel link and turns it into 100% original videos or a permanent pair of channel production skills. Combines full-channel outlier/packaging/long-form script reverse-engineering (NexLev + Swipe-Graph + Human Prose Audit) with the complete 26-page Flodit Ultra Guide discipline (4-pass video & 100%-zoom study, how-it-was-made tech matrix, empty-place 3-4 view gate, 2-light character sheet, color + B&W hardest-still gate, 2-strike method switch, mandatory user match-test approval stop, GPU/SwiftShader/NVENC-12M checks, >250Hz -18dB/-14dB voice clarity + 192kHz oversampled -14 LUFS limiter, and 9 context-stripped blind sub-agent checkers). Use whenever the user shares a competitor video/channel link and asks to study, clone, reverse-engineer, or recreate its animation style for an original video or new channel.
---

# Universal Channel & Animation Style Recreator (`recreate-animation-style`)

Communicate with the user in plain, everyday language without technical jargon. Always provide clickable `file:///` links.

Read [FLODIT-ULTRA-MERGED-MANUAL.md](./references/FLODIT-ULTRA-MERGED-MANUAL.md) for the full tech-identification matrix, exact FFmpeg/GPU commands, audio clarity math, and 9 blind sub-agent checker prompts.

## Mandatory 12-Step Execution Order (Never Skip a Gate)

1. **Full-Channel & All-Outliers Scan (If YouTube Channel):**
   - Scan all channel videos (+ 2–3 peer winners if `< 5` uploads) via `nexlev_nexlev` / `swipe-graph`. Separate **Channel Invariants** (palette, proportions, ASL, font) from **Episode Variables** (era, costumes, props), and dissect `320×180` (`WCAG >= 8:1`) thumbnails + top viewer comments.
2. **4-Pass Reference Study & 100%-Zoom Style Sheet:**
   - Never guess from titles/thumbnails. Watch/inspect 4 separate passes: **(1) Viewer feel**, **(2) 100% full-size zoomed crops + exact pixel Hex/RGB/HSV swatches** (bright, mid, shadow, accent — never eyeball colors!), **(3) Frame-by-frame motion** (`12fps on-twos` vs `24/30/60fps` camera parallax), **(4) Sound spectrum, voice speed, SFX & silence drops**.
   - Fill out the Style Sheet and lock the **5 Most Important Style Traits**.
3. **Identify Build Tech & Pass the Empty-Place Gate First:**
   - Match how each layer was actually made (e.g., *2D flat characters in a 3D Three.js room must receive matching room light and cast ground shadows* — never unlit glowing stickers, never Frankenstein cut-up AI PNGs glued to code limbs, never raw primitive cones/spheres).
   - Build the **empty place (0 characters)** first with **10–12 grounded objects** across Front/Mid/Back, named physical light source, `SRGBColorSpace` (zero stacked warm lights that poison colors), and inspect **3–4 camera views**.
4. **Master Character Sheet (2 Lights) & Hardest Still Gate (Color + B&W + 100% Zoom):**
   - Build one reusable Character Sheet (Front, Side, `3/4`, Back-OTS, Close-ups, Closed-eye blink, Mouth shapes) with real hair volume on top/sides/back (no flat dark cap). Test in **plain neutral light AND the video's scene light**.
   - Finish the **hardest still** before animating, matching in strict order: *Shapes & Depth → Light → Main Colors → Surfaces & Edges → Small Details → Finishing Effects*. Compare side-by-side in **Color AND Black & White** + **100% detail zoom**.
   - **2-Strike Rule:** If adjusting the same setting fails twice, switch methods immediately.
5. **5–13s Side-by-Side Match Test & HARD USER APPROVAL STOP:**
   - Rebuild `5–13s` of the reference (`hstack` same size, same timestamps) strictly to calibrate **visual craft & polish** (colors, glows, typography, timing, audio clarity). **NEVER remake the entire 15–30 min competitor video** — send the short Match Test to the user: *"Does this match the original? Tell me anything that looks different."*
   - **STOP HERE.** Do NOT build the user's original episode until the user explicitly approves the Match Test. Never publish or reuse the Match Test footage.
6. **Full-Video Visual Vocabulary Scan, Original `5/5` LEGO Library & Channel Skills:**
   - **Never stop at 1 scene type from the short Match Test.** Scan overview contact sheets across the **entire 15–30 min outlier** to catalog the **8–10 recurring scene families** (e.g., Chapter Card, Split Myth-vs-Reality, Experiment Diagram, Animated Geometry/Graph, 3D WebGL Upgrade, Live Telemetry Counter, Summary Climb-Back Ladder).
   - **Build the `Originality == 5/5` LEGO Brick Library (`studio/src/<niche>_3d/scenes/`):** While building Episode #1, forge those **8–10 reusable, parameterized scene templates** with our own distinct brand identity (upgraded palette/depth, 3D WebGL upgrades, own typography/HUD cards, royalty-free procedural/Foley SFX, and unique brand mark — passing the acid test *"could ANY viewer mistake this for the competitor?" = 0%*).
   - **Compound Leverage:** Episode #1 forges the 8–10 LEGO templates once (preview 3–4 flagship templates in a 30s Original Brand Showcase at Gate 1 before full render). From **Episode #2 to #100**, simply snap those same reusable LEGO bricks together with new script data, numbers, and `words.json` timings for 10× faster production!
   - Lock all measured settings, palette, lighting, rig rules, and typography in one shared config and package into `/kich-ban-<channel>` + `/lam-video-<channel>` skills.
7. **100% Original Story, Script & 6-Column Line Plan:**
   - Original characters, names, outfits, places, script, and shot order (`Originality == 5/5` mandatory; mark estimates with `"about"`, verify all math/dates, pass `script_human_audit.py` for long-form).
   - **Swarm Scriptwriter Routing (Antigravity):** You are explicitly instructed to call the `swarm` tool (`action: "models", all: true` → `action: "add"`, `name: "scriptwriter"`, pinned to the highest available **Claude Opus** model on the user's account, per `skill-script-humanizer` Step 4.5) to draft & humanize the episode voiceover script before handing it to the 3D/code production pipeline.
   - Map every line: `Line | Key Word | What We See | Action | Camera | Sound`.
   - Enforce: **(a)** Show each named list item as it is spoken; **(b)** Show physical **cause BEFORE reaction**; **(c)** **Changes stay changed** across later shots; **(d)** **Zero duplicate words** in two places on screen at once (`>= 96px` margin at `1920×1080`, `>= 120/380px` at `1080×1920`, `>= 1.5s` hold, never cover faces/hands, readable at phone size).
8. **Voice & Deterministic Word Clock:**
   - Generate consistent voice in one pass (`0.25s` normal pause, `0.5–0.6s` turn pause, `1.0–1.5s` dramatic Silence Drops) and extract exact word timestamps (`words.json`). Drive all Three.js/animation purely from deterministic video `frame` time (zero `Date.now()` or unseeded random).
9. **GPU-Verified Rendering (Local ANGLE or Cloud Colab NVENC + Auto-Shutdown):**
   - Always enable real GPU (`--gl=angle --hardware-acceleration=if-possible` in Remotion; `--browser-gpu --gpu` in HyperFrames), confirm WebGL renderer is NOT `"SwiftShader"`, and use `-b:v 12M` (`1080p`) on hardware encoders (`h264_nvenc` / `videotoolbox` / Colab Tesla T4).
   - **Mandatory Colab CU Protection:** Whenever Google Colab GPU is used, ALWAYS execute `from google.colab import runtime; runtime.unassign()` (or click `Runtime -> Disconnect and delete runtime`) immediately after output is saved/downloaded so zero Compute Units are ever left burning idle.
10. **>250 Hz Speech Clarity & 192 kHz True-Peak Mastering:**
    - Measure `voice.wav` vs `other-sound.wav` above `250 Hz` (`highpass=f=250,highpass=f=250`): non-voice audio must stay **`>= 18 dB` below voice per spoken line** AND **`>= 14 dB` below voice in every `0.05s` active speech slice**.
    - Master once from `draft.mp4` to **`-14 LUFS` / `<= -1.0 dBTP`** via `aresample=192000,alimiter=limit=0.82:level=false,aresample=48000` (`-b:a 256k -ar 48000`), holding the final frame `1.2–1.5s` after the last word with smooth music fade-out.
11. **9 Context-Stripped Blind Sub-Agent Checkers:**
    - Extract full-size `100%` frames (`>= 2 fps` during action + every cut neighbor — never trust small contact sheets alone!).
    - Launch **9 blind sub-agent checkers** (*Style Match, Characters & Bodies, Movement & Timing, Camera & Cuts, Text & Captions, Sound, Story & Facts, Originality & Permission, Final File*) passing ONLY the Style Sheet, Reference Frames, and Draft Frames/MP4 (**ZERO builder notes!**). Re-run affected checkers after fixes (up to 3 rounds). Score 1–5 (`>= 4` all axes, **`Originality == 5` mandatory**).
12. **Final `ffprobe` Verification & Honest Delivery:**
    - Verify `final.mp4` streams, duration, non-blank first frame, uncapped ending, license log, and clearly state what was checked vs what still needs a human headphone/phone listen.
