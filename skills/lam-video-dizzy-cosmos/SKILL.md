---
name: lam-video-dizzy-cosmos
description: Video production skill for Dizzy Cosmos (@DizzyCosmos, benchmark @TheSpaceRaceYT, branch niche/dizzy-cosmos), v6. Covers the channel's match tests and pilot, then per-episode shot plan, 3D on Colab, 2D motion graphics, archival, compile with real hard cuts and dissolves, sound mastering, technical checks, and the sound-on side-by-side with the user before any upload. Style values live only in niches/dizzy-cosmos/STYLE_SHEET.md.
---

# Dizzy Cosmos Video Skill (v6)

Read first, every time:
1. `../../niches/dizzy-cosmos/STYLE_SHEET.md` (the only home of colours, voice, music, cut types, shares of runtime).
2. `../recreate-animation-style/SKILL.md` and `references/DOCUMENTARY-ADDENDUM.md`, and the PDF sections they point to.
3. `../../niches/dizzy-cosmos/2D_REBUILD_PLAN.md` for any 2D work.
4. `../../niches/dizzy-cosmos/06-LICENSE-MANIFEST.json`, `../kich-ban-dizzy-cosmos/SKILL.md`, `../skill-brand-armor/SKILL.md`.

Output format: style sheet section 7.

## 1. Channel setup (once per style, before any episode)

The style sheet's status says what is approved. Anything "not approved" is done here first, in this order (addendum A1 to A3):

1. Re-study three reference videos in full with sound and fill the style sheet.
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
- New hero shots only when the hook or thumbnail needs one. Render a 1080p still first and compare it with the reference 3D frame before rendering frames (PDF section 7, "make the first still count").
- Colab: the user's Colab Pro+ account, the best GPU available (A100, else L4; never settle for T4 without saying so), `OPENIMAGEDENOISE` on L4, confirm the file saved to Drive, then `from google.colab import runtime; runtime.unassign()` so no compute units burn idle.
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

## 3. Per-episode production

1. **Radio cut first** (`kich-ban-dizzy-cosmos` stage 6): approved voice, one take, native speed, `words.json`.
2. **Shot plan** `02-SHOT-LIST-<ID>.json` from the line plan in `03-HINH-<ID>.md`: each line's key word gets its picture on cue, a named list shows each item as it is said, the cause comes before the reaction (PDF section 5). Each shot sets `transition_out`:
   - `{"type": "cut"}` for a hard cut (also the default when `transition_out` is missing),
   - `{"type": "fade", "dur_s": 0.5}` for a dissolve,
   - `{"type": "fadeblack", "dur_s": 0.8}` for a dip to black.
   Use the cut types measured in the style sheet's Cuts row. Hard cuts between parts unless the style sheet says otherwise.
3. **Mix** (PDF section 13): one music bed that fits, effects lined up with their actions at the loudest point, voice clarity at least 18 dB per line and 14 dB per 0.05 s above 250 Hz measured on the stems. The mix ends 1.2 to 1.5 s after the last word and is exactly as long as the shot list.
4. **Compile the draft:** `python scripts/compile_dizzy_cosmos_episode.py --shot-list <episode_dir>/02-SHOT-LIST-<ID>.json --audio <mix>.wav --out <episode_dir>/draft.mp4`. It refuses an audio file that doesn't match the shot list and a shot whose source is too short. It also writes a manifest, contact sheets and `cold_watch_chunks/` (100 s pieces with sound).
5. **Master on the file** (PDF section 13): measure `draft.mp4` with `ebur128=peak=true`, apply the gain and the 192 kHz limiter once from `draft.mp4` into `<ID>_FINAL_1080p24.mp4`, measure again, and re-check voice clarity. Never re-process the same file. (Mastering the WAV before the encode is how DC-01 shipped at +0.4 dBTP.)
6. **Technical check:** `python scripts/audit_episode_hygiene.py --mp4 <final> --shot-list <shot list> --text <01-SCRIPT> <05-PACKAGE> --words <words.json> --voice-offset <s>`. Measured on the file; it also lists what it did not check. It is never a style verdict.
7. **Checkers** (PDF section 15 check 6, addendum A4 and A6): one checker per cold-watch chunk covering every row it can see and hear, plus story and facts on the script. They return problems with times. Fix, re-run, three rounds at most.
8. **Side-by-side before upload** (addendum A4 points 5 and 6): three matching moments (hook, a 2D stretch, a stretch where parts meet) back to back with the reference using `make_sound_on_pair.py --blind` for the checker. A checker that can hear writes the five worst differences and the 1 to 5 table. Then the user watches the same pairs without `--blind`, ideally once on a phone and once on headphones (PDF section 15 check 3). **No Drive upload and no "ready" claim before the user's yes.**
9. **Deliver** (PDF section 17): the file and where it is, three thumbnails, title, description, sources and credits, what was checked and what wasn't.

## 4. Context

Heavy media work (Colab browser loops, video watching, many-page PDF reads) goes to sub-agents that return short problem lists (addendum A6).
