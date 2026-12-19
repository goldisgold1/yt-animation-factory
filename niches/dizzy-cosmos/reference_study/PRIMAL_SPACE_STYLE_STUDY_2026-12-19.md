# Primal Space style study (2026-12-19)

Owner, 2026-12-19: likes this style a lot; study it with the Flodit PDF and the SOPs (DC-03 paused).
Method: PDF section 3 (four passes, measure it, work out how it was made), `recreate-animation-style` step 1.

Files outside git: `Videos/spacerace_study/primal_space_study/` (videos, `study/` sheets and cut list).

## What was studied, and what was not
- Main: "How The CIA Hacked Russia" (CsyQa8_9tlw, 2026-06-30, 9:25, 2.8M views, channel 1.95M subscribers).
- Channel check: "Surviving Venus in the 1970s" (rMGUA77z80E, 5.5M) and "NASA's Most Off Limits Room" (89zdHsb2pWU, 6.4M); also downloaded, not yet studied: the monorail (12M) and Venice (11M) videos.
- Picture: frames every second for 0:00 to 0:45, every 9.4 s for the whole video, every 22 s for the two space videos.
- **Sound: not heard.** Gemini (the listener) is out of quota until about 2026-12-20 05:00 ICT and Claude cannot hear. Only loudness was measured. Voice, music and effects rows stay open.
- Not yet 20 full videos (addendum A1 asks for 20): this is a first study, enough to decide whether to pursue the style.

## Measured
- 1920x1080, 30 fps. MEASURED (ffprobe).
- About 90 picture changes in 9:25: mean shot 6.2 s, median 5.1 s; 8 changes in the first 45 s. MEASURED (ffmpeg scene > 0.12 at 480 px; counts camera-move changes inside a shot as cuts sometimes, so read as approximate).
- Integrated loudness -17.6 LUFS. MEASURED (ebur128).

## The ten rows (PDF section 3 table)
| Row | Observed |
|---|---|
| Basics | 9 to 10 min (17 min for some), 16:9, 30 fps, one sponsor read near the middle with a QR card. |
| Look | Cinematic 3D renders as the backbone, plus flat 2D maps and a little archival, all graded into ONE palette per episode: CIA episode teal and cyan + orange-red + charcoal navy; Venus episode gold and amber + black. OBSERVED. |
| Light | Single strong key light, deep shadows, volumetric haze and god rays (underwater), dark studio backgrounds behind hero objects. OBSERVED. |
| Characters | CIA episode: realistic 3D people (digital humans) in offices and streets; also silhouettes and glowing cyan "x-ray" figures inside a submarine cutaway. Space episodes: almost no people, objects are the characters. OBSERVED. |
| Camera | Slow dolly and push-ins, gentle orbits around hero objects; transitions that push INTO a map on a wall, a poster or a screen, which becomes the next scene. OBSERVED. |
| Cuts | About one picture every 5 to 6 s (MEASURED), mostly straight cuts and in-camera pushes; calm pace. |
| Movement | Smooth, slow, no bounce; small object animations (a device clamps on, a light pulses, a route line draws). OBSERVED. |
| Text | Sparse. Short uppercase labels in a condensed stencil face (place names, "NUCLEAR BASE", "OCTOBER 1971"), white names on archival portraits, thin-line icon gauges with numbers (Venus: pressure, temperature, speed), document close-ups with one highlighted phrase and a circle. No paragraphs on screen. OBSERVED. |
| Sound | Not heard. Loudness -17.6 LUFS MEASURED (quieter than our -14). |
| Story | Cold open on a dated scene ("October 1971") and a mission, explanation through maps and machines, people and stakes, a twist (the betrayal), ending. OBSERVED from pictures only. |

## The five things that matter most (PDF section 3)
1. **One palette per episode**, two or three colours, and every picture (3D, map, archival, documents) graded into it.
2. **3D hero objects and cutaways** lit like product shots: a lander, a submarine, a device, shown whole, then opened up to show the inside.
3. **Flat 2D maps in the same palette**: solid land colour on a dark sea, thin grid, glowing route lines, white stencil labels.
4. **Diegetic transitions**: the camera pushes into a map, poster or screen inside a 3D room and lands in the next scene.
5. **Sparse, designed text**: short stencil labels, icon gauges, one highlighted line on a document; never sentences.

