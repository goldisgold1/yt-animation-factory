# Our skills against the Flodit PDF: cut list (2026-12-19)

The PDF is never edited. Our skills may only add to it. Audit: every rule in recreate-animation-style, the documentary addendum, lam-video, kich-ban and the old style sheet, classed ADDS, REPEATS, CONFLICTS or STALE.

## Already fixed today (rules that weakened the PDF)

1. recreate-animation-style now opens with Step 0: the locked work order, ticked only with proof. Stills are never called a match test; the private 1:1 rebuild is required even for an "inspired by" look.
2. Addendum A2: the three test frames come first; 2D and archival match tests are also compared in black and white; the old hook rounds are marked "not a match test approval".
3. lam-video: study size back to 20+ videos with all four passes and the shot table (was "three videos"); a new 3D recipe needs its movement test and 1:1 match test (was "one still"); checkers are one per PDF row (was one per 100 s chunk, covering every row).
4. The score floor is 4, as PDF section 15 check 4 says. "Or at least the reference's" was removed from lam-video and MARKET-GATES, and the gate tool enforces it from sop_version 4.
5. Gate tool sop_version 4: hook, voice, render and upload are blocked until stages 1 to 4 of the locked work order are ticked. DC-03 is now on v4 and blocked, as intended.
Tests: 23 pass. Skills installed for Claude and Gemini.

## Waiting for your OK: replace repeats with page pointers (shorter skills, nothing lost)

These lines say what the PDF already says, in other words. Proposal: replace each with "PDF section N" so there is one wording only.
- recreate-animation-style: honesty rules 1, 3, 4 (PDF 2, 15); the four passes and shot table (3); the ten rows (3); how it was made (3, 6); the match test chain (3); save the settings (3 step 6); story and script (4, 5); voice rules except "never sped up" (12); build sections (6 to 14); checkers (15).
- Addendum A1 sound pass basics (3 pass 4); A4 checker basics (15 check 6).
- lam-video: frame clock and text sizes (11, 14); line plan rules (5).
- kich-ban: 2.5 words a second and common formats (4, 5); write for the ear (5); one voice take (12); ear check (12).

## Your call (the audit found these, they are decisions, not fixes)

A. **Voice before key pictures.** The PDF order is script, key pictures, voice, timing plan. Our pipeline voices the body first and plans pictures on the voice timing. Keep ours as a documented addition, or follow the PDF order?
B. **Count gates.** The gate tool blocks on 2 to 4 music cues and no text in the hook; kich-ban gates on words per pause. Our own addendum says counts are never gates. Keep them as your exceptions, or turn them into notes?

## Stale, to clean when the old style sheet is retired
Old STYLE_SHEET.md (Space Race era): "study done" next to "shot table empty", a missing `reference_frames/` folder, a retired compiler name, three different cut rules, and owner quotes word for word. The v7 sheet replaces it once stage 2 of the locked work order is done.

## Done after the owner's yes (2026-12-19)
- recreate-animation-style: the long restatements of PDF steps 1 to 3, 7, 8, 10 and 11 are replaced by PDF page pointers plus only what we add (85 lines now). Step 0 now points to the style lock template and its status command.
- kept on purpose: the short reminders in kich-ban and lam-video (2.5 words a second, write for the ear, frame clock, text sizes) already name their PDF section in one line; cutting them saves little and agents use them at the moment of writing.
- new: `skills/recreate-animation-style/templates/STYLE_LOCK_TEMPLATE.md` (sources to reread per stage, PDF step to our detailed step map) and `tools/style_lock_status.py` (next open box, unproven ticks, skipped steps). Dizzy Cosmos lock rebuilt from it.
- still the owner's call: A (voice before key pictures) and B (count gates).
