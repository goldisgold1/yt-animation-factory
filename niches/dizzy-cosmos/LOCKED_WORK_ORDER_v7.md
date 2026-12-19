# Style lock: Dizzy Cosmos v7 look, inspired by Primal Space

Made from `skills/recreate-animation-style/templates/STYLE_LOCK_TEMPLATE.md` on 2026-12-19 (replaces the first locked work order of the same day). It is the Flodit PDF page 3 order as one checklist that the owner and every agent read together.

Rules:
- One stage at a time, top to bottom. Never start a box in a later stage while an earlier box is open (a parallel background job is fine if it is written next to its box).
- Tick `- [x]` only with proof on the same line: `Proof: <file path>`. No proof, no tick.
- Never rename or relabel a step to make it look done (stills are not a match test).
- Status: `python skills/recreate-animation-style/tools/style_lock_status.py <this file>`. Paste its one-line summary at the top of every update to the owner.
- `scripts/episode_gates.py` (sop_version 4, `"style_lock": "../../LOCKED_WORK_ORDER_v7.md"` in GATES.json) blocks hook, voice, render and upload until stages 1 to 4 are ticked.

## Sources, in order of authority (reread at the start of every stage)

1. The owner's newest words (PDF section 2: his latest message comes first). Paraphrase with the date, never quote.
2. The Flodit PDF, untouched: `skills/recreate-animation-style/references/flodit-animation-guide-ultra.pdf` (text copy `.txt`, page markers "flodit.com N").
3. Our method, which only adds to the PDF (if it seems to weaken a PDF rule, the PDF wins; tell the owner):
   - Documentary addendum A1 to A9 (`references/DOCUMENTARY-ADDENDUM.md`).
   - Market gates 0 to 4 (`skills/kich-ban-dizzy-cosmos/references/MARKET-GATES.md`): compare every stage with several winning channels; the market decides craft questions, the owner gives the final yes.
   - SOP changes, newest last: v2 (`niches/dizzy-cosmos/SOP-AUDIT-2026-12-18.md`), v3 (`niches/dizzy-cosmos/SOP-RECHECK-2026-12-19.md`), v4 (this lock and the score floor of 4, `niches/dizzy-cosmos/SKILLS_VS_PDF_CUT_LIST_2026-12-19.md`).
   - Runbook lessons (`skills/lam-video-dizzy-cosmos/references/GEMINI-RUNBOOK.md`).
4. Standing owner decisions (keep this list current): AI voice pacing is his exception (2026-12-18); our look is inspired by the reference, not a copy, and the 1:1 rebuild stays private (2026-12-19); renders run on Colab, never on his PC; Gemini watches and listens, Claude never claims to hear.

Before ticking the first box of a stage, write one line under the stage heading: `Reread: <date>, PDF pages <n>, <method files>, changes since last time: <none or what>`.

## Stage 1: Study (PDF section 3, pages 4 to 6; addendum A1)
Read: PDF pages 4 to 6; addendum A1, A6; market set in MARKET-GATES.
Reread: 2026-12-19, PDF pages 3 to 7, addendum A1 to A9, MARKET-GATES, SOP v3 and v4; changes since last time: v4 lock, score floor 4, owner's "inspired, not copy".