## How it was made (PDF section 3, clues not proof)
- 3D: solid objects with real shadows, reflections and haze, realistic people: Unreal Engine or Blender with digital-human characters. GUESS from the look.
- Maps: flat vector shapes with a texture and glow: After Effects or similar. GUESS.
- For us: Blender on Colab for hero objects and cutaways (already working: DC-03 Pluto cutaway, 2026-12-19), Remotion for the flat maps and gauges, one grade applied to everything. Realistic people are out of reach and not needed for space topics; their space episodes barely use people.

## Fit with Dizzy Cosmos
- Their space episodes ("Surviving Venus", 5.5M) are close to our format: spacecraft cutaways, planet crescents, gauges on a dark background. This is a style we can reach with the Blender rig that rendered DC-03's cutaway today.
- Differences from our DC-02 look: one palette per episode instead of many looks; far less text; 3D carries most of the runtime; maps are flat and graphic, not satellite photos.
- Next, if the owner wants this as the channel look (PDF work order): study more videos with sound when Gemini is back, fill the style sheet, then one match test per part (3D hero, 2D map, text and gauge, transition), each sent side by side for the owner's yes, before DC-03 continues.
- Never copy their scenes, maps, fonts as-is, names or lines (PDF section 4); copy the style, not the video.

## Round 2: five videos measured (2026-12-19, picture only; sound still not heard)

Videos: CIA (CsyQa8_9tlw), Venus (rMGUA77z80E), NASA room (89zdHsb2pWU), monorail (kUYzuAJeg3M, 12M), Venice (77omYd0JOeA, 11M).

| Video | Length | Picture changes | Mean shot | Mean luminance | Very dark pixels |
|---|---|---|---|---|---|
| CIA | 9:25 | 96 | 5.9 s | 0.30 | 52% |
| Venus | 8:42 | 106 | 4.9 s | 0.32 | 50% |
| NASA room | 8:45 | 167 | 3.1 s | 0.29 | 47% |
| Monorail | 8:33 | 93 | 5.5 s | 0.35 | 45% |
| Venice | 9:28 | 124 | 4.6 s | 0.42 | 20% |

MEASURED: ffmpeg scene > 0.12 at 320 px (approximate, camera moves can count); luminance and dark share (L < 0.2) from frames every 6 s (`study/f_*`). Palettes (6-colour median cut over all sampled frames) are near-black plus warm browns and tans plus one off-white in every video; the accent colour changes per episode (teal and orange-red for the CIA, gold for Venus, cool blue arrows for the monorail). Low overall saturation, one accent.

Picture mix, OBSERVED from frames every 18 s across the monorail and Venice videos plus the round-1 sheets (an estimate, not a measurement): 3D renders about two thirds to three quarters of the runtime; archival photos and paintings about 10 to 15%; sponsor screens about 8 to 10%; flat maps about 5 to 10% (more in the CIA story); text cards a few per cent.

New signature seen: **cross-section dioramas**, a slab of ground or a machine cut open like a cake with one measured label ("5m"), and mechanical cutaways with flow arrows in one accent colour. This is the same idea as our DC-03 Pluto cutaway.

## Proposed Dizzy Cosmos look recipe (for the owner's yes; not adopted yet)
- Story, topics, pacing, voice target: The Space Race (benchmark unchanged).
- Picture craft from Primal Space: dark warm-neutral base, one accent colour per episode, 3D carrying about two thirds of the runtime, cutaways and cross-section dioramas as the hero shots, flat maps in the episode palette, short labels and one measured number at a time, no sentences on screen.
- Our signature: the cut-open world (every episode opens its planet or moon at a key moment; the thumbnail shows it).

