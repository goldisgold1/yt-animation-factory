---
name: kich-ban-dizzy-cosmos
description: Script and story skill for Dizzy Cosmos (@DizzyCosmos, benchmark @TheSpaceRaceYT), v6. Packaging first (Gate A), primary-source research, a 4-unit story spine, the hook written and heard before the full script, a full script written for the ear, and the radio cut. Channel style values live only in niches/dizzy-cosmos/STYLE_SHEET.md.
---

# Dizzy Cosmos Script Skill (v6)

Read first, every time:
1. `../../niches/dizzy-cosmos/STYLE_SHEET.md` (the Sound and Story rows, and section 6, "what made DC-01 cheap").
2. `../recreate-animation-style/SKILL.md` and the PDF sections it points to: 4 (copy the style, not the video), 5 (story and script), 12 (voice).
3. `../skill-script-humanizer/SKILL.md`.
4. `../skill-researcher/SKILL.md`, `../skill-topic-hunter/SKILL.md`, `../skill-brand-armor/SKILL.md`.

Before episode 1 of a style: the channel's match tests (including the hook sound match test) must be approved by the user (`recreate-animation-style` steps 4 to 6). If they aren't, stop and say so.

## Stage 1: Topic and packaging (user checkpoint 1)

1. Take the next topic from `niches/dizzy-cosmos/TOPIC_QUEUE.md`. Run the full `skill-topic-hunter` scan every 5 to 8 videos, and a quick check for new outliers each episode.
2. Write the title and three thumbnails before any script, following `skill-topic-hunter` (title and thumbnail rules live there).
3. Gate A: put the three thumbnails unlabelled in a 9-card home feed with 6 real space winners, check at 320x180, and get the user's pick of topic and thumbnail. Why: a weak angle is killed for free here.
4. Spend effort in this order (MEASURED and sourced in `niches/dizzy-cosmos/reference_study/MARKET_EVIDENCE_2026-12-17.md`): thumbnail and title, the first 30 seconds, the script with its humour, then visuals. Packaging rules for this niche (titles, thumbnails, pairing, never-copy list): style sheet section 3c. The thumbnail and title must add to each other: a fact on one and a mystery on the other, never one answering or repeating the other.

## Stage 2: Research (`00-RESEARCH-PACK-<ID>.md`)

1. Run `skill-researcher` (its pack format and how many findings). For Dizzy Cosmos use primary space sources (NASA, JPL, ESA, USGS, peer-reviewed papers, mission logs), in the order that builds suspense.
2. Public-domain footage, images and mission audio, each logged in `06-LICENSE-MANIFEST.json` with source and licence (PDF section 4).
3. Integrity: no invented quotes or papers. Every number is checked against its source, and the same number matches everywhere it appears. Instruments and places are credited correctly.

## Stage 3: Story spine and hook (`00B-STORY-SPINE-<ID>.md`)

| Unit | Time | Job |
|---|---|---|
| 1. Hook | 0:00 to about 0:40 | Open the way the style sheet's channel-wide pattern says (section 0b: today, a surprising claim in the first line, voice within a few seconds). Make the reward clear within 10 seconds (PDF section 5). No decimals; sizes as vivid comparisons. The first picture is interesting (PDF section 5). |
| 2. First domino | 0:30 to 2:00 | Carry straight on from the hook with no second intro. One quick visual proof, then open the bigger mystery before any history. |
| 3. Chapters | 2:00 to the last minute | 4 to 6 chapters of 2 to 3 minutes: question, visual proof, reveal, twist. A believable surprise after the middle (PDF section 5). |
| 4. Payoff | last 45 to 60 s | Answer the opening and end on the strongest feeling. No "in conclusion", no "like and subscribe" (PDF section 5). |

Write three versions of the hook. Each is written for the ear: about 2.5 words per second of speaking time (PDF section 5), so if the voice starts near 6 seconds that is about 60 words for the rest of the first 30 seconds. Measure the reference hook's word count during the study and use that instead once it exists.

