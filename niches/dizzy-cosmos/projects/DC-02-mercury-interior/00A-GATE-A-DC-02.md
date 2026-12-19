# DC-02 Gate A: title and thumbnail (for the owner's pick)

Prepared 2026-12-17 overnight. Files: `C:\Users\Administrator\Videos\spacerace_study\DC02_GATE_A\` (three thumbnails at 1280x720, the 9-card home-feed mockup, a blind copy, and its key). Renders: `studio/src/spacerace_engine/episodes/dc02_mercury/DC02_MercuryHero.tsx` (composition `DC02-MercuryHero`, props in `studio/props/dc02_thumb_*.json`), on NASA's MESSENGER enhanced-colour map PIA17386 (public domain).

## The three pairs

| Pair | Thumbnail words | Title | Blind scroll (fresh Gemini, 9-card feed with 6 real winners) |
|---|---|---|---|
| **B (recommended)** | IRON INSIDE | Nobody Knows Why Mercury Is Built Like This | 3rd click of 9, after Astrum's exoplanets and Space Race's Jupiter: the cutaway gives the fact, the title the mystery |
| A | MOSTLY METAL | What's Really Inside Mercury | Scrolled past: the thumbnail answers the title's question |
| C | MERCURY IS METAL | The Smallest Planet Has a Giant Iron Heart | Thumbnail and title repeat the same fact |

One model's scroll is an opinion, not a test with viewers; the owner picks (kich-ban stage 1, Gate A).

## Why these choices (evidence in `../../NICHE_TEARDOWN_STATUS.md` part 8 and the style sheet's packaging profile)

- Evergreen mystery about a familiar object, framed as a real puzzle (parts 2 and 6: 80 to 100% of winners' top 20 videos are evergreen).
- No news words, no NASA or SpaceX in the title (they run at 0.79x and 0.51x of channel medians), and not Space Race's "What NASA Found on X" series wording.
- One hero shape (the cutaway), black space, one glowing accent, 2 to 3 concrete words, no face, no logo.

## Accuracy notes

- The core reaches about 85% of Mercury's RADIUS, never "85% of the planet" or of its volume.
- "Mercury is metal" simplifies "mostly metal"; prefer B or A's words if accuracy comments matter.
- The map is enhanced colour; if a thumbnail frame appears in the episode, label it "enhanced colour".

## Market check on the Mercury topic (2026-12-17, after the owner asked for a data-backed check against the market)

Until this check, Gate A rested on niche-wide packaging rules (5 winners, 408 titles; thumbnails of the same 5) and one Gemini scroll. Nothing had looked at the Mercury topic's own market. NexLev's free plan was at its weekly limit (50 of 50 calls, resets 2026-12-18 23:28 UTC), so the data came from yt-dlp: 10 Mercury searches, 254 long videos, 194 about the planet, each scored against its own channel's median of recent long videos (outlier = views / median). Data: `Videos/spacerace_study/gate_a_market/mercury_videos_planet.json`.

What real viewers did (MEASURED):

| Video | Views | vs its channel |
|---|---|---|
| Geographics, "Mercury: The Impossible Planet" | 409K | 32.7x |
| Insane Curiosity, "BepiColombo Just Reached Mercury and Found the Impossible" | 500K | 11.5x |
| Space Matters, "Scientists Found Something Strange On Planet Mercury" | 258K | 5.1x |
| Astrum, "What They Didn't Teach You at School about Planet Mercury" | 4.1M | 4.1x |
| KLT, "Why Is Mercury Shrinking?" | 669K | 1.9x |
| KLT, "Mercury's Iron Core" | 330K | 0.96x |
| Astrum, "What Did ESA See Around Mercury? BepiColombo" | 420K | 0.42x |
| The Space Race, "Why Mercury is the hardest planet to reach" | 336K | 0.34x |

Reading: a mystery about Mercury ("impossible", "strange", what you weren't told) beats a plain topic label. The iron core named plainly is only average (0.96x). The BepiColombo news hook is mixed (11.5x for one channel, 0.42x for Astrum), and the fresh arrival videos in the wider pull ran 15x to 87x on small channels.

Blind click test (`skills/skill-niche-validator/tools/feed_click_test.py`, 12 fresh Gemini runs, each candidate alone in a feed of the 8 real videos above, names and views hidden): A, B and C each came 2nd of 9 (median); D ("Two Spacecraft Just Reached Mercury. It Makes No Sense", thumbnail B) came 3rd. **The test failed its own validity check:** the judges put The Space Race's 0.34x video first in every run and Astrum's 4.1x video near last (Spearman of judge rank against real outlier +0.10, no agreement). So model clicks do not predict real clicks here; the click test cannot choose between A, B and C, and the earlier one-judge scroll is weaker evidence than it looked.

**Data-backed pick: B** ("Nobody Knows Why Mercury Is Built Like This" + IRON INSIDE cutaway). It is the only candidate in the winning mystery pattern; A ("What's Really Inside Mercury") sits in the plain-topic pattern that ran about 1x. The BepiColombo news belongs in the first line of the description and the hook (it already is), not the title, because the news angle was mixed and dates fast.

## Not tried yet

A title with a number (numbers ran at 1.17x in the title study), and a non-cutaway thumbnail (a scale comparison) for variety.