## Match tests to run next (recreate-animation-style step 4, each sent side by side for the owner's yes)
1. 3D hero: a cross-section or cutaway of our own subject next to a Primal Space cutaway frame (Venus lander or gyroscope).
2. Flat map: our own region map in the episode palette next to their map frame.
3. Labels and gauges: one measured label and one gauge set next to their Venus gauges.
4. Transition: a camera push into a screen or poster that becomes the next scene, 3 to 5 s, next to theirs.
Sound (voice, music, effects) is studied when Gemini can listen; only then is the hook sound matched.

## Round 3: top video and latest video (2026-12-19, owner asked; picture and words, sound not heard)

| | Top: "The Self Balancing Monorail" (kUYzuAJeg3M) | Latest: "The Scam of the Century" (R-OuMFlpxPQ, 2026-11-13) |
|---|---|---|
| Views | 12M | 577K (low for the channel) |
| Length | 8:33 | 12:08 |
| Picture changes | 93, about one every 5.5 s | 298, about one every 2.4 s |
| Words a minute | 179 | 164 |
MEASURED: ffprobe, ffmpeg scene > 0.12, word count of YouTube auto-subtitles over duration.

**Hook pattern (both, OBSERVED from frames and subtitles; paraphrased, never reuse their lines):**
1. Line 1 names the object while a 3D hero render of it fills the frame ("this is the [object]"), with a date and place label in the first seconds (monorail).
2. Line 2 gives the paradox: it seemed to break physics, or it was not even real.
3. Within about 20 to 30 s, the promise: they built the whole thing in 3D to show how it worked (scam video), or the stakes (cheaper, faster railways).
4. Pictures in the first 40 s: 3D hero in a real-looking setting, a cutaway or cross-section (the plane opened up to show the machine; a drill through ground layers), one archival photo with a name label, a studio diorama on a plain background.

**Top vs latest, what differs:** the 12M video cuts half as often (5.5 s against 2.4 s) and stays on one hero object for long stretches; the 577K video jumps between many kinds of picture (evidence boards, documents, studio renders, archival, sponsor). One video pair proves nothing (topic matters more), but it supports the calmer pace: hold the hero object, do not chase cut counts.

**Ending:** the top video ends on a giveaway and a comment prompt; the latest ends on the story's last fact. No strong pattern.

**For Dizzy Cosmos:** this hook pattern is the same shape as The Space Race's ("This is Pluto" plus a claim against what you were taught), so it fits our benchmark without conflict. DC-03's hook A already opens on the hero render and the paradox; it lacks the promise line ("we built Pluto inside and out to show you").

## Round 4: all 20 videos (2026-12-19; addendum A1's 20 videos; picture and words, sound not heard)

The set: their 12 most viewed long videos plus their 8 latest (one blocked by YouTube, replaced by the next most viewed).
Per-video numbers in `Videos/spacerace_study/primal_space_study/study/measure20.json`; frames every 5 s in `v20/frames_*`.

| Measure (20 videos) | Median | Range |
|---|---|---|
| Length | 9:19 | 5:03 to 15:05 |
| Mean shot | 4.5 s | 1.7 to 8.6 s |
| Picture changes in the first 45 s | 13.5 | 7 to 67 |
| Words a minute (auto-subtitles, 19 videos) | 169 | 139 to 191 |
| Mean luminance | 0.36 | 0.25 to 0.53 |
| Share of very dark pixels | 40% | 12 to 70% |
| Mean saturation | 0.22 | 0.10 to 0.56 |
MEASURED (`skills/recreate-animation-style/tools/measure_channel_batch.py`: ffprobe; ffmpeg scene > 0.12 at 320 px; frames every 5 s at 64x36 for light and colour; subtitle words over duration).

Six of the 20 are space videos, and they are among the biggest: Voyager's camera (7.1M), Apollo's 30-year journey (7.0M), NASA's off-limits room (6.4M), rocket launch sound (5.7M), SpaceX on Mars (5.6M), Venus (5.5M). The space topic works on this channel.

No single number separates their hits from their misses: the top video cuts every 5.4 s, the 8.5M chess-robot video every 1.9 s, the 660K Ford video every 1.7 s. Pace is not the lever; topic and hero object are.

