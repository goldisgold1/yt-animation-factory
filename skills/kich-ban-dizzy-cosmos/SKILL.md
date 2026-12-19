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

1. Take the next topic from `niches/dizzy-cosmos/TOPIC_QUEUE.md`, which is ranked by reach with the top 1% scan (`../skill-topic-hunter/references/TOP-1-PERCENT-SCAN.md`): proven big topics with a sharper angle, not gaps nobody covered. Run the full `skill-topic-hunter` scan every 5 to 8 videos, and a quick check for new outliers each episode.
2. Write the title and three thumbnails before any script, following `skill-topic-hunter` (title and thumbnail rules live there).
3. Gate A: put the three thumbnails unlabelled in a 9-card home feed with 6 real space winners, check at 320x180, and get the user's pick of topic and thumbnail. Why: a weak angle is killed for free here.
4. Spend effort in this order (MEASURED and sourced in `niches/dizzy-cosmos/reference_study/MARKET_EVIDENCE_2026-12-17.md`): thumbnail and title, the first 30 seconds, the script with its humour, then visuals. Packaging rules for this niche (titles, thumbnails, pairing, never-copy list): style sheet section 3c. The thumbnail and title must add to each other: a fact on one and a mystery on the other, never one answering or repeating the other.

## Stage 2: Research (`00-RESEARCH-PACK-<ID>.md`)

