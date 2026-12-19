# DC-02 Story spine: Mercury's interior (v6, 2026-12-16)

## v8 whole rebuild (2026-12-18, owner: no patching, new footage where needed, gates enforced). Read this first.

Why: v7 (the gated 5:26 cut) fell under every market winner's length (8.1 to 31 min, median 15) and was being assembled from
v6 pieces. The owner asked for a whole new build, upgraded ElevenLabs, and `scripts/episode_gates.py` now blocks voice,
render and upload until every gate in `GATES.json` passes. Target 10 to 12 minutes (about 1,750 to 2,100 words at 175 wpm),
every chapter serving the one question (why is Mercury mostly metal, and how do we know), never padding.

| # | Chapter | Source | Words (about) |
|---|---|---|---|
| 0 | Hook (the v7 hook, fixed by the sound gate: no repeat after it, first word by about 0.5 s, delivery cues on "And nobody knows why", Song of Mirrors started so its groove drops on that line) | v7 hook, findings 6, 9, 11 | 85 |
| 1 | The reveal (85% core, 400 km shell, LA to Vegas, Earth's core halfway, cannonball), then the crash stories and "So which is it?" | v6 script, findings 6, 9, 11 | 180 |
| 2 | How we know: MESSENGER's gravity tugs; the strange spin (a day longer than its year, the Sun rising twice); the wobble seen by radar from Earth that proved the core is liquid | v6 + new findings 12, 13 | 290 |
| 3 | Layers and the magnetic field (solid heart, molten metal, a weak, lopsided, old field), then the diamond tease | v6, findings 5, 7 | 230 |
| 4 | A shrinking planet: the cooling core, cliffs up to a mile high, still contracting | v6 + new finding 17 if sourced, finding 4 | 140 |
| 5 | Diamonds at the core's edge (graphite crust, the 2024 study, ocean-deep layer, safe 400 km down, heat and the field) | v6, finding 8 | 230 |
| 6 | The origin trial: giant impact; born farther out; hit-and-run explained; the twist (hollows, potassium against thorium: it kept what should have boiled off); magnetic sorting | v6 + new finding 14, findings 3, 9 | 330 |
| 7 | Why it matters beyond Mercury: iron-rich "super-Mercuries" around other stars, and Earth's own core | new finding 16, finding 9 | 100 |
| 8 | BepiColombo: what its two orbiters will measure from April 2027, what each answer would mean, then the dry closer | new finding 15, finding 10 | 170 |

Total about 1,755 words: about 10 minutes at 175 wpm before pauses, 10.5 to 11 with them. The gate checker blocks voice
under 8 minutes and Part A blocks anything outside the market range.


## v7 hook rewrite (2026-12-18): Gate 0 card and three new hooks. Read this first.

Why: the 2026-12-16 hook was chosen against Space Race alone, and the market check after v4 scored our hook 2 against a
4.3 reference average. The owner asked for the hook to be compared against the whole market at every stage.

### Gate 0: Competitor Rhythm Card, openings only (10 winners, 5 channels)

Sources (first 60 s of each; files in `Videos/spacerace_study/hook_gate_dc02/check/refs/`, outside git): Space Race
Jupiter 7.1M (14x), Pluto 6.4M (12.7x), Europa 6.2M (12.3x), Venus 4.7M (9.3x); Astrum Mercury 3.0M (2.3x), Charon 2.6M
(2.0x); Primal Space Voyager camera 7.1M (2.5x), Apollo 12 7.0M (2.4x); Kurzgesagt Venus 22M (2.2x), Moon crash 22M (2.2x).

| Move | Winners that do it | Ours (2026-12-16 hook) |
|---|---|---|
| The subject is named in line 1, with the video's promise or a shown object ("this is...") | 7 of 10 in line 1, all 10 by about 0:20 | Mercury not named until about 0:08; line 1 is about ice |
| One central contradiction, said by about 0:20 | 9 of 10 (liquid-metal giant, similar-yet-opposite twin, a moon with a "ghost", cameras switched off) | "mostly metal" at about 0:20 |
| A reason it matters now (a mission arriving, a new find) | 2 of 10 (Europa; Astrum's Mercury uses the same arrival we do) | yes, two spacecraft |
| Stakes for us (life, Earth, survival, our own picture) | 5 of 10 | none |
| A question put to the viewer by about 0:30 | 6 of 10 | none until the ice question at about 0:35 |
| A light joke inside the hook | 3 of 10 | none |
| After the hook, the body stays on the promised subject (often its first photo or discovery) | none of the 10 detours to a side topic in its first minute | detours to the ice for about 50 s |

Measured (scripts/measure_script_patterns.py, 32 transcripts): share of the title said by 0:15, market median 0.40,
ours 0.20; stakes words in the first minute, median 4.5, ours 2. Note: the ice is Astrum's own Mercury angle ("so cold"),
so opening on it sells a different video than our title and thumbnail.

### Three new hooks (facts: findings 6, 8, 9, 10, 11)

Hook A (the promise first): "Mercury looks like a ball of rock. It's not. It's mostly metal. A ball of iron that reaches
about eighty-five percent of the way to the surface, and on its own, it's bigger than our entire Moon. No other planet in
our solar system is built like this, and nobody knows why. Right now, two spacecraft are circling Mercury to find out. And
the answer could change how we think every rocky planet got its metal, including ours. Oh, and down where the rock meets
the metal, there might be a layer of diamond." (94 words; title share by 0:15 0.40, stakes words 4)

Hook B (the question first): "Mercury is too heavy. For a planet its size, it weighs far more than rock should. So what's
inside? When spacecraft finally measured it, the answer was strange. Mercury is barely a rocky planet at all. It's a giant
iron core, bigger than our Moon, wrapped in a thin skin of rock. Nobody knows how a planet ends up built like this. Did
something blast its rock away? Did the young Sun pull the iron in? Two spacecraft just slipped into orbit to find out. And
if one model is right, there's a layer of diamond down there, kilometres thick." (100 words; 0.20, 2)

Hook C (show the comparison): "This is the inside of Earth. Our metal core reaches a little past halfway to the surface.
And this is the inside of Mercury. Its core reaches about eighty-five percent of the way out. Mercury is barely a rocky
planet at all. It's a ball of iron bigger than our Moon, wearing a thin shell of rock, and nobody knows why it's built like
this. Right now, two spacecraft are in orbit around it to find out, and the answer could change how we think every rocky
planet got its metal, ours included. Oh, and there might be diamonds down there." (101 words; 0.20, 5; needs an Earth
cut-open shot, new)

Fact notes: "every rocky planet got its metal, including ours" rests on the magnetic-sorting idea (finding 9: metal content
drops with distance from the Sun across the rocky planets) and is said with "could". "Bigger than our entire Moon" compares
radius with radius (finding 11). Diamond is a model (finding 8), said with "might" or "if one model is right".

Gate 1 status: two fresh checkers (blind) are judging the four hooks (these three and the 2026-12-16 one) against the
10 openings; act only on what both name, then the owner hears the chosen hook. Results go below this line.

**Gate 1, round 1 (2026-12-18), two fresh checkers, blind, text against the 10 openings** (verdicts in
`Videos/spacerace_study/hook_gate_dc02/verdict_1.txt` and `verdict_2.txt`). Totals out of 30 (reference median 24.5 / 24):

| Hook | Checker 1 | Checker 2 | Rank (both) |
|---|---|---|---|
| A (promise first) | 24 | 22 | 1 |
| B (question first) | 23 | 22 | 2 |
| C (Earth side by side) | 22 | 20 | 3 |
| 2026-12-16 hook (ice first) | 18 | 15 | 4 |

Named by both (acted on): end on a hinge into the first proof instead of the "Oh, and" diamond postscript (pull 2 or 3
against a median of 4); make the Earth link concrete (compare the cores) instead of "how rocky planets got their metal";
give the viewer the rival explanations, worded correctly (not "the young Sun pulled the iron in"); split the 25-word
sentence; and the body after the hook stays on the inside: the ice detour goes (none of the 10 winners leaves its
promised subject in the first minute). Both flagged "two spacecraft are in orbit" as unverified only because their
folder lacked the source: it is verified (finding 10, ESA 10 Dec 2026: orbit 21 Nov, separation 9 Dec).

Named by one only (noted, not acted on): name the thin rocky shell in words (the cut-open shot shows it); move the diamond
tease into the body (the body already has the tease shot T1 and the diamond chapter).

**Hook A, round 2 (106 words, longest sentence 16):** "Mercury looks like a ball of rock. It's not. It's mostly metal.
Its iron core reaches about eighty-five percent of the way to the surface. That core, on its own, is bigger than our
entire Moon. Earth's core only makes it a little past halfway. No other planet in our solar system is built like this,
and nobody knows why. Was its rock blasted away? Or was it born this way? Two spacecraft from Europe and Japan just
arrived to find out. And the answer could explain why each rocky planet got the metal it did, ours included. So how do
we know any of this?" [6, 9, 10, 11]

Measured: title said by 0:15 0.40 (median 0.40), stakes words 6 (median 4.5). After it, the body goes straight to "Mercury
is small..." (the weighing). The ice section (about 55 s, shots I1 to I5) leaves the opening; proposed new place: right
after the hollows (about 5:10 in v5, before the dark-surface chapter, shot D0), as a mid-video surprise (more things that
should not survive this close to the Sun), which needs two new linking lines. Round 2: two new checkers, verdicts `verdict2_1.txt`, `verdict2_2.txt`.

**Gate 1, round 2 (two new checkers, hook A round 2 alone against the 10 openings): fail on both.** Checker 1: promise 5
(median 4.5), one question 3 (4), stakes 3 (4), surprise 4 (3), pull 2 (4), ear 4 (5). Checker 2: 5 (5), 4 (4), 3 (4),
4 (3), 2 (4), 4 (5). Named by both (acted on in round 3): the closing "So how do we know any of this?" kills the pull and
its "this" is unclear; the stake "why each rocky planet got the metal it did" is abstract, so tie it to the two rival
ideas, each made physical; "two spacecraft just arrived" blurs one joint mission (word it as one mission); and the body
repeats the hook's numbers (85%, the Moon, Earth halfway): either keep the hook brief or cut the body's copy. We kept the
hook brief, so the finished body and its shot timing stay as they are.

**Hook A, round 3 (107 words, longest sentence 15):** "Mercury looks like a ball of rock, but it's mostly metal. Under a
thin shell of rock, most of the planet is one giant iron core. No other planet in our solar system is built like this,
and nobody knows why. Maybe something huge smashed into it and blasted most of its rock away. Or maybe the young Sun's
magnetism dragged iron inward as the planets formed. If so, the same process shaped the iron core of the planet you're
sitting on. A European and Japanese mission just reached Mercury to find out which is true. The first clue? For its size,
Mercury is far too heavy." [6, 9, 10] Measured: title said by 0:15 1.00 (median 0.40), "you" words 2 (median 0.5),
stakes words 3 (median 4.5, range 0 to 11). Fact notes: "most of the planet" holds by volume (derived: 85% of the radius
cubed is about 61% of the volume); "If so" keeps the Earth link inside the magnetic-sorting idea (finding 9).
Round 3 (the last before the owner decides): `verdict3_1.txt`, `verdict3_2.txt`.

**Gate 1, round 3: fail on both** (promise 5 and one question 4 pass; stakes 3, surprise 2, pull 2, ear 3 or 4). Taking
the numbers out dropped surprise from 4 to 2, so the numbers belong in the hook. Three rounds are used up: the owner
decides.

What all six checkers repeated (rounds 1 to 3): the promise and the one question are solved; the last line never
pulled (2 in every round, whatever the closer); surprise needs concrete numbers in the first 30 s; the reason to care
must hold whichever theory wins; name the mission with its real dates; end on an explicit step back into how anyone saw
inside the planet.

**Final candidate for the owner (A4, built only from those repeated points; 116 words, 637 characters; not checked by a
model round, the gate's text rounds are used up):** "Mercury looks like a ball of rock, but it's mostly metal. Its iron core is bigger than our entire Moon, wrapped in a thin shell of rock. No other planet in our solar system is built like this. And nobody knows why. Maybe something huge smashed into it and blasted most of its rock into space. Or the young Sun's magnetic field pulled iron inward while the planets were forming. Whichever it was, it's a clue to how Earth was built too. In November, a European and Japanese mission called BepiColombo reached Mercury. In April, its two orbiters start hunting for the answer. But first, how do you see inside a planet you can't drill into?" [6, 9, 10, 11]

Measured: title said by 0:15 1.00 (median 0.40), "you" words 2 (0.5), stakes words 5 (4.5). Humanizer audit: pass. Fact
notes: core radius 2,074 km against the Moon's 1,740 (finding 11); orbit 21 Nov 2026, science from April 2027 (finding
10); "a clue to how Earth was built" holds for both ideas, said as a clue. Body change it needs: the ice section leaves
the opening, and the body's line "That ball of metal, on its own, is bigger than our entire Moon" is cut so the Moon
comparison lands once. Next: voice A4 (owner's OK on credits), then the real Gate 1, the hook's sound against 3
channels, and the owner listens.


Facts come only from `00-RESEARCH-PACK-DC-02.md` (finding numbers in brackets). Style targets from `niches/dizzy-cosmos/STYLE_SHEET.md` section 0b: surprising claim in the first line, voice within about 1.5 s, calm dry narrator with "we", vivid comparisons instead of decimals, about 15 minutes, body speech rate about 185 wpm with a half-second breath between sentences.

Working title (Gate A still to run): "Something Is Very Wrong Inside Mercury" (39 characters). Alternatives: "Mercury Is Not The Planet You Think It Is", "The Smallest Planet Is Hiding Something Huge".

## Chosen hook (C, tightened), 2026-12-16

A fresh Gemini judge ranked the three hooks blind against 4 real Space Race hook transcripts: C 4/5 hold (closest opening contrast to the reference), A 3/5, B 3/5 (read as trivia). Its fix: cut the detours so "mostly metal" lands by about 15 s. Its suggested last line ("what stripped this planet down to metal") was not used: it states one hypothesis as fact (finding 9 says nobody knows).

> The planet closest to the Sun has ice. Real water ice, hiding in craters where sunlight never reaches. But the ice isn't the strangest thing about Mercury. The strangest thing is inside. When we finally measured what's in there, it turned out Mercury is barely a rocky planet at all. It's mostly metal, a giant iron core wrapped in a thin rocky shell. Nobody knows why it's built like this. But a few weeks ago, two spacecraft slipped into orbit around it, and starting next spring, they're going to weigh this planet from the inside. [2, 6, 9, 10]

## Three hooks (0:00 to about 0:40)

### Hook A: the metal planet, and the news
The smallest planet in our solar system is mostly metal. Not a little bit of metal. If you could slice Mercury in half, you'd find an iron core reaching about eighty-five percent of the way to the surface, under a rocky shell only about as thick as the drive from Los Angeles to Las Vegas. Only Earth is denser. And nobody knows why Mercury is built like this. But just a few weeks ago, two spacecraft slipped quietly into orbit around it, and starting next spring, they're going to weigh this planet from the inside. So let's find out what they're about to discover. [6, 10]

### Hook B: the diamond layer
Deep inside Mercury, where the rock meets the metal, there may be a layer of diamond about fifteen kilometres thick. That's a shell of diamond deeper than Mount Everest is tall, wrapped around a whole planet. It sounds made up. It isn't. It comes from a study published in twenty twenty-four, and it's only one of the strange things hiding inside the smallest planet in our solar system. Mercury is mostly metal. It's still shrinking. It has ice at its poles. And right now, for the first time in more than eleven years, spacecraft are orbiting it again. [8, 6, 4, 2, 10]

### Hook C: the paradox list, then the inside
The planet closest to the Sun has ice. Real water ice, hiding in craters where sunlight never reaches. The planet is also shrinking, and its crust is cracking into cliffs up to a mile high. Its magnetic field doesn't even sit in the middle. It's pushed nearly five hundred kilometres to the north. But none of that is the strangest thing about Mercury. The strangest thing is inside. Because when we finally measured what's in there, it turned out Mercury is barely a rocky planet at all. It's mostly metal. And two spacecraft just arrived to find out why. [2, 4, 5, 6, 10]

## The four units

| Unit | Time | Job | Findings | Picture ideas (style sheet section 0b) |
|---|---|---|---|---|
| 1. Hook | 0:00 to 0:40 | The chosen hook. No second intro after it. | see hook | Photoreal 3D Mercury out of darkness, the Sun's glare on one side; a fast cross-section cut on "mostly metal"; BepiColombo in orbit (ESA footage only if licensed, else our 3D) |
| 2. First domino | 0:40 to 2:00 | Fire and ice: 430 degrees by day, minus 180 by night, still not the hottest planet; ice in the polar craters. Then the bigger question: why is it so heavy for its size? | 1, 2 | Yellow caps temperature labels over 3D; NASA radar ice map (PIA19411) with yellow highlight mask |
| 3a. A shrinking planet | 2:00 to 4:30 | Cliffs, scarps, hollows that may still be growing; scientists still argue how much it has shrunk (1 km to almost 12 km, newest study September 2026). | 3, 4 | NASA scarp and hollow images (PIA18151, PIA16426) in thin white frames; a ruler comparison against a familiar landmark |
| 3b. The off-centre field | 4:30 to 7:00 | A field one percent of Earth's, off-centre, nearly four billion years old: something inside is still moving. | 5 | 2D field lines on dark navy; NASA SVS 4312 visualisation |
| 3c. The reveal | 7:00 to 9:30 | Mostly metal: the core reaches 85% of the way out, a rocky shell about 400 km thick; a solid iron ball inside nearly as big as Earth's inner core. | 6, 7 | The signature cross-section: big saturated rings on a navy grid, yellow condensed labels, camera push in (like Space Race's Jupiter cutaway, our own design) |
| 3d. Diamonds (the turn after the middle) | 9:30 to 11:30 | Graphite on the surface; under core pressure it could turn to diamond, a layer about 15 km thick in one model. Said as a model, not a fact. | 8 | Zoom into the core-mantle boundary; diamond crystal 3D; Everest scale bar |
| 3e. Why so much metal? | 11:30 to 13:45 | Three competing ideas: a giant collision, a planet knocked inward, iron sorted by the young Sun's magnetism. Nobody knows. | 9 | Three short 3D or 2D scenarios, each with a yellow caps title card |
| 4. Payoff | 13:45 to 15:00 | BepiColombo: two spacecraft, eight years to get there, arrived weeks ago, science from April 2027. They will weigh the inside. End on the open question, no "in conclusion". | 10 | 3D spacecraft pair at Mercury; final pull back from the cross-section to the whole planet |

Before recording: recheck ESA's BepiColombo updates page (the pack's last read was 10 December 2026).
