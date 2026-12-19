# Dizzy Cosmos style sheet v7 (DRAFT, 2026-12-19; not approved: needs the owner's yes on each match test)

Owner, 2026-12-19: develop the channel's style after studying Primal Space (20 videos) while keeping The Space Race as the
benchmark. Evidence: `reference_study/PRIMAL_SPACE_STYLE_STUDY_2026-12-19.md` (20 videos, picture and words; sound NOT heard yet).
`STYLE_SHEET.md` stays the source of truth until these settings pass their match tests; then they move there (PDF section 3 step 6).

## The recipe
- Story, topics, pacing, voice target: The Space Race (unchanged benchmark; DC-02's script held up against it).
- Picture craft: Primal Space (one palette per episode, hero objects in 3D, white line diagrams, sparse labels, in-world transitions).
- Our signature: **the cut-open world**. Every episode opens its planet or moon at a key moment and the thumbnail shows it.

## The five things that matter most (PDF section 3)
1. One palette per episode: a dark base (black for hardware, deep navy for orbits) plus one accent taken from the world itself.
2. Four to six hero objects per episode carry the video (list below); everything else is simple and clean.
3. The cut-open world in the hook and on the thumbnail.
4. One short label at a time, plus at most one live readout; never sentences on screen; no text in the first 40 s except a small date or place tag.
5. Transitions inside the world: push into a NASA photo, a screen or a poster.

## Hero objects (Blender on Colab, reusable rigs)
| # | Hero | Rig | Status |
|---|---|---|---|
| 1 | World turning into light (its famous feature rotates into the sun) | planet rig: USGS/NASA map + colour ramp + terminator | built for Pluto (`colab/dc03_hero_shots.py`, pluto_hero_turn) |
| 2 | The cut-open world (slice removed, layers inside) | cutaway rig: half-annulus layers, fill light | built for Pluto (pluto_cutaway_ocean) |
| 3 | The spacecraft that visited, flying past | spacecraft rig: NASA 3D model, product lighting | to build (New Horizons) |
| 4 | Surface close-up, low over the ground | terrain rig: DEM + albedo, long shadows | to build |
| 5 | Cross-section diorama, a block of ground with one measured label | diorama rig | to build |
Rule: the hook opens on hero 1 or 2; render the hero stills first and compare with a reference frame before frames (lam-video 3D rules).

## Ten rows (PDF section 3), from the 20-video study
| Row | Setting | Basis |
|---|---|---|
| Basics | 9 to 13 min, 16:9, 24 fps (ours), 1080p | their median 9:19 MEASURED; our 8-minute floor |
| Look | Dark base (about 40% of each frame near-black), low saturation, one accent; 3D about two thirds of the runtime | MEASURED luminance and darkness; share OBSERVED |
| Light | One hard key light, deep shadows, product-shot lighting on dark or studio backgrounds | OBSERVED |
| Characters | None; objects are the characters | OBSERVED in their space videos |
| Camera | Slow dolly, push-in, gentle orbit; holds on the hero | OBSERVED |
| Cuts | About one picture every 4 to 5 s, but hold the hero longer; pace is not the lever | MEASURED median 4.5 s, range 1.7 to 8.6 s |
| Movement | Smooth, no bounce; small object animations (line draws, label pops, readout counts) | OBSERVED |
| Text | One short label (thin sans or condensed caps) with a leader line; small date and place tags; one readout | OBSERVED |
| Sound | NOT HEARD yet: to fill after the sound pass (voice, music, effects, quiet moments) | open |
| Story | Line 1 names the object over its hero render; line 2 the paradox; by about 0:30 the promise ("we built it inside and out to show you") | OBSERVED in 3 hooks |

## Match tests before any episode uses this (recreate-animation-style step 4; each needs the owner's yes)
1. Cutaway: our Pluto cutaway frame next to a Primal Space cutaway frame.
2. Flat diagram: an orbit or map in our palette next to their Apollo orbit frame.
3. Label and readout: one label and one live readout next to their Apollo velocity readout.
4. Transition: push into a NASA photo becoming the next scene, 3 to 5 s, next to theirs.
5. Hook sound: after the sound pass.

Never copy their scenes, models, fonts as-is, names or lines (PDF section 4).

## Match test log
- 2026-12-19, test 1 (cutaway), round 1: our Pluto cutaway vs Primal Space "Surviving Venus" 1:32. Three biggest gaps: no single bold label on one filled section; floats on flat black (no studio depth); thin flat materials. Files: `Videos/spacerace_study/primal_space_study/match1/`.
- Round 2: lit core (slice key light), teal textured ocean, textured ice, soft studio glow behind, one bold label with a leader line ("OCEAN?") added in finishing. Sent to the owner; waiting for his yes or his list of differences. Still open: cut edges have no thickness or bevel.
- 2026-12-19, test 2 (orbit diagram) and test 3 (label plus readout), round 1 stills, made locally on the PC with PIL (no Colab). Refs: Primal Space Apollo 0:14 and 1:06. My own read of the gaps: test 2 needs a deep blue paper texture and hand-drawn, thicker orbit lines that cross; test 3 needs their dark blue backdrop instead of black, and a thinner label typeface. Sent to the owner for his verdict. Files: `Videos/spacerace_study/primal_space_study/match23/`.
- Test 2 round 2 (same day): navy paper texture, hand-drawn wobbly lines, a second crossing path, thinner label font. Sent. Remaining gap I can see: our grain is finer and noisier than their soft crumpled-paper look; lines a little dim after darkening.
- Test 3 round 2 attempt: putting a blue backdrop behind the planet in post also turned Pluto's shadow side blue (the mask cannot tell night side from space). Fixed the same day on the PC by masking Pluto by its fitted disc instead of brightness, shrinking it to the left third and lifting the night side to deep navy. Sent. Remaining gap I can see: the night side edge is a hard cut against the blue; a Blender render with a blue world would give a softer rim.
- 2026-12-19, test 4 (hero spacecraft), round 1: NASA New Horizons glb in Blender (Cycles on L4, 3 stills in 30 s, `colab/dc03_spacecraft_hero.py`), navy haze and blurred dust added in finishing. Ref: Primal Space Voyager 1:04. Gaps I can see: their camera is low and tilted with the craft smaller in frame, ours is near straight-on and big; their dust streaks with motion; our gold foil still reads brighter and more yellow than their matte finish. Sent to the owner.
- Correction from the study: their spacecraft are not in a studio. Black or navy space, a soft blue glow, blurred dust. The studio floor look is only for opened-up objects (Venus lander).

## Owner decision, 2026-12-19
The owner set the direction: our style is inspired by Primal Space, not a copy of it. So no 1:1 clone and no rebuild of their moments as a target. Match tests now ask "is ours at their quality level, in our own look?", not "is it identical?". Our own look stays: Space Race story and pace, Primal Space level of craft (clean 3D, matte materials, soft haze, slow drifting 3D camera, energy from dust streaks), and our signature, cut-open worlds.

## Audit against Flodit PDF section 3, 2026-12-19 (owner caught it)
Steps skipped before the stills were called match tests: shot table (now done for Voyager 0:00 to 2:30, `reference_study/SHOT_TABLE_PRIMAL_VOYAGER_0-150.md`), movement frame sheets (now done for 2 shots; they overturned the swoop rule), sound pass (open, needs Gemini), three test frames with reasons, black and white comparison, 3 to 5 s movement test, and the required private 1:1 rebuild of one reference moment (PDF step 5). The four stills are PDF steps 2 to 3 only, not match tests.
