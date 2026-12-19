# DC-02 recheck against the SOPs and the Flodit PDF (2026-12-19)

Why: the final scored 2 to 3 of 5 against Space Race and Astrum (4 to 5) in the blind side-by-side, after a night of error fixes. The owner asked for a recheck against the SOPs and PDFs.

How: two independent readers, each given the evidence but not our conclusions. One read the Flodit PDF text and the Documentary Addendum in full; the other read the SOP skills, MARKET-GATES, the style sheet, the earlier SOP audit and `scripts/episode_gates.py`. Their surprising claims were checked against the files before being kept here. Measurements on the final file and the two reference videos were added (tools in the session scratchpad: `motion_stats.py`, `text_stats.py`).

## 1. Measured against the references (MEASURED)

| What | DC-02 v3 | Space Race | Astrum |
|---|---|---|---|
| Frames with big text (30 samples, first 10 min) | 23 of 30 | about 7 of 30 | about 6 of 30 |
| Time with yellow labels or titles on screen (shot list) | 69% | n/a | n/a |
| Text items in the first 40 s | 4 big (8 counting notes) | 0 to 1 | 0 to 1 |
| Near-still quarter seconds (change under 1.0 of 255) | 33% | 34% | 21% |
| Same, in the judged "mixed" stretch | 58% | 73% | 37% |
| Shot length, mean | 6.5 s | about 7 s (style sheet) | n/a |
| Music cues | 7 from 6 tracks | 2 to 4 (SOP) | n/a |
| Sentences over 25 words | 20 of 81 (longest 40) | PDF section 5: 6 to 25 | n/a |

Reading: the biggest measurable gap is text (about three times the references). Raw motion is not the gap against Space Race (its "mixed" stretch is stiller than ours), so "slideshow" means what sits on screen during a hold (flat charts and labels against cinematic imagery), not the amount of movement. Space Race also uses flat 2D diagrams, but in one branded style (blueprint grid, bright layered rings); ours mixes purple bar charts, boxed yellow mono labels, 3D globes and NASA photos.

## 2. Rules we broke or skipped (verified)

1. **Look pilot (Gate 4a, addendum A3, PDF section 2).** Round 1 failed 2/2/2/3; round 2 was checked in stills only; the body pilot was never judged; the full render followed under the owner waiver. The pilot's fault list reappears almost word for word in the final verdicts.
2. **Cutaway never match-tested (PDF sections 3 and 7).** The episode's signature picture (and thumbnail) was carried through six rounds that named the same faults: interiors lit flat against a side-lit planet, a rim past the limb, a faceted inner core. Largest single cause of the hook's picture and style scores.
3. **No hero render in the hook (lam-video Tier A; owner decision 2026-12-17 for 3 to 4 Blender heroes incl. the hook crescent).** The four hero renders sit at 81 to 256 s; the hook and the impacts are engine shots.
4. **Text rules.** Style sheet: no text in the first 40 s (we had 8 items). PDF section 11: one text system (we used about four font families, boxed and unboxed).
5. **Fix and re-score anything under 4 (PDF 15.4, A4.5).** After Gate 4b failed, the v2 and v3 passes fixed errors, not the named style gaps.
6. **Sound.** Effects placed but barely audible on the final (mix listener 7, its first finding; an earlier "fixed" note did not hold). Seven music cues against 2 to 4, no planned silence.
7. **Edit.** 13 of 76 transitions start on a spoken word; no fade through black at any of 12 chapter changes; dissolves between two sizes of the same planet leave ghosts (A7.3) at 0:26, 2:18 and 6:28.
8. **Script.** 20 of 81 sentences over 25 words, from joins made to chase a pauses-per-minute number (A5 says scripts never pass or fail pacing).
9. **Records.** The style sheet still shows the 60-90 s pilot "in build" and edit rhythm "not approved"; Gate A title and thumbnail "not formally locked".

## 3. Rules that exist but nothing enforces (episode_gates.py)

- Text: no text in the hook, label cap, 36 px minimum, one font system. The hook gate checks shot type names only, so `fieldLines` comparison shots pass.
- Stillness: the motion check compares three frames per shot, so slow pushes pass; its file, the stills check and the plan market check are only required to exist, never matched to the current shot list.
- Edit: dissolve length, hard cuts in the first 90 s, transitions in pauses, fades at chapters.
- Music cue count; effect audibility.
- Hand-typed flags pass as evidence (`budget_ok`, `gate3.pass` typed true while its note says not passed).
- Gate 4b verdicts are not tied to the final file's sha256; error-viewer coverage is "3 or more files", not the whole timeline.
- Licence check matches file names only, so the open MESSENGER decision passes.

## 4. Rules missing or contradictory

- Style sheet contradiction: section 0b says about 75% hard cuts (26 videos), the edit rules say dissolve by default (2 openings). Unresolved since 2026-12-18.
- No cutaway craft rule (cut faces lit by the same sun, nothing past the limb, real interior texture).
- No motion threshold for calm styles; no text cap per minute; no music dynamics rule; no effect audibility level.
- One style sheet (built from Space Race) judged against two benchmarks (Astrum shows almost no labels).
- A5 (scripts never pass shot-mix shares) against A8.1 (market budget is a gate).

## 5. Open before any upload

- Owner's yes (not given) and an acknowledgment of the Gate 4 shortfall.
- MESSENGER image licence for a monetised channel: still an owner decision (build log; 06-LICENSE-MANIFEST.json). Options recorded there: accept NASA's guidelines reading with full credit, ask the APL MESSENGER team in writing, or swap to a USGS mosaic.
- Gate 4b for the 2D stretch, re-judged on v3 (that stretch changed): against Space Race ours 3/4/3/3 (style, picture, movement, story and sound) and the reference 3/2/4/4; against Astrum ours 3/3/2/3 and the reference 5/4/4/4. One judge each (single judges are noisy, style sheet section 5). Picture rose from 2 to 4 against Space Race; movement against Astrum stayed low ("ghostly cross-dissolves", slow mechanical zooms). Gate 4 still not passed.

## 6. Proposed SOP changes (need the owner's yes)

1. Gate 4a cannot be waived into a full render: a look pilot judged in motion, every row 4+, before voice and render.
2. Match-test every signature picture (cutaway, impact, orbit) before its first episode.
3. New machine checks in `episode_gates.py`: text time per minute and none in the hook; still-looking holds measured on every frame of a pilot; transitions not on words; music cue count; evidence files hashed to the current shot list; Gate 4b tied to the final sha256.
4. Resolve the cut rule from a measured count across both benchmarks; add a cutaway craft rule and an effect audibility level.
5. After a failed side-by-side, the next pass fixes the named style gaps first; error fixes do not count as a re-score.