### Shot study, first 2 minutes of three space videos (OBSERVED from frames every 2 s)
- **Voyager's camera (7.1M):** opens on the real Pale Blue Dot photo as a small framed card with a tiny label, pushes into the photo's light streaks, a thin date label, then a clean 3D Voyager on black with stars, the camera instrument in 3D close-up, real planet photos as framed cards on dark blue, one flat cutaway diagram (camera tube) on light blue, a physical sponsor segment at about 0:50, archival assembly footage, a 3D instrument with one label ("VIDICON CAMERAS").
- **Apollo's journey (7.0M):** a different palette: deep navy (not black), white orbit lines and dashed paths, small 3D Earth and Moon, a 3D Saturn V with one leader-line label, a velocity and altitude readout in thin type counting up, a push into a poster on a wall as the sponsor transition, year labels on orbit diagrams.
- **SpaceX on Mars (5.6M, older):** mostly third-party renders credited on screen, archival Apollo footage, simple molecule diagrams. Their early style; the 3D-first look came later.

### What holds across the channel (the style to copy)
1. One palette per episode from a dark base: black for hardware and history, deep navy for orbits, warm gold or teal when the subject is hot or watery. A single accent colour.
2. Hero object first: a clean 3D model of the episode's object on a dark or studio background, often cut open to show the inside.
3. Real images treated as objects: NASA photos shown as framed cards or pushed into, not as full-frame wallpaper.
4. Diagrams in white line work: orbits, dashed paths, leader-line labels, one readout at a time (velocity, altitude, temperature).
5. Text: one short label at a time, thin sans or condensed caps; dates and places as small labels.
6. Transitions that live in the world: push into a photo, a poster, a screen.
Sound: not studied yet (needs Gemini).

## Round 5: camera motion, measured (2026-12-19)

MEASURED: `skills/recreate-animation-style/tools/measure_shot_motion.py` (OpenCV optical flow per shot, cuts by histogram jump), "What If We Turned On Voyager 1's Camera?" 0:20 to 2:20, picture only. Output: `Videos/spacerace_study/primal_space_study/match4/ref/voyager_motion.json`. One video so far; repeat on the other space videos before any number becomes a habit (a single video is a description, not a rule).

- 33 shots in 120 s. Only 7 are locked; those are photo cards and archival. Every 3D shot moves.
- The 3D moves are compound: push or pull plus pan plus tilt, often with roll. That is a 3D camera orbiting and dollying around the object, not a 2D zoom on a still.
- Two speeds:
  - Slow drift (most shots): push in about 1 to 3% of frame size per second, little pan. Example 0:42, 0:92, 1:49.
  - Fast swoop (one every 10 to 20 s, short, 2 to 3 s): push 8 to 25% per second with pan, tilt and roll together. Example 0:40, 1:02, 1:29, 2:08. These carry the energy.
- Pull-outs follow push-ins often (0:30, 0:35, 0:49, 0:54, 1:04): reveal the whole object after a detail.
- Last measured shot (2:15) is a transition artefact; ignore it.

What this means for our rig: the Blender camera must orbit and dolly on a curve with eased speed (slow drift by default, a short swoop every 10 to 20 s), never a locked camera on 3D and never a flat 2D zoom on a render.

### Round 5 correction (same day, PDF section 3 frame sheets)
The optical-flow "fast swoop" readings were wrong. Frame sheets (`match4/ref/move_swoop_full.png`, 1:02 to 1:04.6 at 6 fps; `move_89.1.png`, 30 frames) show:
- 1:02 Voyager: the craft barely moves in 2.6 s (a very slow drift and turn). What moves fast is foreground dust: thin white streaks crossing the frame with motion blur. The tracker counted the dust as camera motion.
- 1:29: archival film of the camera platform, not 3D; the "fast" reading was film grain and jitter.
Corrected reading: 3D camera moves are slow, smooth drifts and turns. Speed and energy come from motion-blurred dust streaks passing close to the lens, not from the camera. Ignore the swoop rule above. Remaining check: frame sheets on more shots and more videos before this becomes a setting.

## Topic range: space against other topics (2026-12-19, owner asked)

