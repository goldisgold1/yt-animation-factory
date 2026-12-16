# Claude Opus review of the reverse-engineering flow (2026-12-16)

Branch `fix/v6-reverse-engineering-flow`, from `niche/dizzy-cosmos` at `1c77396` (Neon's v5). Nothing committed, installed or pushed yet.

The full text of the PDF was read (all 26 pages, sections 1 to 23, via a text extraction). The PDF itself is untouched; the searchable text copy now sits beside it.

## Why it kept landing at 4.5/10 (worst first)

1. **The PDF's match test was replaced by model scores.** PDF section 3 step 5: rebuild one real moment of the reference, put it side by side with the original, and wait until the **user** says it matches. The repo turned that into a muted "flash" judge (8.5/10), and Neon's v5 kept a model gate ("Creative Director at least 8.0/10") and changed the test into a pilot on our own topic. Two different topics side by side hide the differences. Every model score on this project glazed; your gut was right every time. *Neon and Carbon both missed this.*
2. **Nobody ever studied the reference with sound.** The 12-video study in `NICHE_WINNERS_STUDY.md` was frames plus loudness and WPM numbers. PDF section 3 asks for a sound pass (voice feel, music mood, quiet moments) and says to write "not heard" if you can't hear. That's why the voice, music and hook were wrong from day one.
3. **The same rules were copied into 5 files** (AGENTS.md, the universal skill, the addendum, the channel skills, the style sheet). Each patch updated some copies and missed others. This is the root cause of every contradiction Carbon found. *Missed by both.*
4. **The "technical hygiene" audit still forced craft and trusted reports instead of the file.** Neon's version still failed episodes for shot-mix bands nobody had measured (35 to 45% 3D and 2D), for not importing `EpisodePrimitives.tsx` (the telemetry look), for fewer than 15 unique 2D scenes, for 2D shots over 18.5 s, and for more than 2 hook cuts. It read loudness and peak from a JSON written before encoding. **Real catch:** the DC-01 v7 MP4 uploaded to Drive measures **+0.4 dBTP** true peak on the file; the JSON said -1.5 (commit `fead492`, titled "zero-clip master"). Its first frame is also pure black. *Missed by both.*
5. **The compiler could not make a hard cut.** Proven on real frames: a shot marked "cut" rendered as a 0.5 s dissolve (frame 48 still red, frame 55 half red, half green). Carbon found the line; this proves and fixes it.
6. **The style sheet banned what the reference does.** It forbade "rounded rectangles around labels" and "alert badges", while the reference uses yellow and purple pill badges and callouts. It also still locked 1 to 2 px strokes, "63 to 96% calm open canvas", the failed voice and the stock piano stems. *The badge contradiction was missed by both.*
7. **The script rules forced number dumps.** `script_human_audit.py` failed any script under 2.5 numbers a minute; the script skill said "ground every beat in a real measurement". The PDF says write numbers as spoken and explain why each matters. The DC-01 script reads `1.07`, `7.155`, `3.551`, `1.769` and `1.33` aloud; the old audit passed it, the new one flags all five.
8. **A sound judge that can't hear.** Claude can't hear audio (PDF section 18 says so). Neon's "inherit" sound judge would be deaf whenever a Claude session runs it, and nothing checked that any judge actually received the audio. *Missed by both.*
9. **Edits never reached the agents.** Agents read installed copies in `~/.gemini/config/skills` and `~/.claude/skills`. The Claude copies were still v4.1. Nothing in the flow said to reinstall after editing. *Missed by both.*
10. **Smaller:** fake PDF step numbers ("Step 4A", "Flodit Step 11"), BOM bytes in two skill files, DC-01 file names and QA timestamps hardcoded in the compiler and audit, the 40/40/20 split was never measured, and `run_unbiased_blind_prep.py` still gated on cut counts.

## What changed

| File | Change |
|---|---|
| `skills/recreate-animation-style/SKILL.md` | Rewritten on the PDF's real 15-stage work order and real section numbers. Honesty rules (never claim watched or heard; label every number MEASURED, OBSERVED or GUESS). User approves every match test, the pilot and every episode. No channel values. |
| `.../references/DOCUMENTARY-ADDENDUM.md` (was `-v5`) | Only adds: study whole videos with sound (A1); one 1:1 match test per part, including hook sound (A2); 60 to 90 s pilot (A3); checkers return problem lists and must prove they heard the audio, side-by-side on every episode, user's yes (A4); what scripts may and may not decide (A5). |
| `.../references/flodit-animation-guide-ultra.txt` | New searchable text copy of the PDF. The PDF wins. |
| `.../templates/STYLE_SHEET_TEMPLATE.md` | The PDF's 10 rows, parts table with approval dates, shot table, labels. Replaces the v3 cartoon template. |
| `.../tools/make_sound_on_pair.py` | New: ours and the reference, same moment, loudness matched, back to back with sound, optional blind order, a checker brief that hides which is ours. Refuses clips without audio. |
| `.../tools/run_unbiased_blind_prep.py` | Labelled picture-only; cut counts no longer part of its pass. |
| `niches/dizzy-cosmos/STYLE_SHEET.md` | Rewritten on the template. Only what was actually observed, with who observed it. Voice, music and 2D unlocked. Badges allowed. Section 6 lists every DC-01 miss beside what the reference does. |
| `niches/dizzy-cosmos/2D_REBUILD_PLAN.md` | New: how to get the illustrated 2D look, step by step from the PDF. |
| `niches/dizzy-cosmos/dna.json` | Voice and look fields cleared; points to the style sheet. Market data kept. |
| `skills/kich-ban-dizzy-cosmos/SKILL.md` | Rewritten: the hook is heard (stage 4) before the full script (stage 5); curiosity-gap formats allowed, the reference's exact lines never; numbers rounded in the voice; no number quota. |
| `skills/lam-video-dizzy-cosmos/SKILL.md` | Rewritten: channel setup (re-study, match tests, pilot) before any episode; EpisodePrimitives no longer mandatory; cut types from the style sheet; no Drive upload before your yes. |
| `skills/skill-script-humanizer/` | Number density is information only; false precision read aloud fails. Doc range fixed to match the code. **Shared by all channels.** |
| `scripts/compile_dizzy_cosmos_episode.py` | Real hard cuts (default) and dissolves; any episode (`--audio`, names from the shot list); QA spots spread over the whole runtime; no import from Gemini's config folder. |
| `scripts/audit_episode_hygiene.py` (replaces `audit_episode_16vars.py`) | Measures the file: format, length, loudness, true peak, first frame, tail after the last word, voice speed, dashes. Says "not a style verdict". |
| `docs/v6-rollout/nexlev-AGENTS.md` | Proposed always-on rules: pointers only, four reminders. Not installed yet. |
| `tests/` | 30 tests, all using real FFmpeg on tiny files. |

## Evidence

- `python -m pytest tests -q -p no:cacheprovider`: 30 passed. Each new check was watched failing first for the right reason.
- Real DC-01 script: new audit fails it on the five decimals read aloud.
- Real DC-01 v7 MP4: new hygiene check fails true peak (+0.4 dBTP) and the black first frame; everything else passes. Report written to `DC-01_FINAL_1080p24_hygiene.json`.
- The old DC-01 shot list still plans exactly as before (all its dissolves are explicit), so nothing downstream breaks.

## Round 2: independent review and methodology audit

Three separate reviewer sub-agents read the diff, the shared skills and the business docs against the PDF and your own words. What they found and what was done:

**The biggest finding:** the thin hairline "dashboard" look never came from Space Race. Its numbers (1 to 1.5 px strokes, 63 to 96% open canvas) were measured on a different channel, Mr. Science (`NX1_E9zndps`), and the master plan credited them to Space Race. No document anywhere shows anyone listening to Space Race with sound before the 2026-12-16 audit.

Fixed in code (tests watched failing first, all 30 pass):
- `make_sound_on_pair.py` leaked which clip was the reference (its title, channel and URL rode along in the metadata) and its moving normaliser flattened a quiet music-only intro to within 0.3 dB of the voice. Now: all metadata stripped, the answer key is written outside the checker's folder, one fixed gain per clip (a 26 dB quieter intro stays 26 dB quieter), and the brief asks for the Originality score.
- `audit_episode_hygiene.py` assumed native voice speed when words.json didn't say, mis-measured the ending when music plays before the first word, and said "8/8" while never checking voice clarity. Now: speed is "REPORTED" or "NOT CHECKED", `--voice-offset` places the voice in the episode, and every run lists what it did not check.
- The compiler silently chopped an audio master longer than the picture and let a too-short clip slide every later shot early. Both now stop with a clear message. It warns that the old lower third is below the PDF's text size and margin minimums.
- `script_human_audit.py` failed scripts written exactly as the PDF asks (full 6 to 25 word sentences) for lacking punchlines. Rhythm is now a note; digits written as digits get a "write numbers as spoken" note.

Fixed in rule text:
- **Radio cut:** the DC-01 settings cut every pause over 0.36 s to 0.24 s and removed 49 seconds of pauses from DC-01; that is the "metronome" voice. Now: keep about 0.25 s between lines and 0.5 to 0.6 s before a big change (PDF section 12), only shorten accidental dead air over about 0.8 s.
- **Mastering order:** DC-01 mastered the WAV before the video encode, which is how it shipped at +0.4 dBTP. Now: mix, compile a draft, master on the file per PDF section 13, re-measure.
- **Per episode:** you hear the 30 s hook pair (30 seconds of your time) before the full script is written; checkers get blind pairs; you get open pairs on phone and headphones before upload.
- **Overkill cut:** one checker per cold-watch chunk instead of one per row per chunk (about 10 checkers for a 14 minute episode instead of about 80); the edit-rhythm match test folded into the pilot.
- **Shared skills** (used by all 5 channels): number quota ("15+ numbers"), runtime and WPM targets copied with different values, voice "locked in dna.json", the free edge-tts voice used for hook tests, and the old "Gate D" script as a hard gate are replaced by pointers to each channel's style sheet and the v6 checks. Fast explainer channels keep their concrete-scene openings through their own style sheets.
- **Old docs** (`README.md`, the 200K playbook, the 18-subsystem SOP, the architecture doc, both changelogs, the 22-video bible): a v6 banner at the top; the README's starter prompt now follows v6. `experiments.json` and `dna.json` no longer carry the rejected voice, palette or WPM target. `winning_genes.json` notes that genes are leads, not rules.
- The style sheet now names the three real audit moments (`FXF-nD4U5zk` 0:00, `1ozN_0gYTBk` 3:50, `64ZgzunmPOU` 5:45) and where their 30 s clips with original audio already sit on disk.

## Decisions that are yours

1. **Do you stop watching episodes after video #5?** The playbook, architecture doc and brand-armor skill say yes ("CEO exits routine QA after Video #5"). v6 says you approve every episode. A middle path: full side-by-side for the first five, then only the hook pair and the three 30 s pre-upload pairs (about 2 minutes per episode), never zero.
2. **Upload pace.** brand-armor says 1 to 2 episodes a week; the channel doctor and playbook say daily from video #7. A daily pace and a 2 minute owner check fit together; a daily pace and full reviews don't.
3. **`YOUTUBE_SCRIPT_ARCHITECTURE_BRIEF.md`** (in the handoff zip, not in the repo) restates five skills with different values and keeps a "8.0/10" model gate. Recommendation: don't add it to the repo. If a friend needs a handout, keep its three closing lessons and point to the skills.

## Not done or not proven

- No new video has been made with this flow. Built, not proven on a real episode.
- `make_sound_on_pair.py` is tested on synthetic clips, not yet on the real Space Race clips.
- The style sheet is mostly "to measure": the re-study with sound still has to happen.
- Skills are not installed, so Gemini and Claude still read the old versions.
- Older docs still contain em and en dashes in their original text (only banners were added).
- `brand-armor` still mandates a 3-layer engine and 2 to 5 new 3D scenes per episode for every channel; that is strategy, left for you.

## Rollout (needs your OK)

1. Commit on this branch.
2. Back up and replace the always-on rules: copy `~\.gemini\config\plugins\nexlev\rules\AGENTS.md` to `AGENTS.md.bak-v5`, then copy `docs\v6-rollout\nexlev-AGENTS.md` over it.
3. `scripts\install-skills.ps1` from this branch (replaces the installed skill folders for Gemini and Claude, which also removes the stale v4 and v5 files there).

Rollback: restore `AGENTS.md.bak-v5`, `git switch niche/dizzy-cosmos`, run `install-skills.ps1` again.

## Next, in order (each waits for your yes)

1. Re-study three Space Race videos in full with sound (Gemini can hear natively) and fill the style sheet.
2. Hook sound match test: the reference hook's own lines read by 3 or 4 candidate voices over 2 or 3 candidate music beds, back to back with the real hook (private). You pick.
3. Match tests for 3D, 2D (`niches/dizzy-cosmos/2D_REBUILD_PLAN.md`) and archival.
4. 60 to 90 second pilot (also tests the edit rhythm).
5. Then the next full episode.
