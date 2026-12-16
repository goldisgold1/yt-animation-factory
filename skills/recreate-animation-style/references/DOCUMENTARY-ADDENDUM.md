# Documentary Addendum (v6)

This file adds to the untouched `flodit-animation-guide-ultra.pdf`. It never removes or weakens a PDF rule. If anything here seems to contradict the PDF, the PDF wins and you tell the user. Section numbers are the PDF's own; the text copy is `flodit-animation-guide-ultra.txt`.

## Why this file exists

The PDF was written for videos of 30 to 90 seconds (sections 1, 2, 5). Long YouTube documentaries add three problems the PDF doesn't meet head on:

1. Sound carries most of the feel: the hook, the narrator's delivery and the music mood. A documentary that looks right and sounds wrong fails in the first few seconds.
2. One episode mixes several parts (for example 3D, 2D motion graphics, archival footage), and each part has its own look to match.
3. A full episode costs hours to build, so a wrong style found at the end wastes days.

The pattern this file prevents: a study that never listens, the PDF's match test replaced by model scores on muted clips, Python thresholds treated as proof of style, and several full renders made before anyone compares one with the reference with sound on. In that pattern the user's gut is right and the scores are wrong. (This repo's own case history is in `docs/OPUS-REVIEW-2026-12-16.md`.)

## A1. Study: whole videos, with sound (adds to PDF section 3)

1. Study the whole channel: **at least 20 full videos** of the benchmark (the owner's rule, 2026-12-12: "minimum should be 20 videos+ ... this work is upstream and decides our style's virality, don't minimum to 3"; only benchmark channels with 10+ long videos). Mix the most viewed with the most recent, since the style may have moved. Do it in two tiers so it stays fast:
   - **All 20+ videos, measured by script** (`tools/measure_reference.py`): length, time to first word, words per minute, pauses, cuts per minute, loudness range. Plus one sound-and-picture pass per video by a listener that can hear. This shows what is constant across the channel (the style) and what varies (the topic).
   - **3 to 5 videos in depth:** full shot tables and the moments used for match tests.
   The PDF's 36-second contact sheet covers only the start; make sheets for the whole runtime.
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

### A2b. The hook sound: voice, bed and mix (learned on the first channel to pass it, 2026-12-17)

Eleven blind rounds took one hook from 3 to a median 4 of 5 against the reference. Those rounds compared our own hook (our topic) with the reference's hook, which is the sound half of the A3 pilot; the stricter A2 rebuild of the reference's own lines was not run. What moved the score, in order:

1. **Voice text.** Send the TTS the plain text. No pause tags inside a sentence (a `[short pause]` tag made the "theatrical pause" every judge flagged) and at most one delivery tag at the very start (laugh-type tags gave a fake chuckle). Check every word with Whisper. Then `tools/voice_debreath.py`: it turns the TTS exhale after each sentence down 15 dB and trims only measured silence, never the 0.15 s before a word. Re-check with Whisper: same words, no word's confidence lower than before. Never speed the voice up afterwards.
2. **Bed source.** Licensed library music, the licence text saved next to the file: first choice a library whose licence needs no credit (for example the YouTube Audio Library's "Attribution not required" tracks); CC-BY only if the credit will be in the description at upload. Keep downloads in a study folder outside git. AI-generated beds scored 1 to 3 of 5 in every round.
3. **Rank beds blind, by ear.** `tools/music_lineup.py` builds the reference hook followed by loudness-matched excerpts in shuffled order; a fresh listener scores each for FIT. It must first quote the reference's opening line. Only the top two or three go on to a mix.
4. **Time the bed to the story.** Find the bed's drop (where its bass and pulse come in) with `tools/music_drop.py`, find where the reference's own bed lifts (listen, or ask the listener), and cut the excerpt with `tools/music_align.py` so our drop lands just before a sentence start at the same point. An excerpt that starts at or after its drop leaves the whole hook "flat"; this single change moved the median from 3 to 4.
5. **Mix with a fader ride, not a long-release sidechain.** `tools/mix_hook_ride.py` holds the bed under each whole sentence (so `tools/voice_clarity.py` passes PDF section 13) and lets it rise in the pauses toward the reference's level, measured with `tools/gap_music_level.py` on the reference mix itself. A sidechain with a long release buried the bed in every pause; a short release broke the clarity rule.
6. **Judge with a panel.** `tools/judge_panel.py`: at least 3 fresh blind listeners, read the median, and confirm a new best with 3 more (one judge's score moves by a point between runs). `--split` scores music, script, pacing and voice separately, to find which part is behind.
7. **The owner listens and decides** (A4 step 6). A panel's median is a model's opinion, not an approval.

Never play sound out loud on the owner's computer to check it (an agent once left a media player playing across the room). Listening is done by giving files to a listener model, or by the owner.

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

## A7. Scale zooms (adds to PDF section 10)

Documentaries reveal size with big zoom-outs (Earth to the Moon's orbit, a lander next to a rocket). Starting points, until the reference's own move has been stepped through frame by frame (PDF section 10), which always wins:

1. A zoom over a big range changes by the same ratio every second: `scale = a * (b / a) ^ u`, with u running from 0 to 1 through the easing. A straight-line blend from 1x to 6x crawls at the start and snaps at the end.
2. Keep one direction through a scene change. Don't zoom in and then reverse out across a handoff; go to the close-up once and pull out in one move.
3. When two scenes share an object across a handoff, draw that object once, on top, at the same place and size in both.

Source: a third-party Shorts kit reviewed on 2026-12-17. GUESS for this channel until a 2D match test uses it.

## A6. Working with long videos

1. Delegate heavy media work (browser loops, many-page PDF reads, video watching) to sub-agents so the main thread stays fast. Sub-agents return short problem lists.
2. Search `flodit-animation-guide-ultra.txt` for the section you need instead of loading the whole PDF into the main thread.
3. For a full episode watch, cut the file into chunks with sound (the compiler makes `cold_watch_chunks/`). Give each chunk to one checker that covers every PDF section 15 row it can see and hear in that chunk. Rows that need the whole thing run once: story and facts on the script, final file by the hygiene script, originality and licences on the asset list. That keeps a 14 minute episode near ten checkers, not dozens.