MEASURED from the channel's full upload list (`Videos/spacerace_study/primal_space_study/all.txt`, videos over 4 minutes), split by space words in the title (rough):
- Space videos: 73, median about 1.0M views, best 7.1M, 21 at 2M or more.
- Other topics (engineering, heists, spies, history): 38, median about 2.3M, best 12M, 23 at 2M or more.
- Their last 20 uploads contain no space topics; the newest ones are lower (577K, 625K, 884K).
Reading: the style carries both; the topic sets the ceiling. For Dizzy Cosmos: broad, everyone-curious space topics. Owner's call on any non-space experiment (YOUTUBE_OS section 7, H).

## Round 6: movement pass (PDF section 3 pass 3), 12 shots across 3 videos (2026-12-19)

OBSERVED from 8 frames spread across each shot (`Videos/spacerace_study/primal_space_study/match4/ref/move_sheets_12shots.jpg`): Apollo (vLefsklLkqQ) shots 4, 7, 8, 9, 16; Ivy Bells (CsyQa8_9tlw) shots 3, 6, 7; Voyager (yCkM6XEsrRo) shots 9, 10, 11, 24. Plus the 30-frame sheets from round 5. Picture only.

- **Camera:** slow and steady in every 3D shot: a slow push, a slow pull-out, a slow dolly along the object, or a slow orbit that reveals the object's sides (Voyager 24, a true 3D orbit). No fast camera moves, no shake, no visible overshoot or settle. At this sampling the speed looks constant through the shot; cuts often land while the camera is still moving.
- **Objects do the acting:** the object moves inside the slow frame: the craft travels past Earth (Apollo 4), drifts and turns above the limb (Apollo 16), thrusters puff (Apollo 9), a glowing pulse runs along a cable (Ivy Bells 7), crew silhouettes change colour from blue to red to show a state change (Ivy Bells 3). One small action per shot.
- **Energy without a fast camera:** foreground dust streaks (Voyager), light shafts underwater (Ivy Bells), sun glare and lens bloom, shallow depth of field.
- **Long holds on 3D:** 3D shots run 2 to 10 s (Voyager 24 holds 9.6 s on one slow orbit); photo cards and archival are shorter.
- **Tool limit found:** the histogram cut detector misses cuts between dark frames (Apollo 4 and 8, Voyager 9 each hold 2 or 3 shots). Shot counts on dark videos are a floor, not exact.
- Easing, from the PDF's 30 consecutive frames at the start and the end of two moves (`match4/ref/ease_4.jpg`: Apollo 1:54.75 and 1:57.0, Ivy Bells 0:25.85 and 0:28.4): shots open already in motion (no ease-in on screen) and the motion is linear and tiny per frame. At the end, one shot is still drifting when it hard-cuts (Apollo), the other slows to a near hold before the cut (Ivy Bells). No overshoot, no bounce. Rig setting: linear camera at constant slow speed; optional slow-down in the last second; hard cut.

What this means for our rig (to confirm in the movement test, PDF step 4): one slow camera move per 3D shot at constant speed, one small object action inside it, a depth cue (dust, haze, light shafts, depth of field), cut while still moving.

## Round 7: colour (PDF section 3 "Colour"), 6 space videos (2026-12-19)

