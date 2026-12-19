# Dizzy Cosmos topic scan, 2026-12-18 (top 1% method)

Research file. Method: `skills/skill-topic-hunter/references/TOP-1-PERCENT-SCAN.md` (five tests). Builds on the v7 section of
`niches/dizzy-cosmos/TOPIC_QUEUE.md` (5 leader channels) and adds 10 channels, 7 of them small. Status: the scan is done;
the ranking is a claim until our own episodes are measured (built, not proven). TOPIC_QUEUE.md and the skills were not edited.

## 1. How it was measured, and what did not go to plan

- NexLev `youtube_channel_outliers` allows 5 calls per 24 hours on the free plan. Earlier calls today had used most of
  them: this run got 1 answer (Mystral) and 4 refusals. So for the other 9 new channels and the 5 leaders, the outlier
  lists were computed from public video metadata read with yt-dlp (flat playlist: id, views, length, approximate date; no
  video was downloaded), with the same formula NexLev uses: x = views of the video / the channel's average views.
- Average used for x: for the 5 leaders, the average implied by NexLev's numbers in TOPIC_QUEUE v7 (Space Race about 505K,
  Astrum 1.30M, Kurzgesagt 10.0M, Primal Space 2.87M), so x values match v7; for Mystral, NexLev's own average (52,564);
  for the other 9, the mean views of the channel's latest 150 long-form videos (3 minutes or longer). Check: on Mystral
  this computed mean (46,847) is 11% below NexLev's figure, close enough to compare.
- Caveat on The Space Race: NexLev's average for it (about 505K) is half its long-form mean (1.05M), probably because
  NexLev counts Shorts. Space Race x values therefore read about 2x higher than other channels'. Where a topic passes the
  5x test only through Space Race, the table says so.
- Dates: YouTube gives relative dates ("3 months ago"). They were converted to approximate dates: older than a month means
  rounded to the month, older than a year means rounded to the year. "Newest 2x+" is therefore approximate.
- Topics: one topic per video, by the object named in the title (keyword rules, then checked by hand). A small channel is
  under 200K subscribers. Alive means a 2x+ outlier dated 2026-06-18 or later.
- Comment mining: the first page of top comments (about 20) on the 2 biggest videos of each of the top 5 topics. Jokes
  ignored; questions, corrections and long reply threads paraphrased.
