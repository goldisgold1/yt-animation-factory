# Dizzy Cosmos (@DizzyCosmos) Style Sheet (v6, the one place for this channel's style)

Benchmark: `@TheSpaceRaceYT`. Built on `skills/recreate-animation-style/templates/STYLE_SHEET_TEMPLATE.md`.

## Status (2026-12-16)

- v6 reset. DC-01 v1 to v7 scored 4.5/10 against the benchmark in a sound-on side-by-side, and the user agreed it doesn't feel like Space Race. Nothing in this file is approved yet.
- **Voice: unlocked.** "Mark" (`UgBBYS2sOqTuMpoF3BR0`) and "Dizzy Cosmos Narrator (Exclusive)" (`YdX4MuLZR6k2eaF9OH8l`) are both out until a hook sound match test is approved by the user.
- **Music: unlocked.** The stock piano and cello stems are out. New bed chosen in the hook sound match test.
- **2D: unlocked.** The `EpisodePrimitives.tsx` hairline look is out. See `2D_REBUILD_PLAN.md`.
- **3D: not match-tested.** The Cycles rig exists; it has never been compared with a reference 3D shot.
- Labels: MEASURED (tool output with command), OBSERVED (watched, with source and time), GUESS. Lines marked "audit" come from the 2026-12-16 sound-on Creative Director audit (Gemini, three 30 second pairs, see `CLAUDE_OPUS_HANDOFF_BUNDLE/04_transcript_and_audits/POSTMORTEM_AND_3_INDEPENDENT_AUDITS.md`). That audit is one model's watch: OBSERVED, not yet confirmed by the user or a second watch.

## 0. References

Twelve benchmark videos were picked earlier (`NICHE_WINNERS_STUDY.md`): `ASEchqxT_5I` Europa, `DW-aL_MiUz4` Starlink, `qQAM7FvLVio` Moon Hole, `_I3KAaI__-M` Jupiter, `0lnQW47gFtI` Uranus, `aw9ENIAqkA8` Artemis, `AhBlFei369g`, `fFc8oeWExzE`, `hadbTV6p5ik`, `z_z8lvZ76Yw`, `GVdFPp1Vh3E`, `3j3wLpojTiM`.

That earlier study used frames plus loudness and WPM numbers. Nobody listened to them as a viewer. **To do:** re-study at least three of them in full with sound (addendum A1) and fill the table below.

| Video | Watched in full with sound? | By whom | Date |
|---|---|---|---|
| `FXF-nD4U5zk` (Jupiter hook, audit pair 1, from 0:00) | 30 s only (audit) | Gemini sub-agent | 2026-12-16 |
| `1ozN_0gYTBk` (2D orbits, audit pair 2, from 3:50) | 30 s only (audit) | Gemini sub-agent | 2026-12-16 |
| `64ZgzunmPOU` (scale and editing, audit pair 3, from 5:45) | 30 s only (audit) | Gemini sub-agent | 2026-12-16 |

The three audit pairs' ids and times come from the session transcript (`FULL_CHAT_DIALOGUE_TRANSCRIPT.md` around line 21690), not from the audit text itself: confirm by watching before using them as match-test moments. They are the best starting moments for the hook, 2D and edit match tests. Local 30 s copies with the original audio (24 fps, for private study and match tests only, never committed to git or used in a video): `C:\Users\Administrator\.gemini\antigravity\brain\b72e0a9d-13da-4d2e-bed7-fc2f70f5dad0\scratch\spacerace_22_study\master_1080p_clips\comp_full_slice{A_jupiter_hook,B_pluto_body,C_artemis_edit}_30s.mp4`. That folder is a Gemini scratch folder and may be cleaned; copy the clips somewhere safe outside the repo before relying on them.

No earlier document shows anyone listening to Space Race with sound. The earlier "22-video bible" and niche study give no method; treat their claims as leads (GUESS). Where they conflict with the audit (for example "slightly dry authoritative" narrator, "continuous warm low-mid bed", "felt piano and bowed cello" opening, "clean flat 2D with a 1px grid"), re-check by listening and watching. One of them did agree with the audit: about 75 to 80% of transitions are hard cuts (GUESS until counted).

