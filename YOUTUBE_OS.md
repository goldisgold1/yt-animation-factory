# YOUTUBE OS: the one operating manual for the YouTube business

The single source of truth for how we start and run faceless YouTube channels. Claude and Gemini read this file first, every session, before any skill. Everything else (skills, PDFs, docs) is detail that this file points to. If another file disagrees with this one, this one wins, unless the owner's newer words say otherwise; then update this file the same day.

Started 2026-12-19, merged from: the Flodit PDF, all 11 repo skills and their references, `docs/archive/PLAYBOOK-200K-MACRO-MICRO.md`, `docs/archive/SYSTEM-ARCHITECTURE-200K.md`, `docs/archive/SOP-18-SUBSYSTEMS.md`, the Gemini runbook, the SOP audits of 2026-12-18 and 2026-12-19, and the owner's decisions.

## 0. How to use this file

1. **Read order every session:** the owner's newest message, this file (sections 1, 5, 6, 7), then the skill for the step you are on.
2. **Authority, top wins:** the owner's newest words (paraphrased with the date, never quoted) > this file > the Flodit PDF (`skills/recreate-animation-style/references/flodit-animation-guide-ultra.pdf`, never edited) > the skills and addendum (they only add to the PDF) > anything in `docs/` or `docs/archive/CLAUDE_OPUS_HANDOFF_BUNDLE/` (archived history).
3. **Tick sheets:** every channel has its own copies: `niches/<slug>/CHANNEL_SETUP.md` (section 3 of this file) and the style lock (`skills/recreate-animation-style/templates/STYLE_LOCK_TEMPLATE.md`). A box is ticked only with a file as proof. Every episode has `GATES.json`, checked by `scripts/episode_gates.py`.
4. **Status, so the owner and agents see the same step:** `python skills/recreate-animation-style/tools/style_lock_status.py <tick sheet>`. Paste its first line at the top of every update to the owner, and copy it into the channel board (section 1).
5. **When anything changes:** a new owner decision goes into section 6 the same day (date, what, what it replaces). A changed number or rule in a skill also gets a line in section 9. Then `scripts/install-skills.sh all`.
6. **Approvals and milestones** also go to the owner's COS (AGENTS.md: `hole-cos` project "Launch YouTube Business").

## 1. Channel board (update at the end of every work block)

| Channel | Branch | Where it is now | Next step | Blocked on |
|---|---|---|---|---|
| Dizzy Cosmos (space docs) | `niche/dizzy-cosmos` (work on `fix/v6-reverse-engineering-flow`, commit `50ada93` plus uncommitted style work) | v7 look (inspired by Primal Space): style lock stage 1 study done, stage 2 style sheet done, stage 3 match tests 9 of 15 (3D, 2D, photo cards: steps 1 to 3 done; 3D movement test round 1 done with 3 differences). Sound moved to stage 4b (owner: picture first). DC-02 final: owner uploads it as it stands. DC-03 Pluto: blocked by the v4 gate until stage 4 and 4b. | 3D movement test round 2 (rim light, denser dust, colour), then 2D and photo-card movement tests, then the three private 1:1 rebuilds for the owner | Owner's yes on the match tests; Gemini for sound (about 05:00 ICT 2026-12-20) |
| Rover Explains (superhero explainers, 2D characters in 3D rooms) | `niche/rover-explains` | Style sheet under the old SOP v3.0 (2026-12-11, 2 reference videos); last branch work 2026-12-11; no episode shipped in this repo copy. Predates v6 and this manual: its study (2 videos, not 20) and match tests do not meet the current checklist. | Owner decides: resume it (then rerun subsystem 2 from a new style lock) or park it | Owner's call |

## 2. The machine: 11 subsystems, built to beat the rings

**The rings** (from the 200K playbook): Ring 1 is the first 30 seconds (the click is kept or lost; the hook, the first picture, the promise). Rings 2 and 3 are holding the viewer through the body to the end (pace, open loops, payoffs, binge to the next video). Every subsystem exists to win a ring or to make the money from it safe.