1. Run `skill-researcher` (its pack format and how many findings). For Dizzy Cosmos use primary space sources (NASA, JPL, ESA, USGS, peer-reviewed papers, mission logs), in the order that builds suspense.
2. Public-domain footage, images and mission audio, each logged in `06-LICENSE-MANIFEST.json` with source and licence (PDF section 4). Aim for enough real footage and NASA animation to fill the video skill's tier D budget (about 3 to 4 minutes per episode, in short stretches across the chapters), and read the licence on each source page: the agency's terms, any mission image-use policy (MESSENGER's says "non-commercial"), and the credit line (a journal credit such as "Courtesy of AAAS/Science" means it is not NASA's to give). Flag anything unclear for the owner before it is planned into shots.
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
3. A checker that can hear (see addendum A4 point 3) lists the worst differences in hook tension, voice and music. Fix the biggest and listen again. Three rounds at most. Run it against hooks from 3 winning channels, one pair each, not only the benchmark channel (`references/MARKET-GATES.md` gate 1: ours at least the references' median on every row).
4. Send the same pair to the user (without `--blind`) and wait for a yes before writing the rest. It takes him 30 seconds, and it is the cheapest place to catch a wrong opening.

Why here: the hook's sound was the first thing that failed DC-01, and it was never heard until seven full episodes were built.

5. SOP v3 (2026-12-19): the approved hook audio then goes into the look pilot (`../kich-ban-dizzy-cosmos/references/MARKET-GATES.md` gate 4a) before stage 5 is voiced. Write sentences for the ear, mostly under 25 words; with the owner's standing AI-voice exception, never join sentences to chase a pauses-a-minute number (DC-02: 20 of 81 sentences ran over 25 words that way).

## Stage 5: Full script (`01-SCRIPT-<ID>.txt`)

1. Write the whole script in one flow from the spine and the approved hook.
2. Write for the ear (PDF section 5): full sentences of mostly 6 to 25 words with varied length, one idea per line, numbers written the way they're spoken and rounded ("about five thousand kilometres"), say why each number matters, "about" for estimates. Exact figures go on screen, not in the voice.
3. Two edit passes: cut 10 to 15% (throat-clearing, repeats, filler, any reset at 0:30); then pull the wildest checked finding from the middle into a tease in the first 20 seconds.
4. Run `python ../skill-script-humanizer/tools/script_human_audit.py 01-SCRIPT-<ID>.txt`. It fails AI cliches, dashes and false precision, and notes flat rhythm and digits. It does not judge the story.
5. Read it aloud (or have it read) and cut anything that only fills time (PDF section 5).
6. Humour pass (`skill-script-humanizer` step 4.2, numbers in style sheet section 3b): jokes per minute within the band for this topic type, every joke passes the deadpan test, about one grounding reaction after every fourth big reveal, our own lines only.
7. Fact trace by fresh checkers (DC-02, 2026-12-17: two rounds caught 13 claims stated more strongly than the sources allow, such as a model result said as fact). Give a fresh checker only the script and the research pack, and ask for every claim the pack does not support, states more strongly than the pack allows, or takes from the pack's "could not verify" list, each with a corrected line written for the ear. Fix, then run a second fresh checker on the new script; stop when it returns nothing. Any new comparison or derived number goes into the pack with its source or arithmetic.
8. Retention read by a fresh checker: the five places a viewer is most likely to click away, lines that sound machine-written, whether interest keeps rising, whether the ending pays off the title. On DC-02 it moved the core reveal from about 4:50 to 2:00, because the hook had already promised it.
9. **Market gate on the script, blocking: no voice credits until it passes** (`references/MARKET-GATES.md` gate 2). Part A measured: `scripts/measure_script_patterns.py` on the market's transcripts (3+ channels), ours inside the market's range on every row. Part B structure: two fresh checkers separately against 6 transcripts from 3 channels; act only on what both name; then the owner hears the hook and ending. 3 rounds at most. Scores of every round go in the build log. Why: DC-02's script skipped this, was voiced and built, and a check after the build scored its hook, loops, humour and payoff 2 against 4 or more.

Length (HARD RULE, owner 2026-12-18): a DC episode is never published under 8 minutes (mid-roll ads start at 8) and aims for the niche's winning band, about 12 to 16.5 minutes (`dna.json`; the 32 market winners measured 2026-12-18 run 8.1 to 31 minutes, median 15). Never pad: reach the length with more checked material, so plan the research for 4 to 6 chapters in stage 2. Re-measure the length (`scripts/measure_script_patterns.py`, the minutes row) after every round of the script gate: checkers reward cuts, and three rounds of cuts took DC-02 from 8:57 to 5:26. If a round leaves the script under 8 minutes, go back to research and add a chapter before any voice is made.

## Stage 6: Radio cut

0. **Voice sample first (SOP v2, 2026-12-18 audit).** Before voicing the body, voice 60 s of body text with the hook's
   voice and settings, then run Gate 3 on it (measure_reference.py pauses and words a minute, and the blind ear test
   against 3 channels). Fix or record the owner's exception now. `episode_gates.py --before voice` refuses without the
   `gate3_sample` record, a script under 14 words per pause point, or a Gate 2 and fact trace done on a different
   script (sha256). DC-02 re-voiced its body three times because pacing was first measured after the full take.

**Hard stop before any voice credits (owner, 2026-12-18):** `python scripts/episode_gates.py <episode folder> --before voice` must print PASS. It reads the episode's `GATES.json` and blocks on any missing or failing gate (Gate A, research, Gate 0 from 3 channels, the hook sound gate against 3 channels, Gate 2 Parts A and B, the 8-minute floor). Record each gate's evidence in `GATES.json` as you go. Never voice on a non-zero exit, and never patch an old render with new pieces: a changed script means a whole new build.

1. Generate the narration with the approved voice and settings: one pass, or for a long script a few takes split at chapter breaks, each sent from a text file so nobody retypes it. Reuse the approved hook take if its words are unchanged. Never join two takes inside one sentence (PDF section 12). Never speed it up; regenerate instead. The voice job goes to Gemini chat "I" (it has the ElevenLabs plugin; a fresh `ask-fresh` chat does not). Check the credit balance first. Voice only on a paid ElevenLabs account (a subscription or pay-as-you-go); the plugin may report a pay-as-you-go account as tier "free", which is fine.
2. Pauses carry the delivery. Match the measured pause between sentences in the style sheet (section 0b point 8; Space Race holds a steady half second), a little longer in the hook and before a big change (PDF section 12); keep planned pauses longer. Only shorten accidental dead air over about 0.8 s, with a -48 dB floor so quiet word endings are never clipped. Do not reuse the DC-01 settings in `scripts/prep_dc01_radio_cut.py` (every pause over 0.36 s cut to 0.24 s): they removed 49 s of pauses from DC-01 and made the voice sound like a metronome.
3. Pacing gate (`references/MARKET-GATES.md` gate 3): measure the radio cut with `measure_reference.py` against the market set; words a minute, median pause and pauses a minute inside the market's range before the mix (DC-02: 18 pauses a minute against 7.5 to 13.2, heard as an "even, segmented" voice).
4. Check every take: `python scripts/check_take_text.py --audio <take> --text <take>.txt --words-out <take>_words.json` compares the words with the script (numbers loosely). Whisper mishears names, so cut short clips around every flagged spot and every name, and have a checker that can hear transcribe them word for word (as black-picture mp4 clips; an mp3 reaches a Gemini checker only as a transcript). Also listen for odd emphasis and cut-off endings (PDF section 12). Retake only what the ear check confirms. Then make `words.json`.

## Deliverables in `../../niches/dizzy-cosmos/projects/<ID>-<slug>/`

1. `05-PACKAGE-<ID>.md` (stage 1): 10 title candidates with the chosen one first, 3 thumbnails, description with chapter times and sources, pinned comment, upload checklist (private first, altered or synthetic content disclosed).
2. `00-RESEARCH-PACK-<ID>.md`, `00B-STORY-SPINE-<ID>.md` (with the 3 hooks and the chosen one).
3. `01-SCRIPT-<ID>.txt`: spoken text only. No headers, no stage notes, no em dashes or en dashes.
4. `02-VOICE-<ID>.txt` (identical to the script) and the radio cut audio plus `words.json`.
5. `03-HINH-<ID>.md`: the PDF section 5 line plan (Line, Key word, What we see, Action, Camera, Sound) per line.
