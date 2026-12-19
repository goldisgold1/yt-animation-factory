# Top 1% topic scan: how every topic queue is built

Owner's direction (2026-12-18): optimise for a huge audience, rank topics by reach, and hunt the top 1% by measurement,
not by guessing and not by looking for gaps nobody covered.

## The idea in one paragraph

Expected value of a topic = chance of a hit x size of the hit. A proven big topic (Jupiter, the Moon, Voyager) has a good
chance and a high ceiling (5M to 35M in the space market); a proven niche topic (Ceres, Miranda) has a decent chance and a
low ceiling. Viewers watch several videos on the same big topic and the feed picks the better-packaged one, so competition
on a big topic costs less than a small ceiling. So: proven and big, with a sharper angle, for 70% of episodes; cheap bets
with huge upside (a new discovery, a new frame) for 30%. The topic is not the moat: packaging, the first 30 seconds and a
recognisable series are.

Why the change: DC-02's first queue (2026-12-15) picked worlds the leaders had not covered (Ceres, Callisto, Miranda,
Mimas, Arrokoth). A world nobody covered usually means few people care. Space Race's top five are repeat big topics
(Jupiter 7.1M at 14x, Pluto 6.4M, an interstellar object 6.4M, Europa 6.2M, Io 5.5M), and it made Jupiter twice and
3I/ATLAS three times.

## The five tests (a top 1% topic passes at least 4)

1. Outlier: at least 5x a channel's average views on one video.
2. Repeated: at least 2x on a second, different channel (the topic pulls, not one channel's brand).
3. Small channels too: a channel under about 200K subscribers got at least 3x on it (it works without a big brand).
4. Alive: an outlier on the topic in the last 6 months (demand is current, not a dead trend).
5. Open angle: the top comments of the 2 or 3 biggest videos ask something those videos left unanswered; that is our angle.

Then two gates: fit (our engine can show it: 3D globe with a real map, licensed footage, 2D) and the couch-click frame
(myth-break, hidden mechanism, "nobody knows why", superlative stakes; never a textbook label: DC-02's data had "Mercury's
Iron Core" at 0.96x against mystery titles at 2x to 33x).

## The scan (every 5 to 8 episodes, plus a 2-minute check for 7-day outliers before each episode)

1. Channel set: 10 to 15 channels. The leaders (The Space Race UCeMcDx6-rOq_RlKSPehk2tQ, Astrum UC-9b7aDP6ZN0coj9-xFnrtw,
   Kurzgesagt UCsXVk37bltHxD1rDPwtNM8Q, Primal Space UClZbmi9JzfnB2CEb0fG8iew, Epic Spaceman UClYDoTmBdnafBCHhnUCqvtw)
   plus small, fast-growing space channels found with NexLev's niche tools.
2. For each: NexLev `youtube_channel_outliers` (`min_outlier_threshold` 2, `max_videos` 150 to 200; works on the free
   plan; large results land in a file: parse it, do not read it whole).
3. Group titles by topic (the object: Jupiter, the Moon, Voyager...), and per topic record: best outlier score, number of
   channels at 2x or more, best view count, newest outlier date, smallest channel that hit it.
4. Score the five tests; keep topics passing 4 or 5 that fit our engine.
5. Comment mining (`youtube_video_comments`) on the 2 or 3 biggest videos of each kept topic: the open angle.
6. Rank: tier (mass reach, big worlds, smaller) first, then score; fill 7 of every 10 slots from passing big topics and 3
   with bets. Keep a series: worlds and frames that chain (for example DC-02 and DC-03 share "nobody knows why").
7. Write the ranked queue into `niches/<slug>/TOPIC_QUEUE.md` with the evidence per topic (views, x, channel, date).
   Each topic still goes through Gate A (packaging against real winners) before any script.
8. Timing: do not publish a big topic within about 30 days of a leader's video on the same object; take the next topic.

After episodes are live, add our own data (stream B, `skill-channel-doctor`): a video at 2x to 3x our median triggers 3 to
5 sequels on the same angle right away (source 4).

NexLev's `video_lab_idea_engine` (search across about 160M videos) would make step 1 to 3 one call, but it is a paid plan
(refused on the free plan, 2026-12-18): the owner decides. The per-channel method above works on the free plan.

## Lessons from the first scan (Dizzy Cosmos, 2026-12-18: `niches/dizzy-cosmos/reference_study/TOPIC_SCAN_2026-12-18.md`)

- NexLev's free plan allows 5 `youtube_channel_outliers` calls per 24 hours. Spend them on the newest channels; for the
  rest, read public metadata with yt-dlp, no download:
  `yt-dlp --flat-playlist --print "%(id)s|%(view_count)s|%(duration)s|%(upload_date)s|%(title)s" https://www.youtube.com/channel/<id>/videos`
  and compute x = views / the channel's mean views over its latest 150 videos of 3 minutes or more.
- Use that long-form mean for every channel. NexLev's average for The Space Race (about 505K) counts Shorts and is half
  its long-form mean (1.05M), so its x values read about twice as high as other channels'.
- Scan the whole catalogue, not only recent videos: NexLev's recent window missed Astrum's Pluto video (18.5M views,
  2022, verified with yt-dlp), which changed the ranking.
- Relative dates ("3 months ago") are approximate; the 30-day timing rule needs the exact date of the leader's video
  (open it) before a topic is scheduled.
- Comment mining on the 2 biggest videos per topic found the open angles cheaply (about 20 top comments each); several
  top comments praised human narration, a risk to watch for an AI voice.
- The first scan's raw lists and one-off scripts (hard-coded to that channel set): `Videos/spacerace_study/topic_scan_2026-12-18/`
  (outside git). A helper agent ran it in about 15 minutes with 29 NexLev calls.