| # | Subsystem | SOP-18 name | Main files | Runs |
|---|---|---|---|---|
| 0 | Channel infrastructure: aged channel, warming, Brand Account, AdSense, tax | Phụ A | `skill-brand-armor` section 0 | once per channel |
| 1 | Niche validator | Phụ E, Khâu 1 | `skill-niche-validator`, its `NICHE-TEARDOWN.md` | once per channel, radar monthly |
| 1b | Market set: 3+ winning channels the channel is compared against | (inside Khâu 1 to 3) | `kich-ban-*/references/MARKET-GATES.md` "The market set" | once, refresh every 5 to 8 episodes |
| 2 | Visual style and sound: study, style sheet, match tests, pilot (the Flodit PDF section 3) | Khâu 3 | `recreate-animation-style` + its style lock template, addendum A1 to A3 | once per look; again whenever the look changes |
| 3 | Script and hook reverse-engineer: winners study, rhythm, humour profile | Khâu 3 to 4 | `skill-script-humanizer`, `niches/<slug>/NICHE_WINNERS_STUDY.md`, MARKET-GATES gate 0 | once, refresh with the market set |
| 4 | Topic and outlier hunter | Khâu 2 | `skill-topic-hunter`, its `TOP-1-PERCENT-SCAN.md` | every episode (full scan every 5 to 8) |
| 5 | Researcher and human scriptwriter | Khâu 4 | `skill-researcher`, `kich-ban-<slug>`, `skill-script-humanizer` | every episode |
| 6 | Packaging: titles and thumbnails | Khâu 8 | `skill-topic-hunter` section 2, `kich-ban-<slug>` stage 1 | every episode |
| 7 | Voice, audio, asset vault, build and render | Khâu 5 to 7 | `kich-ban-<slug>` stage 6, `lam-video-<slug>`, `GEMINI-RUNBOOK.md` | every episode |
| 8 | Market gates: compare with real winners at every stage | Cổng #0 to #2 | `MARKET-GATES.md` gates 0 to 4, `scripts/episode_gates.py` | every episode |
| 9 | Distribution and brand armor | Khâu 9 to 10 | `skill-brand-armor` | every upload |
| 10 | Channel doctor: learn from real numbers | Khâu 11 to 13 | `skill-channel-doctor`, addendum A9 | 48 h, 7 days, weekly, every 4 to 5 videos |

