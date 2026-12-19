# DC-02 full episode build log (started 2026-12-17)

What was done for the full episode after the pilot, in order, with where each result lives. Files under `Videos/spacerace_study/` are outside git.

## Script

- `01-SCRIPT-DC-02.txt` (v2, about 1,560 words). The approved hook is kept word for word, so its recorded take is reused.
- Two independent fresh Gemini fact traces against the research pack (`Videos/spacerace_study/script_judge_dc02*`): 9 then 4 claims fixed (hedges on model results, the field "with an Earth-like dynamo", potassium against thorium, hit-and-run as the long-held idea, the accelerometer's role). Derived numbers and new sources are in the research pack, finding 12.
- A fresh retention read moved the core reveal from about 4:50 to about 2:00 (the hook already says "mostly metal"), cut signposting lines, and tied the ending back to the diamond estimate.
- `script_human_audit.py`: PASS. No dashes.

## Voice

- 5 takes split at chapter breaks (`Videos/spacerace_study/dc02_voice/body_01..05`), Ash `VU16byTywsWv5JpI8rbc`, `eleven_v4`, stability 0.45, `[warmly]` at the start of each take; 8 min 12 s; 4,241 credits (4,176 left). Settings and exact text per take in `KEY.txt` there. Voiced by Gemini chat "I" (a fresh `ask-fresh` chat cannot use the ElevenLabs plugin).
- Word check: `scripts/check_take_text.py` (new) on every take; the flags were Whisper spellings. Ear check by a fresh Gemini on short clips (as black-picture mp4: it cannot hear mp3): "a third as wide as" said correctly, "we've visited" comes out as "we visited" (meaning unchanged), names pronounced cleanly (Arecibo, BepiColombo, MPO, Mio). No retakes.

## Soundtrack

- Tools (new, tested in `tests/test_episode_audio_tools.py`): `assemble_narration.py` (hook + takes, each at -16 LUFS, planned gaps, optional extra pauses at sentence breaks), `build_music_bed.py` (music cues on part or word times, crossfades, loops, per-cue gain, planned silences), then the approved `mix_hook_ride.py` settings and `voice_clarity.py`.
- Music arc chosen from a fresh Gemini listening map of 8 YouTube Audio Library tracks (`Videos/spacerace_study/music_map/MUSIC_MAP_verdict.txt`; its hearing check matched a measured 10 dB low-end drop at 82 s in Song of Mirrors): Song of Mirrors (hook to the end of the reveal; its beat drop lands on "weigh Mercury"), Singularity (heart and field), Spirit of Fire (shrinking, hollows), Frame-Dragging (diamond; its bloom on "Their answer"), Pulsar (why), silence for "Honestly, nobody knows yet.", Rapid Unscheduled Disassembly (the ending). All logged in `06-LICENSE-MANIFEST.json`, attribution not required.
- v1: 8:51, clarity 18.8 dB PASS. A fresh listener found 5 rough spots (abrupt handoffs, a thin patch, the silence before "Honestly" too short, the ending track loud).
- v2 (`Videos/spacerace_study/dc02_mix/v2/full/DC02_full_mix_v2.wav`, recipe `dc02_mix/rebuild_v2.py`): longer handoffs, extra pauses after the diamond tease, after "jacket", before and after "Honestly, nobody knows yet.", Spirit of Fire +3 dB, ending track -3 dB. 8:55, clarity 18.4 dB PASS. Re-listen check running.

## Picture

- New shot kinds built and checked on stills (inner core, diamond band, libration, gravity map, tug arrows, fieldLines, chart); the round 4 pilot renders the same pixels as before.
- Colab renders of pilot rounds 3 and 4 froze on the first frame of the core-and-Moon shot. Cause: the molten texture blurred 4,200 shapes one by one, which a CPU 2D canvas cannot do in time. Fixed (one blur of a padded layer), picture unchanged (mean difference 0.1 of 255), proven with software graphics (old 158 s timeout, new 12 s). `studio/scripts/time_frame_sw.cjs` now catches this before a Colab job (runbook lesson 18).
- Full-episode shot list: in progress (`studio/props/dc02_episode.shots.json`), built from `03-HINH-DC-02.md` on the v2 word times, with substitutions where a planned NASA image or new kind is missing.

## Assets fetched (owner approved the downloads, 2026-12-17)

- Saved in `studio/public/spacerace_assets/dc02_mercury/` and logged in `06-LICENSE-MANIFEST.json`: PIA18151 (shrinking), PIA16426 (hollows), the NASA 2016 small fault scarps image, a still from NASA SVS 4312 (magnetism; the page has no video), and an NSF public-domain photo of the Arecibo dish (Karen Pearce, NSF).
- Not used: PIA14852 (potassium). Its page credits "Courtesy of AAAS/Science": the journal's figure, not NASA's.

## OWNER DECISION before upload: MESSENGER image licence

The MESSENGER image use policy (read 2026-12-17) says the images are "generally available for non-commercial educational and public information purposes", and also that MESSENGER follows NASA's image guidelines (commercial use allowed without implying endorsement). Whether that covers a monetised channel is not spelled out. It affects every MESSENGER-credited asset: the Mercury globe map PIA17386 (on every 3D Mercury shot), PIA19411 (ice), PIA11412 (departing footage), PIA18151, PIA16426 and the 2016 scarps image.
Options: (a) accept the NASA-guidelines reading and credit everything in full; (b) ask the APL MESSENGER team for written permission; (c) swap the globe map for a USGS Astrogeology MESSENGER global mosaic (USGS products are generally public domain; to verify) and drop or replace the other MESSENGER images. (c) is the lowest-risk path for the most-seen asset.

## Locked soundtrack and first full render (2026-12-17 evening)

- Soundtrack v4 is locked: `Videos/spacerace_study/dc02_mix/v4/full/DC02_full_mix_v4.wav`, 536.69 s, clarity 18.5 dB PASS (plan `dc02_mix/music_plan_v4.json`). Three fresh listeners across v1 to v3; v4 applies the points all of them agreed on (ending track softer with a 5 s tail, a natural decay into "Honestly", no pulse jump after the diamond, the thin patch filled). The owner's sound-on watch decides from here.
- Shot list: `studio/props/dc02_episode.shots.json` (91 shots, 536.69 s), generated by `studio/scripts/build_dc02_episode_shots.py` from the line plan and the v2/v4 word times; stills sheets in `Videos/spacerace_study/episode_stills/`. The real NASA/NSF images replace the stand-ins for Arecibo, the magnetism still, the cliffs map, the young scarps and the hollows.
- Full render job: `Videos/spacerace_study/colab_jobs/dc02_episode_v1.zip` (123 MB), queued on Colab after pilot round 4b, no Google Drive. Output expected in `Videos/spacerace_study/dc02_episode/`.
- Licence gap found while packing: `textures/planet_t1_earth.png` and `planet_t1_mars.png` (from DC-01, used for Earth and Mars discs) are not in `06-LICENSE-MANIFEST.json`. Find their source or replace them before upload.
- Polish after the first render: PIA18151 is a whole-planet map with legend panels (reads as a science figure); crop it to the map or use a closer scarp view.

## Market check on the picture (addendum A8), run late, 2026-12-17

Run after the full render had started (the A8 rule was written that evening). Fresh Gemini on contact sheets: our 91 shot first frames against three Space Race episodes sampled every 9 s (`Videos/spacerace_study/market_check_a8/`, verdict `market_check_a8_verdict.txt`).
- Mix: references 3D 27 to 70%, 2D 14 to 41%, real footage 16 to 34%; ours 3D 58%, 2D 20%, real 10% (no rockets, probes or people). Distinct picture kinds: references 12 to 15, ours about 7.
- Worst: about 66% of shots are a centered ball on black (34 globe, 18 cutaway; runs of 10 and 8); almost no real-world footage, even under BepiColombo; recycled images (ice map 2x, scarp image 3x, near-twin theory slides); charts opening on empty axes; never on the surface; the last third collapses into globes.
- Its 12% "black" count is partly a sampling artifact (first frames of dissolve-ins), not playback.
- Verdict: sound and story on track; picture likely under 4 against the reference, so a picture v2 is needed before upload (A4 point 5). Plan: real NASA mission footage and photos (MESSENGER launch, cleanroom, Mariner 10, mission control, team), 3D spacecraft models, at most 2 globe shots in a row, more picture kinds (surface views, impact sims), charts that open populated, no repeated assets. The full render v1 still serves as the sound and story check copy.

Owner's decision, 2026-12-17 about 23:50: picture v2 includes 3 or 4 Blender hero shots (hook crescent, core reveal, diamond layer, impact; Cycles on the Colab GPU, which does not use Chrome) on top of the real footage and the variety rules.

Owner's decision, 2026-12-17 about 23:15: cancel the v1 render, fix the GPU path and re-render, so the first episode is as good as it can be. The v1 full render (software, about 4.5 h in) was cancelled; the GPU test runs on the freed L4 now; picture v2 is rendered once the footage is approved and the shot list is rebuilt.

## GPU fixed (2026-12-17, near midnight)

`colab/gpu_mode_test.py` on the Colab L4, 240 pilot frames against software: angle-egl on Remotion's default headless shell PASSED (worst frame 37.9 dB) at 79 s against 232 s in software (2.9x faster). Every angle-egl run on Chrome for Testing was corrupted (9.9 to 27.4 dB), including with Remotion's no-GPU-raster switch; vulkan, egl and angle did not start. `remotion_render_job.py` now tries `angle-egl-shell` first and stops testing once a GPU mode matches. A full episode should take about 1 hour instead of 4.5.

The v1 full render had in fact finished (275 min, software) right before the cancel; downloaded in 3 parts by Gemini, 0 flash runs on `scripts/check_flash_frames.py`, sent to the owner's phone (`Videos/spacerace_study/dc02_episode/`). The owner watched it with sound and liked it.

## Footage for picture v2 (2026-12-18)

29 files (237.6 MB) downloaded, prepared and logged (`08-FOOTAGE-READY-DC-02.md`): 8 silent clips (SDO Mercury transits 2016 and 2019, NASA SVS magnetosphere 4954, polar shadowed craters 11184, KSC radar tracking), 15 photos (MESSENGER cleanroom, pad, liftoff, propellant loading, media briefing; Mariner 10 launch, mosaic and flight spare; Solomon's medal; transit at the Washington Monument; a student watching the 2016 transit), NASA gravity map 4258 and topography 30820, the USGS public-domain colour mosaic (4K, 8K, grey 4K) and 665 m elevation map, and the NASA 3D MESSENGER GLB (Draco plus WebP: needs DRACOLoader in three.js).
Rules for using them: skip SVS 4763 AIA 193 (Mercury vanishes) and prefer HMI or AIA 171; SVS 11184 only after its first ~12 s (MESSENGER mosaics before that); the KSC radar clip is 320 px (small inset only, never the Shuttle still at 36 to 39 s of the cut); people photos stay out of the thumbnail.
USGS map: black no-data gaps near the north pole (3.8% of the map). Filling them (inpaint, or a hillshade of the elevation map) did not look right, so globe shots on the USGS map keep the north polar cap out of view; polar shots use SVS 11184 and PIA19411 instead.

## New music for picture v2 (2026-12-18)

Five YouTube Audio Library tracks downloaded by Gemini (owner approved; attribution not required; `library_music/LICENSES.txt`), then mapped by ear by a fresh listener (`Videos/spacerace_study/music_map2/MUSIC_MAP2_verdict.txt`). Only two are cinematic strings and piano: lib9 "Turning Slowly" (Ugonna Onyekwe; piano into cellos and violins, big swell at 1:38, drop to piano and cello at 1:57, drums from 2:16 to avoid) and lib13 "Waiting" (Andrew Langdon; calm piano ostinato, no hits). Not usable despite their library tags: lib10 (downtempo beat with a vocal sample), lib11 (rock band), lib12 (pop-rock with electric guitar). Library tags are not enough: every track is mapped by ear before use.
Voice test: Ash with stability 0.30 and style 0.30 on 22 s of the why chapter (196 credits, 3,980 left), word-checked TEXT MATCH; sent to the owner as current then expressive, waiting for his pick.

## Night of 2026-12-18: voice v2, soundtrack v5, picture v2 and v3, hero shots

- Voice: the owner picked the expressive setting (Ash, stability 0.30, style 0.30). All five body takes re-voiced on his second ElevenLabs account, a pay-as-you-go plan (8,483 credits; the plugin reports that plan as tier "free", which is fine). Files `Videos/spacerace_study/dc02_voice/v2_expressive/`. `check_take_text.py`: three takes TEXT MATCH, five flags in takes 1 and 2; a fresh Gemini ear check of seven clips (flags plus names) heard every word as written. The hook keeps its approved take.
- Soundtrack v5 (`Videos/spacerace_study/dc02_mix/rebuild_v5.py`): the new takes debreathed and re-checked, pauses placed by word, the v4 arc with two changes from the side-by-side: lib13 "Waiting" takes over after the hook's diamond tease (the old bed there was called upbeat electronic), and lib9 "Turning Slowly" replaces lib4 for the core chapter, started so its 1:38 swell lands on "But it means that after billions of years". First build failed the clarity gate ("That's odd." 13.8 dB under Spirit of Fire, "plenty of carbon" 17.5 dB): lib6 to -1 dB, lib1 to -1.5 dB, rebuilt.
- Picture v2 (`studio/props/dc02_episode_v2.shots.json`): 91 shots, real imagery 26%, no text in the hook. Re-timed to the new voice with `studio/scripts/retime_dc02_v2_to_v5.py`: 271 cues, five needed a fix (Whisper spells its / it's and "halfway" differently between takes; found by comparing the next three words at every cue in both takes).
- Stills market check of v2 (fresh Gemini, `Videos/spacerace_study/market_check_a8_v2_verdict.txt`): 2 of 5 on variety, real imagery, polish and eye-hold, 1 on repetition, "not on par". One cutaway and one grey globe fill 47% of frames; no 3D spacecraft; real people and hardware in 7% of frames; sparse dark-navy charts with visible errors; half the pixels near black. Better than v1 (no dead black frames, charts fixed, launches and clean rooms added). So v2 is not rendered; picture v3 is built against that list.
- Hero shots: preview v1 found the crescent black, a sky streak, MESSENGER a black cutout. After one fix round (preview v2): flyover good (craft lit, ground reads cratered), sunrise good (now 7.5 s, contact at 2.5 s), crescent still receives no light at all (measured 0 on the lit limb). One more fix for the crescent rides along with three new Blender shots for v3 (MESSENGER in orbit, MESSENGER low pass, a sunlit horizon glide); if it fails again it is dropped.
- Earth and Mars discs: `planet_t1_earth.png` and `planet_t1_mars.png` had no recorded source (the Mars one looks like a tinted Moon texture). Replaced with NASA public-domain photos cut to discs: Apollo 17 AS17-148-22727 and Viking PIA00407 (`textures/earth_apollo17_as17-148-22727_disc.png`, `textures/mars_viking_pia00407_disc.png`), logged in `06-LICENSE-MANIFEST.json`.
- Hero shots final (Colab L4, 2026-12-18 about 02:00): v3 fixed the crescent. Its real cause was framing geometry (from 5 to 6.5 radii away only a 9 px band of the lit side faced the camera); the phase is now 142 to 128 degrees and every shot runs a light check that stops the render if lit ground comes out black. Installed in `studio/public/spacerace_assets/dc02_hero/`: hero_crescent_rise (8 s), hero_sunrise_limb (7.5 s, contact at 2.5 s), hero_messenger_flyover (8 s), hero_messenger_orbit (8 s), hero_messenger_lowpass (6 s); all 1080p24, 0 flash frames. hero_horizon_glide rendered but not used: its invented close-up terrain reads as grainy dunes, not Mercury.
- Soundtrack v5 clarity: two short expressive lines kept failing the gate because mix_hook_ride's own Whisper split differs from the check's ("That's odd." treated as a gap, so the music rose 3 to 4 dB under it). New `skills/recreate-animation-style/tools/clarity_repair.py` dips the music only under the lines the checker itself fails, until they pass; the v4 levels and the 20.5 dB hold stay as approved.
- Picture v3 (`studio/props/dc02_episode_v3.shots.json`, 86 shots on the v5 timing with the 3.0 s lead): cutaway 6 beats, plain globe 3, real imagery 31%, 20 picture kinds by our count, MESSENGER in 3D, full-frame impacts, five light chart cards. Stills market check (fresh Gemini, `market_check_a8_v3_verdict.txt`): still 2 of 5 on every count (repetition up from 1), "not on par". Its concrete defects are real (a students-at-a-telescope photo under "first orbiters", an unlabelled medal photo with President Obama, a title cut to "BORN FARTHER OU", three beats shown twice, a messy figure crop, the lost launch shot, blurry procedural orange spheres); its style advice contradicts the v2 judge (that one asked for light cards, this one calls them blinding cream slides) and it counts about 7 picture kinds where the list has 20. Decision: one v3.1 pass on the concrete defects (light cards become saturated accent cards), then render and let the in-motion side-by-side and the owner judge; stills judges have stopped moving (2 to 2 across a large rebuild).
- Soundtrack v5 passed clarity (worst 18.5 dB, one 3 dB dip under "That's odd."). Fresh listening check (`dc02_mix/listen_verdict_v5.txt`, unprimed): sound 3.5, story 4 of 5; biggest problem audible stitching at chapter turns (the lib9 swell cut off into Spirit of Fire's drone at 3:52, Spirit of Fire's warbly tail into flat plucks at 5:08, a static drone under the formation ideas, a dry drop before "Honestly") plus the voice brightening on the first sentence of each take (3:53, 6:45). Soundtrack v6 (`dc02_mix/rebuild_v6.py`): lib9 resolves into its 1:57 drop before Spirit of Fire takes over on "Mercury is shrinking"; Spirit of Fire fades before its tail; lib7 "Rapid Unscheduled Disassembly" replaces lib1 for the diamond chapter with its 1:08 swell on "as diamond"; lib13's questioning section (from 1:28) replaces lib3 Pulsar for the formation ideas, with a longer tail into "Honestly". The take-start brightness is the AI voice's ceiling; effects bridges at chapter turns soften it.
- Picture v3.1 (same files; v3 kept as `dc02_episode_v3_pre31.shots.json`): the ten concrete defects fixed (stray photos out, launch back, no cut text, duplicates gone, clean crops, purple accent cards, molten spheres 3, grey globes and horizons 8, real imagery 36.5%, the 2004 KSC clean-room footage as a framed inset). Fresh stills score (`market_check_a8_v31_verdict.txt`): 2 to 2.5 of 5, "a clear step up from V2" but not on par; it still wants human and hardware B-roll beyond the licensed MESSENGER photos and fewer spheres on black. Rendered on Colab (job `colab_jobs/dc02_episode_v3.zip`, 12,838 frames, silent; the soundtrack is muxed on the PC) so the in-motion side-by-side and the owner can judge.
- Soundtrack v6 final (`dc02_mix/v6/full/DC02_master_v6.wav`): clarity PASS 18.7 dB, also with the 35 effects counted as background (`mix_sfx.py` with `studio/props/dc02_episode_v3.sfx.json`). Whisper's sentence split varies between runs, so a line passed in one check and failed in the next; `clarity_repair.py` now holds every run of spoken phrases (found from the voice's energy, inner pauses up to 0.8 s) to the target, whatever split the checker makes. Cost: the music sits 0.7 dB lower under speech and 0.9 dB lower in pauses than the approved v4 (21.0 and 16.3 dB under the voice), the speech-to-pause breathing unchanged. Mastered with `dc02_mix/master_v6.py`: -14.02 LUFS, -1.49 dBTP.
- FINAL v1 FILE (2026-12-18 about 04:15): picture v3.1 rendered on the Colab L4 (angle-egl-shell, frame match 99 dB against software, 37.5 min for 12,838 frames), soundtrack v6 master muxed on the PC: `Videos/spacerace_study/dc02_episode/v3/DC02_episode_final_v1.mp4` (630 MB), phone copy `_phone.mp4` (96 MB) and `phone_parts/` (5 parts under 30 MB, sent to the owner). `audit_episode_hygiene.py`: 7/7 PASS (1080p24, length drift 0.017 s, -14.0 LUFS, -1.4 dBTP, first frame not blank, 5.2 s after the last word, 0 dashes). `check_flash_frames.py`: 0 runs. The render job's own counter said 5: one fast fade-in ramp at 5.4 s and the three impact flashes (single bright frames by design); its counter flags monotonic ramps, the stricter local checker does not. The audit script now reads DC-Episode shot lists (`durationS`) and list-format words files.
- Side-by-side against Space Race, final v1 (blind, one fresh Gemini per pair, same moments as the v1 check, `Videos/spacerace_study/dc02_sbs_v3/`): hook ours 3/3/3/4 (theirs 5/4/5/5; v1 was 2/3/2/3), 2D stretch at 1:19 ours 3/3/2/3 (theirs 4/4/4/4; v1 4/4/3/3), mixed stretch at 7:20 ours 3/3/3/3 (theirs 4/4/4/4; v1 4/4/3/3), order style / picture / movement / story and sound; originality 5 in all three. The hook improved; the body did not reach 4. The three verdicts agree on two problems: movement (charts and diagrams held frozen 6 to 10 s between hard cuts; photos only get slow Ken Burns pushes; the reference keeps parallax and dissolves going) and cohesion (bright white clean-room photos and purple cards against the dark space look read as an infographic deck; the hook still has four looks and an SDO clip with black letterbox bars). Lesson for the SOP: the stills check pushes variety, the motion check punishes clashing looks; the reference gets both by grading every source into one dark look and by never letting a frame sit still. "Charts open populated" (a stills fix) must not mean "charts sit still".
- Music timing bug found by the v3 builder: voice_words.json counts from the first word, the mix starts the voice 3.0 s in. Word-named music cues get the lead from build_music_bed.py, but the plain-number lib9 start did not, so the 1:38 swell landed 3 s before its line; fixed in rebuild_v5.py. `retime_dc02_v2_to_v5.py` has the same gap (v2 only; v3 writes `dc02_episode_v5_words_mix.json` with the lead added).
- Sound effects: `studio/scripts/build_dc02_v2_sfx.py` writes 27 effects on picture events (vault files only, none in the silence before "Honestly"); v3 gets its own copy matched to its shots.
- FINAL v2 FILE (2026-12-18 about 06:30): picture v3.2 (`studio/scripts/build_dc02_episode_v32_shots.py`: one dark grade on every photo, navy blueprint cards, motion in every shot, hook dissolves, same timing) rendered on the Colab L4 (angle-egl-shell, 43 min), soundtrack v6 muxed on the PC: `Videos/spacerace_study/dc02_episode/v32/DC02_episode_final_v2.mp4` (662 MB), phone parts in `v32/phone_parts/` (5 parts, 12 to 23 MB). Audit 7/7 PASS (as v1: drift 0.017 s, -14.0 LUFS, -1.4 dBTP, 5.24 s after the last word, 0 dashes); `check_flash_frames.py` 0 runs. Mux without `-shortest`: it dropped the last 3 frames (the audio is 0.017 s shorter than the picture).
- Side-by-side v3.2 (blind, same three moments, one fresh Gemini per pair, `Videos/spacerace_study/dc02_sbs_v32/`), ours (theirs): hook 3/3/3/3 (5/4/4/4), 2D 3/3/3/3 (5/4/5/5), mixed 4/4/3/4 (3/3/3/3); originality 5 in all three. Against v3: movement up one in the 2D pair, the mixed pair now scores above the reference, the hook flat. Named defects, all fixed in v3.3: the line "two spacecraft slipped into orbit ... weigh this planet from the inside" over the SDO solar transit (a 7 s story mismatch at the hook's climax); a pale halo on airless Mercury's limb; the density chart nearly frozen for 7 s with "generic marbles" (Earth without continents, Saturn without rings); Earth clipped top and bottom beside Mercury, the two lit from different sides; labels ghosting through dissolves ("GRAVITY MAP", "MAGNETIC SORTING?"); no rumble under the night liftoff. Found on the rendered stills, not by the checkers: two different credit lines stacked during 7 dissolves, and NASA's own "Mercury Topography" title and legend inside the SVS 30820 frame.
- Picture v3.3 (`studio/scripts/build_dc02_episode_v33_shots.py`, derived from the finished v3.2 list, same cues and timing): engine options, all opt-in so earlier lists render as before: `textHandoff` (in a dissolve, the old credit and labels leave by the middle and the new ones arrive after it; proved on 16 rendered frames of the 238.8 s dissolve), globe `halo` (0.5 on all 21 globe views), chart markers with a real disc `image`, cloud `bands` and a `ring`, chart `zoomFocus` and `float`. Shots: H6 is BepiColombo's two orbiters drawing their orbits on "two spacecraft slipped into orbit" (no text, the hook keeps none); W1 Earth r 440 and Mercury r 168.5 (to scale), both lit from the viewer's side, push to 1.12; W2 real Earth and Mars discs, banded Jupiter, ringed Saturn, markers sway 5 px, a push that closes in on Mercury and Earth after "only Earth is denser" (centre near the top so the bars grow away from the heading; the first try crowded "5,429" into it); S4 topography push 1.30 to 1.45. 14 stills rendered locally from a trimmed asset folder before the Colab job. Soundtrack v3.3 (`dc02_mix/build_audio_v33.py`): the v6 mix with the liftoff rumble moved into the pause before "You can't drill" and 3 dB up; clarity PASS 18.7 dB with the effects counted as background; master -14.02 LUFS, -1.49 dBTP (`dc02_mix/v6/full/DC02_master_v33.wav`). The SDO 2016 transit is no longer used; the upload pack credits follow the v3.3 cut.
- FINAL v3 FILE (2026-12-18 about 08:20): picture v3.3 rendered on the Colab L4 (angle-egl-shell, 44 min), soundtrack v3.3 muxed on the PC: `Videos/spacerace_study/dc02_episode/v33/DC02_episode_final_v3.mp4` (673 MB), phone parts in `v33/phone_parts/` (4 parts, 20 to 29 MB, sent to the owner; part 2 re-sent with the rumble). Audit 7/7 PASS; `check_flash_frames.py` 0 runs (the job's own counter said 6: intended fades and impact flashes, lesson 25). Every v3.3 fix checked on the rendered frames (orbiters in the hook, Earth inside the frame, real discs on the chart, no topography title, no stacked credit at 239.0 s, no GRAVITY MAP ghost at 115.75 s).
- Side-by-side v3.3 (blind, same three moments, `Videos/spacerace_study/dc02_sbs_v33/`), ours (theirs): hook 4/3/3/4 (4/3/3/4), 2D 4/4/3/3 (4/3/4/4), mixed 3/3/3/4 (4/4/4/4); originality 5. Average of our twelve scores 3.42 (v3.2 3.25, v3 3.0); the gap to the reference 0.33 (v3.2 0.67). The hook ties the reference for the first time. Noise: the mixed moment barely changed from v3.2 to v3.3 but moved a point (4/4/3/4 to 3/3/3/4) while the reference moved 3 to 4, so one checker per pair is worth about plus or minus 1; read the named defects, not single scores. Still named: the cutaway's flat walls and seam, the hero sunrise's flat round glow, a faint halo, a double-planet ghost in the cutaway-to-orbits dissolve, near-still holds on the Earth beside Mercury and the chart (the 5 px sway and slow push read as still), an under-lit MESSENGER in the hero orbit clip, the white credit over the white rocket, the flat 2D impact, and again a silent launch.
- The silent launch, measured: the rumble file sits near -20 dB RMS and fades in over 1.5 s, so at -12 dB gain and 8 dB of ducking it landed near -40 dBFS, about 15 dB under the bed (the v6 one at -15 dB was never audible either). At -2 dB unfiltered it masked "You can't drill into a planet" (clarity 17.6 dB); `mix_sfx.py` now takes a per-effect `lowpass` (test added), and the rumble at 0 dB low-passed at 200 Hz adds 12 dB in the 30 to 150 Hz band over the liftoff with the voice band unchanged (clarity PASS 18.7 dB, -14.02 LUFS, -1.49 dBTP). Final v3 remuxed with it, audit 7/7 again. Other effects at -18 to -23 dB are likely inaudible too; measure them before DC-03 (runbook lesson 34).
- The effects layer was silent (found 2026-12-18 about 09:00 while chasing the launch): measured where each effect lands, 34 of 35 sat 18 to 68 dB under the voice and music, because `gain_db` is relative to each file and the vault's files differ by 40 dB (`paper_slide_warm` peaks at -32 dBFS, `sub_boom_soft` above 0). `mix_sfx.py` now places an effect by `rel_db`, its level against the mix where it lands (tests added); the v3.3 plan uses -4 to -6 for the impacts, the liftoff and the booms, -11 to -15 for ticks, snaps, risers and slides, and low-passes the low hits. Clarity PASS 18.2 dB after turning down the two effects on "Slice Mercury open" at 1:59 (16.5 dB before); master -14.03 LUFS. Measured again in the master: impacts and booms land 5 to 10 dB under the bed, accents 9 to 17, the card slides about 23 (their file is quiet and hits the +18 dB cap). Final v3 remuxed with it (audit 7/7, -1.3 dBTP), phone parts rebuilt; the master with the old silent effects is kept as `dc02_mix/v6/full/DC02_master_v33_quietfx.wav` for a quick revert.
- Side-by-side of final v3 with the audible effects (blind, same three moments, `Videos/spacerace_study/dc02_sbs_v33fx/`), ours (theirs): hook 3/3/3/3 (5/4/4/5), 2D 4/4/2/3 (3/2/4/4), mixed 4/4/3/4 (3/3/3/3). Averages ours 3.33, theirs 3.58 (the round before: 3.42 and 3.75); pooled over both v3.3 rounds we sit about 0.3 under the reference, inside the plus or minus 1 a single checker gives. The effects are heard now (the orbit whoosh in the hook; "well-placed subtle sound effects" in the mixed stretch). Still named: near-still holds on the Earth beside Mercury and the density chart (movement 2), the hook's flat synth bed and the AI voice's even cadence (the accepted ceiling), the cutaway's diagram shading, the sunrise glow, the airless halo. The launch still reads as silent: its rumble is low-passed at 200 Hz to keep the voice clear, a range phone speakers barely play; left as it is. Phone parts with this sound sent to the owner (all 4 replaced).
- Picture v3.4 (`studio/scripts/build_dc02_episode_v34_shots.py`, from the v3.3 list, same cues, timing and soundtrack): the shots checkers kept calling still now move (W1 Earth and Mercury drift toward each other with Mercury turning 10 deg/s and a push to 1.18, Earth r 400 so it never clips; W2 a push to 1.15 centred near the top after "only Earth is denser", markers sway 8 px; W4a the liftoff drifts down 90 px as the camera follows the rocket), the hook's cut-open planet dissolves in over 0.6 s instead of 0.31, and the limb halo is 0.3 (0.15 on the T1 dive). Seven stills checked locally; the first try at the chart's push (1.2, centre y 200) put "MERCURY" on the source line. Packed with the soundtrack so Colab muxes it (`colab_jobs/dc02_episode_v34.zip`, 348 MB) and only the finished file comes back, because the disk had 0.8 GB; final v1's full file and phone copy were deleted to make room (its phone parts kept).
- FINAL v4 FILE (2026-12-18 about 10:05): picture v3.4 rendered on the Colab L4 (angle-egl-shell, 99 dB match) with soundtrack v3.3 muxed on Colab: `Videos/spacerace_study/dc02_episode/v34/DC02_episode_final_v4.mp4` (675 MB), phone parts in `v34/phone_parts/` (4 parts, sent to the owner). 12,838 frames, `check_flash_frames.py` 0 runs, audit 7/7 PASS (-14.0 LUFS, -1.4 dBTP), its sound matches `DC02_master_v33.wav` at zero offset; every v3.4 change checked on the rendered frames. Side-by-side (`dc02_sbs_v34/`), ours (theirs): hook 3/3/3/3 (4/4/4/5), 2D 4/4/4/4 (3/3/3/3), mixed 4/4/3/4 (3/2/3/3); originality 5. Averages ours 3.58, theirs 3.33: the first round where ours is ahead overall, and the 2D stretch's movement rose from 2 or 3 to 4 ("smooth rising chart animation and counting numbers"). The hook stays the weak spot (3 against about 4.3 over the last three rounds); named again: the cut-open planet's flat rim and the crease down its middle, the round sunrise glow, the busy Milky Way, and the 0.6 to 0.9 s dissolves at 0:12, 0:23 and 0:30, which still read as hard cuts (the reference dissolves slowly). Fixes for a later pass, not made: 1.5 s hook dissolves, a cutaway shading pass (rim texture, no seam), one sky for the hook. Final v3's full file and phone parts were deleted for disk (the three checker runs grew Gemini's history by about 0.47 GB and the disk hit 0.12 GB); v3 can be re-rendered from `dc02_episode_v33.shots.json`.
- Picture v3.5, hook only, PREVIEW RENDERED, NOT IN A FULL EPISODE YET (`studio/scripts/build_dc02_episode_v35_shots.py` writes `studio/props/dc02_episode_v35.shots.json`; same cues, timing and soundtrack as final v4; the first 44 s differ): dissolves into H2, H3 and H6 last 1.5 s and into H5 1.2 s (the v4 check heard the 0.6 to 0.9 s ones as hard cuts), H4 stays 0.9 s for the sunrise on the music drop, T1 stays 1.0 s (at 1.5 s the orbits globe and the close horizon showed as two planets); H6's planet starts at H5's last size and place, so the cut-open planet closes up into the whole one (a matched dissolve, checked on four local frames); the hook's Milky Way at opacity 0.08. Not rendered because the disk had 0.84 GB and a cycle needs about 1.2 GB plus about 0.5 GB of Gemini history per check round. To render: `python scripts/pack_remotion_colab_job.py --composition DC-Episode --props studio/props/dc02_episode_v35.shots.json --audio <dc02_mix/v6/full/DC02_master_v33.wav> --output DC02_episode_final_v5.mp4 --zip <colab_jobs/dc02_episode_v35.zip>`, then the same Colab steps as v3.4 (delete the zip once Colab has it). Still open for the hook: the cutaway's look (flat rim, the crease where the two cut faces meet) and the hero sunrise's round glow.
- v3.5 hook preview (2026-12-18 about 10:50): with 0.64 GB free a whole-episode pack ran out of disk (its working copies need about 600 MB), so `studio/props/dc02_hook_v35_preview.shots.json` is the v3.5 list cut at 60 s (shots H1 to I3) and was packed with the first 60 s of `DC02_master_v33.wav` (job 87 MB), rendered on the Colab L4 with `--gl angle-egl-shell`: `Videos/spacerace_study/dc02_episode/v35/DC02_hook_v35_preview.mp4` (1,440 frames, 0 flash runs, sound identical to final v4's first minute at zero offset), phone copy `_phone.mp4` (26 MB) sent to the owner to compare with part 1 of final v4. Not checked by a Gemini checker (each run adds about 0.15 GB of Gemini history and the disk had 0.44 GB); the owner's sound-on comparison decides. `colab/remotion_render_job.py` now takes `--range A-B` (render frames A to B, audio trimmed to match) for a preview of part of a full list. To put v3.5 into the episode, render `dc02_episode_v35.shots.json` in full with `DC02_master_v33.wav` (needs about 1.3 GB free on the PC).
- FINAL v5 FILE (2026-12-18 about 11:56): the full episode with the v3.5 hook, rendered on the Colab L4 (angle-egl-shell) with soundtrack v3.3 muxed on Colab: `Videos/spacerace_study/dc02_episode/v35/DC02_episode_final_v5.mp4` (682 MB). 12,838 frames, 0 flash runs, audit 7/7 PASS, sound identical to final v4 at zero offset, and the body after the hook bit-identical to v4 (PSNR infinite at 2:00, 5:00 and 8:00). Phone parts in `v35/phone_parts/`; only part 1 differs from v4's, so only part 1 was sent. Disk made by deleting my own superseded files (the v4-era mix folder, the first mix's stems, old listening checks, scratch binaries, the hook preview's full-size file), not the owner's Gemini history. Not run: a Gemini side-by-side of v5 (disk). The owner picks v4 or v5; the upload pack's credits, chapters and captions fit both.
- Speckle on Mercury (owner, 2026-12-18 about 12:00: "not that HD, blurry"): v3.2 to v5 were rendered on the Colab L4 in angle-egl-shell, which drew the globe's crater relief as speckle (reduced float precision: the relief's one-texel steps, about 0.0004 in UV, fall under the 16-bit float spacing near 0.5); software and the PC's Intel GPU render it clean. The render job's GPU test compared only frames 0 to 119, the Blender crescent clip, so it never saw a globe. Fixed: the globe renderer asks for precision highp; `pack_remotion_colab_job.py` writes `test_at` (up to 4 globe shots, or `--test-at`) and `remotion_render_job.py` tests GPU against software on those frames; the packer drops its slim asset copy after bundling (the disk peak was three copies). Also added: globe `reliefSmooth` (off). The T1 dive stays soft: the 4K map is stretched about 2.5x there. Final v6 (v5 with the fix) is with Gemini for Colab.
- Market check on the voice, same tool as the 26 reference videos (`measure_reference.py` functions on the final voice's word times; the Whisper model was deleted by a Temp cleanup, so no new transcript): first word 3.0 s (median 1.5), speech 191 wpm in the first minute and 193 in the body (172.7 and 184.6), body sentence pause 0.56 s (0.58), hook pause 0.52 s (0.68), pauses per minute in the body 18.0 (10.8, range 7.5 to 13.2), loudness range 3.3 LU (3.2). We pause almost twice as often as the reference, which matches the checkers' "even, segmented" voice.
- Market check on the script (`Videos/spacerace_study/script_market_dc02/verdict.txt`, a fresh Gemini on our script with real times against four reference transcripts: Jupiter, Europa, Io, Pluto): hook 2 against 4.3, mystery and open loops 2 against 4.3, pacing of reveals 4 against 3.6 (ours better: a new surprise every 24 s), humour 2 against 3.9 (0.22 jokes a minute against 0.46, none before 6:15), payoff 2 against 4.3 (ends on "nobody knows" and 50 s of mission dates). Top fixes it named: one hook that lands the promise by 0:30 and no ice detour at 0:44 to 1:20; an ending that answers or flips the opening question; one causal arc for field, shrinking and hollows; one bold diamond number; 2 or 3 dry asides before 5:00 and vivid comparisons for 430 C, the 500 km offset and 50,000x. One checker reading text (it cannot hear the approved music swell); real retention comes after upload. Earlier script checks (fact traces, a retention read, the text audit) never compared the script with the market variable by variable.
- Upload pack completed for final v3: the chapters are the cut's real shot starts (0:00, 1:22, 1:55, 2:30, 2:58, 3:52, 4:36, 5:09, 6:44, 7:45), and `10-CAPTIONS-DC-02.srt` holds the exact script timed from the final voice (`skills/recreate-animation-style/tools/make_captions.py`, tests added: 169 captions, two lines of 42 characters at most, 0.9 s or longer, no overlaps, text identical to `01-SCRIPT-DC-02.txt`).
- Disk: the PC ran down to about 0.5 GB several times this night. Deleted (all rebuildable): the first episode render and its phone copies, final v2 (never sent; re-render from `dc02_episode_v32.shots.json`), job zips, Remotion bundles in `studio/out/`, pair clips of the earlier side-by-sides (verdicts and keys kept), temporary mixes. Not touched: about 35 GB of Gemini conversation history under `.gemini/antigravity` (every checker run and the Colab chat store their videos there; the Colab chat alone is 552 MB).

## Side-by-side against Space Race (addendum A4 point 5), v1, 2026-12-18 about 00:10

Three blind pairs against FXF-nD4U5zk (Jupiter), one fresh Gemini checker each (`Videos/spacerace_study/dc02_sbs/`; ours was clip A in all three). Scores ours (theirs):
- Hook (0:00 to 0:40): style 2 (5), picture 3 (4), movement 2 (5), story and sound 3 (4). Worst: clashing looks in 40 s (flare 3D, NASA still with yellow callout, textbook cutaway, neon orbit lines), a nearly static opening planet, five abrupt cuts, cramped pauses; theirs is one textless cinematic look with slow dissolves and parallax.
- 2D stretch (ours 1:19, theirs 9:00): style 4 (4), picture 4 (3), movement 3 (4), story and sound 3 (4). Static holds, muddy dissolves, an upbeat electronic bed, no sound accents.
- Mixed stretch (ours 7:20, theirs 3:36): style 4 (4), picture 4 (3), movement 3 (4), story and sound 3 (4). Slide-deck text, a 6 s still that reads frozen, 17 s on one globe, a polite music bed; theirs grounds the story in archival people.
- Originality 5 (pass) in all three.
Under 4, to fix before upload: the hook's look and movement, movement and pace everywhere, story and sound everywhere (music energy, sound effects; the AI voice is the accepted ceiling). One checker per pair, so act on the named problems more than the exact scores.

## After this video (owner's call, 2026-12-17)

Found 2026-12-17: the goldenbusiness Colab account allows only ONE GPU session at a time ("Too many sessions"), so parallel Colab GPU runtimes are out on this account; parallel parts would need CPU runtimes (untested whether they count against the same limit) or other machines. The GPU path is therefore the main lever: `colab/gpu_mode_test.py` (8 setups matched frame by frame against software on 240 pilot frames) is queued on the L4 right after the episode render.

Speed up rendering before DC-03: (1) split a render into 3 or 4 frame ranges on parallel runtimes, if any can run in parallel, and join them without re-encoding; (2) render each shot as its own clip once and re-render only changed shots on revisions. Also see whether the new `vulkan` or `egl` GPU modes pass the job's frame-match test. The DC-02 full render ran 3 h or more in software mode because angle-egl corrupted frames (worst 18.7 dB vs software) and angle could not start.

## Still to do

1. Pilot round 4 from Colab: flash-frame check, then to the owner (with and without the sound effects layer).
2. Fetch and log the planned NASA images (PIA18151, PIA16426, PIA14852, the 2016 young scarps image, SVS 4312, an Arecibo photo), after the owner's OK to download.
3. The remaining new shot kinds from the line plan, then swap out the substitutions.
4. Sound effects layer for the full episode (`mix_sfx.py`, plan per chapter).
5. Full render on Colab, `check_flash_frames.py`, picture and sound checkers, the owner's sound-on side-by-side, then upload (`09-UPLOAD-PACK-DC-02.md`).

## 2026-12-18: subsystem fixes and the hook rewrite (gates 0 and 1)

- Whisper base.en restored to the Hugging Face cache (141 MB; the cleanup had removed it); loads with local_files_only.
- Gate 2 rebuilt (MARKET-GATES.md): Part A measured with `scripts/measure_script_patterns.py` against 32 winning
  transcripts from 4 channels; Part B two fresh checkers, act only where both agree, then the owner. The earlier
  "share moments, comment prompt, next-video line" checklist was not supported by the niche's data and was dropped.
- Topic method: `skill-topic-hunter/references/TOP-1-PERCENT-SCAN.md` (five tests, 70/30, rank by reach); a helper is
  running the free-plan scan into `reference_study/TOPIC_SCAN_2026-12-18.md`.
- Gate 0 card for the hook from 10 winning openings across 5 channels, and three new hooks: see the v7 section at the top
  of `00B-STORY-SPINE-DC-02.md`. Measured: hook A says 0.40 of the title by 0:15 (market median 0.40; the old hook 0.20).
- Gate 1, round 1: two fresh Gemini checkers, blind (W = C, X = the 2026-12-16 hook, Y = A, Z = B), files in
  `Videos/spacerace_study/hook_gate_dc02/`.
- Gate 1 text rounds 1 to 3 (6 fresh checkers): round 1 ranked hook A first and the old ice-first hook last (both
  checkers); rounds 2 and 3 failed hook A on pull, stakes and ear (round 3 also surprise). The final candidate A4 is built
  from the points all six repeated; the owner decides (story spine, v7 section). Not voiced yet.
- Script study: Space Race's 8 breakouts (9x+) against its 8 weakest (under 3x): slower speech, fewer numbers, shorter
  sentences, more "we", more early stakes, fewer superlatives (MARKET-GATES.md, Part A note). DC-02 is heavy on
  superlatives (2.9 a minute) and light on "we" (1.3).
- Gate 1 blind (2026-12-18): the final hook and the old hook mixed unlabelled into the 10 winning openings, two fresh
  checkers: both ranked hook A4 1st of 12 and the old hook 2nd. Low confidence: the same judges put Kurzgesagt's 22M Moon
  opening 11th; text-only judging favours clean prose over spoken openings that lean on their pictures.
- Gate 2 (full script, two fresh checkers each round against 8 transcripts from 4 channels; Part A measured on 32):
  - Round 1 (v7 draft): below the references on 7 of 8 rows (one question 2 to 3, loops 2 to 3, cadence 2, acts 2,
    payoff 2, drop-off 2; numbers made vivid at 4). Acted on what both named: ice detour cut, theories out of the hook,
    density stall cut, shrinking dispute cut, diamond hedging cut and the chapter ends on the field link, ending
    calendar and "Honestly, nobody knows yet" cut, one Earth payoff line.
  - Round 2: loops and cadence 3, humour at the references; acts, payoff, drop-off 2. Acted on: cut-open reveal right
    after the hook, BepiColombo to the ending, diamond after the field, the origins as a trial (impact, then the hollows
    as the twist, then magnetic sorting), shrinking cut, hit-and-run cut, MPO removed.
  - Round 3 (the last round): cadence 3 to 4 (at), acts 3, humour 3 to 4 (at or above); one question 3, payoff 2,
    drop-off 2. The owner had said to rate against the market rather than ask him and to finish today, so the points
    both round-3 checkers named were applied without a fourth round: the crash stories moved up right after the
    cut-open reveal with a "So which is it?" line, the "Which brings us back" reset cut, the field-age line and the
    radius-fraction clause cut, the diamond tease moved after the field, the potassium sidebar folded into the hollows
    conclusion, and the ending rebuilt around magnetic sorting as the pattern behind Earth's core and BepiColombo as
    the tiebreaker. Not acted on, with reasons: converting miles to kilometres (re-voicing mid-take risks tone seams;
    NASA's own wording is "up to a mile high"); rewriting "could affect the magnetic field" into "explains the weak
    field" (the research pack does not support it).
  - Part A on the final script: every row inside the market range (a question was added after the cuts left none).
  - Fixed counter: `measure_script_patterns.py` counted "only", "most of", "but first" and "track record" as
    superlatives; with the fix, breakouts and weaker Space Race videos show no superlative difference (1.08 against
    1.04), so the earlier "too many superlatives" note was an artifact.
- v7 build: picture and voice cut from the clean v6 render and v6 voice at the same frame-aligned times
  (`Videos/spacerace_study/dc02_v7/plan_v7.py`, `edl_v7.json`), five new rendered pieces (hook, "which is it", bridge,
  Earth pattern, verdict) in one Colab job (`studio/props/dc02_v7_new.shots.json`), six new voice lines (879
  characters), soundtrack `dc02_v7/rebuild_v7.py`, assembly on Colab `dc02_v7/assemble_v7.py`.
- Gate 1 with sound (2026-12-18, `Videos/spacerace_study/hook_gate_dc02/sound/`): the v7 hook (first 30 s of the v7 mix) back to
  back, blind, sound only, against the first 30 s of Space Race (Jupiter), Astrum (Mercury) and Primal Space (Voyager;
  Kurzgesagt's download failed), one fresh listener each. Keep watching: ours 2 of 3. Medians ours against references:
  tension 3 / 2, promise 4 / 3, voice 3 / 4, music 3 / 4: FAIL on voice and music. Named by all three: the repeat right
  after the hook. Fixes go into the whole rebuild (owner, 2026-12-18: no patching v6; `scripts/episode_gates.py` now
  blocks voice, render and upload until every gate passes).
- v8 hook (2026-12-18): two deliveries (tags from the style sheet only) x three music starts (each started so its lift lands
  on "And nobody knows why"), all clarity-checked; two blind listeners both ranked voice B + Horizons (Scott Buckley, CC-BY
  4.0, credit in the description) first and both named the rushed gap after "why": 0.8 s added at the sentence end,
  clarity repaired (19.2 dB). Gate 1 against Space Race, Astrum and Primal Space: keep watching ours 3 of 3; medians
  4/4/4/4 against 2/2/3/3: PASS (`Videos/spacerace_study/dc02_v8/hook_gate2/`).

## 2026-12-18 evening: v8 whole rebuild, script to soundtrack

- Script gate: Part B rounds 1 to 3 (the maximum), every problem both checkers named fixed; Part A in range on every
  row; fact trace 14, 5, 2, 2, 1, then 0 unsupported claims (round 6), and 0 again (round 7) on the sentence-joined
  script. `episode_gates.py --before voice`: PASS.
- Voice v8 (Ash, eleven_v4, stability 0.3, style 0.3, four takes at chapter breaks, the approved hook take reused):
  8:32 of narration. Ear check by a blind fresh listener: every name and number clean.
- Gate 3 (pacing) against Space Race (26 videos) plus Astrum and Primal Space (4 videos, `measure_market3`): words a
  minute and median pause in range; pauses a minute 18.5 against 7.5 to 13.9: FAIL. What was tried, each measured:
  trimming comma pauses in the audio (16.8 to 17.3, no change: base.en Whisper's word edges, not the silence, set
  the gaps); joining 27 linked sentences in the script, fact trace and Part A re-run, body re-voiced (v8b): 16.8;
  take settings on one chapter (stability 0.5: 16.9; stability 0.5 and style 0: 16.4; current: 15.5).
- Ear test as the market rating (3 blind listeners, 60 s of our mixed body against 60 s of each channel's body):
  flow 2, 2, 4 against 4, 4, 2 (the Primal Space stretch was a sponsor read). Named faults: the same gap after nearly
  every line, the same falling ending on every line, a narrow announcer range. Clarity 5 of 5 in all three.
  The first is editable (voice_debreath evens every sentence gap to 0.5 s); `skills/recreate-animation-style/tools/
  shape_pauses.py` now keeps full pauses at paragraph breaks and tightens linked lines; the ear test is re-run on it.
  The other two are the AI voice (the owner's standing decision: AI voice until the channel earns about $2,000 to
  3,000).
- Picture: a line plan (`studio/scripts/make_dc02_v8_plan.py`, 03-HINH generated from it) replaced automatic
  re-timing; six new shot types (spin and orbit, day against year, sun path, radar wobble, exoplanet cutaway,
  instrument cards), key labels raised to 36 px. New licensed assets: NASA PIA19243 Enterprise Rupes, Mariner 10
  Venus (PIA23791), DSCOVR/EPIC Earth; `planet_t1_*` textures dropped (no documented source). Market check on the plan
  (`05-MARKET-CHECK-PLAN-DC-02.md`): 20 picture kinds, real imagery 23% and in every chapter but the hero-render hook,
  no globe runs over 2, no photo twice, median shot 5.4 s (market 5.7).
- Ear re-test after shape_pauses.py (2026-12-18, `Videos/spacerace_study/dc02_v8/gate3_ear_shaped/`): flow 2, 2, 4 against
  4, 5, 2, voice 2, 3, 3, and two clipped word endings from the cuts. Shaping dropped (off by default in
  build_v8_audio.py); soundtrack rebuilt unshaped. Gate 3 is not passed: the owner chooses between a market-rated voice
  audition and shipping with this voice as his exception.
- Voice test (2026-12-18 night, free ear test on takes already paid for): Ash, Ian (`rr9oBze1kuNJYeAV7xos`) and Nick
  (`7jynqzOvnVP89nA7TB0m`) reading the same chapter, eleven_v4, same settings, same music, 9 blind listeners against
  Space Race, Astrum and Primal Space (a documentary stretch, not the sponsor read). Flow 2 for every voice against 4 to 5;
  voice 2 to 3; keep listening 2. Pauses a minute 15.3, 16.1, 16.9. No AI voice tried beats the market; the next step is a
  human read converted with ElevenLabs Voice Changer (owner: later). `Videos/spacerace_study/dc02_v8/voice_test/`.

## v8 look pass (2026-12-18, evening): SOP v2, pilots before the full render

- Why: Gate 4 on the first v8 render scored picture 2 of 5 against Astrum (near-black opening, a cartoon lava core,
  a lens flare, flat blue-grid diagrams, mixed styles), and the chunk viewers listed about 30 errors.
- Hook (0 to 42 s) rebuilt as one bright 3D world: the sunlit planet opens on "mostly metal", slides aside for a 3D
  Moon, Earth is a 3D Blue Marble globe that opens to its own core, then sits beside Mercury at the same size. The flat
  map is gone (the shell shot carries the LA to Las Vegas line). No flat shot types before 40 s (gate rule).
- Engine: globes take a saturation (`view.sat`), fieldLines globes can open, cut faces carry wider light and shade,
  edge-on field planes fade out (no bright bar), credits, notes and the Illustration tag carry a dark outline, the
  radar beam starts at the dish and its waves sit under their text, every diagram uses the dark starfield (builder
  style pass and ProbeShots).
- Shots replaced or fixed from the chunk checks: core layers (3D cutaway with the inner core), cooling and shrinking (one
  continuous 3D shot), Enterprise Rupes and the 2016 young cliffs (shown whole), canyon chart (4 s, km), wrinkles
  (grazing Sun), churning core (3D cutaway), graphite (real dark ground, color mosaic), diamond pointer and labels,
  hollows (PIA19267, PIA19246), the hot-formation line (Mercury in the glare), the glancing hit (impact after the
  cut, no stacked labels), magnetic sorting (the young Sun's field, SDO disc), giant collision (an impact), the density
  chart ("almost the same size", g/cm3), BepiColombo's two orbits, which story is true (Mercury, not the Sun), the
  bookend (no flare streak), the ending (fades to black).
- Sound: effects re-placed for the new designs (route sweep dropped, the hit follows the new hit, the churn re-attached),
  lib2 and lib5 overlap at the stakes line (was a half-second hole), round-3 music polish built, one extra dip at 1:48
  (clarity 19.4 dB worst). Master -14.01 LUFS, 499.12 s. Mix listener 3 runs on this master.
- New assets: NASA Blue Marble (Earth map), PIA19267, PIA19246, an SDO AIA 171 disc; all in the licence manifest and
  the upload pack credits.
- Plan market check: PASS (8.32 min, real imagery 23%, 17 picture kinds, no globe runs over 2).
- Pilots: hook (45 s, 34 MB job) and body (3:24 to 5:02, 100 MB job, forced swangle) on Colab; Gate 4a side-by-sides
  against Space Race and Astrum follow. The full render waits for both.

## 2026-12-19: final v2 (segments 2 and 4 re-rendered)
- Why: the chunk viewers on the first full join found a hard cut where the ending should fade (BlackShot drew nothing),
  a 12-second stall at the 2025-simulations line, dissolve mismatches and a stacked label in segment 4, and crossing
  pointers, a popping cutaway, a slamming wedge and flat relief in segment 2.
- Fixes: BlackShot opaque (the end now fades from luma 38.7 to 3.8 over 2.7 s), a new grazing-crash shot for the
  simulations line, HT4 label pointers uncrossed, HT1 opens with a dissolve, the cooling shot closes gently, S5b relief 5.
- Render: s2b and s4b on Colab (swangle, 3000 and 3039 frames). Segments 1 and 3 kept: their props equal the current
  shot list's slices shot for shot (only renumbered segment-4 cues differ, unused there). Joins checked by eye.
- Join: s1 + s2b + s3 + s4b, video stream copy plus the final master, no -shortest. 12039 frames, 501.625 s.
  Hygiene 7/7, 0 flash runs (the Colab counter's one hit was the designed Kepler-107c impact glow, a 2-frame ramp).
- Still open: Gate 4b scored 2 to 3 of 5 against Space Race and Astrum (owner decides); chunk viewers on the
  re-rendered ranges running; polish notes in segments 1 and 3 not fixed (see chunks_final c_240_270 to c_330_360).

## 2026-12-19: v3 polish pass (segments 2 and 4 again), started while the owner decides on v2
- Why: the final-file viewers on v2 found picture facts wrong (BepiColombo's orbits drawn near the equator at similar
  sizes; a Moon photo as a protoplanet in the grazing-crash shot, with no contact; K2-229 b drawn as a cold rock;
  Mercury drawn larger than Mars; "SOLID CORE" for the inner core) and craft errors (the cooling cutaway's lid flying in;
  field lines leaving the poles bare; a hit flash over the title; one icon for two instruments).
- v2 stays shippable: its shot list is frozen in `studio/props/dc02_episode_v8_v2final.shots.json` and GATES.json points
  there until v3 lands. The diff touches only shots in 125 to 250 s and 375 to 501.6 s; segments 1 and 3 slices equal
  their packed props.
- Fixes: polar orbits to scale on one clock across H6, E3 and E5b (ESA figures, research addendum); Y2c is a mirrored
  grazing crash of two similar bodies with a soft flash (`flashScale`, `ringScale`, also on Y2); K2-229 b hot tint, rim
  glow and frontal light in the lineup (`planet.sun`, `halo`, `haloColor`); planet sizes in order; P8 hit moved off the
  title, "KEPLER-107 c" without the question mark; gamma icon for MGNS and the MPO credit; "SOLID INNER CORE"; S1 stays
  open while it shrinks, words clear of the limb; HT5 and F4a open polar lines (north 4, south 2 on F4a), the shift
  starts on "lopsided".
- Stills checked locally (21 frames). Jobs: colab_jobs/dc02_v8_full_s4c.zip and s2c.zip, queued with chat I at 09:03.


## 2026-12-19: MESSENGER licence, facts for the owner's decision (still open)
- MESSENGER's usage statement (https://messenger.jhuapl.edu/Explore/Usage-Statement.html): images are generally available for
  non-commercial educational and public information use, no fee or written permission, credited "NASA/Johns Hopkins
  University Applied Physics Laboratory/Carnegie Institution of Washington", no implied endorsement; MESSENGER follows
  NASA's image guidelines. It does not say whether monetised use needs permission; JPL's policy (https://jpl.nasa.gov/imagepolicy)
  sends commercial requests to the owner named in each caption.
- USGS Astrogeology hosts MESSENGER MDIS global mosaics (e.g. https://astrogeology.usgs.gov/search/map/mercury_messenger_mdis_global_mosaic_250m),
  access "None" constrained, use "Please cite authors". A swap covers the globe map only; the episode's other MESSENGER stills
  (hollows, graphite, cliffs, Enterprise Rupes) stay under the MESSENGER statement either way.
- So the choice is really: (a) use with full credit under NASA's guidelines, (b) the same plus a written request to APL
  for certainty, or (c) swap the globe map to the USGS mosaic and keep (a) or (b) for the stills. No decision recorded yet.

- Decision (owner, 2026-12-19): option (a), MESSENGER images used under NASA's guidelines with the full credit line and no implied endorsement.

## 2026-12-19: owner's upload decision
The owner decided to upload DC-02 himself as it stands, knowing Gate 4 did not pass (about 3 of 5 on style against Space Race and Astrum). Recorded in GATES.json as his exception. The gate tool still reports Gate 4 as failed; that is correct and stays. Next: a new episode built on a better topic and a proven look.
