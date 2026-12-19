# DC-02 Pilot (addendum A3): script and shot plan

Status: drafted 2026-12-17 overnight; owner approved all four match tests on 2026-12-17; built 2026-12-17 (see "Build record" at the end). The pilot's own short script is exempt from the no-scripting rule.

Length: about 85 s = the locked hook (0:00 to about 0:43) + the core reveal (about 0:43 to 1:25), the stretch where 3D, 2D and real footage meet (spine unit 3c, with a touch of 3e).

## Part 1: the hook (locked)

Voice, music and mix as approved: `C:\Users\Administrator\Videos\spacerace_study\DC02_hook_best_AshWarm_SongOfMirrors_ride.wav` (Ash with only `[warmly]`, stability 0.45; "Song of Mirrors" by Unicorn Heads, YouTube Audio Library, no attribution needed; drop aligned to "When we finally measured"; fader ride; clarity 18.5 dB). Text: as in the spine's chosen hook (v2 wording used for that take).

## Part 2: the core reveal (new, about 130 words, about 45 s at the channel's pace)

Facts: research pack findings 6, 9 and 11. Humour: style sheet 3b (one grounding line right after the reveal; deadpan; a straight setup before it). No pause tags; one `[warmly]` at the start only if this is recorded as a separate take.

> So here's what mostly metal actually looks like.
> Slice Mercury open, and most of what you see is metal. The core reaches about eighty-five percent of the way from the centre to the surface.

