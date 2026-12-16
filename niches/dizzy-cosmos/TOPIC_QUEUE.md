# v6 correction (2026-12-17): read this before using the queue below

The queue below (2026-12-15) predates the niche teardown. Three of its premises are now wrong:

1. **"0% overlap, verified" is false.** It only checked recent uploads. Against the five winners' FULL video lists (yt-dlp, 2026-12-17, `Videos/spacerace_study/niche_packaging/lists/`): Ceres 2 videos (Astrum "What NASA's Dawn Saw on Ceres and Vesta", 2.9M views); Cassini's finale 5 videos (top 9.3M); Arrokoth 2 (Pluto and Arrokoth 18M); Callisto 1 (747K); Ganymede 1 (915K); Miranda 1 (95K); Mimas 0. Views on a topic prove demand; the angle must differ.
2. **Titles copy Space Race's series wording** ("What NASA Found Inside/On..."): never copy (Flodit PDF section 4, style sheet 3c), and "NASA" in a title ran at 0.79x of channel medians.
3. **Thumbnail words like "85% IRON" mislead** (Mercury's core is 85% of the radius, not of the planet).

The order changed too: DC-02 is now **Mercury's interior** (this queue's slot 6), chosen 2026-12-16 from an 8.0x outlier; Gate A in `projects/DC-02-mercury-interior/00A-GATE-A-DC-02.md`.

**How to pick the next topics (evidence: `NICHE_TEARDOWN_STATUS.md` parts 2, 6, 8):** an evergreen mystery about a familiar world, framed as a real scientific puzzle; a consistent catalog from video 1 (the sidebar mostly recommends a channel's own videos); titles with the object named and no NASA or news words; a thumbnail with one hero shape and 0 to 3 words that add to the title. Re-run `skill-topic-hunter` with NexLev (via Gemini chat "I") before locking DC-03.

**Candidates kept for that scan, with today's coverage:** Mimas's hidden young ocean (uncovered; demand unproven), Ceres's bright salt spots (covered, proven demand: needs a fresh angle), Callisto (lightly covered, JUICE is on its way), Miranda's giant cliff (covered once, low views: weak demand signal). Cassini's finale and Arrokoth are heavily covered by the winners: only with a clearly new angle.

---

# Dizzy Cosmos (`@DizzyCosmos`) - Zero-Overlap Ranked 8-Episode Batch Topic Queue (`TOPIC_QUEUE.md`)

> **Generated:** 2026-12-15 | **Batch Rule:** Refresh full 4-source NexLev scan once every 5-8 episodes (+ 2-minute `<7d` outlier delta check per video).
> **Zero-Overlap Verification:** Cross-checked against `@TheSpaceRaceYT` (35 latest uploads + 32 top outliers `1.1M-7.1M`) AND `@astrumspace` (35 latest uploads + 9 top outliers `2.6M-4.7M`). **0% overlap** with any recently covered moon, planet, or mission on either channel.
> **Strategy:** Borrow proven `3M-7M` curiosity frames (`What NASA Found Inside...`, `Why Something Is Glowing...`, `Why NASA Deliberately Crashed...`) and pivot 100% to untapped neighbor worlds. **Zero** em/en-dashes.

---

## Ranked 8-Episode Zero-Overlap Queue (`DC-01` to `DC-08`)

| # | Slot / Stream | Proven Market Frame (`3M-7M`) | Untapped Neighbor `Dizzy Cosmos` Title (`32-54c`) | Thumb Text (`0-3` Words, Zero Title Repeat) | Target Runtime | 0% Overlap Verified |
| :-: | :--- | :--- | :--- | :--- | :-: | :-: |
| **1** | **`DC-01` (LOCKED LAUNCH)** (`#1` Neighbor Pivot) | `@TheSpaceRaceYT` Jupiter `7.1M` (`14.1x`), Europa `6.2M` (`12.3x`), Io `5.5M` (`10.9x`) | **`What NASA Found Inside Jupiter's Largest Moon`** (`45c` - **Ganymede**) | `A: BIGGER THAN MERCURY` / `B: 4 HIDDEN OCEANS` / `C: PLANET?` | `13-14m` | **YES (`0` vids on SR/AS)** |
| **2** | **`DC-02`** (`#1` Neighbor Pivot) | `Something Weird Is Happening` / Visual Anomaly `6.2M` | **`Why Something Is Glowing on This Dwarf Planet`** (`45c` - **Ceres Occator Crater**) | `SALT VOLCANO` / `CERES` | `13-15m` | **YES (`0` vids on SR/AS)** |
| **3** | **`DC-03`** (`#1` Jovian Halo) | `What NASA Found on [Moon]` `5.5M` + Moon Base `4.1M` | **`What NASA Found on Jupiter's Most Cratered Moon`** (`47c` - **Callisto Valhalla Basin**) | `SAFE HAVEN` / `CALLISTO` | `13-15m` | **YES (`0` vids on SR/AS)** |
| **4** | **`DC-04`** (`#1` Stakes Frame) | `@TheSpaceRaceYT` Saturn `2.9M` (`5.8x`) + Extreme Event `4.3M` | **`Why NASA Deliberately Crashed Into Saturn`** (`41c` - **Cassini Grand Finale**) | `RING RAIN` / `22 PLUNGES` | `14-16m` | **YES (`0` recent overlap)** |
| **5** | **`DC-05`** (`#1` Superlative) | `@astrumspace` Uranus `4.7M` (`3.6x`) + Extreme Terrain | **`The Moon With a 20-Kilometer Ice Cliff`** (`38c` - **Miranda / Verona Rupes**) | `12 MIN FALL` / `MIRANDA` | `12-15m` | **YES (`0` vids on SR/AS)** |
| **6** | **`DC-06`** (`#1` Myth-Break) | `@astrumspace` Mercury `3.0M` (`2.3x`) -> Interior Core Pivot | **`What NASA's Probe Found Inside Mercury's Core`** (`45c` - **MESSENGER 85% Iron Core & Diamond Layer**) | `85% IRON` / `DIAMOND LAYER` | `13-15m` | **YES (Distinct interior angle)** |
| **7** | **`DC-07` (Petri Dish)** | Hidden Ocean Mystery `6.2M` + Fresh `2024 Nature` Discovery | **`Why Saturn's Death Star Moon Hides a Young Ocean`** (`48c` - **Mimas Stealth Ocean**) | `NO CRACKS` / `MIMAS` | `13-15m` | **YES (`0` vids on SR/AS)** |
| **8** | **`DC-08` (Petri Dish)** | Deep Outer Solar System `3.4M-6.4M` | **`What New Horizons Found Past Pluto`** (`34c` - **Arrokoth / 2014 MU69**) | `4.5 BILLION YRS` / `ARROKOTH` | `13-15m` | **YES (`0` vids on SR/AS)** |
