# Dizzy Cosmos v7 match tests (style lock stage 3)

Flodit PDF section 3 "Rebuild the style in this order", steps 1 to 5, one block per picture part. Reference frames (private, outside git): `C:/Users/Administrator/Videos/spacerace_study/primal_space_study/reference_frames_v7/`. The four stills sent on 2026-12-19 before the study was finished count only as early practice; they are not these match tests.

## Step 1: three test frames per part, and what makes each one work

### Part: 3D (hero objects and cutaways)
1. **Main look: `spacecraft_voyager_1m04.png`** (Voyager over a navy haze). Works because: one matte white object against a dark gradient, low angle so the dish reads as big, one hard key from the upper left, near-black shadow side, a soft blue glow behind, a few blurred dust specks for depth. The object fills about two thirds of the height.
2. **Hardest picture: `cutaway_venus_1m32.png`** (the Venus lander cut open). Works because: thick cut faces read as a solid object, one section filled with a flat colour and one bold label ("25 BAR"), interior detail stays small and grey so the filled section wins, soft studio light from above, a soft floor shadow, black falloff at the edges. Hardest because it needs modelling (thick walls, interior parts) and studio light at once.
3. **Main object: `partlabel_voyager_1m34.png`** (camera platform close-up with "VIDICON CAMERAS"). Works because: a close-up that fills the frame with readable parts, gritty matte textures, hard light, black background, one thin leader line to one thin caps label about 3% of the height.

### Part: 2D (flat diagrams and readouts)
1. **Main look: `flat2d_filterwheel_voyager_2m12.png`** (filter wheel). Works because: flat shapes with almost no shading except one metallic gradient ring, a dark-to-mid blue backdrop with thin bright diagonal lines, a few saturated colours only inside the object, the object centred and about 80% of the height.
2. **Hardest picture: `orbit_apollo_0m14.png`** (orbit paths). Works because: thick soft white lines with a slight glow, the paths cross and loop, real-looking small planet discs, a textured navy backdrop with a vignette. Hardest because the lines must look hand-drawn and alive, not vector-perfect.
3. **Main object: `readout_apollo_1m06.png`** (rocket with VELOCITY and ALTITUDE). Works because: one small 3D object on a clean blue gradient, two readouts right-aligned, thin word over a bold number, about 6% and 5% of the height, lots of empty space.

### Part: Photo cards and archival
1. **Main look: `photocard_voyager_1m57.png`** (Jupiter photo card). Works because: the real NASA photo sits as a flat card about 75% of the height, no border or shadow, on a dark navy backdrop with thin bright diagonal lines running behind it; the photo keeps its own colours; a slow push.
2. **Hardest picture: `hook_datetag_voyager_0m12.png`** (the Pale Blue Dot streaks, full frame, with a date tag). Hardest because the photo is pushed into until its grain and light streaks fill the frame, and the tag (thin "14th February", bold "1990") sits on top without a box.
3. **Main object: archival film frame** (Voyager 1:36, the engineer at the camera, shot 30 in the shot table). Works because: real footage with its own warm grade and grain, full frame, short.

## Steps 2 and 3: 2D and photo cards (2026-12-19)

Built by `studio/scripts/v7_stills.py` (stills, PC, no render). Files: `C:/Users/Administrator/Videos/spacerace_study/primal_space_study/mt_v7/` (`step2_2d_pluto_layers.png`, `step2_photocard_pluto.png`, side by sides `step3_2d.jpg`, `step3_photocard.jpg` with a black-and-white row).

- 2D, our scene: Pluto's layers as a flat cross-section (ice shell, ocean, rock core) in their filter-wheel grammar. Photo card: NASA PIA19952 (the heart), about 76% of the height, no border.
- Round 1, three biggest differences: (1) the light lines: theirs few, thick, glowing; ours thin, many, parallel. (2) the 2D object: theirs dark overall with small parts (rimmed windows, screws, glass highlights); ours flat bright rings, and in black and white our white ice ring dominated. (3) the photo crop: ours showed a black night-side wedge that read as a hole.
- Round 2 fixed (2) and (3): dark disc dominates, layers sit in a brass-rimmed window with three screws and two glass streaks, ice moved to a mid value (black and white now matches theirs); crop moved to the lit side.
- The line problem came back twice (wrong fan direction, then bunched on the left), so the method changed (PDF section 3 step 3): their line layout was MEASURED with Hough line detection on the reference (perspective lines converging above and right of the frame, near (1.25 W, -1.2 H), shallow about 28 degrees upper left, steep 67 to 77 degrees on the right) and ours is built from those numbers. Round 3 matches the layout.
- Still different (next round or the movement test): their left side is darker with fewer lines; their photo has old-scan softness (ours is a sharp NASA image, kept on purpose).