- [x] Reference set listed: at least 20 full videos in two tiers (top and latest). Proof: reference_study/PRIMAL_SPACE_STYLE_STUDY_2026-12-19.md round 4
- [x] Pass 1, viewer: what it is about, why people keep watching, how it feels. Proof: reference_study/PRIMAL_SPACE_STYLE_STUDY_2026-12-19.md rounds 1 to 4
- [x] Pass 2, picture: full-size frames; shapes, edges, surfaces, light, colour, depth. Proof: reference_study/PRIMAL_SPACE_STYLE_STUDY_2026-12-19.md rounds 1 to 4
- [ ] Pass 3, movement: the PDF's 30-frame sheets on the main moves of at least 3 videos; objects and camera separately; start, end, top speed, overshoot, settle, easing. Proof: (partial: Voyager 1:02 and 1:29 sheets, round 5 correction; 2 more videos to go)
- [ ] Pass 4, sound: voice, music, effects and quiet parts with times, by a listener that can hear (or marked not heard). Proof: (waits on Gemini, about 05:00 ICT 2026-12-20; loudness only so far)
- [ ] Shot table for one whole reference video: start, end, what we see, camera, action, text, sound, job. Proof: (partial: reference_study/SHOT_TABLE_PRIMAL_VOYAGER_0-150.md, 0:00 to 2:30 of 9:36)
- [ ] Measured: probe, cuts, look (PDF "Measure it" commands or equivalents), picture mix per addendum A1 point 6. Proof:
- [ ] Colour: main, background, shadow and accent colours with rough share. Proof:
- [ ] Light: main light direction, shadow softness and colour, edge light, glow, haze, reflections. Proof:
- [ ] Proportions: text height, subject size, line thickness against picture height. Proof:
- [ ] How it was made (PDF section 3 table), one row per part. Proof:
- [ ] Five things that matter most. Proof:

## Stage 2: Style sheet (PDF section 3; `templates/STYLE_SHEET_TEMPLATE.md`)
Read: PDF page 4 (the ten rows); addendum A1 point 6, A5 (labels; no statistic becomes a gate).

- [ ] Ten rows filled from Stage 1 proof, each value MEASURED, OBSERVED or GUESS. Proof:
- [ ] Reference frames saved next to the sheet. Proof:
- [ ] Five things that matter most copied in, the first still will be checked against them. Proof:

## Stage 3: Match tests (PDF section 3 "Rebuild the style in this order" steps 1 to 5; addendum A2). Repeat the block for each part.
Read: PDF pages 6 and 7; addendum A2, A2b (hook sound), A7 (scale zooms); runbook lessons for the tool used (Blender on Colab, Remotion).

### Part: 3D (hero objects and cutaways)
- [ ] Step 1, three test frames: main look, hardest picture, main object, each with what makes it work. Proof:
- [ ] Step 2, one still in our own scene, matched in order: shapes and depth, light, main colours, surfaces and edges, small details, finishing effects. Proof:
- [ ] Step 3, side by side at the same size, in colour and in black and white; three biggest differences fixed; compared again. Proof:
- [ ] Step 4, 3 to 5 second movement test: one main action, one camera move, one scene change; speed, pauses, blur, settle matched. Proof:
- [ ] Step 5, match test: private 5 to 10 second 1:1 rebuild of one reference moment, side by side at the same times, sent with "Does this match the original? Tell me anything that looks different." Proof:

### Part: 2D (flat diagrams and maps)
- [ ] Step 1, three test frames: main look, hardest picture, main object, each with what makes it work. Proof:
- [ ] Step 2, one still in our own scene, matched in order: shapes and depth, light, main colours, surfaces and edges, small details, finishing effects. Proof:
- [ ] Step 3, side by side at the same size, in colour and in black and white; three biggest differences fixed; compared again. Proof:
- [ ] Step 4, 3 to 5 second movement test: one main action, one camera move, one scene change; speed, pauses, blur, settle matched. Proof:
- [ ] Step 5, match test: private 5 to 10 second 1:1 rebuild of one reference moment, side by side at the same times, sent with "Does this match the original? Tell me anything that looks different." Proof:

### Part: Photo cards and archival
- [ ] Step 1, three test frames: main look, hardest picture, main object, each with what makes it work. Proof:
- [ ] Step 2, one still in our own scene, matched in order: shapes and depth, light, main colours, surfaces and edges, small details, finishing effects. Proof:
- [ ] Step 3, side by side at the same size, in colour and in black and white; three biggest differences fixed; compared again. Proof:
- [ ] Step 4, 3 to 5 second movement test: one main action, one camera move, one scene change; speed, pauses, blur, settle matched. Proof:
- [ ] Step 5, match test: private 5 to 10 second 1:1 rebuild of one reference moment, side by side at the same times, sent with "Does this match the original? Tell me anything that looks different." Proof:

### Part: Hook sound
- [ ] Step 1, three test frames: main look, hardest picture, main object, each with what makes it work. Proof:
- [ ] Step 2, one still in our own scene, matched in order: shapes and depth, light, main colours, surfaces and edges, small details, finishing effects. Proof:
- [ ] Step 3, side by side at the same size, in colour and in black and white; three biggest differences fixed; compared again. Proof:
- [ ] Step 4, 3 to 5 second movement test: one main action, one camera move, one scene change; speed, pauses, blur, settle matched. Proof:
- [ ] Step 5, match test: private 5 to 10 second 1:1 rebuild of one reference moment, side by side at the same times, sent with "Does this match the original? Tell me anything that looks different." Proof:

## Stage 4: Owner approves the match (PDF section 2)
Read: PDF page 3; addendum A2 rule 3.

- [ ] The owner says each match test matches. His decision paraphrased with the date in the style sheet. Proof:
- [ ] Settings saved in one place (PDF section 3 step 6). Proof:

## Stage 5: Pilot (addendum A3, documentaries)
Read: addendum A3, A4; MARKET-GATES gate 4a; SOP v3 look pilot rules (hero render in the hook, no text in the hook).

- [ ] 60 to 90 s on our own topic with the approved parts, sound on, beside the closest reference moment; the owner's yes. Proof:

## Stage 6 onward: each PDF step and the detailed version our system runs for it

The PDF is the skeleton for the whole video, not only the style. Our system runs the same steps in the same order, in more detail. For every step: do ours, and check it still meets the PDF line it fills. Ours may add, never skip or weaken.

| PDF step (page 3 order) | PDF section | Our detailed version | Gate that checks it |
|---|---|---|---|
| (before story) Topic and packaging | 4, 5 | `skill-topic-hunter`, kich-ban stage 1: 10 titles, 3 thumbnails, 9-card feed test (Gate A) | episode_gates `--before hook` |
| Story | 5 | kich-ban stages 2 and 3: research pack, rhythm card from 3 channels (Gate 0), 4-unit spine, 3 hooks | `--before hook` |
| (inside script) Hook first | 5 (first line, promise in 10 s) | kich-ban stage 4: hook voiced and heard against 3 channels (Gate 1), owner hears it | `--before voice` |
| Script | 5 | kich-ban stage 5: full script, humanizer, humour, fact trace, pattern check against the market (Gate 2), 8-minute floor | `--before voice` |
| Key pictures | 5, 7 | lam-video line plan (Line, Key word, What we see, Action, Camera, Sound); look pilot in motion (Gate 4a) | `--before voice` (v3) |
| Voice | 12 | kich-ban stage 6: voice sample (Gate 3), one take, never sped up, radio cut | `--before voice` |
| Timing plan | 5, 12 | lam-video shot list on word cues, market check on the plan (addendum A8) | `--before render` |
| Build | 6 to 14 | lam-video quality tiers: Blender on Colab, Remotion 2D, archival with licences, mix with 2 to 4 cues | `--before render` |
| Preview and fix | 15 | stills sheet, frame checks, one heavy render at a time | |
| Separate checkers | 15 check 6 | one checker per PDF row (Gemini can see and hear) | |
| Final render, check the file | 13, 17 | hygiene script, loudness, sha256 recorded | `--before upload` |
| (added) Side-by-side, sound on | 15 check 4 | Gate 4b against 2+ channels, every row 4 or more, then the owner | `--before upload` |
| Deliver | 17 | upload pack, 3 thumbnails; the owner clicks upload | owner |
| (added) Learn | 17 | addendum A9: numbers at 48 h and 7 days into the next build log | |