(Changed before recording: "almost everything you see is iron" overstated it. A core at 85% of the radius fills about 72% of a slice's area, and the core is iron with nickel and lighter elements, so "most of what you see is metal".)
> That ball of metal, on its own, is bigger than our entire Moon.
> And the rock we think of as Mercury, the craters, the cliffs, the ice, all of it sits in a shell only about four hundred kilometres thick. Roughly the drive from Los Angeles to Las Vegas.
> Earth's core, for comparison, only makes it a little past halfway out.
> So the smallest planet is basically a cannonball wearing a thin rocky jacket.
> Planets aren't supposed to be built like this. Maybe something huge slammed into it and blasted most of its rock away. Maybe it was born farther out and got knocked inward.
> Honestly, nobody knows yet.

Humour density: this 85 s excerpt carries 2 to 3 dry beats (the hook's ice aside, the cannonball line, the honest "nobody knows"), above the 0.4 to 0.7 a minute Space Race uses on planetary science (style sheet 3b, 26 videos). Fine for a tone test; the full script spaces them out.

Checks: numbers said as spoken and rounded; exact figures go on screen; no reuse of any Space Race line; "radius" kept as radius. The young-Sun "boil-off" idea is left out on purpose (finding 9: potassium measurements argue against volatile loss).

## Shot plan (where the parts meet; quality budget tiers from `lam-video-dizzy-cosmos`)

| Time | Line | Picture | Tier and tool | Cut in |
|---|---|---|---|---|
| 0:43 | "So here's what mostly metal…" | Whole Mercury, sun from the left, slow push | B, `DC02-MercuryHero` (no cut), animated | hard cut from the hook's last shot |
| 0:46 | "Slice Mercury open…" | The wedge slides out, the glowing core appears | A, `DC02-MercuryHero` with the cut, animated | continuous |
| 0:52 | "…eighty-five percent…" | Labels pop on the word: "IRON CORE: 85% OF THE RADIUS", "ROCKY SHELL: ~400 KM" | C, Remotion 2D (yellow condensed caps, text rules PDF section 11) | over the 3D |
| 0:56 | "…bigger than our entire Moon." | Scale comparison: the Moon slides in beside the core sphere, to scale (radius 1,740 km vs 2,074 km) | C, 2D scale device (addendum A7 zoom rule) | hard cut |
| 1:01 | "…Los Angeles to Las Vegas." | Simple map line, 400 km scale bar | C, 2D map | hard cut |
| 1:05 | "Earth's core…" | Earth and Mercury cross-sections side by side, core share as filled rings (55% vs 85%) | C, 2D | hard cut |
| 1:09 | "…a cannonball wearing a thin rocky jacket." | Back to the 3D cutaway, slow orbit; the joke lands on the picture, no gag graphic | A, 3D | dissolve (the one dissolve) |
| 1:13 | "Maybe something huge slammed into it…" | Two quick scenario cards: an impactor, then a planet nudged inward | C, 2D (or B, 3D if time) | hard cuts |
| 1:20 | "Honestly, nobody knows yet." | NASA MESSENGER footage or NASA SVS animation of Mercury (public domain), held, then cut to black | D, archival, credit top centre as measured in the archival test | hard cut |

Sound: the hook's bed carries through, ducked by the fader ride; one silence drop before "Honestly, nobody knows yet." (style sheet: 1 to 3 drops per episode).

## Before the build

- The owner's yes on match tests 1 to 4 (folder `Videos/spacerace_study/MATCH_TESTS_FOR_OWNER`).
- One voice take for part 2 (about 600 characters, about 320 credits; 8,817 left as of 2026-12-17).
- YouTube disclosure: the interior render shown as if real counts as altered or synthetic content (research pack section 7): disclose at upload, and label the cutaway as an illustration on screen.
- Then: pilot back to back with the closest reference moment, a checker that can hear, and the owner's yes before any full script.

## Build record (2026-12-17)

Files outside git: `C:\Users\Administrator\Videos\spacerace_study\dc02_pilot\`.

- **Voice, part 2:** one take through Gemini chat "I" (ElevenLabs MCP): Ash `VU16byTywsWv5JpI8rbc`, `eleven_v4`, stability 0.45, `[warmly]` at the start only, 46.3 s, 400 credits (8,417 left). `part2_ash.mp3`, settings in `KEY.txt`.
- **Mix:** the approved hook take (`voice_audition_r3/a6_db.wav`) and part 2 (debreathed with `voice_debreath.py`, 17 exhales down 15 dB) each normalised to -16 LUFS; part 2 starts 1.35 s after the hook's last word. Music: "Song of Mirrors" from 2.63 s into the track, the same start point as the approved hook (cross-correlation score 1.0 against `excerpts/som_a6.wav`). Mixed with `mix_hook_ride.py` on the approved settings (`--lead 3.0 --music-lufs -21 --clear 20.5 --gap 11 --ramp 0.15 --hi-gain -2 --low-gain 3 --low-duck 2 --xo 120`). Clarity: worst sentence 18.6 dB (target 18 or more), PASS. The hook part matches the approved hook mix: music stem correlation 1.000, voice stem 0.995, zero offset. Silence drop: music out from 81.49 to 81.89 s; "Honestly, nobody knows yet" at 82.0 s plays without music. Result `pilot_audio.wav`, 85.8 s.
- **Picture:** composition `DC02-Pilot` (`studio/src/spacerace_engine/episodes/dc02_mercury/DC02_Pilot.tsx`, globe in `MercuryGlobe.tsx`, cues generated from Whisper word times in `dc02PilotCues.ts`). Rendered silent, the mixed audio muxed afterwards.
- **Shots as built:** 0:00 3D crescent out of darkness; 0:05.6 NASA PIA19411 water ice (push in, "WATER ICE" label, credit line); 0:12 3D push in; 0:17.6 3D on the music's drop; 0:22.8 the octant slice pulls out on "mostly metal"; 0:29.7 BepiColombo 2D orbits (MPO, Mio, "IN ORBIT SINCE 21 NOV 2026", "SCIENCE FROM APRIL 2027"); 0:37.7 whole planet, slice on "Slice Mercury open", ruler and "IRON CORE / 85% OF THE RADIUS" on "eighty-five"; 0:49.3 core beside the Moon to scale by radius; 0:53.4 push to the shell, "ROCKY SHELL ≈ 400 KM"; 1:01.1 map, Los Angeles to Las Vegas on I-15 (Natural Earth outlines); 1:03.9 Earth and Mercury cross-sections at the same size (55% and 85%); 1:07.6 the one dissolve into the slow cutaway orbit ("cannonball"); 1:15.0 "A GIANT IMPACT?" card; 1:19.0 "BORN FARTHER OUT?" card; 1:21.9 NASA PIA11412 MESSENGER departing footage in silence; 1:24.25 black.
- **Cutaway geometry:** round 1 removed a vertical quarter; from the front its two half discs read as an egg. Round 2 removes the octant (x, y, z > 0), the textbook cutaway with three quarter-disc faces. Every cutaway shot carries a small "Illustration" tag (research pack section 7).

### Checks and rounds

| Round | Sound (3 blind judges, audio only) | Picture and sound (1 fresh judge, blind, vs Space Race "Jupiter Is Not What You Think" 0:00 to 1:26) | What changed next |
|---|---|---|---|
| 1 | ours 4, 4, 4 vs reference 3, 3, 3 | ours: style 3, picture 2, movement 2, story and sound 4 (reference 5, 4, 4, 5) | egg-shaped cutaway and side light; slice left as a paper lid and played twice; same cutaway four times; flat 2D circles; labels over bright terrain and crossed by lines; square glow box; NASA clip cropped the poles |
| 2 | (not re-run; same audio) | ours: style 2, picture 2, movement 2, story and sound 3 (reference 4, 4, 4, 5) | seam on the core ball; map labels off the frame; ruler read as both core and shell; the ice photo barely moved; cutaway clipped at the bottom; muddy corner glare; BepiColombo shot mostly empty |
| 3 | | rendered on Colab (owner: not on the PC) | |

Round 2 went to the owner (`for_owner_r2/DC02_pilot_SpaceRace_then_Ours.mp4`) with the judge's notes; one picture judge varies a lot between runs (story and sound 4 then 3 for identical audio), so the owner's watch decides. Judges' recurring view, not yet acted on: the AI voice is "even" next to the reference's human narrator (owner's decision: AI voice until the channel earns), and the 2D scenario cards are simpler than Space Race's 2D.
