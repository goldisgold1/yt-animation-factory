# Niche teardown: the 14 parts (SOP, 2026-12-17)

How to reverse-engineer a YouTube niche and its leading channels before making anything. Built by merging a blind framework from a fresh Gemini 4 Neon (xhigh) with Claude's own, then checked against what one real study (Dizzy Cosmos, benchmark @TheSpaceRaceYT) found. Each channel keeps its own status table (for example `niches/dizzy-cosmos/NICHE_TEARDOWN_STATUS.md`).

## Tools (in `../tools/`, tested in `tests/test_niche_tools.py`)

- `pull_niche_data.py list | meta | comments | transcripts`: every video with views per channel; full metadata with the "most replayed" heatmap; top comments by likes; captions as timestamped text, with faster-whisper on local copies when YouTube rate-limits.
- `analyse_niche_data.py titles | comments | replay`: title patterns scored against each channel's median; comment themes by share of likes plus a digest for a model; replay peaks and dead spots cut into shuffled clips for a blind viewer model.
- The style and sound tools live in `recreate-animation-style/tools/`; the humour method in `skill-script-humanizer` step 4.2; a model watches or listens through `scripts/gemini_bridge.py`.

## The rule that matters most: a niche is not one channel

Layers A and B are studied across the whole niche. Layer C is studied on **3 to 5 winning channels**, not only the benchmark. What every winner does is a rule of the niche. What only the benchmark does is a style choice: copy it only if the owner wants that channel's look (the style skill, `recreate-animation-style`, handles that part).

Labels for every finding: MEASURED (tool output, with the command), OBSERVED (watched or read, with source and time), GUESS. A model's description of a video is OBSERVED by that model, not proof; check surprising claims against the frames or the data.

## Layer A: the niche as a market

| # | Part | Variables to measure or observe | Where the data comes from | Good vs bad | Decision it feeds | Owned by |
|---|---|---|---|---|---|---|
| 1 | Market size, newcomers, story supply | top channels' monthly views; channels under 2 years old reaching 100K+ views; outlier ratio (a video's views divided by its channel's median); topics still untold | NexLev, channel pages, YouTube metadata (yt-dlp) | young channels break out and stories remain, vs only old giants win or clones flood the feed | enter or walk away | `skill-niche-validator` steps 1 to 3 |
| 2 | Traffic and the suggested neighbourhood | whether views come from Browse (home page), Suggested (the up-next sidebar) or Search; which channels' videos sit next to the leaders'; evergreen vs news-cycle demand | logged-out viewing of leaders' videos (a model with a browser), NexLev similar channels, search suggestions | big neighbour niches and evergreen views, vs tiny search volume or fads | title framing (curiosity for Browse, keywords for Search); topic mix | this file, run once per niche |
| 3 | Audience: values and dislikes | likely age, country, TV or phone, focused or background watching; what they praise and complain about; repeat commenters; what they ask for | top comments by likes (yt-dlp `--write-comments`), classified by a model; community posts | depth and craft praised, vs errors, filler and robotic delivery called out | tone, the factual bar, the never-do list | this file; results go in the channel's style sheet |
| 4 | Money | RPM (ad money per 1,000 views, estimate only), video length (8 minutes unlocks mid-roll ads; about 15 minutes fits 2 to 3 breaks if people keep watching) | NexLev batch metrics (estimates, never payouts), runtimes | RPM range and length that pays, vs a low-RPM audience | target length, budget per video | `skill-channel-doctor` |
| 5 | Rules and risks | copyright and Content ID, reused-content and synthetic-media policies, licences of borrowed footage, sensitive topics | YouTube policies, licence pages, the channel's licence manifest | public-domain or licensed sources, monetised peers, vs reliance on others' clips | sourcing rules, disclosure, off-limits topics | `skill-brand-armor`, the licence manifest |

Owner decisions that narrow Layer A for this factory (2026-12-17): money is studied as **RPM only, no sponsors**; the **AI voice is accepted** (the owner read the policy); a human narrator comes once a channel earns about $2,000 to 3,000.

## Layer B: the leading channels as businesses