Formats you may use: a curiosity gap, "what you were taught is wrong", a countdown, a question. These are common formats (PDF section 4). Never reuse the reference's exact lines, titles or catchphrases.

## Stage 4: Hear the hook before writing the rest

1. Make the hook sound: the chosen hook read by the channel's approved voice, at native speed, over the approved music, with the measured silence or swell before the first word.
2. Build a back-to-back pair with the reference hook: `python ../recreate-animation-style/tools/make_sound_on_pair.py --ours hook.wav --ref ref_hook.mp4 --ref-start <s> --dur 30 --audio-only --blind --out <dir>`. Give the checker only `<dir>`.
3. A checker that can hear (see addendum A4 point 3) lists the worst differences in hook tension, voice and music. Fix the biggest and listen again. Three rounds at most.
4. Send the same pair to the user (without `--blind`) and wait for a yes before writing the rest. It takes him 30 seconds, and it is the cheapest place to catch a wrong opening.

Why here: the hook's sound was the first thing that failed DC-01, and it was never heard until seven full episodes were built.

## Stage 5: Full script (`01-SCRIPT-<ID>.txt`)

1. Write the whole script in one flow from the spine and the approved hook.
2. Write for the ear (PDF section 5): full sentences of mostly 6 to 25 words with varied length, one idea per line, numbers written the way they're spoken and rounded ("about five thousand kilometres"), say why each number matters, "about" for estimates. Exact figures go on screen, not in the voice.
3. Two edit passes: cut 10 to 15% (throat-clearing, repeats, filler, any reset at 0:30); then pull the wildest checked finding from the middle into a tease in the first 20 seconds.
4. Run `python ../skill-script-humanizer/tools/script_human_audit.py 01-SCRIPT-<ID>.txt`. It fails AI cliches, dashes and false precision, and notes flat rhythm and digits. It does not judge the story.
5. Read it aloud (or have it read) and cut anything that only fills time (PDF section 5).
6. Humour pass (`skill-script-humanizer` step 4.2, numbers in style sheet section 3b): jokes per minute within the band for this topic type, every joke passes the deadpan test, about one grounding reaction after every fourth big reveal, our own lines only.

Length: let the story decide. The market band in `dna.json` is a description of what peers run, not a target to fill.

## Stage 6: Radio cut

1. Generate the whole narration in one pass with the approved voice and settings. Never join two takes inside one sentence (PDF section 12). Never speed it up; regenerate instead.
2. Pauses carry the delivery. Match the measured pause between sentences in the style sheet (section 0b point 8; Space Race holds a steady half second), a little longer in the hook and before a big change (PDF section 12); keep planned pauses longer. Only shorten accidental dead air over about 0.8 s, with a -48 dB floor so quiet word endings are never clipped. Do not reuse the DC-01 settings in `scripts/prep_dc01_radio_cut.py` (every pause over 0.36 s cut to 0.24 s): they removed 49 s of pauses from DC-01 and made the voice sound like a metronome.
3. Listen to all of it (or have a checker that can hear do it) for names, numbers, missing words, odd emphasis and cut-off endings (PDF section 12). Then make `words.json`.

## Deliverables in `../../niches/dizzy-cosmos/projects/<ID>-<slug>/`

1. `05-PACKAGE-<ID>.md` (stage 1): 10 title candidates with the chosen one first, 3 thumbnails, description with chapter times and sources, pinned comment, upload checklist (private first, altered or synthetic content disclosed).
2. `00-RESEARCH-PACK-<ID>.md`, `00B-STORY-SPINE-<ID>.md` (with the 3 hooks and the chosen one).
3. `01-SCRIPT-<ID>.txt`: spoken text only. No headers, no stage notes, no em dashes or en dashes.
4. `02-VOICE-<ID>.txt` (identical to the script) and the radio cut audio plus `words.json`.
5. `03-HINH-<ID>.md`: the PDF section 5 line plan (Line, Key word, What we see, Action, Camera, Sound) per line.
