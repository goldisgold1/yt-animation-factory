# Market gates: compare against the market at every stage, before money or render time is spent

Owner's rule (2026-12-18): compare against the market, meaning several winning channels, constantly and back and forth,
not against one benchmark channel and not only at the end.

This is not a new rule: `skill-script-humanizer` Law #0 (build from live market outliers) and its Step 1 (a
Competitor Rhythm Card from winning videos before writing) already require it, and the Claude handoff lists "Script &
Audio Soul Never Tested Against Market" as DC-01's Problem #5. It was still skipped on DC-02, so this file turns those
rules into gates: each one blocks the next step until it passes, and its scores go into the build log.

Why: on DC-02 the script got fact traces and one retention read, then was voiced and built. A market check after the
build scored the hook, open loops, humour and payoff 2 of 5 against 4 or more, when fixing it meant a re-voice and a
rebuild. Every side-by-side used one Space Race video, and the render's GPU test looked only at the opening clip, so
a speckled globe passed four renders. Each gate below sits before the step that costs money or hours.

## The market set (refresh every 5 to 8 episodes with `skill-topic-hunter`)

- Winners in this niche (style sheet 3c, market evidence): The Space Race, Astrum, Primal Space, Kurzgesagt, Epic
  Spaceman, plus the 2 or 3 fastest-growing newcomers from the latest niche scan.
- For each gate pick at least **3 channels, 2 videos each**, of the same topic type as the episode (a planetary
  mystery against planetary mysteries, a mission story against mission stories), and prefer each channel's outliers
  (views over the channel median) over its average videos.
- Never only The Space Race. Never copy any of them (style sheet 3c "never copy"; brand armor).

Text: `yt-dlp --skip-download --write-auto-subs --sub-langs en --sub-format vtt -o "<dir>/%(channel)s/%(id)s" <url>`
into `Videos/spacerace_study/market_transcripts/` (outside git; owner's OK for downloads holds for subtitles of the
market set). Video, for side-by-sides only: `yt-dlp` as the reference-video rule says, outside git.

## Gate 0: the Competitor Rhythm Card (`skill-script-humanizer` Step 1), before the story spine

The humanizer's card (opening 15 s, core paradox, humour delivery, evidence style, pacing wave, plant and payoff
object), filled from the market set above: 3 channels, 2 videos each, not one channel. Saved in the episode's story
spine file; gates 1 and 2 are judged against it.

## Gate 1: the hook (kich-ban stage 4), before writing the rest

- Our hook sound against the hooks of 3 channels (back to back, `make_sound_on_pair.py --blind`, one pair per channel).
- A checker that can hear scores hook tension, the promise, voice and music 1 to 5 for ours and each reference.
- Pass: ours at least the median of the references on every row. Otherwise fix and re-run; 3 rounds at most, then the
  owner hears the pairs and decides.

## Gate 2: the script (kich-ban stage 5), before any voice credits

Two parts: what can be measured is measured against the market's own transcripts; what cannot (story structure) needs
two independent checkers to agree, then the owner.

**Part A, measured.** `python scripts/measure_script_patterns.py --ours <our script as .srt or timed text> --title "<our
title>" <market transcripts>` on the market set's transcripts (at least 3 channels, 2 or more videos each; store them in
`Videos/spacerace_study/market_transcripts/` and the benchmark's `humour/transcripts/`). It reports, per row, the market
median and range and our value: share of the title said by 0:15 and 0:30, "you" and stakes words in the first minute,
superlatives a minute, questions a minute, and how often winners end on a question, a comment ask, a spoken next-video
pointer or a subscribe ask. Pass: ours inside the market's range on every row, or a written reason in the build log.
Change only what falls outside the range. Do not add what winners mostly do not do. Length is a row too (added 2026-12-18): the checkers in Part B reward cuts, and three rounds of cuts took DC-02 to
5:26 when the 32 winners run 8.1 to 31 minutes (median 15); after every round of cuts, re-measure the length and keep it
inside the range, by adding material that serves the story, not by padding.

What it showed on DC-02 (2026-12-18, 32 transcripts: 26 Space Race, 2 each Astrum, Primal Space, Kurzgesagt): title said
by 0:15 0.20 against a median 0.40 (low); by 0:30 1.00 against 0.50 (fine); stakes words 2 against 4.5 (low); superlatives
2.9 a minute against 1.5 and questions 0.46 against 0.20 (above the median, inside the range); and winners rarely end with
a comment ask (9%) or a spoken next-video pointer (22%). So "add share moments, a comment prompt and a next-video line"
was not supported by this niche's data and is not a rule here.

Breakouts against the same channel's weaker videos (2026-12-18, 26 Space Race transcripts: the 8 at 9x or more against
the 8 under 3x; same narrator, so the script and topic are what differ; rank correlation over all 26 in brackets).
Breakouts talk slower (174 against 188 words a minute, -0.71), use fewer numbers (2.0 against 3.2 a minute, -0.60) and
shorter sentences (18 against 22 words, -0.53), say "we, our, us" more (2.5 against 1.9 a minute, +0.38), put more stakes
words in the first minute (8.5 against 4, +0.30). Superlatives show no difference once the counter stops
counting "only", "most of", "but first" and "track record" (1.08 against 1.04; the first count, 1.5 against 1.8, was an
artifact). Small sample, and
the weaker eight are mostly news updates while the breakouts are evergreen mysteries, so topic is mixed in: treat these as
directions, not thresholds. DC-02 then: 179 words a minute, 1.0 numbers, 12.8 words a sentence, 1.3 "we", 2 stakes words,
1.5 superlatives a minute with the fixed counter (v7 script: 1.03, market median 0.96).

