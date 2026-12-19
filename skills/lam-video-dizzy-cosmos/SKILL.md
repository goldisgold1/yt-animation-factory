---
name: lam-video-dizzy-cosmos
description: Video production skill for Dizzy Cosmos (@DizzyCosmos, benchmark @TheSpaceRaceYT, branch niche/dizzy-cosmos), v6. Covers the channel's match tests and pilot, then per episode a market check on the plan, the shot list, 3D on Colab, 2D motion graphics, archival with licence checks, the mix and music arc, the Colab render with frame checks, technical checks, and the sound-on side-by-side with the user before any upload. Style values live only in niches/dizzy-cosmos/STYLE_SHEET.md.
---

# Dizzy Cosmos Video Skill (v6)

Read first, every time:
1. `../../niches/dizzy-cosmos/STYLE_SHEET.md` (the only home of colours, voice, music, cut types, shares of runtime).
2. `../recreate-animation-style/SKILL.md` and `references/DOCUMENTARY-ADDENDUM.md`, and the PDF sections they point to.
3. `../../niches/dizzy-cosmos/2D_REBUILD_PLAN.md` for any 2D work.
4. `../../niches/dizzy-cosmos/06-LICENSE-MANIFEST.json`, `../kich-ban-dizzy-cosmos/SKILL.md`, `../skill-brand-armor/SKILL.md`.
5. `references/GEMINI-RUNBOOK.md`: the order of commands for one episode, which stages are scripted, and the lessons from the DC-02 pilot. The owner wants Gemini to run episodes alone after the first 2 to 3 (2026-12-17); keep that file current whenever a step changes.

Output format: style sheet section 7.

## 1. Channel setup (once per style, before any episode)

The style sheet's status says what is approved. Anything "not approved" is done here first, in this order (addendum A1 to A3):

1. Study the reference channel per addendum A1 (at least 20 full videos in two tiers) with all four PDF passes and the shot table, and fill the style sheet. Follow the channel's locked work order.
2. One match test per part: hook sound, 3D, 2D, archival. Each is a private 1:1 rebuild of one real reference moment, sent to the user side by side (or back to back with sound) with "Does this match the original? Tell me anything that looks different." Wait for a yes on each.
3. A 60 to 90 second pilot on our own topic (its short script is exempt from the rule below), sent back to back with the closest reference moment. It also tests the edit rhythm. Wait for a yes.
4. Write the approved settings into the style sheet, with the date of each approval.

No episode is scripted past Gate A or rendered until all four parts and the pilot are approved.

## 2. Parts

### Quality budget per episode (evidence: `niches/dizzy-cosmos/reference_study/MARKET_EVIDENCE_2026-12-17.md`)

Effort goes where it pays back. Peer channels in the 1M to 6.6M median-views tier all use distinctive custom visuals, while the stock-footage channels sit 4 to 35 times lower; but in Space Race's replay data custom 3D appeared as often at dead spots as at peaks, and long stretches of pure real footage appeared only at dead spots. So:

| Tier | What | Tool | About |
|---|---|---|---|
| A | The hook, the 2 to 4 payoff moments, the thumbnail render | Blender on Colab (hero) | 2 min of screen time |
| B | Planet and orbit beauty shots | three.js planet rigs in Remotion | 3 to 4 min |
| C | Explanations and size comparisons | the Remotion 2D kit | 5 min |
| D | Proof: launches, briefings, missions | NASA footage and NASA animations, credited | 3 to 4 min, in short stretches |

Use a NASA or agency animation before building a shot that only illustrates (landers, rovers, hardware), unless it is a tier A moment. Build reusable rigs (planet library with NASA maps, a cutaway rig, NASA 3D models) so each episode starts further ahead.