- Raw data (video lists, scripts, classified JSON) for re-checks: `C:\Users\Administrator\Videos\spacerace_study\topic_scan_2026-12-18\`
  (outside git).

## 2. Channel set (15: 5 leaders from v7 plus 10 new, 7 of them small)

| Channel | Channel id | Subscribers | Average views used for x | Long-form mean (latest 150) | Long-form videos read | Newest upload | Note |
|---|---|---|---|---|---|---|---|
| The Space Race | UCeMcDx6-rOq_RlKSPehk2tQ | 967,000 | 505,000 (NexLev) | 1,047,207 | 468 | 2026-12 | known leader; benchmark |
| Astrum | UC-9b7aDP6ZN0coj9-xFnrtw | 2,930,000 | 1,300,000 (NexLev) | 1,365,400 | 468 | 2026-12 | known leader |
| Kurzgesagt | UCsXVk37bltHxD1rDPwtNM8Q | 25,900,000 | 10,000,000 (NexLev) | 12,146,667 | 249 | 2026-12 | known leader; general science |
| Primal Space | UClZbmi9JzfnB2CEb0fG8iew | 1,950,000 | 2,870,000 (NexLev) | 2,212,330 | 112 | 2026-11 | known; now mostly engineering and history |
| Epic Spaceman | UClYDoTmBdnafBCHhnUCqvtw | 720,000 | 2,101,300 (computed) | 2,101,300 | 10 | 2026-08 | known; only 10 long-form videos |
| SEA | UCG9ShGbASoiwHwFcLcAh9EA | 783,000 | 1,233,773 (computed) | 1,233,773 | 88 | 2026-12 | new, mid; slow cosmic-scale docs, no AI |
| Space Matters | UCb7fZdCnbt3AqnjgoNyT6UQ | 343,000 | 255,574 (computed) | 255,574 | 150 | 2026-12 | new, mid; space plus Earth what-ifs |
| Insane Curiosity | UCNYaxPiba3oxmeL_3jKxnYA | 670,000 | 119,327 (computed) | 119,327 | 150 | 2026-12 | new, mid; very high volume (150 uploads since about 2026-05) |
| Mystral | UCJjF4t1KxqMybXXDsFTOmiw | 33,600 | 52,564 (NexLev) | 46,847 | 150 | 2026-12 | new, SMALL; NASA-mystery long-form, uploads almost daily |
| JoshSullivanSpace | UC0R1xxKKwBKwhkb5CgK4yUw | 26,000 | 75,814 (computed) | 75,814 | 80 | 2026-12 | new, SMALL; joined 2025-10; SpaceX and 3I/ATLAS news-explainers (long-form, not shorts) |
| Supernova | UCw6LgheDViJ929DzIHE5Zhg | 10,100 | 35,637 (computed) | 35,637 | 58 | 2026-09 | new, SMALL; joined 2025-09; "every mission explained" format |
| Boring Space | UCem0RtgLQWokYeAaJLYfMdw | 43,600 | 70,969 (computed) | 70,969 | 88 | 2026-07 | new, SMALL; joined 2025-10; sleep-length docs; no upload since about 2026-07 |
| Deep Space News | UCewXKgR29p87NNf7i-vb-nA | 56,700 | 38,980 (computed) | 38,980 | 150 | 2026-12 | new, SMALL; joined 2026-07; 150 uploads in about 2 months, content-farm style: demand signal only, not a model |
| Actual Space | UCe1Mh6sCPbsIgsgso3QPOow | 59,300 | 137,754 (computed) | 137,754 | 76 | 2026-12 | new, SMALL; journey-style docs |
| WUFO | UCAwfCgYna9kN2XRx0-wObyQ | 48,600 | 77,638 (computed) | 77,638 | 80 | 2026-05 | new, SMALL; planets and exoplanets docs; no upload since mid-2026 |

How the new channels were found: `youtube_search` (type channel) for "space documentary", "planets explained" and "solar
system mysteries" (mostly tiny or astrology channels), and NexLev similar channels for The Space Race (83 channels, which
gave most of the small ones). Dropped: Voidlore (2 subscribers), Space Mysteries (56), news, kids, astrology and
non-English channels. Growing: Boring Space, JoshSullivanSpace and Supernova started in late 2025 and Deep Space News in
2026-07, each with millions of views already; Boring Space and WUFO have not uploaded since mid-2026.

## 3. Per-topic table (every topic with at least one 2x+ outlier; sorted by score, then best views)

Tests: T1 a video at 5x or more; T2 2x or more on a second channel; T3 a channel under 200K at 3x or more; T4 a 2x+ outlier
since 2026-06-18; T5 an open angle found in comments (mined for the top 5 only; n/m = not mined). "All videos / median x"
counts every video on the topic across the 15 channels and the median x: a low median on a big topic means many videos
on it flop, so the angle and packaging decide.

| Topic | Best x (channel) | Channels at 2x+ | Best views (channel) | Newest 2x+ | Small channel 3x+ (best) | T1 5x | T2 repeat | T3 small | T4 alive | T5 open angle | Score | All videos / median x | Fit (3D globe style) | Note |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| The Moon | 48.7x Deep Space News | 8 | 22,000,000 Kurzgesagt | 2026-11 | Deep Space News 48.7x | yes | yes | yes | yes | yes | 5/5 | 228 / 0.34x | high: LRO globe and maps, Apollo archive | mass tier; crowded (228 videos, median 0.34x): the angle decides |
| Pluto and Kuiper belt | 13.8x Astrum | 4 | 18,000,000 Astrum | 2026-09 | WUFO 6.7x | yes | yes | yes | yes | yes | 5/5 | 32 / 0.50x | high: New Horizons global map | T4 only via a Kuiper-belt video (2026-09); Pluto itself last hit about 2025-12 |
| Voyager and the edge of the solar system | 11.1x Deep Space News | 6 | 8,300,000 Astrum | 2026-11 | Deep Space News 11.1x | yes | yes | yes | yes | yes | 5/5 | 47 / 0.46x | medium: NASA 3D spacecraft model, heliosphere needs new 3D | mass tier |
| Jupiter | 14.1x The Space Race | 4 | 7,100,000 The Space Race | 2026-11 | Mystral 3.5x | yes | yes | yes | yes | yes | 5/5 | 47 / 0.49x | high: Juno and Cassini globe maps | T1 from Space Race (6.8x even on long-form basis) |
| Earth (climate, geology) | 24.7x Mystral | 7 | 37,000,000 Kurzgesagt | 2026-11 | Mystral 24.7x | yes | yes | yes | yes | n/m | 4/5 | 74 / 1.40x | high: Earth globe | off-niche (El Nino, polar vortex, faults): owner decides |
| Cosmology and physics concepts | 11.0x Space Matters | 9 | 28,000,000 Kurzgesagt | 2026-11 | Boring Space 6.7x | yes | yes | yes | yes | n/m | 4/5 | 201 / 0.51x | low: concept animation | off-style |
| Venus | 9.3x The Space Race | 3 | 22,000,000 Kurzgesagt | 2026-10 | none | yes | yes | no | yes | yes | 4/5 | 36 / 0.55x | high: Magellan radar globe, Venera archive | T1 only via Space Race NexLev basis (4.5x on long-form basis); small channel best 2.6x |
| Galaxies (Andromeda, Milky Way) | 18.1x Actual Space | 6 | 7,100,000 SEA | 2026-10 | Actual Space 18.1x | yes | yes | yes | yes | n/m | 4/5 | 73 / 0.38x | low: needs new galaxy 3D | journey format; overlaps cosmic scale |
| Scale and distances of the universe | 19.7x Boring Space | 5 | 6,900,000 SEA | 2026-11 | Boring Space 19.7x | yes | yes | yes | yes | n/m | 4/5 | 59 / 0.79x | medium: globes plus star fields; galaxy scale needs new 3D | strongest small-channel signal in the scan |
| SpaceX, rockets, stations | 10.1x The Space Race | 5 | 6,400,000 Primal Space | 2026-12 | Mystral 5.4x | yes | yes | yes | yes | n/m | 4/5 | 321 / 0.26x | low | news, off-style |
| Space telescopes (JWST, Euclid, Hubble) | 8.8x Deep Space News | 4 | 4,200,000 Astrum | 2026-12 | Deep Space News 8.8x | yes | yes | yes | yes | n/m | 4/5 | 102 / 0.33x | medium: public-domain images, 2D | news-driven |
| Exoplanets | 7.7x WUFO | 5 | 3,800,000 Astrum | 2026-10 | WUFO 7.7x | yes | yes | yes | yes | n/m | 4/5 | 24 / 0.48x | low-medium: no real surface maps | small-channel hits use claims we would not make |
| Nearest stars and interstellar travel | 6.4x Actual Space | 2 | 876,000 Actual Space | 2026-09 | Actual Space 6.4x | yes | yes | yes | yes | n/m | 4/5 | 14 / 0.70x | low: stars need new 3D | low ceiling (876K) |
| The Sun | 29.3x Insane Curiosity | 2 | 11,000,000 Astrum | 2026-06 | none | yes | yes | no | yes | n/m | 3/5 | 48 / 0.26x | high: SDO imagery on a globe | only 2 outlier videos; T4 at the cutoff (about 2026-06) |
| Interstellar objects | 12.7x The Space Race | 4 | 6,800,000 Astrum | 2026-01 | JoshSullivanSpace 5.6x | yes | yes | yes | no | n/m | 3/5 | 43 / 1.33x | medium: orbit diagrams, no surface | most consistent topic (median 1.33x) but no 2x+ since about 2026-01: cooling until a new visitor |
| Mars (human missions) | 10.3x The Space Race | 2 | 5,200,000 The Space Race | 2026-11 | none | yes | yes | no | yes | n/m | 3/5 | 26 / 0.49x | low: renders of future ships | Space Race SpaceX angle; off-style |
| Aliens and the Fermi paradox | 3.5x Kurzgesagt | 3 | 35,000,000 Kurzgesagt | 2026-11 | none | no | yes | no | yes | n/m | 2/5 | 38 / 0.56x | low: concept animation | Kurzgesagt-driven |
| Black holes | 3.9x Astrum | 6 | 33,000,000 Kurzgesagt | 2026-10 | none | no | yes | no | yes | n/m | 2/5 | 80 / 0.51x | low: needs new 3D | 33M ceiling but never 5x and no small channel at 3x |
| Saturn and rings | 7.2x Astrum | 3 | 9,300,000 Astrum | 2026-04 | none | yes | yes | no | no | n/m | 2/5 | 29 / 0.61x | high: globe plus rings | no 2x+ since about 2026-04 |
| Mars (planet and rovers) | 5.3x Astrum | 2 | 6,900,000 Astrum | 2025-12 | none | yes | yes | no | no | n/m | 2/5 | 114 / 0.48x | high: globe, rover archive | Astrum-only hits, none since about 2025-12 |
| Europa | 12.3x The Space Race | 1 | 6,200,000 The Space Race | 2026-10 | none | yes | no | no | yes | n/m | 2/5 | 13 / 0.45x | high: globe | one channel; Astrum posted a Europa video 2026-12-17 |
| Io | 10.9x The Space Race | 2 | 5,500,000 The Space Race | 2026-02 | none | yes | yes | no | no | n/m | 2/5 | 5 / 1.23x | high: globe with volcano map | two leaders, none since about 2026-02 |
| Uranus | 4.4x The Space Race | 2 | 4,800,000 Astrum | 2026-11 | none | no | yes | no | yes | n/m | 2/5 | 13 / 0.27x | high: globe | alive (Astrum 4.8M about 2026-11) but best 3.7x on long-form basis |
| Nuclear tests in space | 8.5x The Space Race | 2 | 4,300,000 The Space Race | 2024-12 | none | yes | yes | no | no | n/m | 2/5 | 3 / 2.46x | high: Earth globe, radiation belts, aurora | T1 only via Space Race NexLev basis (4.1x long-form); untouched since 2024 |
| Mercury | 4.2x Insane Curiosity | 2 | 4,000,000 Astrum | 2026-12 | none | no | yes | no | yes | n/m | 2/5 | 21 / 0.67x | high: globe (DC-02 build) | alive: BepiColombo video 4.2x on 2026-12-04 |
| Neptune and Triton | 5.1x The Space Race | 2 | 3,500,000 Astrum | 2026-03 | none | yes | yes | no | no | n/m | 2/5 | 18 / 0.73x | high: globe | T1 only via Space Race NexLev basis; Kurzgesagt Neptune 8.3M on 2026-12-04 |
| Asteroids, comets, impacts | 2.5x Space Matters | 2 | 3,100,000 Astrum | 2026-11 | none | no | yes | no | yes | n/m | 2/5 | 46 / 0.31x | medium |  |
| Titan | 3.6x WUFO | 2 | 1,600,000 The Space Race | 2025-12 | WUFO 3.6x | no | yes | yes | no | n/m | 2/5 | 18 / 0.57x | high: globe | low ceiling (1.6M) |
| Largest stars and neutron stars | 3.5x Kurzgesagt | 4 | 35,000,000 Kurzgesagt | 2026-02 | none | no | yes | no | no | n/m | 1/5 | 29 / 0.92x | low: needs new 3D | Kurzgesagt-driven |
| Planet Nine / new planet | 3.0x The Space Race | 1 | 1,500,000 The Space Race | 2026-11 | none | no | no | no | yes | n/m | 1/5 | 1 / 2.97x | medium-high: outer solar system orbits | one video, 3 weeks old |
| Ceres and asteroids belt | 2.2x Astrum | 1 | 2,900,000 Astrum | 2022-12 | none | no | no | no | no | n/m | 0/5 | 4 / 0.48x | high: globe | single old hit |

## 4. Evidence per topic (2x+ outliers: the biggest five, plus recent or small-channel ones)

Titles are quoted as evidence only. Never reuse their wording for our titles.

**The Moon** (29 outliers at 2x+)

| Title (evidence only, never reuse) | Views | x | Channel | Date |
|---|---|---|---|---|
| What Happens if the Moon Crashes into Earth? | 22,000,000 | 2.2x | Kurzgesagt | 2022-12 |
| What if We Nuke the Moon? | 20,000,000 | 2.0x | Kurzgesagt | 2020-12 |
| The Mysterious 30 Year Journey of Apollo 12 | 7,000,000 | 2.4x | Primal Space | 2023-12 |
| The Mystery at the Most Dangerous Place on the Moon | 4,400,000 | 3.4x | Astrum | 2025-12 |
| How NASA Will Build A City On The Moon | 4,100,000 | 8.1x | The Space Race | 2025-12 |
| What Apollo Astronauts Really Saw on the Moon - And It's Unbelievable | 1,900,000 | 48.7x | Deep Space News (small) | 2026-11 |
| Every Artemis Mission Explained | 683,000 | 19.2x | Supernova (small) | 2026-01 |
| Every Apollo Mission Explained | 545,000 | 15.3x | Supernova (small) | 2025-12 |
| What The Soviets Were Hiding On The Moon (They Buried The Footage) | 468,000 | 8.9x | Mystral (small) | 2026-05 |
| Why NASA Never Sent Astronauts Back to the Moon After 1972 | 291,000 | 7.5x | Deep Space News (small) | 2026-11 |

**Pluto and Kuiper belt** (8 outliers at 2x+)

| Title (evidence only, never reuse) | Views | x | Channel | Date |
|---|---|---|---|---|
| The Final Images We Will Ever See of Pluto and Arrokoth | 18,000,000 | 13.8x | Astrum | 2022-12 |
| What did NASA's New Horizons discover around Pluto? | 9,200,000 | 7.1x | Astrum | 2018-12 |
| What NASA Found on Pluto | 6,400,000 | 12.7x | The Space Race | 2025-12 |
| The Facts Nearly Everyone Gets Wrong About Pluto | 3,300,000 | 2.5x | Astrum | 2023-12 |
| We Finally Found Out Why Pluto's Moon Charon Is Broken | 2,600,000 | 2.0x | Astrum | 2025-12 |
| Pluto Is Not What You Think: The Truth Behind the Dwarf Planet! / Space Documentary | 520,000 | 6.7x | WUFO (small) | 2025-12 |
| Why Reaching Pluto or Proxima Centauri Is Still Impossible / Space Documentary | 332,000 | 4.3x | WUFO (small) | 2025-12 |
| A Tiny World Beyond Neptune Has An Atmosphere That Shouldn't Be Possible | 253,000 | 2.1x | Insane Curiosity | 2026-09 |

**Voyager and the edge of the solar system** (12 outliers at 2x+)

| Title (evidence only, never reuse) | Views | x | Channel | Date |
|---|---|---|---|---|
| What Voyager Detected at the Edge of the Solar System | 8,300,000 | 6.4x | Astrum | 2024-12 |
| What If We Turned On Voyager 1's Camera? | 7,100,000 | 2.5x | Primal Space | 2022-12 |
| How far can Voyager 1 go before we lose contact? | 6,700,000 | 2.3x | Primal Space | 2019-12 |
| What Voyager 1 Found Beyond the Edge of Our Solar System | 3,500,000 | 2.7x | Astrum | 2026-11 |
| Voyager 1 and 2 Detected Something Beyond the Edge of Our Solar System | 3,300,000 | 2.5x | Astrum | 2022-12 |
| NASA Just Received an Unexpected Transmission From Voyager 2 | 433,000 | 11.1x | Deep Space News (small) | 2026-10 |
| An Epic Journey To The Edge Of The Solar System / Space Documentary 2025 | 570,000 | 4.1x | Actual Space (small) | 2025-12 |
| Why Hasn't Voyager Frozen Yet After Half a Century? | 416,000 | 3.5x | Insane Curiosity | 2026-07 |

**Jupiter** (8 outliers at 2x+)

| Title (evidence only, never reuse) | Views | x | Channel | Date |
|---|---|---|---|---|
| Jupiter Is Not What You Think | 7,100,000 | 14.1x | The Space Race | 2025-12 |
| NASA's Stunning Discoveries on Jupiter's Largest Moons | 4,500,000 | 3.5x | Astrum | 2021-12 |
| What They Didn't Teach You in School About Jupiter / Our Solar System's Planets | 3,600,000 | 2.8x | Astrum | 2024-12 |
| NASA's Unexpected Discoveries on Jupiter / Juno | 3,000,000 | 2.3x | Astrum | 2017-12 |
| Jupiter isn't a planet | 2,800,000 | 5.5x | The Space Race | 2026-11 |
| What NASA Actually Found Inside the Great Red Spot | 185,000 | 3.5x | Mystral (small) | 2026-03 |

**Earth (climate, geology)** (32 outliers at 2x+)

| Title (evidence only, never reuse) | Views | x | Channel | Date |
|---|---|---|---|---|
| What If You Detonated a Nuclear Bomb In The Marianas Trench? (Science not Fantasy) | 37,000,000 | 3.7x | Kurzgesagt | 2018-12 |
| The Deadliest Being on Planet Earth - The Bacteriophage | 35,000,000 | 3.5x | Kurzgesagt | 2018-12 |
| The Day the Dinosaurs Died - Minute by Minute | 23,000,000 | 2.3x | Kurzgesagt | 2021-12 |
| What El Nino Will Do to Earth | 7,000,000 | 5.4x | Astrum | 2023-12 |
| Aftermath of the Biggest Volcano Eruption Ever Caught on Tape from Space - Tonga | 4,700,000 | 3.6x | Astrum | 2022-12 |
| What NASA Actually Found At The Bottom Of The Ocean | 1,300,000 | 24.7x | Mystral (small) | 2026-04 |
| The Two Earthquakes That Will Shatter America / 4K Documentary | 1,600,000 | 13.4x | Insane Curiosity | 2026-06 |
| Before Life, Before Oceans - The Birth of Planet Earth / Space Documentary | 759,000 | 9.8x | WUFO (small) | 2026-03 |
| The Worst Possible US Disaster Just Got EVEN WORSE?!? | 1,800,000 | 7.0x | Space Matters | 2026-10 |
| What Happens After El Nino Is Worse Than El Nino Itself | 753,000 | 6.3x | Insane Curiosity | 2026-10 |

**Cosmology and physics concepts** (22 outliers at 2x+)

| Title (evidence only, never reuse) | Views | x | Channel | Date |
|---|---|---|---|---|
| Three Ways to Destroy the Universe | 28,000,000 | 2.8x | Kurzgesagt | 2014-12 |
| String Theory Explained - What is The True Nature of Reality? | 26,000,000 | 2.6x | Kurzgesagt | 2018-12 |
| Time Does Not Exist. Let me explain with a graph. | 5,700,000 | 4.4x | Astrum | 2022-12 |
| The 9 Experiments That Will Change Your View of Light (And Blow Your Mind) | 4,700,000 | 3.6x | Astrum | 2024-12 |
| I shrink 10x every 21s until I'm an atom - The Micro Universe | 4,700,000 | 2.2x | Epic Spaceman | 2024-12 |
| Spacetime - Einstein's Idea We Still Dont Understand | 476,000 | 6.7x | Boring Space (small) | 2025-12 |
| Gravity: The Force We Completely Misunderstand! | 397,000 | 5.6x | Boring Space (small) | 2025-12 |
| Where Is Everything In The Universe Going? / Space Documentary 2025 | 740,000 | 5.4x | Actual Space (small) | 2025-12 |
| Who created God, if God created the universe? | 556,000 | 4.0x | Actual Space (small) | 2025-12 |
| The Most Beautiful Objects in the Universe / Space Documentary 2025 | 519,000 | 3.8x | Actual Space (small) | 2025-12 |

**Venus** (5 outliers at 2x+)

| Title (evidence only, never reuse) | Views | x | Channel | Date |
|---|---|---|---|---|
| How To Terraform Venus (Quickly) | 22,000,000 | 2.2x | Kurzgesagt | 2021-12 |
| What The Soviets Found On Venus | 4,700,000 | 9.3x | The Space Race | 2025-12 |
| The Soviet Obsession With Venus Revealed | 3,700,000 | 7.3x | The Space Race | 2024-12 |
| Real Sounds Of Venus Reveal That Something Is Seriously Strange About The Planet | 136,000 | 2.6x | Mystral (small) | 2026-10 |
| Why Every Spacecraft Sent To Venus Was Destroyed | 107,000 | 2.0x | Mystral (small) | 2026-07 |

**Galaxies (Andromeda, Milky Way)** (8 outliers at 2x+)

| Title (evidence only, never reuse) | Views | x | Channel | Date |
|---|---|---|---|---|
| Journey to the Andromeda Galaxy [4K] | 7,100,000 | 5.8x | SEA | 2022-12 |
| I poured all the galaxies in the Universe into a pool | 4,300,000 | 2.0x | Epic Spaceman | 2024-12 |
| An Epic Journey Around The Milky Way / Space Documentary 2024 | 2,500,000 | 18.1x | Actual Space (small) | 2024-12 |
| The Distance Between Galaxies Is Worse Than You Think | 726,000 | 6.1x | Insane Curiosity | 2026-10 |
| Journey to Andromeda - Stunning Discoveries From Our Neighbor Galaxy / Space Documentary | 375,000 | 4.8x | WUFO (small) | 2025-12 |
| The True Scale Of Andromeda | 267,000 | 3.8x | Boring Space (small) | 2025-12 |
| The Final Hour - When Andromeda Hits The Milky Way | 243,000 | 3.4x | Boring Space (small) | 2025-12 |
| The True Scale of Our Milky Way in the Universe | 233,000 | 3.3x | Boring Space (small) | 2025-12 |

**Scale and distances of the universe** (15 outliers at 2x+)

| Title (evidence only, never reuse) | Views | x | Channel | Date |
|---|---|---|---|---|
| The Cosmic Scale | 6,900,000 | 5.6x | SEA | 2021-12 |
| Beyond the Cosmic Horizon | 4,900,000 | 4.0x | SEA | 2019-12 |
| The Jaw-Dropping Scale of Voids and Supervoids | 4,200,000 | 3.4x | SEA | 2020-12 |
| A Light-Year Is So Huge Your Brain Can't Comprehend It | 3,600,000 | 14.1x | Space Matters | 2026-10 |
| The Great Attractor | 3,400,000 | 2.8x | SEA | 2021-12 |
| Light Years: The Distance That Breaks Our Brains! | 1,400,000 | 19.7x | Boring Space (small) | 2025-12 |
| The true Scale of the Universe - How Big is the Universe? / Space Documentary 2026 | 1,400,000 | 10.2x | Actual Space (small) | 2026-06 |
| The Speed of Light Is So Fast Your Brain Can't Comprehend It | 1,900,000 | 7.4x | Space Matters | 2026-11 |
| The True Scale of the Universe: How Small Is Earth Really? | 513,000 | 7.2x | Boring Space (small) | 2025-12 |
| The Largest Object We've Ever Found in the Universe! | 216,000 | 3.0x | Boring Space (small) | 2026-01 |

**SpaceX, rockets, stations** (25 outliers at 2x+)

| Title (evidence only, never reuse) | Views | x | Channel | Date |
|---|---|---|---|---|
| NASA's Most Off Limits Room | 6,400,000 | 2.2x | Primal Space | 2023-12 |
| How Starlink Actually Works | 5,100,000 | 10.1x | The Space Race | 2026-09 |
| What Life Inside The SpaceX Starship Will Be Like! | 3,800,000 | 7.5x | The Space Race | 2025-12 |
| The Real Reason The Boeing Starliner Failed | 3,300,000 | 6.5x | The Space Race | 2024-12 |
| What Life Inside The SpaceX Starship Will Be Like! | 3,100,000 | 6.1x | The Space Race | 2023-12 |
| This is The End of The International Space Station | 286,000 | 5.4x | Mystral (small) | 2026-11 |
| Jensen Huang Leaving Nvidia Might Actually Be a HUGE SpaceX Win | 366,000 | 4.8x | JoshSullivanSpace (small) | 2026-11 |
| Nobody Can Keep Up With SpaceX ANYMORE | 342,000 | 4.5x | JoshSullivanSpace (small) | 2026-10 |
| The Real Reason Starship Has 33 Engines | 2,200,000 | 4.4x | The Space Race | 2026-10 |
| SpaceX's Louisiana Move Is Texas's Worst NIGHTMARE | 298,000 | 3.9x | JoshSullivanSpace (small) | 2026-12 |

**Space telescopes (JWST, Euclid, Hubble)** (9 outliers at 2x+)

| Title (evidence only, never reuse) | Views | x | Channel | Date |
|---|---|---|---|---|
| Hubble's Images of Our Solar System Shocked Me / Hubble Space Images Episode 9 | 4,200,000 | 3.2x | Astrum | 2019-12 |
| The Telescope Images Scientists Have Been Waiting 12 Years For / Euclid | 2,800,000 | 2.2x | Astrum | 2025-12 |
| Why The Nancy Grace Roman Telescope Will Break Reality | 1,800,000 | 3.6x | The Space Race | 2026-09 |
| NASA Reveals First Images from The Nancy Grace Roman Space Telescope | 1,500,000 | 3.0x | The Space Race | 2026-12 |
| Everything Discovered By The James Webb Space Telescope (since launch) | 1,300,000 | 2.6x | The Space Race | 2025-12 |
| James Webb Just Found Something Strange - And the Universe Might Be Broken | 342,000 | 8.8x | Deep Space News (small) | 2026-10 |
| JUST IN: Euclid Telescope Just Captured These UNEXPLAINED Images! | 143,000 | 3.7x | Deep Space News (small) | 2026-11 |
| James Webb Just Found Something That Appears Older Than the Universe | 121,000 | 3.1x | Deep Space News (small) | 2026-10 |

**Exoplanets** (8 outliers at 2x+)

| Title (evidence only, never reuse) | Views | x | Channel | Date |
|---|---|---|---|---|
| The Most Bizarre Exoplanets We've Ever Found | 3,800,000 | 2.9x | Astrum | 2026-02 |
| The Best Earth-like Exoplanet Has 4 Major Problems | 2,700,000 | 2.1x | Astrum | 2023-12 |
| Earth 2.0 EXISTS And It's NOT What You Think / Mind-Blowing Discovery | 1,200,000 | 4.7x | Space Matters | 2024-12 |
| SHOCKING! James Webb Found a Planet Better Than Earth With 99.7% Chance of Life! | 597,000 | 7.7x | WUFO (small) | 2025-12 |
| The Most Unusual Planets in the Universe / Space Documentary 2024 | 308,000 | 2.2x | Actual Space (small) | 2024-12 |
| James Webb Telescope Finally Captured a Real Image of Another World - And It's Stunning | 236,000 | 6.1x | Deep Space News (small) | 2026-10 |

**Nearest stars and interstellar travel** (2 outliers at 2x+)

| Title (evidence only, never reuse) | Views | x | Channel | Date |
|---|---|---|---|---|
| An Epic Journey To Our Closest Stars / Space Documentary 2025 | 876,000 | 6.4x | Actual Space (small) | 2025-12 |
| Why Reaching the Nearest Star Has a Problem Nobody Talks About | 316,000 | 2.6x | Insane Curiosity | 2026-09 |

**The Sun** (2 outliers at 2x+)

| Title (evidence only, never reuse) | Views | x | Channel | Date |
|---|---|---|---|---|
| The Deepest We Have Ever Seen Into the Sun / SDO 4K | 11,000,000 | 8.5x | Astrum | 2023-12 |
| What's Directly Above And Below The Sun? | 3,500,000 | 29.3x | Insane Curiosity | 2026-06 |

**Interstellar objects** (12 outliers at 2x+)

| Title (evidence only, never reuse) | Views | x | Channel | Date |
|---|---|---|---|---|
| Everything We Know About 'Oumuamua | 6,800,000 | 5.2x | Astrum | 2025-12 |
| The Object That Will Change Your View of Space Forever | 6,400,000 | 12.7x | The Space Race | 2025-12 |
| What Is Actually Happening With 3I Atlas | 4,300,000 | 8.5x | The Space Race | 2025-12 |
| What The News Should Have Told You About 3I Atlas | 3,200,000 | 6.3x | The Space Race | 2025-12 |
| Everything We Know About 3I/ATLAS, the New 'Oumuamua | 3,100,000 | 2.4x | Astrum | 2025-12 |
| 3I/ATLAS's Tails Are Extraordinary | 423,000 | 5.6x | JoshSullivanSpace (small) | 2025-12 |
| 3I/ATLAS ACTUAL Size Revealed | 328,000 | 4.3x | JoshSullivanSpace (small) | 2026-01 |
| Why Did 3I/ATLAS Not Fragment Near The Sun? | 238,000 | 3.1x | JoshSullivanSpace (small) | 2025-12 |

**Mars (human missions)** (3 outliers at 2x+)

| Title (evidence only, never reuse) | Views | x | Channel | Date |
|---|---|---|---|---|
| How SpaceX Will Build a City on Mars | 5,200,000 | 10.3x | The Space Race | 2026-01 |
| How SpaceX Will Land On Mars | 2,400,000 | 4.8x | The Space Race | 2024-12 |
| Why NASA Still Can't Bring Astronauts Back From Mars | 133,000 | 2.5x | Mystral (small) | 2026-11 |

**Aliens and the Fermi paradox** (6 outliers at 2x+)

| Title (evidence only, never reuse) | Views | x | Channel | Date |
|---|---|---|---|---|
| The Fermi Paradox - Where Are All The Aliens? (1/2) | 35,000,000 | 3.5x | Kurzgesagt | 2015-12 |
| Why Alien Life Would be our Doom - The Great Filter | 28,000,000 | 2.8x | Kurzgesagt | 2018-12 |
| How to Build a Dyson Sphere - The Ultimate Megastructure | 24,000,000 | 2.4x | Kurzgesagt | 2019-12 |
| What Do Alien Civilizations Look Like? The Kardashev Scale | 21,000,000 | 2.1x | Kurzgesagt | 2020-12 |
| What Will Humanity Do If We Ever Discover Aliens? | 3,300,000 | 2.5x | Astrum | 2024-12 |
| The Universe Might Be Full of Dead Civilizations | 250,000 | 2.1x | Insane Curiosity | 2026-11 |

**Black holes** (10 outliers at 2x+)

| Title (evidence only, never reuse) | Views | x | Channel | Date |
|---|---|---|---|---|
| The Largest Black Hole in the Universe - Size Comparison | 33,000,000 | 3.3x | Kurzgesagt | 2021-12 |
| Why Black Holes Could Delete The Universe - The Information Paradox | 32,000,000 | 3.2x | Kurzgesagt | 2017-12 |
| Black Holes Explained - From Birth to Death | 30,000,000 | 3.0x | Kurzgesagt | 2015-12 |
| The Black Hole Bomb and Black Hole Civilizations | 29,000,000 | 2.9x | Kurzgesagt | 2018-12 |
| Wormholes Explained - Breaking Spacetime | 25,000,000 | 2.5x | Kurzgesagt | 2018-12 |
| What TON 618 Would Look Like at Different Distances | 383,000 | 3.2x | Insane Curiosity | 2026-10 |

**Saturn and rings** (4 outliers at 2x+)

| Title (evidence only, never reuse) | Views | x | Channel | Date |
|---|---|---|---|---|
| NASA Cassini's Final Images of Saturn Stunned Me | 9,300,000 | 7.2x | Astrum | 2020-12 |
| Cassini's Final Discoveries | 3,500,000 | 2.7x | Astrum | 2017-12 |
| Saturn Is The Scariest Planet In Our Solar System | 3,000,000 | 5.9x | The Space Race | 2026-03 |
| What NASA Actually Found Inside Saturn's Storm | 111,000 | 2.1x | Mystral (small) | 2026-04 |

**Mars (planet and rovers)** (10 outliers at 2x+)

| Title (evidence only, never reuse) | Views | x | Channel | Date |
|---|---|---|---|---|
| The Tragic Final Images of NASA's Opportunity Rover / Opportunity Episode 7 | 6,900,000 | 5.3x | Astrum | 2020-12 |
| Why These Rocks on Mars Shocked Perseverance Scientists the Most / 1st Year Supercut | 5,000,000 | 3.8x | Astrum | 2023-12 |
| How Opportunity Shocked NASA Scientists / Supercut | 5,000,000 | 3.8x | Astrum | 2021-12 |
| The Highest Resolution Images Ever Taken of Mars' Victoria Crater / Opportunity Episode 3 | 4,200,000 | 3.2x | Astrum | 2019-12 |
| What Did India's Mars Orbiter Mission See On Mars? / MOM Mangalyaan ISRO | 3,000,000 | 2.3x | Astrum | 2019-12 |

**Europa** (1 outliers at 2x+)

| Title (evidence only, never reuse) | Views | x | Channel | Date |
|---|---|---|---|---|
| Something Weird Is Happening On Europa | 6,200,000 | 12.3x | The Space Race | 2026-10 |

**Io** (2 outliers at 2x+)

| Title (evidence only, never reuse) | Views | x | Channel | Date |
|---|---|---|---|---|
| What NASA Found on Io | 5,500,000 | 10.9x | The Space Race | 2026-02 |
| Truly Stunning Io Images and Groundbreaking Jupiter Science from NASA's Juno Probe / Year 8 Update | 3,900,000 | 3.0x | Astrum | 2025-12 |

**Uranus** (2 outliers at 2x+)

| Title (evidence only, never reuse) | Views | x | Channel | Date |
|---|---|---|---|---|
| Uranus: The Weirdest Planet in the Solar System | 4,800,000 | 3.7x | Astrum | 2026-11 |
| We Need to Talk About Uranus | 2,200,000 | 4.4x | The Space Race | 2026-07 |

**Nuclear tests in space** (2 outliers at 2x+)

| Title (evidence only, never reuse) | Views | x | Channel | Date |
|---|---|---|---|---|
| What Happened When The USA Nuked Space (declassified) | 4,300,000 | 8.5x | The Space Race | 2024-12 |
| The Big Problem That Happened After We Nuked Space | 3,200,000 | 2.5x | Astrum | 2024-12 |

**Mercury** (4 outliers at 2x+)

| Title (evidence only, never reuse) | Views | x | Channel | Date |
|---|---|---|---|---|
| What They Didn't Teach You at School about Planet Mercury / NASA's MESSENGER Discoveries | 4,000,000 | 3.1x | Astrum | 2023-12 |
| Why Is the Closest Planet to the Sun So Cold? | 3,000,000 | 2.3x | Astrum | 2026-09 |
| Why is the Closest Planet Also the Most Difficult to Visit? / NASA's MESSENGER Mercury Probe | 2,600,000 | 2.0x | Astrum | 2021-12 |
| BepiColombo Just Reached Mercury and Found the Impossible | 501,000 | 4.2x | Insane Curiosity | 2026-12 |

**Neptune and Triton** (3 outliers at 2x+)

| Title (evidence only, never reuse) | Views | x | Channel | Date |
|---|---|---|---|---|
| James Webb's New Images of Neptune Have Left Scientists Confused | 3,500,000 | 2.7x | Astrum | 2025-12 |
| Our Solar System's Planets: Neptune | 2,800,000 | 2.2x | Astrum | 2016-12 |
| What NASA Found on Neptune | 2,600,000 | 5.1x | The Space Race | 2026-03 |

**Asteroids, comets, impacts** (6 outliers at 2x+)

| Title (evidence only, never reuse) | Views | x | Channel | Date |
|---|---|---|---|---|
| The Image NASA Didn't Want to Receive from the Deep Impact Probe / Supercut | 3,100,000 | 2.4x | Astrum | 2023-12 |
| Aftermath of the Biggest Explosion Ever Caught on Camera / Shoemaker-Levy 9 | 3,100,000 | 2.4x | Astrum | 2022-12 |
| These Images Will Change Your View of Comets Forever (And They Blew Our Minds!) | 2,600,000 | 2.0x | Astrum | 2024-12 |
| Aftermath of the Asteroid Impact that Killed the Dinosaurs | 2,600,000 | 2.0x | Astrum | 2024-12 |
| What Happens If the Apophis Asteroid Hits Our Planet? | 646,000 | 2.5x | Space Matters | 2026-11 |

**Titan** (2 outliers at 2x+)

| Title (evidence only, never reuse) | Views | x | Channel | Date |
|---|---|---|---|---|
| What NASA Found on Titan | 1,600,000 | 3.2x | The Space Race | 2025-12 |
| Scientists Believe There's Life on Titan and It's Weirder Than You Think! | 279,000 | 3.6x | WUFO (small) | 2025-12 |

**Largest stars and neutron stars** (9 outliers at 2x+)

| Title (evidence only, never reuse) | Views | x | Channel | Date |
|---|---|---|---|---|
| The Largest Star in the Universe - Size Comparison | 35,000,000 | 3.5x | Kurzgesagt | 2020-12 |
| The Most Dangerous Stuff in the Universe - Strange Stars Explained | 24,000,000 | 2.4x | Kurzgesagt | 2019-12 |
| Neutron Stars - The Most Extreme Things that are not Black Holes | 23,000,000 | 2.3x | Kurzgesagt | 2019-12 |
| The Largest Star (Stephenson 2-18) | 4,200,000 | 3.4x | SEA | 2021-12 |
| Is This the Largest Star In the Universe? | 3,100,000 | 2.4x | Astrum | 2026-02 |

**Planet Nine / new planet** (1 outliers at 2x+)

| Title (evidence only, never reuse) | Views | x | Channel | Date |
|---|---|---|---|---|
| There is a New Planet in our Solar System | 1,500,000 | 3.0x | The Space Race | 2026-11 |

**Ceres and asteroids belt** (1 outliers at 2x+)

| Title (evidence only, never reuse) | Views | x | Channel | Date |
|---|---|---|---|---|
| What NASA's Dawn Saw on Ceres and Vesta Stunned Me / Supercut | 2,900,000 | 2.2x | Astrum | 2022-12 |


## 5. Open angles from comments (source 3, top 5 topics)

Paraphrased; like and reply counts show how much a question pulls.

**The Moon** (Astrum, most dangerous place on the Moon, 4.4M; Space Race, what China found, 3.8M)
- The biggest thread on the Space Race video asks why nobody has gone back to the Moon since the 1970s (391 likes, 188
  replies, more replies than any other top comment). Neither video answers it. The same question as a full video hit 7.5x
  on Deep Space News (2026-11), so the demand is measured, not guessed.
- On the Astrum video, viewers ask why a 1976 Soviet sample that showed water was waved off as contamination, and how many
  years that cost; an engineer from LCROSS corrects details and notes a mission the video skipped (LADEE).
- Viewers stress how little we know below the surface, and thank the narrator for saying "we think" instead of stating
  guesses as fact.
- Our angle: why nobody went back for 50 years, or the far side that nobody can explain (keeps the DC-02 "nobody knows
  why" series frame). Both are open.

**Jupiter** (Space Race, Jupiter is not what you think, 7.1M; Astrum, what school did not teach about Jupiter, 3.6M)
- Two separate top comments state as fact that Jupiter shields Earth from comets (3.4K likes, 125 replies; 195 likes).
  Neither video tests that belief, and the science is disputed: a myth-break nobody has made.
- An engineer who worked on ESA's JUICE probe asks what it will find when it arrives (8.7K likes, 346 replies).
- A citizen-science volunteer notes that how Jupiter's gases circulate is still mostly unknown; another viewer asks for the
  story of every Jupiter probe and what each learned.
- Our angle: does Jupiter really protect us (myth-break), told through the probes' data.

**Voyager and the edge of the solar system** (Astrum, what Voyager detected at the edge, 8.3M; Primal Space, Voyager's camera, 7.1M)
- The top comment marvels that 1970s electronics still work after 47 years (6.8K likes, 367 replies); another top comment
  corrects the myth that Voyager was advanced, its parts were about 10 years old at launch (6.6K likes).
- Viewers ask what two new Voyagers built with today's technology would find (804 likes, 55 replies). Neither video covers
  the probe concepts that would answer it.
- Relatives of people who built the power sources describe the health cost to the builders (2.5K likes): a human story
  that needs careful checking before use.
- Our angle: how an old machine outlived the people who built it, and what its successor would see.

**Pluto and the Kuiper belt** (Astrum, final images of Pluto and Arrokoth, 18M; Space Race, what NASA found on Pluto, 6.4M)
- Viewers grieve the line that these are the last Pluto pictures of our lifetime (1.2K likes) and ask, in effect, whether
  anyone will go back. Neither video covers return-mission ideas.
- Several top comments (4K, 3.5K and 2.3K likes) say their school books showed Pluto as a blue icy ball and ask how we got
  it so wrong.
- The planet-status fight is still alive (3.5K likes, 145 replies), including why dwarf planets are not simply a kind of
  planet.
- Our angle: the Pluto every textbook got wrong (myth-break), ending on whether we will ever return.

**Venus** (Space Race, what the Soviets found on Venus, 4.7M; Kurzgesagt, terraforming Venus, 22M)
- The top non-sponsor comment complains that the only sound ever recorded on Venus was talked over (3.3K likes). Mystral's
  video built on the real Venus sounds hit 2.6x in 2026-10: the demand is real.
- Corrections point to a missed mission, the Vega balloons that floated in Venus's air for about two days, arguably the
  first flight on another planet.
- Viewers note that only the Soviets ever landed there (1.2K likes, 126 replies) and ask why nobody has returned since 1985.
- On Kurzgesagt, a top thread turns to Earth heading the same way (2.7K likes): how Venus became Venus.
- Our angle: the Soviets are still the only ones who landed, and the planet that went from Earth's twin to the worst place
  in the solar system.

**Production signal across topics.** Several top comments on Space Race (Pluto: 1.5K and 1K likes; Moon: 250 likes) thank
the channel for a human narrator instead of an AI voice. Viewers notice the voice and say so.

## 6. Ranked top 10 (7 proven big, 3 bets)

Order: score on the five tests (a thin pass counts half), then ceiling (biggest views), then fit with our 3D globe engine. Timing (step 8 of the
method: not within about 30 days of a leader's video on the same object) decides the production order, not the rank.

| # | Topic | Type | Tests | Evidence in one line | Open angle (ours, working words only) | Fit | Timing |
|---|---|---|---|---|---|---|---|
| 1 | The Moon | proven big | 5/5 | 8 channels at 2x+; Kurzgesagt 22M (2.2x), Astrum 4.4M (3.4x), Deep Space News 1.9M at 48.7x (small, 2026-11) | why nobody went back for 50 years; or the lopsided far side nobody can explain | high | Space Race Moon video about 2026-11-18: check the exact date, then go |
| 2 | Voyager and the edge of the solar system | proven big | 5/5 | Astrum 8.3M (6.4x) and 3.5M (2026-11-20); Primal Space 7.1M; Deep Space News 11.1x (small, 2026-10) | the old machine that outlived its makers; what a new one would see | medium | after 2026-12-20 (Astrum 2026-11-20) |
| 3 | Jupiter | proven big | 5/5 | Space Race 7.1M (14.1x) and 2.8M (5.5x, about 2026-11); Mystral 3.5x (small) | does Jupiter really shield Earth (myth-break) | high | Space Race about 2026-11-18: check the exact date |
| 4 | Pluto and the Kuiper belt | proven big | 5/5, T4 thin (only a Kuiper-belt video since 2026-06) | Astrum 18M (13.8x) and 9.2M (7.1x); Space Race 6.4M (12.7x); WUFO 6.7x (small) | the Pluto every textbook got wrong; will we ever go back | high | open now: leaders' last Pluto video about 2026-07, under 1x |
| 5 | Venus | proven big | 4/5 | Kurzgesagt 22M (2.2x); Space Race 4.7M (9.3x NexLev basis, 4.5x long-form); Mystral 2.6x (2026-10) | only the Soviets ever landed: why nobody went back; from twin to hell | high | after 2026-12-27 (Astrum Venus 2026-11-27) |
| 6 | Cosmic scale (light-years, size of the universe) | proven big | 4 of 4 measured; T5 not mined | Space Matters 3.6M (14.1x, 2026-10) and 1.9M (7.4x, 2026-11); Boring Space 19.7x and Actual Space 10.2x (both small); SEA 6.9M | mine comments first | medium: globes plus star fields; galaxy scale needs new 3D | open (leaders' last about 2026-05) |
| 7 | Io and Europa (Jupiter's big moons) | proven big (family) | 3 of 4 measured as a family | Space Race Europa 6.2M (12.3x, 2026-10) and Io 5.5M (10.9x); Astrum Io 3.9M (3.0x) and Galilean moons 4.5M (3.5x) | chains after Jupiter (#3) in the sidebar; mine comments first | high | Io first; Europa after 2027-01-17 (Astrum Europa 2026-12-17) |
| 8 | Nuclear tests in space | bet | 2 of 4 measured | Space Race 4.3M (8.5x NexLev basis, 4.1x long-form) and Astrum 3.2M (2.5x), both about 2024; nobody since | the day a bomb lit up the sky, shown on an Earth globe with the radiation belts | high | open |
| 9 | Planet Nine or a new planet in our solar system | bet | 1 of 4 measured | Space Race 1.5M (3.0x) on 2026-11-27: fresh demand on a new-discovery frame | verify the underlying discovery before any script | medium-high | after 2026-12-27 |
| 10 | The Sun | bet (new frame) | 3 of 4 measured | Insane Curiosity 3.5M (29.3x, about 2026-06); Astrum 11M (8.5x, SDO) | a new frame on a familiar object | high | open (leaders' last Sun video about 2026-08, under 1x) |

Suggested production order after DC-02 (Mercury), given timing: Pluto (open now), the Moon and Jupiter once their exact
Space Race dates are 30 days old, Voyager after 2026-12-20, Venus after 2026-12-27; bets 8 and 10 any time as the 30%.

## 7. What this changes in the v7 queue (for the owner; TOPIC_QUEUE.md not edited)

- Confirmed: the Moon (DC-03), Voyager (DC-04) and Venus (DC-05) pass 4 or 5 tests.
- Missing from the v7 queue but passing: Jupiter (5/5) and Pluto (5/5 with a thin T4, and the only big topic with open timing today).
- Downgrade interstellar visitors (v7 DC-06): it is the most reliable topic in the scan (median 1.33x over 43 videos, 4
  channels including a small one at 5.6x), but no 2x+ outlier since about 2026-01 and recent videos run 0.1x to 1.5x.
  Keep it on a trigger: the next interstellar object found.
- Downgrade Saturn (DC-07, 2 of 4: no small channel at 3x, nothing since about 2026-04), Uranus (DC-08, 2 of 4, although
  Astrum's 4.8M Uranus video is only about a month old) and Titan (DC-10, 2 of 4, 1.6M ceiling).
- Replace the largest stars and black holes experiment (DC-09): huge views (33M to 35M on Kurzgesagt) but never 5x and no
  small channel at 3x in this set, and it needs new 3D. Cosmic scale has the strongest small-channel evidence of the scan.
- Mercury (DC-02) is alive: Insane Curiosity's BepiColombo video hit 4.2x on 2026-12-04, Astrum's 3.0M Mercury video is
  from about 2026-09.
- Off-niche, for the owner only: Earth from space topics (El Nino, polar vortex, the ocean floor, faults) were 2x+ outliers
  on 7 of the 15 channels, including Astrum 7.0M and Mystral 24.7x. Our Earth globe could show them. Not ranked here.

## 8. NexLev calls and failures

- 29 NexLev calls, 25 answered, 4 refused: `youtube_search` 3, `youtube_channel_about` 9 (6 candidates, 3 leaders for
  subscriber counts), `get_similar_channels` 1 plus 1 status poll, `youtube_channel_outliers` 5 (1 answered, 4 refused by
  the free plan's 5 per 24 hours limit), `youtube_video_comments` 10.
- `video_lab_idea_engine` was not used. Nothing was bought, no plan was changed, no video was downloaded.
- Fallback for the refused outlier calls: yt-dlp metadata lists (section 1).
