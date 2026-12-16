---
name: skill-script-humanizer
description: Anti-AI-Slop YouTube Scriptwriting Skill for all 5 faceless channels (learned forensically from Miko 1.68M/48h, Fasted Fred ~$4.10 RPM, and Organ Drama). Forces the Script Bot to study live top competitor transcripts BEFORE writing, use human narrative tension & visual deadpan humor instead of ChatGPT office clichés, and pass automated anti-AI audit before Gate 1.
---

# `skill-script-humanizer` - Bot Kịch Bản Viết Như Người Thật (Chống AI Flop v1.0)

> ### **LAW #0 - CONTINUOUS DUAL-STREAM LEARNING (`niches/<slug>/dna.json` holds the market data; style values such as runtime, pace, voice and opening live only in the channel's `STYLE_SHEET.md`)**
> **Never hardcode generic YouTube formulas and never freeze knowledge.** Every script (Station 3) MUST first load **`niches/<slug>/dna.json`** + **`niches/<slug>/experiments.json`**, fusing:
> 1. **Stream A (Live Market Outliers):** Exact hook structure (`0:00-0:30`), runtime band, WPM, sentence cadence, and tension resets measured directly from top `3x+` outliers in THAT specific niche.
> 2. **Stream B (Own Studio Retention Telemetry):** Exact timestamp drop-off cliffs and winning hook/pacing genes recorded from our own published videos (`Watch Minutes / Impression`).

> **Grounded in live forensic transcript audits (`08/12/2026`):**
> - **`Miko` (`i6uMvou3VYI` · 1.68M views/48h · `~$3.18` RPM est.):** `2,526 words` (`14:52`, `170 WPM`), avg `8.9 w/sent`, `32.3% <= 5 words`, `56` concrete numbers, `144` second-person `"you/your"`, **`0` AI clichés**.
> - **`Fasted Fred` (`Dr2B_DMznfQ` & `s_PNk_v9a9k` · `~$4.10` RPM est.):** `2,061-2,316 words` (`12-13.6m`, `171 WPM`), avg `11.4 w/sent`, `70` concrete numbers, **real journal citations spoken naturally**, recurring physical prop (`gap meter`, `dinner bell`, `cleaning crew`), silent visual organ gags instead of screaming office dialogue, **`0` AI clichés**.
> - **Contrast - `Organ Drama` (`YLTig_JHxdk` · `~$1.40` RPM est.):** `1,144 words` (`7:16`), avg `6.6 w/sent`, `51% <= 5 words`, only `7` numbers, repetitive ESL/kiddie phrasing (`"sugar savings are getting low... sugar savings are very low now"`, `"big tummy ache"`). Works on concept, loses 65% RPM because of juvenile writing!

---

## MANDATORY 6-STEP BOT WORKFLOW (ZERO SKIPPING!)

### Step 1 - Mandatory Competitor Transcript Study (Before Drafting 1 Word!)
Before writing any script for any of the 5 channels, the Script Bot MUST pull the verbatim transcripts of **2-3 winning competitor videos** (published recently or top channel outliers via NexLev `get_video_transcript`) and output a **Competitor Rhythm Card**:
1. **Opening 15 seconds (`0:00-0:15`):** How do they open: straight into a concrete moment (time, place, object), or music first and then a question? Write down what this channel's reference actually does.
2. **Core Tension / Paradox:** What surprising contradiction keeps an adult watching past minute 3?
3. **Humor Delivery:** How do they earn laughs? (Deadpan understatement? Silent visual gag? Absurd physical contrast? NEVER generic quips!)
4. **Evidence Style:** How do they weave real studies/numbers without sounding like Wikipedia?
5. **Pacing Rhythm:** Sentence-length wave (long vivid setup → 2-4 word punchline).
6. **Plant & Payoff Object:** What single physical prop or visual image is planted in the first 30 seconds and paid off cleanly in the final 60 seconds?

---

### Step 2 - Build the "Real Human Story Spine" (Before Dialogue!)
Every script MUST lock these 5 concrete ingredients from `skill-researcher` BEFORE writing prose:
1. **1 Opening of the kind the channel's reference uses** (see its `STYLE_SHEET.md` Sound and Story rows). Fast explainers usually open on a concrete scene (`Time + Place + Sensory Detail`); cinematic documentaries may open on music and then a simple curiosity question:
   - ✅ *"11:00 a.m. Fred is in a meeting so quiet you can hear the projector fan."* (`Fasted Fred`)
   - ✅ *"400 pounds of steel... The band on your wrist weighs 1,000 pounds."* (`Miko`)
   - ❌ *"Have you ever wondered what happens inside your body when..."* (INSTANT AI SLOP!)