### 3D (Blender Cycles on Colab)
- Reuse first: the existing library (`A1` Moon terminator, `A2` Shackleton DEM, `B1` LRO flyby, `B2` Jupiter and Europa transit, `C1` planetary cutaway, `C2` lunar base, `D1` Earth with orbits, `D2` interstellar anomaly, `D3` spacecraft lineup, `D4` volcanic caldera, plus the DC-01 `Jup_*`, `Gan_*`, `Eur_*` shots). Only shots that pass the 3D match test's look can be reused.
- New hero shots only when the hook or thumbnail needs one. Render a 1080p still first and compare it with the reference 3D frame (PDF section 7). A new 3D recipe (a new object type, light rig or camera style) also needs its 3 to 5 second movement test and its 1:1 match test approved by the owner before any episode frames (PDF section 3 steps 4 and 5).
- Colab: the user's Colab Pro+ account, the best GPU available (A100, else L4; never settle for T4 without saying so), `OPENIMAGEDENOISE` on L4. Upload inputs into `/content` and download results from it directly; skip Google Drive (every new runtime asks the owner for a Drive click and the Drive API is rate-limited). Then `from google.colab import runtime; runtime.unassign()` so no compute units burn idle.
- Light: one sun angle across planets and moons in a scene, one grade across all 3D and footage (style sheet section 5).
- Before building a new 3D look, read the "Mistakes already made" table in the installed `finn-x-blender-mcp` skill. For planets, its "thin bright edge plus layered haze, not a flat outer glow" applies. Its "lit backdrop, not black" row conflicts with the reference's pure black space; the 3D match test decides.

### 2D motion graphics
- Follow `2D_REBUILD_PLAN.md`. The look target is the style sheet's Look and Text rows: illustrated, textured, warm, colourful, with badges and callouts that pop on cue.
- `studio/src/spacerace_engine/vector_explainer/EpisodePrimitives.tsx` made the dark hairline dashboard look that failed. Do not build new scenes on it. Reuse a piece of it only if that piece passes the 2D match test.
- Animate from the video's frame clock only: no `Date`, timers or unseeded random (PDF section 14).
- Text: at least 36 px for key labels, at least 96 px from every edge, held at least 1.5 s, never the same words in two places (PDF section 11).
- Size comparisons with real outlines (a country or state laid over a moon or planet): draw the outline at the body's true kilometres per pixel from an equal-area shape, never a web map's stretched shape. When moving a small region to another latitude on a map, scale its width by cos(source latitude) / cos(target latitude); that is close enough for small regions only (GUESS for large ones).
- Big zoom-outs that reveal size: addendum A7.