## Steps 2 and 3: 3D (2026-12-19)

Our scene: the NASA New Horizons model (NASA VTAD, licence-logged) in Blender on Colab L4 (`colab/dc03_spacecraft_hero.py`, 3 views, about 30 s per run), finished on the PC with the navy haze and dust (`studio/scripts/v7_stills.py` `finish_space`). Files: `mt_v7/3d_r1/`, `3d_r2/`, `3d_r3/`, side by side `mt_v7/step3_3d.jpg`.
- Round 1, three biggest differences against their Voyager 1:04: (1) light: ours evenly lit, theirs one hard key and a near-black shadow side; (2) colour: our yellow foil dominated and the low angle hid the white dish face; (3) backdrop: ours bright blue everywhere, theirs near-black with the glow only behind the object.
- Round 2: camera above so the white dish face shows; darker backdrop with the glow behind the craft. The foil still lit evenly.
- Round 3: found the cause: the "rim" light sat beside the camera and acted as a front light. Rim moved behind, key to the side, foil made duller and less yellow. In black and white the values now match: white dish, mid-grey body, near-black shadow, dark space.
- Still different: their camera is lower with the object bigger; they have motion streaks of dust (movement test).

## Step 4: 3D movement test, round 1 (2026-12-19)

120 frames (5 s, 24 fps) on Colab L4 in 17.2 min (about 8.6 s a frame at 48 samples): one slow linear push and drift, the craft turning 4 degrees, no ease (study rounds 5 and 6). Finished on the PC with far dust drifting and near dust streaks crossing (`finish_space_motion`). Files: `mt_v7/ours_newhorizons_move_5s.mp4`, side by side with their Voyager 1:02 `mt_v7/movement_test_3d_side_by_side.mp4`, sheet `mt_v7/movement_sheet.jpg`. Picture only (Claude saw stills; Gemini has not watched it yet).
- Matches: camera speed and kind (barely moving, slow drift and turn), energy from dust, not from the camera.
- Three biggest differences: (1) dark parts on our craft's right side (shadowed power unit, black parts) merge into the background and read as holes; theirs always keep an edge light; (2) their dust streaks are denser and brighter; (3) our foil reads more yellow in motion than in the round 3 still (the finishing step did not darken it).
- Next round: rim light from the right side as well, a dust layer in Blender or a denser streak layer, the same colour correction as the still. Then Gemini watches the pair.

## Step 1 for the second look (Ivy Bells), 2026-12-19

### Part: Mission maps (red-orange map on a charcoal grid)
1. **Main look: `ivy_tf_254.png`** (the 1974 to 1979 map). Works because: one flat red-orange land colour on charcoal, no shading, a thin white route that draws itself, one white dot per place, a big grey year in condensed caps that counts up; the map is cropped tight so the shape of the coast becomes graphic.
2. **Hardest picture: `ivy_tf_40.png`** (push from a real wall map in a 3D office into the flat map). Hardest because two worlds meet: a lit 3D room with a physical map that becomes the flat graphic map without a cut.
3. **Main object: `ivy_20.png`** (dot plus "NUCLEAR BASE" label). Works because: one white dot, one condensed caps label about 5.8% of the height, nothing else on the map.

### Part: Tinted 3D scene with figures
1. **Main look: `ivy_tf_437.png`** (the handshake under a green desk lamp). Works because: one warm practical light in a dark room, faces half lit, figures still, a prop (the lamp) gives the colour accent, shallow depth of field.
2. **Hardest picture: `ivy_tf_482.png`** (crowd of white mannequins with one man in colour). Hardest because: dozens of walking figures, a daylight square, the one coloured figure must stay readable while the camera tracks.
3. **Main object: `ivy_tf_160.png`** (teal underwater pod under light shafts). Works because: monochrome teal fog, soft shafts from above, one object, no hard shadows.

For space history these become: a mission map (for Pluto: Lowell Observatory, Flagstaff, 1930; New Horizons' route); a dim room with figures (Clyde Tombaugh at the blink comparator in 1930, or mission control in 2015); a tinted 3D scene (the observatory dome at night).

## 3D and the remaining steps

 Order per part: one still in our own scene (Pluto and New Horizons), matched in order (shapes and depth, light, main colours, surfaces and edges, small details, finishing effects), then the side by side in colour and black and white, then a 3 to 5 s movement test, then the private 1:1 rebuild of one reference moment, sent to the owner with "Does this match the original? Tell me anything that looks different."