MEASURED: k-means (10 clusters, Lab) on every saved frame (one per 5 s) of the 6 space videos (SpaceX on Mars, NASA's off-limits room, rocket launch sound, Apollo 12, Voyager, Venus), 96x54 per frame. Whole videos, so archival, photo cards and sponsor segments are included.

| Colour | Share | Role |
|---|---|---|
| `#0B0A0B` near-black | 28% | space, shadow side, backgrounds |
| `#0D1D38` deep navy | 16% | the blue haze of space shots, explainer backdrops |
| `#372D24` dark warm brown | 12% | archival film, Mars and Venus ground, sepia photo cards |
| `#666467`, `#A5A19C` greys | 18% | spacecraft bodies in shade and light |
| `#E9E8E6` near-white | 8% | lit spacecraft, dishes, label text |
| `#624C2A`, `#B07850` browns | 11% | surfaces, warm archival |
| `#6C9BCA` sky blue | 4% | Earth's limb, lit haze |
| `#BA9F38` gold | 3% | gold foil, flames |

- Light split: 49% of pixels dark (L under 20), 37% mid, 14% bright (L over 70).
- Saturated colour is rare: about 10% of pixels. Of those, about 64% are orange to red (hue 0 to 60: flames, Mars, warning labels, the Ivy Bells red map) and about 32% cyan to blue (hue 180 to 240: glows, light pulses, Earth).
- Reading: a dark base (black plus deep navy), matte white and grey objects, and one warm accent (orange) against one cool accent (cyan), used sparingly. The colour comes from lit objects, not from coloured backgrounds.

## Round 8: light and proportions (2026-12-19)

**Light** (OBSERVED on the frames in `match4/ref/` and `match4/prop/sheet.jpg`; shadows read for direction):
- Space shots: one hard key light from one side, a near-black shadow side (little or no fill), a thin rim or edge light that separates the object from the dark. Often a visible light source in frame: the Sun as a bright point with glare, or a soft blue glow behind the object (the navy haze).
- Depth cues: shallow depth of field, out-of-focus dust or streaks in front, light shafts underwater (Ivy Bells), lens bloom on bright edges.
- Studio objects (the Venus lander cutaway): soft large light from above, a soft floor shadow, a dark backdrop that falls off to black at the edges.
- Surfaces are matte: white paint, grey metal, gold foil read soft, not mirror-like. Reflections are rare.

**Proportions** (MEASURED, white-pixel extents in `match4/prop/`; heights as share of frame height):
- Label word ("VELOCITY", thin caps): about 6% (about 65 px at 1080p). Number under it (bold digits, thin unit): about 5%. Right edge about 14% in from the frame's right side; the pair is right-aligned.
- Date tag ("14th February" thin, "1990" bold): about 7 to 9% with ascenders; left edge about 31% in.
- Label inside a cutaway ("25 BAR", bold number plus thin unit): about 8%, centred on the filled section.
- Part label with a leader line ("VIDICON CAMERAS", thin caps): about 3%.
- Font pattern: one geometric sans in two weights, thin for words, bold for numbers (Montserrat-like: GUESS).
- Subject size (OBSERVED): hero objects fill about 45 to 75% of the frame height; wide shots keep the object at 15 to 30%.

## How it was made (PDF section 3 table), per part

| Part | What we see | How it was made | Proof label | How we build it |
|---|---|---|---|---|
| 3D hero objects | Spacecraft, landers, planets that show new sides as the camera orbits | 3D in Blender | MEASURED: their Blender screen at 8:58 of the Voyager video (shot 93) | Blender on Colab (`colab/dc03_hero_shots.py`, `colab/dc03_spacecraft_hero.py`), NASA 3D models where they exist |
| Cutaways | Object sliced open, one section filled and labelled | 3D boolean cut, studio light, label added on top | OBSERVED | Same Blender rig with a cut and thick cut faces |
| Flat diagrams | Orbits, filter wheels, camera tube, maps | 2D vector motion graphics (tool unknown: GUESS After Effects) | OBSERVED | Remotion 2D on the same palette |
| Photo cards | Real NASA photos in a thin frame on dark blue with diagonal light lines, slow push | 2D compositing of real photos | OBSERVED | Remotion card template plus licensed NASA images |
| Archival film | Old engineering footage, graded warm | Real footage | OBSERVED | NASA archival, licence-logged |
| Text | One label or readout at a time, thin plus bold | Motion graphics on top of the render | MEASURED sizes above | Remotion text layer |
| Dust, glare, haze | Streaks, bloom, blue glow | In-render particles and lens effects, or added on top (unknown) | OBSERVED | Blender particles or a composited layer |

## The five things that matter most (from the finished picture study, 2026-12-19; every still is checked against these)

1. **Dark base, matte objects, rare colour.** About half of every frame is near-black or deep navy; objects are matte white, grey and gold; saturated colour is about 10% of pixels and is either a warm orange accent or a cool cyan one (round 7).
2. **3D carries the story.** About 60% of the story time is 3D renders (Blender), one hero object per shot, filling 45 to 75% of the frame height, lit by one hard key with a near-black shadow side, a rim light and a visible light source or blue glow (rounds 6 and 8, picture mix).
3. **Slow camera, the object acts.** One slow camera move per shot at constant speed (no ease-in, no bounce), one small object action inside it (a thruster, a light pulse, a colour change), depth from dust, haze, light shafts or depth of field, and the cut lands while it still moves (rounds 5 and 6).
4. **Almost no text.** One label or one readout at a time, thin words with bold numbers, white, about 5 to 7% of frame height, right-aligned about 14% from the edge; about 4 text moments in the first 2.5 minutes (round 8, shot table).
5. **Real proof shown as objects.** NASA photos as framed cards on dark blue with thin diagonal light lines (about 12%), short archival film (about 5%), and flat 2D diagrams for insides and orbits (about 18%) (picture mix).

Our signature on top (owner, 2026-12-19, inspired, not a copy): the cut-open world, a cutaway of the topic's object in the hook and the thumbnail.

## Round 9: the second look, "How The CIA Hacked Russia" (Ivy Bells), chosen by the owner 2026-12-19

Evidence: `reference_study/SHOT_TABLE_PRIMAL_IVYBELLS.md` (79 shots), movement sheets `Videos/spacerace_study/primal_space_study/match4/ref/ivybells_move_sheets.jpg` (10 shots), reference frames `reference_frames_v7/ivy_*.png`. Picture only.

**Picture mix** (MEASURED from the shot table, story part, sponsor excluded): 3D rooms with human figures 26%, red-orange maps 23%, teal underwater 3D 15%, real portrait photos 9%, archival film 7%, title and date cards 7%, surveillance images 4%, documents 3%, mannequin crowd 3%, Earth 2%.

**Movement** (OBSERVED, 8 frames across each shot):
- Maps: slow drift or push while the map builds: a path draws itself, dots and labels pop in, years count up (1974 to 1979), a dashed route carries an icon. One shot pushes from a real wall map inside a 3D office into the flat map (a transition inside the world).
- Underwater: slow drift while parts light up (a cyan pulse along the cable, a red dot, a screen turning on).
- Rooms: slow push or arc around figures that barely move (a held handshake, a turned head); one number pops in ("+$35,000" in green). The crowd shot tracks forward with one walking man in colour among white mannequins.
- Same rule as the space look: slow camera, the action is inside the frame.

**Colour** (MEASURED, k-means on 113 saved frames): charcoal teal `#1A1F21` 26%, warm near-black `#0A0907` 19%, off-white `#E2E0D7` 12% (paper, labels), teal `#2F474F` 9%, olive grey `#5E6558` 9%, warm brown `#412E1E` 7%, red-orange `#C04122` 7% (the maps), cyan `#4CD4D8` 2% (glows). Saturated pixels 11%: about 79% red-orange, 20% cyan. Light split: 48% dark, 36% mid, 16% bright.

**Light** (OBSERVED): underwater: soft light shafts from above, teal fog, no hard shadows. Rooms: one warm practical light (desk lamp, green banker's lamp) in a dark room, faces half lit; the red wall map often lit behind the figures.

**Proportions**: map place label (condensed stencil-like caps, white) about 5.8% of frame height, MEASURED; person name card, two lines of big condensed caps, about 17% of the height, OBSERVED estimate; map dots about 2%.

**How it was made** (clues, not proof): maps are 2D motion graphics (flat shapes, line draws, counters); underwater and rooms are 3D with volumetric light; the human figures look like posed stock 3D characters (GUESS: Blender or a game engine; their Blender screen in the Voyager video makes Blender likely); the crowd is many copies of one mannequin with a walk cycle.

**What it adds to the five things**: (a) red-orange maps on charcoal with a grid are the "where and when" device; (b) people in dim 3D rooms carry the human story; (c) real portraits with big condensed caps names. For space history: mission maps (launch sites, routes, ground tracks) in this grammar; dim 3D rooms (mission control, an office, a lab) with figures; NASA archival and portraits with names.