### Archival
- Real NASA, ESA and USGS footage and images, each in `06-LICENSE-MANIFEST.json`. Graded to match the 3D. Credits small and plain, bottom left.
- Look at every downloaded picture and clip before it goes in, and drop anything mislabelled, off topic or too small: it must be the right body, spacecraft, mission and year. Labels and frames may go over a real photo; never change what the photo shows.
- Licence, before use, on the source page itself: NASA-made work is generally not copyrighted in the US, but a Photojournal page can credit a journal (for example "Courtesy of AAAS/Science": not NASA's, do not use), and a mission can have its own image-use policy (MESSENGER's says "non-commercial educational and public information purposes"; whether that covers a monetised channel is the owner's decision, see `projects/DC-02-mercury-interior/04-BUILD-LOG-DC-02.md`). Prefer NASA-made, USGS-made or explicitly public-domain sources. ESA material is usually CC BY-SA 3.0 IGO: check the share-alike terms before using it.

## 3. Per-episode production

**Hard stops (owner, 2026-12-18):** `python scripts/episode_gates.py <episode folder> --before render` must print PASS before the Colab render (radio cut, voice pacing gate, a whole-episode shot list of 8 minutes or more, the market check on the plan), and `--before upload` before any upload or "ready" claim (render, technical checks, side-by-side against 2+ channels, captions, upload pack, the owner's yes). Each step records its evidence in the episode's `GATES.json`. A script change means a new shot list and a whole new render, never v-old footage patched with new pieces.

The commands for each step are in `references/GEMINI-RUNBOOK.md` (rewritten for DC-02, 2026-12-17). The old DC-01 path (`02-SHOT-LIST-<ID>.json`, `compile_dizzy_cosmos_episode.py`) is retired: episodes are a shot list for the `DC-Episode` composition, rendered on Colab.

1. **Radio cut first** (`kich-ban-dizzy-cosmos` stage 6): the approved hook take reused, the body in one take or a few takes split at chapter breaks, native speed, every take word-checked and ear-checked, `words.json`.
2. **Market check on the plan, before building anything** (addendum A8). Two checks, both cheap next to a full render:
   - **Budget:** from the line plan `03-HINH-<ID>.md`, add up the planned minutes per quality tier (section 2 table). Real footage and NASA animations (tier D) below about 3 minutes, or no hero render (tier A) for the hook and the 2 to 4 payoffs, is a gap: fix the plan, or write down why and get the owner's OK. DC-02's first cut had about 40 s of real imagery and no hero render; that was found only after the shot list was built.
   - **Assets first:** every planned NASA or agency picture and clip is fetched, looked at, and its licence logged (including the mission's own image-use policy, see Archival) before the shot list is written. A shot list built on stand-ins has to be built twice.
3. **Shot list** `studio/props/<ep>.shots.json` for `DC-Episode`, from the line plan, timed to word cues (`references/SHOT-LIST-FORMAT.md`). Each line's key word gets its picture on cue, a named list shows each item as it is said, the cause comes before the reaction (PDF section 5). Transitions follow the style sheet's edit rules (dissolves by default, a few deliberate hard cuts, fades through black between chapters) and start in a pause measured on the voice stem, never on a word. Set `"textHandoff": true` so credits and labels never stack or ghost through a dissolve (`references/GEMINI-RUNBOOK.md` lesson 29). Stills sheet of every shot's first and last frame; time every canvas-textured shot's first frame on software graphics (`studio/scripts/time_frame_sw.cjs`).
   **Variety rules** (DC-02's first cut failed the market check on these: 66% of shots were one globe or cutaway on black, about 7 picture kinds against the reference's 12 to 15):
   - at most 2 planet-globe or cutaway shots in a row; break runs with real footage, a diagram, a map, a chart, a spacecraft or a surface view;
   - at least 12 distinct kinds of picture per episode (for example: hero 3D, globe, cutaway, surface or ground-level view, spacecraft in 3D, real mission footage, real photo of people or hardware, map, chart, scale comparison, simulation, document or headline);
   - real footage or photos in every chapter, about 15 to 25% of the runtime overall (tier D);
   - no image or clip used twice in an episode; a returning idea gets a new framing or a new picture;
   - every chart, diagram and label opens already populated (no empty axes on screen), and still moves after that: a camera push or drift, a parallax layer, bars or counters settling, spacecraft moving on their orbits. "Populated" never means "still";
   - **one look**: every real photo and clip is graded into the channel's dark space look (highlights down, no blown-out whites, the same shadow and highlight tint, vignette, grain), and cards and charts are built in the same dark world with colour as accent only. Variety of picture kinds lives inside one look, never as a change of look;
   - **motion check**: render a start, middle and end frame of every shot; any shot whose middle and end frames are near-identical is a static hold to fix.
   DC-02's v3 met the variety numbers and still scored 2 to 3 of 5 on movement and style in the in-motion side-by-side: charts held still for 6 to 10 s, photos only had slow pushes, and bright clean-room photos and purple cards clashed with the dark world ("an infographic deck").
4. **Stills against the reference** (addendum A8): our stills sheet next to frames from the three side-by-side moments of the reference; a checker lists the worst differences (variety of picture types, real footage share, repetition). Fix before the full render. Use it for counts (repetition, picture kinds, real-imagery share, frames lost in black, cut or overlapping text). Its style advice is weak: two DC-02 stills judges gave opposite advice on light cards, and stills cannot show movement, the main gap found in motion. The style gate is the in-motion look pilot (step 5b), before the full render; step 9 only confirms it on the final file.
5. **Mix** (PDF section 13): `assemble_narration.py` (takes, gaps, planned pauses), `build_music_bed.py` (2 to 4 music cues chosen from a listening map, crossfaded, never dead air at a handoff), the approved `mix_hook_ride.py` settings, `voice_clarity.py` at least 18 dB per sentence, optional effects with `mix_sfx.py`. A fresh listener hears the mix (as a black-picture mp4, with a hearing check) and lists problems with times; stop after the points two listeners agree on. This runs on the master BEFORE packing the render (record `mix.listener_master_sha256`), so a mix fix never needs a re-mux.
5b. **Look pilot before the full render (SOP v2, 2026-12-18 audit).** Judge the look on a short piece, never on the whole video: render the hook (0 to 40 s) plus two body stretches (a 2D stretch and a stretch where parts meet), about 90 s in all, on Colab with `--range` (about 20 minutes a round). Run the in-motion side-by-side (step 9's method) on it against 2+ channels; iterate until every row is 4 or more (PDF section 15 check 4: below 4, write the cause, fix, score again), then the owner watches the hook. Only then pack the full render. The hook is tier A: no flat shot types in 0 to 40 s (charts, 2D sections, maps, cards, 2D collisions, procedural textures such as the molten Voronoi core); one continuous, bright 3D look. Upgrading a template in the pilot (globe light, cutaway material, camera move) upgrades every shot that uses it. `scripts/episode_gates.py --before render` refuses without the preview record (Gate 4a) and the mix listener on the current master. Why: DC-02's look was first judged in motion after a 2-hour render and scored 2 of 5 on picture against Astrum. **SOP v3 (2026-12-19):** a first look pilot on the voiced hook runs before the body is voiced (MARKET-GATES gate 4a), no waiver; every new signature picture (cutaway, impact, orbit, hero globe) gets a first still compared with a reference frame before frames are rendered; after a failed side-by-side the next pass fixes the named style gaps first, and error fixes do not count as a re-score. `episode_gates.py` (sop_version 3) also blocks: text in the hook, no hero clip (`"hero": true`) in the hook, music cues outside 2 to 4, shot changes inside a spoken word, and a Gate 4b verdict on a different file than the final.
6. **Render on Colab, never on the owner's PC** (owner, 2026-12-17): free disk of 3 GB or more first, then `pack_remotion_colab_job.py` (record the shot list and master sha256 in GATES.json `render`), then `colab/remotion_render_job.py` without Google Drive. The job picks a GPU mode only if 12 globe test frames match a software reference at 38 dB or more; `--gl swangle` forces software when in doubt. After download, check several globe shots at 100% crops against local stills (runbook lesson 51) before calling the render clean.
7. **Check the downloaded file before anyone watches it:** `scripts/check_flash_frames.py` must find 0 runs (a GPU mode once wrote 263 corrupted frames into an 86 s pilot). Then master on the file (PDF section 13): measure with `ebur128=peak=true`, apply gain and limiter once into `<ID>_FINAL_1080p24.mp4`, measure again; never re-process the same file. `scripts/audit_episode_hygiene.py` for format and loudness; it is never a style verdict.
8. **Checkers** (PDF section 15 check 6, addendum A4 and A6): one checker per PDF section 15 row, each with only its own job (a row's checker may get the file in chunks of about 100 s), plus story and facts on the script. They return problems with times. Fix, re-run, three rounds at most.
9. **Side-by-side before upload, confirming the look pilot** (addendum A4 points 5 and 6): three matching moments (hook, a 2D stretch, a stretch where parts meet) back to back with references from at least 2 winning channels, not one (`../kich-ban-dizzy-cosmos/references/MARKET-GATES.md` gate 4), using `make_sound_on_pair.py --blind` for the checker. A checker that can hear writes the five worst differences and the 1 to 5 table; any part under 4 is fixed and re-checked. If the gap is the mix of picture types (too little real footage, no hero shot), fix the mix, not the polish. Then the user watches the same pairs without `--blind`, ideally once on a phone and once on headphones (PDF section 15 check 3). **No upload and no "ready" claim before the user's yes.**
10. **Deliver** (PDF section 17): the file and where it is, three thumbnails, title, description, sources and credits, captions from the exact script, chapters, a pinned comment, what was checked and what wasn't. The three thumbnails are final renders (the hero 3D still or a clean composite, checked at phone size), not Gate A drafts.
11. **Learn after upload** (the step that turns one video into a better next one): turn on YouTube's thumbnail Test & Compare with the three thumbnails. At 48 hours and at 7 days, read click-through rate, the share still watching at 0:30 (Intro), the retention curve's drops with their times, average view duration, and the most-liked comments; run `skill-channel-doctor` on them. Write what changes in the next episode (one change at a time where possible) into that episode's build log before its script starts.

## 4. Context

Heavy media work (Colab browser loops, video watching, many-page PDF reads) goes to sub-agents that return short problem lists (addendum A6).
