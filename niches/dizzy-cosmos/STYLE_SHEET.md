# Dizzy Cosmos (@DizzyCosmos) Style Sheet (v6, the one place for this channel's style)

> **BEING REPLACED (2026-12-19).** This is the Space Race era sheet (v6), still the rules DC-02 was built under. The new v7 look (inspired by Primal Space) is in `STYLE_SHEET_v7_DRAFT.md` and is built through `LOCKED_WORK_ORDER_v7.md`; when its stage 4 is approved, v7 becomes this file and this version moves to `docs/archive/`. See `YOUTUBE_OS.md`.

Benchmark: `@TheSpaceRaceYT`. Built on `skills/recreate-animation-style/templates/STYLE_SHEET_TEMPLATE.md`.

## Status (2026-12-17)

- v6 reset. DC-01 v1 to v7 scored 4.5/10 against the benchmark in a sound-on side-by-side, and the user agreed it doesn't feel like Space Race.
- **Study: done.** 26 videos measured by script, Gemini listened with sound, 3 studied in depth (section 0b, `reference_study/`).
- **Sound (voice, music, mix): chosen, user said "Ok u did a good jov" (2026-12-17).** Ash `[warmly]` take over "Song of Mirrors", drop-aligned, fader ride; median 4 of 5 from 3 blind judges (section 5). This was our own hook against theirs (the pilot's sound), not the strict A2 rebuild of their own lines.
- **All four match tests approved by the owner, 2026-12-17.** Watched as sent: hook sound (`1_HookSound_SpaceRace_then_Ours.wav`), 2D `MT2D-PlutoKuiper` round 16, 3D `MT3D-JupiterReveal` final, archival `MTArch-ArtemisPress` round 6 (folder `C:\Users\Administrator\Videos\spacerace_study\MATCH_TESTS_FOR_OWNER`). These renders are the locked look; the old `EpisodePrimitives.tsx` hairline look is out.
- **Pilot (addendum A3): in build, 2026-12-17.** Script and shot plan in `projects/DC-02-mercury-interior/00C-PILOT-DC-02.md`. No full script or episode render until the owner says yes to the pilot.
- Labels: MEASURED (tool output with command), OBSERVED (watched, with source and time), GUESS. Lines marked "audit" come from the 2026-12-16 sound-on Creative Director audit (Gemini, three 30 second pairs, see `docs/archive/CLAUDE_OPUS_HANDOFF_BUNDLE/04_transcript_and_audits/POSTMORTEM_AND_3_INDEPENDENT_AUDITS.md`). That audit is one model's watch: OBSERVED, not yet confirmed by the user or a second watch.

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

## 0b. Channel-wide pattern, 22 videos (2026-12-16)

OBSERVED by fresh Gemini 4 Neon chats watching each whole video with sound (each report starts with a word-for-word quote of the first line as proof of hearing). Set: 26 picked (14 most viewed, 12 most recent, 3 deep), 22 reported so far. Reports: `C:\Users\Administrator\Videos\spacerace_study\listen\*.json` (outside git). Script measurements (time to first word, pace, pauses, cuts) are in `reference_study/MEASUREMENTS.md`; where they disagree with the model estimates, the measurements win.

Constant across the channel (this is the style):
1. **Narrator:** calm, warm, conversational, low-hype, dry deadpan humour, explains through everyday scale comparisons (Texas, Chicago, Cuba, Disney World, a human hair). First person and "we" are common ("So, let's dive in").
2. **Music:** quiet under the voice in 22 of 22: ambient piano arpeggios and warm synth pads, sometimes soft strings or a gentle electronic pulse. Drops to silence 1 to 3 times per video. Sound effects are subtle (risers, whooshes, soft impacts): median about 20 per video, range 0 to 65.
3. **Hook:** a surprising claim in the first line (20 of 26; myth-break 4, question 1, scene 1). Voice starts at a median **1.5 s** (11 of 26 start at 0.0 s; range 0 to 7.6 s). MEASURED. The Jupiter episode's 6.6 s music-first opening is the long end, not the rule.
8. **Pace and breath (MEASURED, 26 videos, `reference_study/MEASUREMENTS.md`):** body speech rate median **185 wpm** (166 to 207); a steady **0.58 s** median pause between sentences (0.50 to 0.68), about 11 per minute; hook pauses a little longer (median 0.68 s). **5.0 hard cuts per minute** (1.2 to 13.3), median 5.7 s between hard cuts; dissolves come on top. Loudness range a compressed **3.2 LU**. Episode length median **15.5 min** (10 to 31).
4. **Picture:** constant switching between high-contrast photoreal 3D space and flat 2D on dark navy (often a blueprint grid) or black starfield, sometimes vivid purple; real footage and photos throughout. Median share 36% 3D, 34% 2D, 24% real footage, 2% text cards; news episodes run up to 85% footage.
5. **Text:** bright yellow (sometimes lime) bold condensed capitals for labels, dates and chapter questions; small white uppercase tags; thin white leader and dashed lines; in some episodes yellow or hot-pink highlight bars and pills with black or white text; yellow highlight masks laid over real NASA photos.
6. **Cuts:** about 75% hard cuts (median; 40 to 92%), dissolves for the rest.
7. **Their brand mark:** "ANIMATIONS MADE BY ACTUAL HUMANS" stamped on their 3D in several episodes. Their branding: never copy the words; a proud human-made signal of our own is fair (PDF section 4).

Varies by episode (topic, not style): share of 3D vs footage, purple vs navy backgrounds, an ending plug for the channel or not, a 60-second trailer-style intro on one big-mystery episode.

## 1. The ten rows

| Row | What we know | Label |
|---|---|---|
| Basics | 16:9, long form (about 16 min median per `NICHE_WINNERS_STUDY.md`), English, one faceless narrator | GUESS for length until re-measured |
| Look | Three parts: 3D space scenes, 2D motion graphics, real agency footage. 2D is illustrated, colourful and textured: a warm glowing sun, a textured tilted Kuiper Belt, chunky styled planets, rich starry, violet or dark canvases, detailed cut-outs | OBSERVED (audit) |
| Light | 3D hook: one cohesive, moody, high-contrast space world. Lighting stays consistent from shot to shot | OBSERVED (audit) |
| Characters | None (faceless). Spacecraft and landers appear as detailed cut-outs | OBSERVED (audit) |
| Camera | 2D: dramatic zoom outs and zoom backs in to reveal scale. 3D: hero compositions | OBSERVED (audit) |
| Cuts | Crisp hard cuts between 2D and 3D, and into 3D footage. Soft dissolves seen in the Jupiter hook (3 in the first 38 s). Per-act counts not yet measured | OBSERVED (audit, and earlier agent for the 3 dissolves); counts TO MEASURE |
| Cuts in the opening 86 s (2026-12-17, owner: the owner felt the cuts were rushed and asked for the transitions to be checked) | Jupiter: 0 hard cuts, 10 dissolves or fades, average shot 7.2 s, longest 12 s. Pluto: 3 hard cuts, 9 dissolves or fades, average 6.6 s, longest 11 s. Nearly every transition sits in a pause between sentences; the camera keeps moving inside each shot (slow push, orbit, flyby). Our pilot round 2: 15 hard cuts, 0 visible dissolves, average 5.2 s (4.3 s in its second half), labels cut away under a second after they appear, one planet-to-planet jump cut on black | OBSERVED by a fresh Gemini that logged every transition with times (`Videos/spacerace_study/cut_study_verdict.txt`); hard-cut counts MEASURED with ffmpeg scdet on the same windows |

**Edit rules from that study (apply to every episode):** the default transition is a dissolve of 0.5 to 1 s; a hard cut is a deliberate jolt (the music's drop, a switch into archival or a web page), about 0 to 3 in the first 90 s; transitions land in a pause, never on a word; a fade through black marks a section change; shots average about 7 s and a payoff number or label holds at least 2 s before any transition; every shot moves (push, orbit, drift, flyby), and 2D frames animate inside; never cut from a planet on black to the same planet on black (dissolve, or change scale and angle with motion).
| Movement | Badges and labels pop on cue with the narration; orbits trace smoothly | OBSERVED (audit) |
| Text | No text in the hook. Snappy yellow and purple data badges and pill badges (for example "W > H"), dashed yellow callout lines | OBSERVED (audit) |
| Sound | About 6.5 s of music with no voice before the first word (Jupiter video), dark eerie synth swell. Narrator: casual, slightly bright, sounds genuinely fascinated, natural pauses, varied pitch. Hook is a simple curiosity gap, not facts. Numbers and shapes said in plain words ("a really weird orbit with a very dramatic oval shape"). Music: sparse, eerie, cinematic space ambience | OBSERVED (audit). 6.5 s TO MEASURE |
| Story | Hook opens a mystery, then the video answers it piece by piece | OBSERVED (audit), TO STUDY in full |

**Sound, measured on `FXF-nD4U5zk` 0:00 to 0:30 (2026-12-16):**
- First spoken word at **6.60 s**. MEASURED (faster-whisper `base.en` word timestamps on the original audio).
- About **130 words per minute while talking** (50 words), with pauses of **1.66 s, 1.18 s and 0.92 s** inside the hook. MEASURED (same run). Much slower and more spacious than the 172 to 185 WPM "peer" figure in `dna.json` and the DC-01 radio cut (every pause cut to 0.24 s).
- First line: "The planet Jupiter is not what you think." Then: almost everything taught in school about it is wrong; it is not a giant ball of gas. MEASURED (transcript). Study only, never reuse.
- Before the voice: near-silence swelling into an ambient synth pad, soft bell or piano-like notes from about 2 s, a low bass undertone, no sound effects or percussion. OBSERVED by a fresh Gemini 4 Neon chat that passed a hearing check (quoted the first line word for word, and answered "no audio" for a muted copy).

## 1b. Every variable we match (checklist, 2026-12-17)

The owner asked how many things a style match covers. These are all of them; each episode is checked against this list (checkers get it too). Status: **matched** (measured or judged and fixed), **fixed in pilot r4**, **open** (not yet measured or built), **accepted gap** (the owner's decision).

| Group | Variable | Target (benchmark) | Status |
|---|---|---|---|
| Packaging | Title pattern | mystery about a familiar object; numbers and "Found" help; no NASA/SpaceX words | matched (Gate A, real outlier data) |
| Packaging | Thumbnail | one hero shape, black space, 0 to 3 words, fact on the thumbnail and mystery in the title | matched |
| Packaging | Length | about 15.5 min median (10 to 31) | planned 13 to 15 min |
| Story | Hook | surprising true claim in line 1, voice within a few seconds, a promise | matched (sound judges 4/5 vs 3/5) |
| Story | Structure | hook, first domino, rising units, honest payoff; open loops | matched in the spine; full script to check |
| Story | Humour | deadpan, about 0.4 to 0.7 dry lines a minute | pilot denser on purpose; spread out in the full script |
| Story | Numbers | rounded and physical when spoken, exact on screen | matched |
| Voice | Pace and pauses | 185 wpm body, 0.58 s sentence pauses | to measure on the full voice take |
| Voice | Timbre | warm, human | accepted gap (AI voice until the channel earns $2-3k) |
| Sound | Music bed and drops | ambient pads, a drop on a key line, 1 to 3 silences an episode | matched |
| Sound | Voice over music | 18 dB clarity, about 11 dB music in pauses | matched (18.6 dB) |
| Sound | Sound effects | how many whooshes, impacts, risers | open: never measured. A fresh judge comparing Destiny with our pilot (2026-12-17) scored our sound 2 of 5 to their 4 mainly for this: no sound under the orbits drawing, the map line, the slice closing or the giant impact |
| Sound | Music arc | the score turns with the story (new cue or lift per section, a reset after the hook) | open: the pilot runs one bed for 86 s; the full episode needs 2 to 4 cues |
| Sound | Loudness | -14 LUFS, compressed range about 3.2 LU | check at master |
| Picture | 3D look | one hard sun, black space, soft terminator, limb glow | matched (match test), cinematic grade added in r4 |
| Picture | 2D look | near-black ground, lemon labels, Barlow titles | matched (match test); scenario cards still simpler than theirs |
| Picture | Archival | full bleed, credit line on the top edge | matched (match test) |
| Picture | Share of 3D / 2D / archival | GUESS 40 / 40 / 20 | open: never measured |
| Picture | Text on screen | how often, size, placement, hold time | partly; labels hold 2 s or more from r4 |
| Edit | Transitions | dissolves by default, 0 to 3 hard cuts in the first 90 s, cuts in pauses | fixed in pilot r4 |
| Edit | Shot length | about 7 s average, 10 to 12 s longest | improved in r4 (still a little short) |
| Edit | Camera inside shots | always moving: push, orbit, flyby | improved in r4; flybys not built yet |
| Edit | Variety | no framing repeated, no same-subject jump cuts | fixed in r2 and r4 |
| Channel | Upload pack | description sources, credits, chapters, disclosure | drafted; chapters after the script |

## 2. Parts of the video

| Part | Share of runtime | How the reference makes it | How we make it | Match test | User approved |
|---|---|---|---|---|---|
| Hook sound | first 20 to 30 s | music swell, then curiosity hook, warm human narrator | Ash `[warmly]` over "Song of Mirrors", drop-aligned, fader ride (section 5, addendum A2b) | `1_HookSound_SpaceRace_then_Ours.wav` | yes, 2026-12-17 |
| 3D | GUESS 40% (never measured) | moody high-contrast scenes | three.js in Remotion (`match_tests/MT3D_JupiterReveal.tsx`): real NASA map, fitted orientation and grade; Blender only for tier A hero shots | `MT3D-JupiterReveal` final | yes, 2026-12-17 |
| 2D motion graphics | GUESS 40% (never measured) | illustrated, textured, colourful | `match_tests/MT2D_PlutoKuiper.tsx` and `KuiperBelt3D.tsx` (round 16) | `MT2D-PlutoKuiper` r16 | yes, 2026-12-17 |
| Archival | GUESS 20% (never measured) | agency footage | NASA, ESA, USGS public domain, `06-LICENSE-MANIFEST.json`; `match_tests/MTArch_ArtemisPress.tsx` | `MTArch-ArtemisPress` r6 | yes, 2026-12-17 |
| Edit rhythm (tested in the pilot) | n/a | hard cuts between parts, dissolves in places | compiler supports both (`scripts/compile_dizzy_cosmos_episode.py`) | DC-02 pilot, in build | no |

Measure the real shares from the shot tables of three reference videos before using any number.

## 2b. Picture mix and sound design (addendum A1 point 6; what A8 checks before a full render)

Measured 2026-12-18 on contact sheets of three Space Race episodes (one frame every 9 s; `Videos/spacerace_study/market_check_a8/`) and three blind side-by-sides against FXF-nD4U5zk (`Videos/spacerace_study/dc02_sbs/`). OBSERVED by fresh Gemini checkers; the numbers are rough.

| Measure | Reference | Our rule |
|---|---|---|
| Share of runtime | 3D 27 to 70%, 2D 14 to 41%, real footage and photos 16 to 34% (missions, launches, cleanrooms, scientists, archive), black 0 to 1% | real footage and photos 15 to 25% with people; hero renders on the hook and 2 to 4 payoffs |
| Kinds of picture per episode; longest run of one kind | 12 to 15 kinds; no long runs of one shot type | at least 12 kinds; at most 2 globe or cutaway shots in a row; no asset used twice |
| Text on screen | short labels and a few bold title cards; the hook has no text | labels only; no bullet-list slides; no text in the first 40 s |
| Movement | always moving, slow dissolves between related shots, parallax depth, stills drift | no static hold over about 2 s; real photos get a visible push or 2.5D depth; charts and diagrams keep a camera move or parallax layer after they open populated; cut (not dissolve) between unrelated shots; motion check on start, middle and end frames of every shot |
| One look | every source sits in one dark cinematic world (Jupiter bands, blueprint-grid diagrams, archival photos all graded dark) | every real photo and clip graded dark (highlights down, same tint, vignette, grain); cards and charts on dark navy blueprint grid, colour as accent only; DC-02 v3's white clean-room photos and purple cards read as "an infographic deck" in the side-by-side |
| Music | continuous cinematic strings and piano that swell on big moments | 2 to 4 cues; strings and piano for the big chapters (library lib9 to lib13); planned silences kept |
| Sound effects | present on transitions and impacts | effects layer on every episode (`mix_sfx.py`) |
| Length; earnings per 1,000 views | median 15.5 min; about $6 (NexLev estimate) | plan research for 12 to 16 min |
| Voice | warm human narrator | AI until the channel earns about $2,000 to 3,000 (owner's decision); the known gap |

## 3. The five things that matter most (from the 22-video pattern, section 0b)

1. A calm, warm, conversational narrator with dry humour who makes every number a vivid everyday comparison, over quiet ambient piano and pads.
2. A surprising claim in the very first line, with the voice in within a few seconds.
3. Constant switching between high-contrast photoreal 3D, real footage and photos, and flat 2D on dark navy or black, all tied together by bright yellow bold condensed capitals.
4. 2D is simple and bold: big filled shapes, thin white leader lines, cutouts and yellow highlight masks over real images. Never thin hairline diagrams on empty black.
5. Mostly hard cuts (about 75%), dissolves for the rest.

## 3b. Humour profile (MEASURED on all 26 study videos, 2026-12-17; method: `skill-script-humanizer` step 4.2)

From about 430 minutes of Space Race narration, two fresh Gemini passes (12 and 14 videos) tagged 306 jokes; the two passes agree closely on every number below except where a range is given. The quotes stay in the private study notes (`Videos/spacerace_study/humour/gemini_a/` and `gemini_b/`); never reuse them.

- **Frequency:** 0.71 jokes a minute overall (one every 85 s or so); per video 0.1 to 1.5. Engineering failures, Cold War stories and humans living somewhere miserable: about 0.8 to 1.5 a minute. Planetary science, explainers and mission news: about 0.4 to 0.7. Pure awe (first images from a telescope): close to zero, on purpose.
- **Delivery:** 93.5% land with a flat delivery and no laugh in the voice, so the humour suits our AI voice if the words carry it.
- **Mechanics:** understatement 29%, anticlimax 12%, self-aware aside 12%, then absurd comparison, sarcasm and pop culture (mostly 1980s and 1990s film and TV) about 9 to 10% each, callback, wordplay and personification the rest.
- **Targets:** mostly the object itself, humanity, and agencies or companies; named individuals almost never.
- **Placement:** about half mid-explanation; 24 to 42% within 20 s after a reveal (the two passes coded this differently); the rest at transitions and outros. The first joke comes at a median of about 0:45 to 1:15; about half the videos joke inside the first minute, and only when the premise itself is absurd or sceptical. An awe or mystery hook stays straight.
- **Shape:** a sincere setup of about 22 to 23 words (middle half 14 to 28), then a short flat deflation.
- **Recurring devices (the kinds, not their lines):** a running nickname for an object, a phrase that comes back three times with growing dryness, an honest one-line skip of dense physics, a wry "that's another video" exit, the everyday indignities of living in space, deadpan confirmation of the viewer's disbelief.

## 3c. Packaging profile (MEASURED and OBSERVED across 5 winners, 2026-12-17)

Niche teardown part 8. Data: `Videos/spacerace_study/niche_packaging/`; tools: `skills/skill-niche-validator/tools/analyse_niche_data.py`.

- **Titles** (408 newest long videos of The Space Race, Astrum, Primal Space, Kurzgesagt and Epic Spaceman, each scored against its own channel's median): a number 1.17x; "Found" or "Discovered" 1.10x; "Real Reason" or "Why" 1.10x; "NASA" 0.79x; SpaceX, Starship or Elon 0.51x (23% of the bottom quarter). Correlations; topic and title are tangled. Winners' biggest videos are evergreen mysteries about a familiar object, framed as a puzzle.
- **Thumbnails** (each winner's best vs worst recent thumbnails, at phone size, given blind to a fresh Gemini, which picked the better group for all 5 channels): one hero shape (a cutaway, a scale shock, a split); clean black space with 1 or 2 glowing accents; 0 to 3 concrete words, ideally naming the object; big text in a clean zone; no faces. What hurts: vague copy ("WE HAVE A PROBLEM"), grey or muddy images, cluttered or tiny text, behind-the-scenes topics.
- **Pairing:** the thumbnail and the title must add to each other. In a blind scroll test the pair "fact on the thumbnail, mystery in the title" was picked; "the thumbnail answers the title's question" was scrolled past; "both say the same thing" was flagged.
- **Never copy:** Space Race's bottom-left stacked logo and its "THIS IS [WORLD]" template; Astrum's thin wide-tracked type; Kurzgesagt's flat neon vector look; Epic Spaceman's suited host; Primal Space's boxed cutaway labels.

## 4. Shot table

Empty until the re-study. Fill per PDF section 3: Ref, Start, End, What we see, Camera, Action, Text, Sound, Story job.

## 5. Saved settings

- **Palette:** an earlier agent recorded these as sampled from the reference: Space Void `#04060A`, Deep Blueprint Navy `#04162E`, Physics Purple `#722AF6` / `#4E2ABA`, Signal Yellow `#EFEA1C`, Crimson `#F51946`, Archival Paper `#E6E2D8`, White `#FFFFFF`. GUESS until re-sampled from saved reference frames.
- **3D recipe (ours, not match-tested):** Blender Cycles on Colab GPU, `OPENIMAGEDENOISE` on L4, real NASA maps and DEMs, pure black space, one sun angle across planets and moons. The audit found a flatly lit grey Ganymede and big lighting jumps between shots, so this recipe needs its own match test.
- **Typography:** bold condensed display or clean humanist sans. Key labels at least 36 px, at least 96 px from every edge (PDF section 11).
- **Voice (provisional, 2026-12-17):** "Ash, Calm & Magnetic Narrative" (ElevenLabs shared library `VU16byTywsWv5JpI8rbc`, `eleven_v4`, default settings, tags `[curious] [warmly] [short pause] [pause] [surprised]`, never `[mischievously]`, which produced a forced chuckle). Blind rounds vs Space Race: most human of 7 voices tried (Chris, Will, Marcus K, Adam, Ash x3) but still "smooth, solemn, uniform" next to their brighter, wry narrator; accepted as the known gap by the user (the voice aside). One voice, one take per episode, native speed, never `atempo` (user rule, 2026-12-15), never an imitation of a real person (PDF sections 4, 12). Owner decision 2026-12-17: the AI voice stays until the channel proves it can earn about $2,000 to 3,000, then a human narrator (a human voice only once the channel earns about $2,000 to 3,000 (owner's decision)), even though Space Race's most-liked production comments praise a human voice (`reference_study/MARKET_EVIDENCE_2026-12-17.md`). Until then the script carries the warmth, with humour written to land deadpan. Hook rounds 5 to 7 (2026-12-17): every judge flagged "theatrical pauses" ("The strangest thing... is inside") and a "heavy sigh"; the first came from our own `[short pause]` and `[pause]` tags in the text sent to ElevenLabs, so never put pause tags inside a sentence, and `[amused]` or lower stability (0.3) gave a synthetic chuckle again. ElevenLabs adds a loud exhale 0.1 to 0.3 s after most sentences: turn it down about 15 dB in the gap (never cut it), and never trim the silence in the last 0.15 s before a word (a "t" or "k" needs it; cutting it blunted "two").
- **Music:** not chosen yet; the user picks by ear in the hook sound test. Candidates from a blind audition by a fresh Gemini against Space Race's Jupiter hook (2026-12-16, files renamed, score out of 5 for "could replace the reference under a calm narrator"): `01_deep_cosmos_cello_piano_hook` 4 (trim the reverb tail, slightly less sad), `02_orbital_mystery_analog_pad` 4 (soften and low-pass the arpeggio, mix low), `04_historical_archive_tape_warm` 3, `06_cosmic_revelation_outro_lift` 3 (too melodramatic under voice), `05_anomaly_tension_sub_drone` 2 (ominous), `03_engineering_pulse_minimal` 1 (playful marimba, clashes with speech). DC-01's bed used 05, 02, 03 and 06, which likely explains the "tech-startup" feel. One steady quiet bed, with 1 to 3 drops to silence per episode (section 0b). Hook rounds 1 to 4 (2026-12-16/17): ElevenLabs Music beds m1 and m2 (pulse, percussion) judged "corporate tech explainer" (1 and 2 of 5); m3 (dark pads, slow pulse) passes voice clarity (19 dB worst sentence) but judged "one sleepy drone, no lift"; library track 01 fails clarity under the voice (8.2 dB). Music is still open: try licensed library music next. Mixing rule learned: music up front for about 2.5 s, then sidechain-ducked under the voice; put `asetpts=N/SR/TB` after `adelay` or a later `atrim` silently removes the lead-in. Rounds 5 to 7 (2026-12-17): two more ElevenLabs beds (m4, m5) still 2 to 3 of 5 ("one flat mood"). Licensed library music: Scott Buckley's library (scottbuckley.com.au/library, CC-BY 4.0, free for monetized YouTube ONLY with a credit in the description, e.g. "[Track] by Scott Buckley, released under CC-BY 4.0. www.scottbuckley.com.au"; his Content ID system claims videos without it). A fresh Gemini ranked 10 excerpts blind against the Pluto hook: Horizons from 0:40 5 of 5, Aphelion from 1:36 and Artemis from 1:15 4 of 5. Under the voice all three still scored 3 of 5 (the reference 4 of 5) with the same two notes: our bed "stays dark and brooding" while theirs becomes "a warm, curious, upbeat pulsing synth groove" by about 0:18 to 0:20, and the voice delivery. Mixing rules learned: a single heavy duck (ratio 20) hides the music's lift; a lighter full-band duck fails voice clarity (6 to 10 dB). What passes: a two-band bed, below 120 Hz only lightly ducked (+3 dB) and above it ducked hard with a 900 ms release (a short release lets the music jump up inside sentences once the exhales are turned down). The method and its tools now live in the skill (recreate-animation-style addendum A2b and `tools/`: voice_debreath, voice_clarity, gap_music_level, music_lineup, music_drop, music_align, mix_hook_ride, judge_panel; tested in `tests/test_hook_sound_tools.py`). This sheet keeps only this channel's choices and results. Rounds 8 to 10 (2026-12-17): single judges are noisy (the same mix scored 4, then 3 and 3), so every candidate now gets 3 fresh blind judges and we go by the median. The step that moved the score: **the bed's drop (where its bass and pulse come in) must land on a sentence start about 17 to 20 s into the hook**, as in the reference (its bass hit lands about 0:19, its swell about 0:30); starting an excerpt at or after its drop left the whole hook "flat". First median 4 of 5 (judges 4, 3, 4; one rated ours above the reference): voice a6 (Ash, stability 0.45, only `[warmly]` at the start, no pause tags), bed "Song of Mirrors" by Unicorn Heads (YouTube Audio Library, no attribution required, cleared for monetized videos; LICENSES.txt in the study folder), played from 2.6 s into the track so its drop at 0:20 lands on "When we finally measured", 3.0 s lead-in, two-band duck, upper band -2 dB, voice clarity 18.3 dB worst sentence. Machinery of the Stars "aligned the same way" stayed 3, 3, 3, but that test is void: an aligner bug (found by the skill's tests on 2026-12-17) lengthened the lead-in instead of shortening it, so its drop landed about 2.7 s early. Three more judges then gave that mix 3, 3, 3 (6 judges: median 3), so it was not yet a solid 4. Split scores (music, script, pacing, voice separately) showed our script on par (4 to 5) and the music "flat". MEASURED (gaps between words, above 250 Hz): Space Race's music sits about 11 dB under the voice in the pauses, ours sat 17 dB under, because a sidechain with a 900 ms release never lets the bed back up between lines. Fix: a measured fader ride (`mix_auto.py`), with the music's upper band held 20.5 dB under the voice across each whole sentence (from 0.2 s before its first word, so the clarity rule still passes at 18.5 dB) and riding up toward 11 dB under in the gaps and the lead-in, the low band only lightly ducked. Result (2026-12-17, 3 judges): 4, 4, 3, median 4 of 5; split scores ours vs reference: script 4/5/4 vs 5/4/5, pacing 4/4/3 vs 4/3/4, music 3/4/3 vs 4/4/5, voice 4/4/2 vs 4/4/5. File: `DC02_hook_best_AshWarm_SongOfMirrors_ride.wav` in the study folder. The user's words after it: "Ok u did a good jov" (2026-12-17); the hook is not yet formally approved as the locked hook. The remaining notes are the voice (one judge: "synthetic") and the music build. GUESS until the user hears it.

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