**Part B, structure.** Two fresh checkers, separately (`python scripts/gemini_ask_file.py fresh <prompt> <out> --workdir
<dir>`, a new chat each), each get our script with times and 6 reference transcripts (3 channels x 2) and `BRIEF` below.
Act only on the problems both name; a point one checker names alone is noted, not acted on. Rows: the one question the
video answers (clear by about 1:00), open loops and whether each pays off, reveal cadence (no stretch over about 60 s
without something new), acts (4 to 6 of 2 to 4 minutes, a twist after the middle, no fact-list stretch), numbers made
vivid, the payoff (answers or flips the opening question, ends on the strongest feeling), the 5 likeliest drop-off
points. Then the owner reads or hears the hook and the ending and decides. One checker scored DC-02's hook, loops and
payoff 2 against 4.3 but its "weak loops" point did not match the measured question rate: model scores alone are not a
gate (memory: model scores glazed DC-01).

Pass: Part A inside the range (or reasoned) and no problem named by both checkers left unfixed. 3 rounds at most, then
the owner. Record each round in the build log.

BRIEF (adapt the file names): "Judge our script as a viewer-retention editor would, against the reference
transcripts, row by row. For every row give OUR value with times, each reference's value with times, and a verdict.
Evidence only: times and short paraphrases; never quote more than 12 words of a reference and never suggest reusing
their lines. Then the 5 changes that would most improve retention, worst first, with times and a rewrite direction."
(DC-02's version: `Videos/spacerace_study/script_market_dc02/BRIEF.md`.)

## Gate 3: voice pacing, on a voice SAMPLE before the body is voiced (SOP v2), confirmed on the radio cut

- Measure the radio cut with `skills/recreate-animation-style/tools/measure_reference.py` and the market set's videos
  with the same tool (needs the local faster-whisper model).
- Pass: words a minute, median pause and pauses a minute inside the market's range (DC-02: 18 pauses a minute against
  7.5 to 13.2, which the checkers heard as an "even, segmented" voice). Fix with the take settings or by merging short
  sentences in the script, not by speeding up.
- SOP v2 order (2026-12-18 audit): voice the hook plus 60 s of body first; measure that sample and ear-test it against
  3 channels; only then voice the body. A fail is fixed then (voice, settings, script) or recorded as the owner's
  standing exception (which rows it waives), never discovered after the whole body is paid for. Record it in
  GATES.json `gate3_sample` (evidence, wpm, pauses a minute, pass or exception).
- The market range comes from 3 channels, never Space Race alone: `Videos/spacerace_study/measure` (Space Race, 26
  videos: 7.5 to 13.2 pauses a minute) and `measure_market3` (Astrum, Primal Space: 12.0 to 13.9).
- Check this before voicing, from the script: count the sentence ends. At about 190 words a minute, nearly every full
  stop becomes a measured pause, so fewer than about 14 words a sentence will fail. Trimming pauses in the audio does
  not fix it (DC-02 v8, runbook lesson 44): join linked sentences, keep the punchlines and chapter beats short.

## Gate 4a: the look pilot, in motion, before the full render (SOP v2)

**SOP v3 (2026-12-19, after DC-02 shipped at about 3 of 5 on style): the look pilot moves in front of the body voice and
can no longer be waived.** Once the hook is voiced and Gate 1 passed, build a 45 to 90 s look pilot: that voiced hook
(opening on a hero render, no text in the first 40 s) plus one body passage with a signature picture. Judge it in
motion against 2+ channels; every row 4 or more (PDF section 15 check 4); the owner watches its hook. Three rounds at
most, then the owner decides. Recorded in GATES.json `look_pilot` (mp4, pairs with moments "hook" and "body",
owner_hook_yes); `episode_gates.py --before voice` refuses without it when `"sop_version": 3`. The full-shot-list preview
below still runs before the full render. Why: DC-02's look was judged in motion only after the full build, and every
later pass fixed errors instead of the named style gaps.

- Render the hook plus two body stretches (about 90 s) on Colab with `--range`; side-by-side in motion against 2+
  channels with `make_sound_on_pair.py --blind`; every row 4 or more (PDF section 15 check 4); the owner watches the
  hook. Iterate on the pilot (about 20 minutes a round), never on a full render. Recorded in GATES.json `preview`
  (mp4, shot_list_sha256, pairs with verdict and key, owner_hook_yes); `episode_gates.py` reads the scores itself.

## Gate 4: picture and sound (lam-video steps 4, 8 and 9), before render and before upload

- Stills against frames of 3 channels (counts: picture kinds, real-footage share, repetition, text).
- Before the full render, the GPU test frames include the shots that carry the look (globes, hero clips): the packer
  writes `test_at` from the shot list (`pack_remotion_colab_job.py`).
- Before upload, the in-motion side-by-side runs against at least 2 channels, not one: the same three moments of ours
  against a matching moment from each channel. Any row under 4, or under the references' median, is fixed and re-run.
- Full-episode checkers per 100 s chunk (lam-video step 8) on the final cut, not only the three moments.

## Back and forth

Each gate is a loop: check, fix the worst named problem, re-check with a fresh checker, at most 3 rounds, then the
owner. A later stage never waives an earlier gate: if a fix changes the script, gate 2 runs again on the changed part
before it is voiced. One checker per pair is worth about plus or minus 1 point; act on the named problems more than the
exact scores, and on what two checkers agree on.