**Where the hairline look came from:** the 1 to 1.5 px white strokes and "63 to 96% open canvas" were measured on a different channel, Mr. Science (`NX1_E9zndps`), and then credited to Space Race in the master plan. Never carry them back in.

Reference frames go in `niches/dizzy-cosmos/reference_frames/` named `<videoid>_<mm>m<ss>s.jpg`.

## 1. The ten rows

| Row | What we know | Label |
|---|---|---|
| Basics | 16:9, long form (about 16 min median per `NICHE_WINNERS_STUDY.md`), English, one faceless narrator | GUESS for length until re-measured |
| Look | Three parts: 3D space scenes, 2D motion graphics, real agency footage. 2D is illustrated, colourful and textured: a warm glowing sun, a textured tilted Kuiper Belt, chunky styled planets, rich starry, violet or dark canvases, detailed cut-outs | OBSERVED (audit) |
| Light | 3D hook: one cohesive, moody, high-contrast space world. Lighting stays consistent from shot to shot | OBSERVED (audit) |
| Characters | None (faceless). Spacecraft and landers appear as detailed cut-outs | OBSERVED (audit) |
| Camera | 2D: dramatic zoom outs and zoom backs in to reveal scale. 3D: hero compositions | OBSERVED (audit) |
| Cuts | Crisp hard cuts between 2D and 3D, and into 3D footage. Soft dissolves seen in the Jupiter hook (3 in the first 38 s). Per-act counts not yet measured | OBSERVED (audit, and earlier agent for the 3 dissolves); counts TO MEASURE |
| Movement | Badges and labels pop on cue with the narration; orbits trace smoothly | OBSERVED (audit) |
| Text | No text in the hook. Snappy yellow and purple data badges and pill badges (for example "W > H"), dashed yellow callout lines | OBSERVED (audit) |
| Sound | About 6.5 s of music with no voice before the first word (Jupiter video), dark eerie synth swell. Narrator: casual, slightly bright, sounds genuinely fascinated, natural pauses, varied pitch. Hook is a simple curiosity gap, not facts. Numbers and shapes said in plain words ("a really weird orbit with a very dramatic oval shape"). Music: sparse, eerie, cinematic space ambience | OBSERVED (audit). 6.5 s TO MEASURE |
| Story | Hook opens a mystery, then the video answers it piece by piece | OBSERVED (audit), TO STUDY in full |

**Sound, measured on `FXF-nD4U5zk` 0:00 to 0:30 (2026-12-16):**
- First spoken word at **6.60 s**. MEASURED (faster-whisper `base.en` word timestamps on the original audio).
- About **130 words per minute while talking** (50 words), with pauses of **1.66 s, 1.18 s and 0.92 s** inside the hook. MEASURED (same run). Much slower and more spacious than the 172 to 185 WPM "peer" figure in `dna.json` and the DC-01 radio cut (every pause cut to 0.24 s).
- First line: "The planet Jupiter is not what you think." Then: almost everything taught in school about it is wrong; it is not a giant ball of gas. MEASURED (transcript). Study only, never reuse.
- Before the voice: near-silence swelling into an ambient synth pad, soft bell or piano-like notes from about 2 s, a low bass undertone, no sound effects or percussion. OBSERVED by a fresh Gemini 4 Neon chat that passed a hearing check (quoted the first line word for word, and answered "no audio" for a muted copy).

## 2. Parts of the video

| Part | Share of runtime | How the reference makes it | How we make it | Match test | User approved |
|---|---|---|---|---|---|
| Hook sound | first 20 to 30 s | music swell, then curiosity hook, warm human narrator | voice and music to audition | not made | no |
| 3D | GUESS 40% (never measured) | moody high-contrast scenes | Blender Cycles rig (`colab/`), see section 5 | not made | no |
| 2D motion graphics | GUESS 40% (never measured) | illustrated, textured, colourful | to rebuild, `2D_REBUILD_PLAN.md` | not made | no |
| Archival | GUESS 20% (never measured) | agency footage | NASA, ESA, USGS public domain, `06-LICENSE-MANIFEST.json` | not made | no |
| Edit rhythm (tested in the pilot) | n/a | hard cuts between parts, dissolves in places | compiler supports both (`scripts/compile_dizzy_cosmos_episode.py`) | pilot not made | no |

