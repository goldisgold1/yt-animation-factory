# Dizzy Cosmos 2D Rebuild Plan (v6, 2026-12-16)

Goal: 2D motion graphics that feel like `@TheSpaceRaceYT`'s (illustrated, warm, colourful, textured, badges that pop on cue) with our own designs, topics and layouts. This follows Flodit PDF section 3 ("Rebuild the style in this order") and section 6. Style values, once approved, go in `STYLE_SHEET.md` section 5, not here.

## Why the old 2D failed

`studio/src/spacerace_engine/vector_explainer/EpisodePrimitives.tsx` was built to pass `extract_negative_style_budget.py` (at least 55% plain background, no long horizontal lines, low edge density). Those numbers were written to stop cheap AI HUD boxes. They also forced the look into thin 1 to 2 px lines on flat black with legends and stat boxes, which is the opposite of the reference. The PDF's own warnings describe what happened: "empty backgrounds, every item floating" (section 7, flat 2D) and "false precision" (section 7, data story). Pixel statistics can describe a style; they can't make one. And the thin-stroke numbers weren't even Space Race's: they were measured on Mr. Science (`NX1_E9zndps`) and credited to Space Race by mistake.

Keep from it: the deterministic frame clock, word cues from `words.json`, and `assertSceneClearance` for safe margins (PDF sections 11 and 14). Drop: the look.

## Step 1: Three reference frames (PDF section 3, rebuild step 1)

Pick from real reference videos, saved full size in `niches/dizzy-cosmos/reference_frames/`:

1. **Main look:** an orbit or solar-system diagram (the audit saw a glowing sun, a textured tilted Kuiper Belt, chunky planets, then Pluto's oval orbit traced round a golden sun).
2. **Hardest picture:** the scale comparison (landers as detailed cut-outs on a purple canvas, camera zooms out as one dwarfs the others, dashed yellow callout and a pill badge).
3. **Main object:** one data badge popping on its word.

Starting points: the audit's second and third pairs, `1ozN_0gYTBk` from 3:50 (orbits) and `64ZgzunmPOU` from 5:45 (scale and editing). Those ids come from the session transcript, not the audit text, so confirm them by watching. Whoever does the re-study picks the exact frames, writes the video id and time in the file name, and writes under each frame what makes it work: shapes, glow, colours with hex, texture and grain, edges, depth layers, text style, and proportions (line thickness to picture height, text height to picture height, subject size to frame; PDF section 3 "Measure it").

## Step 2: Choose the method with the hardest still (PDF section 6)

The PDF says: if you aren't sure, make the hardest still first and keep the method that looks best. Make frame 2 (scale comparison) two ways:

- **A. Remotion with textured layers:** SVG and Canvas layers with real texture (noise and grain filters, soft radial glows, painted gradients), planets built from real NASA maps on discs with stylised shading, chunky shapes, separate front, middle and back layers (PDF section 7, flat 2D). Fits our existing Remotion stack.
- **B. Blender 2.5D layers plus Remotion:** planets, belts and spacecraft rendered in Blender (orthographic camera, emission and toon shading, glow) as image layers, with badges, callouts and text animated in Remotion. Uses the Colab rig we already have.

No AI image generation for the look unless the user approves it first (he questioned it on 2026-12-16).

## Step 3: Still, side by side, fix the top three (PDF section 3, rebuild steps 2 and 3)

1. Build in this order: overall shapes and depth, light, main colours, surfaces and edges, small details, finishing effects. Effects can't fix weak shapes or light.
2. Put it beside the reference frame at the same size. Compare in colour and in black and white, whole frame then zoomed details.
3. Fix the three biggest differences, compare again. If the same problem comes back twice, change the method (A to B or back).
4. Check the five most important traits from the style sheet.

## Step 4: Movement test, 3 to 5 seconds (PDF section 3 step 4, section 10)

One badge pop, one orbit trace, one camera zoom out. Step through the reference move frame by frame first:

    ffmpeg -ss <start> -t 1 -i reference.mp4 -vf "scale=360:-2,tile=6x5" -frames:v 1 -update 1 study/move.png

Match speed, pauses, overshoot and settle. Starting points if the reference shows nothing different (PDF section 10): entrances 0.3 to 0.5 s with a fast start and soft stop, moves across 0.5 to 0.8 s soft both ends, bounce 10 to 15% only on light pops and landings, never squash text, group items 0.06 to 0.1 s apart, about 1 s to read a number. Time each pop to its word in `words.json`.

## Step 5: Match test and the user's yes (PDF section 3 step 5)

Rebuild reference frame 2's moment (5 to 10 seconds) as closely as possible: same scene type, camera, movement, timing, light, colours. Side by side with the original at the same size and times. Ask the user: "Does this match the original? Tell me anything that looks different." Fix and resend until he says yes. Private only: never posted, never in an episode.

## Step 6: Save settings, then build the kit

1. Write the approved colours, glow sizes, grain amount, line weights as a share of picture height, badge and callout style, easings and text style into `STYLE_SHEET.md` section 5.
2. Only then build reusable scenes, one at a time, each passing its own still check against the closest reference frame: orbit system, scale comparison, badge and callout, map, timeline, cross-section.
3. Per PDF section 5: show each named item as it's said, cause before reaction, one new idea at a time.

## The order around it (from the addendum)

Re-study with sound, then the hook sound match test (voice and music), then match tests for 3D, 2D (this plan), archival and edit rhythm, then the 60 to 90 second pilot, then the next episode. Each step waits for the user's yes.