**Gate names, one list:** Gate A (packaging), Gate 0 (rhythm card), Gate 1 (hook sound), Gate 2 (script), Gate 3 (voice pacing), Gate 4a (look pilot in motion), Gate 4b (finished episode side by side). The older names (Gate B, C, D; Cổng #0 to #2) map onto these and are not used any more.

**New channel:** run the setup of subsystems 0, 1, 1b, 2, 3 (section 3), then episodes (section 4).
**Replacing one subsystem on a running channel** (a new look, a new voice, a new market set): rerun only that subsystem's setup, then rerun whatever it feeds: a new look reruns the pilot and Gate 4a; a new voice reruns Gate 1 and Gate 3; a new market set reruns gate 0. Everything else stays.

## 3. Channel setup checklist (copy this section into `niches/<slug>/CHANNEL_SETUP.md` and tick it there)

One subsystem at a time, in this order. Tick only with proof. Owner approvals marked (O); market data (M); model checkers may list problems, never approve.

## Subsystem 0: Infrastructure (can run in parallel with subsystem 1; reread `skill-brand-armor` section 0)
- [ ] Aged or clean channel, US location and residence, English (US), all 3 verification levels (phone and ID for custom thumbnails and Test & Compare). (O) Proof:
- [ ] Brand Account; editors never touch the owner's Gmail. (O) Proof:
- [ ] AdSense: 1 person or LLC = 1 AdSense; at most 2 channels per AdSense entity; separate browser and IP per pod. (O) Proof:
- [ ] 3 to 7 days of warming: watch and comment on US niche competitors. (O) Proof:
- [ ] Budget cap before monetisation written down (playbook: about $3 to $5 per episode). (O) Proof:

## Subsystem 1: Niche (reread `skill-niche-validator`, `NICHE-TEARDOWN.md`)
- [ ] Newcomer scan and competitor count (NexLev, minScore 0.73, limit 100), the 8 hard criteria and 6 gates. (M) Proof: `niches/<slug>/dna.json`
- [ ] 14-part teardown in the skill's order (stop if parts 1, 2, 4 or 5 fail). (M, then O) Proof: `niches/<slug>/NICHE_TEARDOWN_STATUS.md`
- [ ] One-sentence niche definition, branch made with `scripts/new-niche.ps1`. (O) Proof:

## Subsystem 1b: Market set (reread MARKET-GATES "The market set")
- [ ] 3+ winning channels, 2 videos each of the same topic type, outliers preferred, never only the benchmark; transcripts via yt-dlp outside git. (M) Proof:

## Subsystem 2: Look and sound (reread the Flodit PDF pages 3 to 7, addendum A1 to A3)
- [ ] Style lock made from the template in `niches/<slug>/`; its stages 1 to 4 done (study, style sheet, match tests, owner's yes on every match test). (O) Proof: style lock status line "stage 5"
- [ ] Pilot 60 to 90 s on our own topic, sound on, beside the closest reference moment. (O) Proof:
- [ ] Narrator chosen in the hook sound match test, written only in the channel's style sheet. (O) Proof:

## Subsystem 3: Script and hook model (reread `skill-script-humanizer`, MARKET-GATES gate 0)
- [ ] Winners study: transcripts of 8 to 10 big videos across several channels (hook pattern, pace, structure, humour). (M) Proof: `niches/<slug>/NICHE_WINNERS_STUDY.md`
- [ ] Humour profile from 10+ benchmark transcripts, written into the style sheet. (M) Proof:
- [ ] Channel script skill (`kich-ban-<slug>`) and video skill (`lam-video-<slug>`) made from the Dizzy Cosmos ones, with channel values only in the style sheet. Proof:

## Subsystem 4 to 10: per-episode set-up
- [ ] `TOPIC_QUEUE.md` with the first 10 topics from the 4 sources (outliers, neighbouring niches, comments, double-downs). (M) Proof:
- [ ] Licence manifest started (`06-LICENSE-MANIFEST.json`). Proof:
- [ ] Channel doctor timers set (48 h, 7 days, weekly, every 4 to 5 videos). Proof:

## 4. Every episode, in order (each PDF step, our detailed version, the check)

The Flodit PDF page 3 order is the skeleton; our system runs each step in more detail. Ours may add, never skip or weaken.

| # | Step | PDF step | Subsystem and file | Proof | Check |
|---|---|---|---|---|---|
| 1 | Topic: 2-minute 7-day outlier check; full top-1% scan every 5 to 8 episodes | before story | 4: `skill-topic-hunter` | `TOPIC_QUEUE.md` | |
| 2 | Packaging: 10 titles, 3 thumbnails; Gate A from real market numbers and a 320x180 feed, owner picks | before story | 6: topic-hunter section 2, kich-ban stage 1 | `00A-GATE-A-<ID>.md` | `episode_gates --before hook` |
| 3 | Research from primary sources, licences checked on the source page | story | 5: `skill-researcher`, kich-ban stage 2 | `00-RESEARCH-PACK-<ID>.md` | `--before hook` |
| 4 | Gate 0 rhythm card (3 channels x 2 videos), story spine, 3 hooks | story | 3 and 5: MARKET-GATES gate 0, kich-ban stage 3 | `00B-STORY-SPINE-<ID>.md` | `--before hook` |
| 5 | Gate 1: hook voiced, blind pairs against 3 channels, owner hears it (Ring 1) | script | 8: kich-ban stage 4 | GATES.json gate1 | `--before voice` |
| 6 | Gate 4a look pilot: voiced hook plus a body passage, 45 to 90 s, hero render in the hook, no text in the hook, every row 4+ against 2+ channels, owner watches the hook (Ring 1) | key pictures | 7 and 8: lam-video 5b, MARKET-GATES 4a | GATES.json look_pilot | `--before voice` |
| 7 | Gate 2: full script, humanizer, humour, fact trace by 2 checkers, pattern check against the market, 8-minute floor (Rings 2 and 3) | script | 5 and 8: kich-ban stage 5 | `01-SCRIPT-<ID>.txt` | `--before voice` |
| 8 | Gate 3 voice sample, then the full narration in one take, never sped up | voice | 7: kich-ban stage 6 | radio cut, `words.json` | `--before voice` |
| 9 | Market check on the plan, line plan, shot list on word cues, stills sheet, mix with 2 to 4 cues | timing plan, build | 7: lam-video steps 2 to 5, addendum A8 | `03-HINH-<ID>.md`, shots.json | `--before render` |
| 10 | Render on Colab (never the owner's PC), frame checks, master once | build, final render | 7: lam-video 6 and 7, runbook | mp4, sha256 | `--before render` |
| 11 | Checkers, one per PDF section 15 row; Gate 4b side by side with sound against 2+ channels, every row 4+; owner watches | checkers, check file | 8: lam-video 8 and 9 | GATES.json gate4 | `--before upload` |
| 12 | Upload pack, 3 final thumbnails, captions, AI disclosure; the owner clicks upload | deliver | 9: lam-video 10, brand armor | `09-UPLOAD-PACK-<ID>.md` | owner |
| 13 | Learn: Test & Compare; numbers at 48 h and 7 days into the next build log; double-downs on breakouts | (added) | 10: channel doctor, addendum A9 | build log | |

## 5. Standing owner rules (do not break; dates are when he set or confirmed them)

- Nothing is uploaded or called ready without his yes; he clicks upload himself.
- Renders run on Colab (one runtime, `runtime.unassign()` after), never on his PC. One heavy render at a time.
- Never play sound aloud on his PC. Gemini watches and listens; Claude only sees stills and never claims to have heard.
- No em or en dashes in anything we write.
- The market decides craft questions (hook, script, packaging) by comparing with several winning channels; he gives the final yes. Model click tests never pick packaging.
- Whole builds only; never patch old renders. 8-minute floor (2026-12-18).
- The AI voice is accepted; its pause rate is his recorded exception (2026-12-18). Never speed the voice up.
- Our look is inspired by the reference, not a copy; the PDF's 1:1 rebuild stays private and is never posted (2026-12-19).
- The Flodit PDF work order is locked; the style lock is ticked only with proof (2026-12-19).
- Paraphrase him with the date; never quote him in docs.
- Claude leads the first 2 to 3 episodes, then Gemini runs them alone; every step must be a runnable recipe.
- Downloads and spending need his OK (yt-dlp reference videos have a standing OK). Keep messages short and plain.

## 6. Decisions log (newest first; a newer line replaces any older rule it names)

- 2026-12-19: Dizzy Cosmos v7 adds two owner choices: (a) a second look from Primal Space's "How The CIA Hacked Russia" (Ivy Bells): teal-tinted 3D scenes with glowing figures, red-orange flat maps on a dark grid, old photos; it goes through the same style lock steps; (b) topics become space history stories told the Primal Space way (a real mission, the people, the problem, how it was solved). The topic queue is re-ranked on that angle with market numbers before DC-03 is locked.
- 2026-12-19: Dizzy Cosmos v7: picture style first; the sound study and the hook sound match test move to style lock stage 4b, after the picture match tests. The episode's hook stays blocked until 4b is done.
- 2026-12-19: One operating manual (this file) replaces the scattered subsystem maps. `docs/archive/PLAYBOOK-200K-MACRO-MICRO.md`, `docs/archive/SYSTEM-ARCHITECTURE-200K.md`, `docs/archive/SOP-18-SUBSYSTEMS.md` and `docs/archive/CLAUDE_OPUS_HANDOFF_BUNDLE/` are history.
- 2026-12-19: SOP v4: the style lock blocks hook, voice, render and upload until the PDF match test is approved; score floor is 4 on every row (no "at least the reference's"); checkers are one per PDF row.
- 2026-12-19: Dizzy Cosmos moves to a new look inspired by Primal Space; DC-03 paused until it is approved.
- 2026-12-19: DC-02 is uploaded by the owner as it stands (Gate 4 not passed; his exception).
- 2026-12-19: SOP v3: look pilot in motion before the body is voiced; hero render in the hook; no text in the hook; Gate 4b tied to the file's sha256.
- 2026-12-18: 8-minute floor; AI voice pacing exception; SOP v2 (look pilot before the full render, voice sample gate).
- 2026-12-16: v6: the untouched Flodit PDF is the base; only the owner approves match tests, pilots and episodes. Replaces "3 blind judges at 4.0" and "8.0/10" from SOP-18 and the v5 bundle.

**Old numbers replaced (do not bring back):** runtime "20 to 30 min" and "18 to 32 min" (now: 8-minute floor, length set by the story and the market band); voice "192 wpm" (now: measured market pace in the style sheet); Gate C "8.0/10" (now: every row 4 of 5); match test "5 to 13 s" (now: 5 to 10 s, PDF); match test approved by "3 blind judges" (now: the owner); "render locally first" (now: Colab only); breakout "1K views" (now: 2 to 3 times the channel median); verdict "after 6 episodes" (now: 10 to 15).

## 7. Open owner calls (answer, then move the answer to section 6)

- A. Voice before key pictures: the PDF plans key pictures before the voice; we voice first and plan pictures on the voice timing. Keep ours as a documented addition, or follow the PDF?
- B. Count gates (2 to 4 music cues, no text in the hook, words per pause, 12 picture kinds): our own addendum says counts are never gates. Keep as your exceptions, or turn into notes?
- C. Upload cadence: 1 to 2 a week (brand armor) or every 2 days then daily (channel doctor)?
- D. Human voice: when (first profit, $2K to $3K a month, or $10K a month)? Narrator: exclusive Voice Design voice only, or a library voice in phase 0?
- E. Should the channel pilot (subsystem 2) also block episode 1 in the gate tool? Today only stages 1 to 4 of the style lock block.

- F. Picture rules (asked 2026-12-19, not yet answered): add "the wallpaper test" (pause on any random frame; would it work as a wallpaper?) and "4 to 6 hero shots per episode, most render time on the hook and the thumbnail" to subsystem 7?
- G. Topic rules from the Zorro gap article (asked 2026-12-19, not yet answered): add to `skill-topic-hunter` (1) collect the "this is good BUT" comments on the top 5 videos, (2) study channels that tried the topic and failed, and check whether the reason still holds, (3) try to kill the idea before building (why hasn't a bigger channel done it, is the audience big enough, could someone copy it in a weekend)?
- H. Topic range (finding, 2026-12-19): Primal Space's non-space videos get a median of about 2.3M views against 1.0M for space (38 against 73 videos over 4 minutes, sorted by title words, rough). We stay on space with broad, everyone-curious topics; a non-space "how it works" episode is an experiment only if you want it.

## 8. Where things live

- Tools, by job (all in the repo; nothing lives only in a scratchpad):
  - Study a reference: `skills/recreate-animation-style/tools/measure_reference.py` (one video), `measure_channel_batch.py` (a channel's 20 videos), `measure_shot_motion.py` (camera motion per shot; confirm fast readings with the PDF's 30-frame sheets), `extract_negative_style_budget.py` (what they never draw).
  - Style lock: `style_lock_status.py`.
  - Compare and judge: `make_sound_on_pair.py`, `run_unbiased_blind_prep.py`, `judge_panel.py`, `scripts/gemini_bridge.py` (Gemini sees and hears), `scripts/gemini_ask_file.py`.
  - Script: `scripts/measure_script_patterns.py`, `skills/skill-script-humanizer/tools/script_human_audit.py`, `scripts/check_take_text.py`.
  - Sound: `voice_debreath.py`, `voice_clarity.py`, `clarity_repair.py`, `clarity_floor_dip.py`, `gap_music_level.py`, `music_lineup.py`, `music_drop.py`, `music_align.py`, `mix_hook_ride.py`, `mix_sfx.py`, `synth_sfx.py`, `build_music_bed.py`, `shape_pauses.py`, `trim_inner_pauses.py`, `assemble_narration.py`.
  - Build and render: `scripts/make_shot_cues.py`, `scripts/pack_remotion_colab_job.py`, `scripts/pack_blender_colab_job.py`, `colab/remotion_render_job.py`, `colab/blender_render_job.py`, `colab/dc03_hero_shots.py`, `colab/dc03_spacecraft_hero.py`.
  - Check and ship: `scripts/episode_gates.py`, `scripts/check_flash_frames.py`, `scripts/audit_episode_hygiene.py`, `skills/recreate-animation-style/tools/make_captions.py`, `universal_anti_slop_audit.py` (advisory).
  - DC-01 era, kept for history (do not use for new episodes): `scripts/*dc01*`, `compile_dizzy_cosmos_episode.py`, `assemble_step5_v2_masters.py`, `master_step5_cinema_audio.py`.
- Skills (repo `skills/`, installed copies in `~/.claude/skills` and `~/.gemini/config/skills`): recreate-animation-style, skill-niche-validator, skill-topic-hunter, skill-researcher, skill-script-humanizer, skill-brand-armor, skill-channel-doctor, kich-ban-dizzy-cosmos, lam-video-dizzy-cosmos, kich-ban-rover, lam-video-rover.
- Gate tool: `scripts/episode_gates.py` (tests in `tests/`). Style lock status: `skills/recreate-animation-style/tools/style_lock_status.py`.
- Gemini's lessons: `skills/lam-video-dizzy-cosmos/references/GEMINI-RUNBOOK.md` (steps found only there are listed in section 9 to be folded into skills).
- Per channel: `niches/<slug>/` (style sheet, style lock, channel setup, topic queue, projects/<ID>/ with GATES.json).
- Reference videos and renders: `C:\Users\Administrator\Videos\spacerace_study\` (outside git).

## 9. Change log and housekeeping to do

- 2026-12-19: this file created. Skills audited against the PDF (`niches/dizzy-cosmos/SKILLS_VS_PDF_CUT_LIST_2026-12-19.md`); 7 conflicts fixed; gate tool v4; style lock template and status command.
- 2026-12-19: done with the owner's OK: the playbook, system architecture, SOP-18, the Dec 11 changelog and the Claude Opus handoff bundle moved to `docs/archive/`, each stamped "archived, see YOUTUBE_OS.md"; README, CHANGELOG and the old style sheet now point to the new paths.
- 2026-12-19 housekeeping: study tools moved out of the temporary scratchpad into `skills/recreate-animation-style/tools/` (`measure_channel_batch.py`, `measure_shot_motion.py`); tools index added to section 8; the old v6 style sheet stamped "being replaced"; Rover row filled; `.gitignore` now skips other sessions' worktrees and the large NASA videos; Gemini's handoff (`hole-fm-handover/docs/HANDOFF_CLAUDE_TO_ANTIGRAVITY_2026-12-19.md` and its copy in Gemini's hole-cos skill) points here; open calls F, G, H added. 97 tests pass.
- Risk: about 140 files of this work (the gate tool, the new skills tools, DC-02 and DC-03 files, this manual) are not committed yet. Commit when the owner says so.
- To do: fold the runbook-only steps into the skills (scripts `make_shot_cues.py`, `render_stills.cjs`, `compare_stills.py`, `make_pilot_props.py`; freeze the shot list during polish; picture facts in the research pack; voice settings record).
- To do: fill the Rover Explains row and its channel setup sheet.