Measure the real shares from the shot tables of three reference videos before using any number.

## 3. The five things that matter most (draft, confirm after the re-study)

1. The opening sounds like a story starting: music first, then a curious human voice asking a simple question.
2. 2D graphics look illustrated and warm (texture, glow, colour), never like a dark code dashboard.
3. One cohesive dark-space grade across 3D and footage, so cuts feel like one film.
4. Hard cuts give the edit its rhythm; dissolves are the exception.
5. Facts are told in plain spoken words; digits appear on screen when they help.

## 4. Shot table

Empty until the re-study. Fill per PDF section 3: Ref, Start, End, What we see, Camera, Action, Text, Sound, Story job.

## 5. Saved settings

- **Palette:** an earlier agent recorded these as sampled from the reference: Space Void `#04060A`, Deep Blueprint Navy `#04162E`, Physics Purple `#722AF6` / `#4E2ABA`, Signal Yellow `#EFEA1C`, Crimson `#F51946`, Archival Paper `#E6E2D8`, White `#FFFFFF`. GUESS until re-sampled from saved reference frames.
- **3D recipe (ours, not match-tested):** Blender Cycles on Colab GPU, `OPENIMAGEDENOISE` on L4, real NASA maps and DEMs, pure black space, one sun angle across planets and moons. The audit found a flatly lit grey Ganymede and big lighting jumps between shots, so this recipe needs its own match test.
- **Typography:** bold condensed display or clean humanist sans. Key labels at least 36 px, at least 96 px from every edge (PDF section 11).
- **Voice:** not chosen. Must be one voice in one take per episode, native speed, never `atempo` (user rule, 2026-12-15), never an imitation of a real person (PDF sections 4, 12).
- **Music:** not chosen. One steady bed that fits the mood (PDF section 13); fades and swells where the story needs them.

## 6. What made DC-01 look and sound cheap (2026-12-16 audit)

| Our miss | What the reference does instead |
|---|---|
| Voice starts at 0.8 s with "5,268 kilometers across, beating Mercury by 389 kilometers" | Music first, then a simple curiosity hook |
| Decimals read aloud ("7.155", "3.551", "1.769") | Shapes and sizes in plain words |
| Smooth corporate AI baritone, same rhythm every line | Casual, bright, fascinated human delivery with pauses |
| Bright upbeat piano or synth loop | Sparse eerie cinematic ambience |
| Slow muddy crossfades on every cut | Crisp hard cuts |
| Lighting jumps between shots; flat bright grey moon | One moody high-contrast world |
| Lower-third on a hero shot in the hook | No text in the hook |
| Thin hairline circles on black, right-side legend, floating stat box | Illustrated textured orbits, badges that pop on cue |
| Two plain vertical bars on a dark grid | Dramatic zoom and cut-outs that show scale |
| Three flat planet cut-outs on a flat blue screen | Detailed cut-outs with camera moves |

Badges, pills and callout lines are allowed: the reference uses them. What failed was the cold engineering-dashboard look, not labels.

## 7. Technical format (the only values scripts check)

- 1920x1080, 24 fps constant, H.264 `yuv420p`, BT.709, `tv` range.
- Audio: 48 kHz stereo AAC 256 kbps, integrated loudness -14.0 LUFS (plus or minus 0.5), true peak -1.0 dBTP or lower, voice clarity per PDF section 13 (18 dB per line, 14 dB per 0.05 s, measured above 250 Hz on stems).
- Start: the first frame shows a real picture (PDF sections 5 and 17), ideally the thumbnail's subject; music may play over it before the first word.
- End: hold the last picture 1.2 to 1.5 s after the last word (PDF section 13).
- These values are coded in `scripts/audit_episode_hygiene.py` (`SPEC`). Change both together.
- No em dashes or en dashes in scripts, on-screen text, titles or descriptions.