| # | Part | Variables | Sources | Good vs bad | Decision | Owned by |
|---|---|---|---|---|---|---|
| 6 | Positioning, growth history, upload pace | the core promise; early videos vs the breakout and any pivot; uploads per month; hit rate (share of videos beating the channel median); series vs standalone | videos sorted oldest and popular, yt-dlp metadata, NexLev or Social Blade growth curves | a clear repeatable promise and 30%+ hit rate, vs one viral fluke | the channel premise, the launch slate, the schedule | this file |
| 7 | Production system and cost | visual method mix (own 3D, own 2D, agency renders, footage), what is borrowed vs made, reusable templates, likely tools and team, hours or cost per finished minute | close watching (a model watches the video), credits and logos in frames, job posts | a repeatable modular workflow the budget can sustain, vs film-grade work the views can't pay for | tool stack, cost cap, quality budget | `lam-video-<channel>` (quality budget) |
| 8 | Topics, angles, titles, thumbnails | winning topic buckets; the emotional angle; title formulas and their view counts; thumbnail subject, word count, contrast, phone readability; how title and thumbnail add to each other | full video lists with views (yt-dlp `--flat-playlist`), thumbnails shrunk to phone size and compared by a model, NexLev outliers and A/B tests | clear in under a second, honest curiosity gap, distinct from neighbours, vs clutter, clickbait, a copycat look | topic scorecard, packaging rules | `skill-topic-hunter`; packaging rules in the channel's script skill (Gate A) |

## Layer C: inside the videos (3 to 5 winners)

| # | Part | Variables | Sources | Owned by |
|---|---|---|---|---|
| 9 | Hook, promise, story structure | first words and seconds before speech; what the hook promises; chapter questions and open loops (questions raised early, answered later); time between surprises; the turn; the ending and hand-off to the next video | transcripts with times, "most replayed" heatmaps (yt-dlp), a model watching | `recreate-animation-style` (Story row), `kich-ban-<channel>` |
| 10 | Writing, research, accuracy | spoken rhythm, plain words, primary-source detail, numbers said aloud, errors viewers catch | transcripts read aloud, claims checked against primary sources, critical comments | `skill-researcher`, `skill-script-humanizer` |
| 11 | Personality and humour | jokes per minute, joke mechanics (understatement, anticlimax, asides, comparisons…), targets, placement, how much lands deadpan, recurring gags | transcripts, every joke tagged by a model (`skill-script-humanizer`, humour study) | `skill-script-humanizer` (method), the channel's style sheet (profile) |
| 12 | Voice, music, sound | narrator feel, pace, pauses; music mood and changes; voice-to-music balance in the pauses; effects; silence | listening by a model that hears, measurement tools | `recreate-animation-style` (Sound row, addendum A2b) |
| 13 | Visuals, pacing, editing | the mix of visual modes, shot length, cut types, text system, movement, grade | the style skill's study passes and match tests | `recreate-animation-style` |

## Layer D: our edge

| # | Part | What to write down | Owned by |
|---|---|---|---|
| 14 | Gaps the leaders miss, and the never-copy list | the leaders' shared weak spots (from comments and teardowns) and the specific upgrade we bring; the hard lines: never copy their scripts, jokes, lines, titles, thumbnails, branding, catchphrases or exact shot order (Flodit PDF section 4) | `skill-brand-armor`, the channel's status file |

## Parts that need a model that can watch or hear, or the owner

Numbers alone cannot judge sound (12), visual craft and real cost (7, 13), story drag and wooden prose (9, 10), humour (11), phone readability of packaging (8), audience tone and live sidebars (2, 3), or what feels fresh vs copied (14). Use a listener or viewer model (`scripts/gemini_bridge.py`), then the owner.

## Order (cheapest stop-checks first)

1. Viability: parts 1, 2, 4, 5. Stop if any fails.
2. Audience and cost: parts 3, 6, 7.
3. Packaging: part 8, before any scripting.
4. Full teardowns of 3 to 5 winners: parts 9 to 13.
5. Lock the edge: part 14.

Minimum a small team must not skip: 1, 3, 4 and 5, 6 and 7, 8, a teardown of the winners (9 to 13), and 14.
