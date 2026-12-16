# Documentary Addendum (v6)

This file adds to the untouched `flodit-animation-guide-ultra.pdf`. It never removes or weakens a PDF rule. If anything here seems to contradict the PDF, the PDF wins and you tell the user. Section numbers are the PDF's own; the text copy is `flodit-animation-guide-ultra.txt`.

## Why this file exists

The PDF was written for videos of 30 to 90 seconds (sections 1, 2, 5). Long YouTube documentaries add three problems the PDF doesn't meet head on:

1. Sound carries most of the feel: the hook, the narrator's delivery and the music mood. A documentary that looks right and sounds wrong fails in the first few seconds.
2. One episode mixes several parts (for example 3D, 2D motion graphics, archival footage), and each part has its own look to match.
3. A full episode costs hours to build, so a wrong style found at the end wastes days.

The pattern this file prevents: a study that never listens, the PDF's match test replaced by model scores on muted clips, Python thresholds treated as proof of style, and several full renders made before anyone compares one with the reference with sound on. In that pattern the user's gut is right and the scores are wrong. (This repo's own case history is in `docs/OPUS-REVIEW-2026-12-16.md`.)

## A1. Study: whole videos, with sound (adds to PDF section 3)

1. Study at least three full reference videos from the benchmark channel, plus one or two peers. The PDF's 36-second contact sheet covers only the start; make sheets for the whole runtime.
2. Do the PDF's sound pass for real: list voice, music, effects and quiet parts with their times. For documentaries also write down:
   - Time from first frame to first spoken word, and what plays before it.
   - How the hook is written: a question, a mystery, a surprise, or facts. Quote the hook's first two lines in the study notes (study only; never reuse them).
   - The narrator's feel: pitch, warmth, pace changes, pauses, how numbers are said (rounded or exact).
   - Music: instruments, mood, how often it changes, whether it stops for moments.
3. Cuts: for each act (hook, explainer, body, ending) count hard cuts and dissolves separately, and note the average and shortest shot. Never turn a dissolve seen in one place into a rule for the whole video.
4. Colour and light across parts: note whether 3D, 2D and archival share one grade, and how.
5. If the model doing the study cannot hear (Claude cannot; see PDF section 18, earshot), the sound pass is done by a model that receives audio, by earshot, or by the user, and the study says which. Otherwise the Sound row says "not heard" and the study is unfinished.

## A2. One match test per part, with sound where the part has sound (adds to PDF section 3 steps 1 to 5)

The PDF's match test is a private 5 to 10 second rebuild of one real moment of the reference, put side by side with the original and approved by the user. For a documentary, do one for each part:

| Part | What the match test rebuilds | How it is compared |
|---|---|---|
| Hook sound | The reference's first 20 to 30 seconds of sound, rebuilt: the same silence or music before the first word, the reference's own hook lines read by our candidate voice (private, never used), our candidate music | Back to back, sound on, eyes closed (`tools/make_sound_on_pair.py --audio-only`) |
| 3D | One reference 3D shot: same kind of subject, framing, light and camera move | Side by side, same size, colour and black and white (PDF section 3 step 3) |
| 2D motion graphics | One reference 2D sequence: same kind of diagram, palette, texture, movement and text | Side by side, then back to back with sound |
| Archival | One reference archival moment: grade, crop, movement, credit style | Side by side |

Rules:

1. Same moment, rebuilt. Not our own topic. Two different topics side by side hide the differences, which is how the old "60s pilot on our own topic" let a weak style through.
2. Still first, then a 3 to 5 second movement test, then the match test (PDF section 3 steps 2 to 5). Fix the three biggest differences each round. If the same problem comes back twice, change the method (PDF section 3 step 3).
3. Send each match test to the user with the PDF's question: "Does this match the original? Tell me anything that looks different." Wait for a yes. A model may list differences before you send it; a model never approves it.
4. Never post a match test or use it in a video (PDF section 3).

## A3. Pilot before any full episode (documentaries only)

After every match test is approved:

1. Build a 60 to 90 second pilot on our own topic: the real hook (sound and picture) plus one stretch where the parts meet. Use the approved voice, music, grade and cut types. This is also the test of the edit rhythm (cut types and timing where parts meet). Its own short script is exempt from any "no scripting before the pilot" rule.
2. Run the PDF section 15 checkers on it (A4 below).
3. Send it to the user beside the closest reference moment, back to back with sound. Wait for a yes before writing or rendering the full episode.

Why: a 90 second pilot costs an hour; a full episode costs a day or more.

## A4. Checkers and the side-by-side, with sound (adds to PDF section 15)

1. Every checker in PDF section 15 check 6 gets only its job, the style sheet, the reference clips or frames, and the draft. Never the builder's notes, scores or reasons.
2. A checker returns problems with times, worst first. It does not return a pass. "Looks good" is not an answer. If it finds nothing, it says what it looked at and listened to.
3. The Sound checker and the side-by-side checker must receive the audio. Before trusting the report, confirm it states it heard the voice and music (for example by quoting one spoken line and naming the music's instruments at a given time). A report without that is "not heard" and the check did not run.
4. Do not swap in a cheaper or faster model to save time. Use the strongest model available that takes video with audio.
5. Side-by-side for every episode, not only the first: at least three matching moments (hook, a 2D stretch, a stretch where parts meet), ours and the reference back to back with sound (`tools/make_sound_on_pair.py`). The checker writes the five worst differences with times and scores the PDF section 15 check 4 table (1 to 5 per part; Originality only passes at 5). Any part under 4 is fixed and re-checked. "Don't raise a score just to finish" (PDF section 15).
6. Then the user watches the same pairs. The episode is not ready until the user says yes. No script, model score or contact sheet replaces this.

## A5. What scripts may and may not decide (adds to PDF section 17)

Scripts check things that have one right answer:

- Format: size, frame rate, pixel format, colour range, codec, audio stream present.
- Length: the file matches the timing plan.
- Sound levels measured on the final file: loudness about -14 LUFS, peak -1 dBTP or lower (PDF section 13). Voice clarity measured on the stems (PDF section 13).
- The first frame isn't blank and the ending isn't cut off (PDF section 17).
- Text hygiene: no em dashes or en dashes.

Scripts never decide:

- Whether the style, sound, story or pacing matches the reference.
- Shot-mix percentages, shot-length bands, cut counts, pixel statistics or words per minute as pass or fail. These may be written in the style sheet as MEASURED descriptions to guide the build.

A script's output always says "technical check only, not a style verdict".

## A6. Working with long videos

1. Delegate heavy media work (browser loops, many-page PDF reads, video watching) to sub-agents so the main thread stays fast. Sub-agents return short problem lists.
2. Search `flodit-animation-guide-ultra.txt` for the section you need instead of loading the whole PDF into the main thread.
3. For a full episode watch, cut the file into chunks with sound (the compiler makes `cold_watch_chunks/`). Give each chunk to one checker that covers every PDF section 15 row it can see and hear in that chunk. Rows that need the whole thing run once: story and facts on the script, final file by the hygiene script, originality and licences on the asset list. That keeps a 14 minute episode near ten checkers, not dozens.