2. **1 Genuine Scientific Paradox (`"Both are true"` Engine):**
   - Give viewers a contradiction their brain MUST resolve (e.g., *"You're getting less fuel, yet your hunger drops off a cliff. Sounds backwards. Both are true."*).
3. **1 Physical Running Prop (`Fasted Fred` Secret):**
   - Anchor abstract biology in ONE memorable physical object carried through the whole video (e.g., a wristwatch stamped with a factory logo, a pocket gap meter, a glowing `$100` bill, a tiny janitor crew on a timer).
4. **Real Numbers and Named Studies Where They Make a Point (no count, no quota):**
   - Never say *"studies show"* or *"a lot of sugar"*. Name the real year/journal/institution cleanly in 1 breath (*"In a 2016 study in the journal Gut, researchers put pressure sensors inside fasting volunteers..."*).
5. **Show-Don't-Scream Visual Humor (`Deadpan` Law):**
   - Let the animation/visual carry the joke while the narrator stays calm and sharp (*"Pull-ups? Zero. The bar bends before your arms do."* / *"Inside Fred, the stomach snaps to attention at the whistle and salutes."*).
   - If organs appear, give them **silent expressive visual acting** or **ultra-rare 1-line deadpan reactions** - NEVER 10 minutes of screaming sitcom office banter!

---

### Step 3 - Anti-AI-Slop Blacklist (ZERO TOLERANCE - AUTO-FAIL!)
The Script Bot is **STRICTLY FORBIDDEN** from using ANY of these textbook ChatGPT/LLM clichés:
- **Fake hype openers:** `"Have you ever wondered"`, `"Picture this"`, `"Imagine this"`, `"Buckle up"`, `"Let's dive in"`, `"Dive into"`, `"What if I told you"`, `"Strap in"`, `"Ever notice how"`
- **Artificial reveal crutches:** `"Here's the twist"`, `"Here's the kicker"`, `"Here's the crazy part"`, `"Spoiler alert"`, `"Plot twist"`, `"The truth is"`, `"The secret is"`, `"Let's break it down"`, `"Mind-blowing"`, `"Game-changer"`
- **ChatGPT quirky-office comedy clichés:** `"not a tech startup"`, `"Trust the process"`, `"January gym membership"`, `"file a complaint with HR"`, `"rent-free"`, `"billionaire mode"`, `"boss mode"`, `"essential employee"`, `"couch potatoes"`, `"main character energy"`, `"plot armor"`
- **AI essay filler & contrast crutch:** `"Not just X - it's Y"` / `"It isn't just X; it's Y"` (max 1 per entire script!), `"delve"`, `"unlock"`, `"unleash"`, `"furthermore"`, `"moreover"`, `"in conclusion"`, `"at the end of the day"`, `"it's a testament to"`, `"tapestry"`, `"symphony of"`, `"quietly reshaping"`
- **Weak YouTube outro begging:** `"Don't forget to like and subscribe"`, `"Hit that bell"`, `"Let me know in the comments below!"` → Instead, end like `Miko` (*sharp cold payoff*) or `Fasted Fred` (*clever 1-line bridge to the next video on screen*).

---

### Step 4 - Human Sentence-Wave Rhythm Law
AI writes uniform medium-length sentences (`10-13 words` over and over = robotic drone).
Human viral scripts (`Miko` & `Fasted Fred`) use **Wave Pacing**:
- **Setup sentence (12-20 words):** Paints a concrete vivid visual or fact.
- **Punch sentence (2-5 words):** Stops the viewer cold (*"It isn't."* / *"Both are true."* / *"Zero."* / *"Nobody here knows that."* / *"The shift did."*).
- **Runtime & WPM (never hardcoded here):**
  - Length and pace: see the channel's `STYLE_SHEET.md` (`dna.json` only describes what peers run). The story decides the length; never pad to a word count or a WPM.
- **Modular Mini-Video Causal Stitching:** The channel's own script skill sets the chapter structure (for example 4 to 6 chapters of 2 to 3 minutes in `kich-ban-dizzy-cosmos`). Channels without one: build long-form scripts as `10-20` linked `1-2 minute` mini-mysteries joined by explicit causal tension transitions (*"which immediately breaks what we just saw..."*) - zero encyclopedic padding, zero channel self-intro.

---

