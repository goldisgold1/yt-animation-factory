# Dizzy Cosmos style sheet v7 (DRAFT, 2026-12-19; stage 2 of the style lock; not approved: needs the owner's yes on each match test)

Owner, 2026-12-19: develop the channel's style after studying Primal Space (20 videos) while keeping The Space Race as the
benchmark. Evidence: `reference_study/PRIMAL_SPACE_STYLE_STUDY_2026-12-19.md` (20 videos, picture and words; sound NOT heard yet).
`STYLE_SHEET.md` stays the source of truth until these settings pass their match tests; then they move there (PDF section 3 step 6).

## The recipe
- Story, topics, pacing, voice target: The Space Race (unchanged benchmark; DC-02's script held up against it).
- Picture craft: Primal Space (one palette per episode, hero objects in 3D, white line diagrams, sparse labels, in-world transitions).
- Our signature: **the cut-open world**. Every episode opens its planet or moon at a key moment and the thumbnail shows it.

## The five things that matter most (PDF section 3; from the finished study, stage 1 of `LOCKED_WORK_ORDER_v7.md`)
1. Dark base, matte objects, rare colour: about half of each frame black or deep navy; matte white, grey and gold objects; saturated colour about 10%, one warm orange or one cool cyan accent.
2. 3D carries the story (about 60% of story time): one hero object per shot, 45 to 75% of frame height, one hard key, near-black shadow side, rim light, a visible light source or blue glow.
3. Slow camera, the object acts: one slow constant move per shot, one small object action, depth from dust, haze or depth of field, cut while moving.
4. Almost no text: one label or one readout at a time, thin words and bold numbers, about 5 to 7% of frame height.
5. Real proof shown as objects: NASA photos as framed cards on dark blue with thin diagonal light lines, short archival, flat 2D diagrams for insides and orbits.
Our signature on top: the cut-open world in the hook and the thumbnail.

## Hero objects (Blender on Colab, reusable rigs)
| # | Hero | Rig | Status |
|---|---|---|---|
| 1 | World turning into light (its famous feature rotates into the sun) | planet rig: USGS/NASA map + colour ramp + terminator | built for Pluto (`colab/dc03_hero_shots.py`, pluto_hero_turn) |
| 2 | The cut-open world (slice removed, layers inside) | cutaway rig: half-annulus layers, fill light | built for Pluto (pluto_cutaway_ocean) |
| 3 | The spacecraft that visited, flying past | spacecraft rig: NASA 3D model, product lighting | to build (New Horizons) |
| 4 | Surface close-up, low over the ground | terrain rig: DEM + albedo, long shadows | to build |
| 5 | Cross-section diorama, a block of ground with one measured label | diorama rig | to build |
Rule: the hook opens on hero 1 or 2; render the hero stills first and compare with a reference frame before frames (lam-video 3D rules).

## Ten rows (PDF section 3), from the finished study (evidence: `reference_study/PRIMAL_SPACE_STYLE_STUDY_2026-12-19.md` rounds 1 to 8, `reference_study/SHOT_TABLE_PRIMAL_VOYAGER.md`)
| Row | Setting | Basis |
|---|---|---|
| Basics | 16:9, 1080p, 24 fps (ours; theirs 30); 9 to 13 min, 8-minute floor | MEASURED: their median 9:19 (20 videos); floor is the owner's rule |
| Look | Black `#0B0A0B` and deep navy `#0D1D38` base (about half of every frame dark); matte greys `#666467`, `#A5A19C` and near-white `#E9E8E6` objects; accents orange (flames, labels) and cyan (glows), together about 10% of pixels; photo and explainer backdrop: dark blue with thin diagonal light lines | MEASURED: k-means on 6 space videos (round 7); backdrop OBSERVED |
| Light | One hard key from one side, near-black shadow side, rim light, a visible Sun point or blue glow behind; studio cutaways: soft top light, soft floor shadow, backdrop falling off to black; matte surfaces | OBSERVED (round 8) |
| Characters | Look A (space hardware): none, objects are the characters. Look B (history): posed 3D human figures in dim rooms (desk, handshake, mission control), faces half lit or at a distance, barely moving; a crowd of white mannequins with one figure in colour for "one person among many" | OBSERVED (Voyager; Ivy Bells round 9) |
| Camera | One slow move per 3D shot (push, pull, dolly along, or slow orbit that shows new sides), constant speed, no ease-in, no shake; optional slow-down in the last second; depth of field | OBSERVED, 30-frame sheets (rounds 5 and 6) |
| Cuts | Hard cuts while the camera still moves; mean shot 4.5 s (range 1.7 to 8.6 s across 20 videos); 3D shots hold 2 to 10 s; photo cards and archival shorter | MEASURED (measure20.json), OBSERVED |
| Movement | The object acts inside the slow frame: one small action per shot (thruster puff, light pulse along a cable, colour change, craft drifting past); energy from dust streaks, light shafts, glare | OBSERVED (rounds 5 and 6) |
| Text | Look B adds: map place labels in condensed stencil-like white caps about 5.8% of frame height (MEASURED), person names in two lines of big condensed caps about 17% (OBSERVED), one phrase circled in a document. Both looks: one label or one readout at a time; thin geometric sans for words, bold for numbers (Montserrat-like: GUESS); label word about 6% of frame height, number about 5%, right-aligned about 14% from the edge; part labels about 3% with a thin leader line; date tag thin plus bold; about 4 text moments in 2.5 min | MEASURED sizes (round 8), OBSERVED counts (shot table) |
| Sound | Deferred by the owner (stage 4b): not heard yet | open |
| Story | Owner 2026-12-19: space history stories told the Primal Space way (a real mission, the people, the problem, how it was solved). Hook names the famous object over a real photo or hero render, a date tag, then a fast montage, then the 3D hero by about 0:20; numbers as single readouts; the ending pays off the opening image | OBSERVED (Voyager shot table, 3 hooks) |

## Two looks, one channel (owner, 2026-12-19)
- **Look A, space hardware** (Voyager video): black and navy base, matte white and grey 3D objects, orange or cyan accent, photo cards on dark blue with diagonal light lines, flat 2D diagrams.
- **Look B, history and people** (Ivy Bells video): charcoal teal `#1A1F21` and warm near-black base, red-orange `#C04122` maps on a charcoal grid with white dots and drawing paths, teal-tinted 3D scenes with light shafts, dim 3D rooms with figures under one warm lamp, real portraits with big condensed caps names, archival film. Picture mix in their video: rooms 26%, maps 23%, tinted 3D 15%, portraits 9%, archival 7%.
- How they combine in one episode: Look A for the machines and the science, Look B for the people, the places and the timeline. Shared rules: slow camera, the action is inside the frame, one label at a time, dark base, rare saturated colour.

Reference frames (private study, outside git): `C:/Users/Administrator/Videos/spacerace_study/primal_space_study/reference_frames_v7/` (cutaway, orbit diagram, readout, spacecraft, hook date tag, part label, photo card, flat 2D). Each still we make is checked beside the closest one.

Picture mix to plan against (MEASURED on the Voyager story part, 447 s): 3D renders 60%, flat 2D diagrams 18%, real photo or data cards 12%, archival film 5%, stock 3%.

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
Steps skipped before the stills were called match tests: shot table (now done for Voyager 0:00 to 2:30, `reference_study/SHOT_TABLE_PRIMAL_VOYAGER.md`), movement frame sheets (now done for 2 shots; they overturned the swoop rule), sound pass (open, needs Gemini), three test frames with reasons, black and white comparison, 3 to 5 s movement test, and the required private 1:1 rebuild of one reference moment (PDF step 5). The four stills are PDF steps 2 to 3 only, not match tests.