### Step 4.2 - Humour: learn it from the niche, write it to land deadpan
Humour is part 11 of the niche teardown (`../skill-niche-validator/references/NICHE-TEARDOWN.md`). On the first space channel studied, humour-themed comments carried 58% of all comment likes, so it is not decoration.

**Study (once per channel, refresh every 10 to 15 episodes):**
1. Transcripts of at least 10 of the benchmark's videos, and of 3 to 5 other winners in the niche when possible: YouTube captions via `yt-dlp --skip-download --write-auto-subs --sub-langs "en.*" --sub-format vtt`, or faster-whisper on local copies when YouTube rate-limits.
2. A model tags every joke: mechanic (understatement, anticlimax, self-aware aside, pop culture, absurd comparison, personification, sarcasm, wordplay, callback…), target (the object, humanity, an agency, a company, the viewer, the channel), position (hook, right after a reveal, mid-explanation, transition, outro), setup length in words, whether it lands with a flat delivery, strength 1 to 3.
3. Measure: jokes per minute per video and by topic type, the mechanic and target mix, setup length, the share within 20 s of a reveal, when the first joke comes, and running gags.
4. Write the profile (numbers and rules, no quotes) into the channel's `STYLE_SHEET.md`. Their actual jokes, lines and running gags stay in the private study notes: never reuse them (Flodit PDF section 4).

**Write (every script):**
- Hit the channel's measured jokes-per-minute band for the topic type; never more.
- Setup-to-punch asymmetry: a sincere 15 to 30 word setup, then a flat 3 to 12 word deflation. Never signal the joke in the setup.
- The deadpan test: read every joke in a calm, even monotone. If it only works with a knowing tone, rewrite it until the words carry it. AI and TTS voices can't fake a laugh: never use `[amused]`, `[mischievously]` or similar tags (they gave a synthetic chuckle in blind tests).
- Keep an awe or mystery hook straight; joke in the hook only when the premise itself is absurd.
- Target objects, institutions and human nature, not named individuals.
- Our own comparisons and running gags only, built from this channel's topics.

---

### Step 4.5 - Mandatory Antigravity Swarm Scriptwriter Routing (`Claude Opus` Worker)
When running inside **Antigravity** to draft, polish, or A/B-benchmark any YouTube episode voiceover script (Subsystem 4), you are **explicitly instructed to call the `swarm` tool**:
1. Call `swarm` with `action: "models", all: true` to inspect the exact available models on the user's Antigravity account.
2. Select the highest available **Claude Opus** model from that list (e.g., `Claude Opus 4.6`, `Claude Opus 5.5`, or whichever latest Opus variant is listed) and spawn a dedicated `scriptwriter` worker via `swarm` (`action: "add"`, `name: "scriptwriter"`, `model: "<exact_opus_model>"`, `workspace: "inherit"`), giving it the full Research Pack, Competitor Rhythm Card, Steps 2-4 rules, and exact output file path.
3. Wait for the `scriptwriter` worker to deliver the clean voiceover script, run Step 5 (`script_human_audit.py`), and if any check fails, message the `scriptwriter` worker once to tighten rhythm/facts until `PASS`. Once finalized, call `swarm` (`action: "kill"`, `name: "scriptwriter"`) so no idle workers are left behind.
4. *(Fallback: if running in Claude Code CLI natively or if no Claude Opus model is listed in `swarm models`, draft directly with the best available model and note which exact model was used.)*

---

### Step 5 - Mandatory Automated Cold Audit (`script_human_audit.py`)
Before ANY script can pass Gate 1 to Elle:
1. Run `python tools/script_human_audit.py <script.txt>`.
2. **PASS criteria (ALL required):**
   - `0` banned AI clichés found
   - `"not just ... it's"` contrast-crutch occurrences `<= 1`
   - `0` falsely precise numbers read aloud (a figure with two or more decimal places, like `7.155`; round it in the voice and put exact figures on screen, PDF section 5 and the "data story" row of section 7)
   - Number count per minute is printed for information only. It is never a pass or fail: a hook full of figures is what failed Dizzy Cosmos DC-01. Use numbers where they make a point, written the way they are spoken.
   - Short punch share and sentence-length spread are printed as notes, never a fail. Vary the length (Flodit PDF section 5: full sentences, usually 6 to 25 words)
   - `0` kiddie words (`"tummy ache"`, `"kids"`, `"hooray"`, `"yay!"`, `"boo-boo"`)
3. If ANY check fails → **REJECT & REWRITE automatically before Elle ever sees it!**
4. Separately, by hand (the tool can't check it): Live YouTube Policy Audit #1 (`support.google.com/youtube`) on the exact audit date.
