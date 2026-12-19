# Changelog — `yt-animation-factory`

> **History only (v6, 2026-12-16).** This records what was done at the time. Do not follow it as current instructions: see `skills/recreate-animation-style/SKILL.md` and the channel `STYLE_SHEET.md`.

## `v2.3` (`2026-12-11`) — Market-Driven Channel OS, Real 1080p Asset Forge & Demonetization Radar

### Core System & Skills Upgrades (Available on `main` for ALL Niches)
1. **`LAW #0 — Market Decides Everything (Zero Guessing)`:** Added at the top of `docs/archive/SOP-18-SUBSYSTEMS.md`, `skill-topic-hunter`, `skill-script-humanizer`, and `recreate-animation-style`. We never guess what is entertaining — every topic, hook, visual beat, and asset is reverse-engineered from real viral outliers + verified by real YouTube metrics (`CTR / 30s Hold / AVD`).
2. **Cross-Niche Multi-Channel Winners Study (Before Writing Ep #1):** Never reverse-engineer only 1 competitor channel. Pull real transcripts + top viewer comments across `6–10` winning videos from multiple channels in the niche into `niches/<slug>/NICHE_WINNERS_STUDY.md` to capture the full virality skeleton (`185–196 WPM`, `0:00–0:30` 4-step paradox hook, rapid curiosity questions, outro binge bridge).
3. **Living Per-Channel `$0 → $20K` OS (`niches/<slug>/channel-os.json` + `STYLE_STUDIO.html`):** Every channel branch now has its own interactive command center covering: (1) Real 1080p Asset Vault side-by-side vs. real competitor frames, (2) 15-frame full-video Original Channel Audit, (3) 6-Phase `$0 → $20K/mo` checklist, and (4) Pilot Episode Queue + interactive `48h/7d` Metrics Doctor.
4. **Zero Fake Clipart Rule + Just-In-Time Compounding Vault (`Asset Gap Diff`):** Never put quick HTML canvas doodles in an Asset Vault. After `03-HINH` (Beat-by-Beat Visual Plan) is drafted, automatically diff every script beat against `BUILT` assets in `channel-os.json` (`REUSE $0` vs. spawn `Asset-Builder` worker on the fly, capped at `3–5` new hero assets/episode after Ep #1).
5. **Mandatory 5-Axis Blind Asset Audit Gate:** Every new `1920×1080` asset must pass blind grading side-by-side against real market outliers BEFORE entering the Vault: **Market Appeal / Scroll-Stop Virality (`>= 4.0`) · Brand Fit & Palette (`>= 4.0`) · Originality (`== 5.0`) · Fact/Science Clarity (`>= 4.5`) · 100%-Zoom Craft (`>= 4.0`)**.
6. **Mandatory 35-Second Live Original Script & Motion Stress Test (Gate 1):** Never remake a full competitor video and never render 15 minutes blind. Stress-test `3–4` moving 3D/Optical assets directly on `0:00–0:35` of the real Episode #1 script + real voice + `>250Hz / -14 LUFS` SFX + 3 blind checkers (`5/5` originality) before full render.
7. **Monthly Saturation & Demonetization Radar (`skill-niche-validator` + `skill-brand-armor`):** Track `<90d` clone saturation (`search_niche_finder_channels` `minScore: 0.73`: `3–10` Green / `15–35` Yellow → must beat by 1 visual tier / `50+` Red abort) and ping `check_channel_monetization` on the top `5–8` competitors monthly (`>= 2` flipping unmonetized = Red Alert → trigger format upgrade / human voice switch).

### Branch Update (`niche/dizzy-cosmos`)
- **Live NexLev Radar (`2026-12-11`):** Both `Carter Studios` (`39.2K` subs) and `Mr Space Explainer` (`1.30M` hit) verified **`isMonetized: true` (GREEN)**; `33` `<90d` peers (`YELLOW`) proves why flat 2D clones are crowding in and why our non-blue Three.js r187 3D WebGL moat wins.
- **6 Real Viral Transcripts Audited (`308K–1.30M` views):** Locked exact hook, WPM, sentence cadence, and outro binge formulas in `niches/dizzy-cosmos/NICHE_WINNERS_STUDY.md`.
- **Real 1080p Three.js WebGL + Optical CAD Production Assets:** Built `ThreeHeroAssets.tsx` & `OpticalHeroAssets.tsx` across **3 non-blue luxury cinema palettes** (`Interstellar Obsidian & Solar Gold`, `Editorial Ivory/Sage/Ember`, `Obsidian Silver/Champagne/Amethyst`) — 0 tech-blue wash, 0 fake clipart.

### How Teammates Update Locally
```powershell
git fetch origin
git checkout main
git pull origin main
.\scripts\install-skills.ps1 -Target antigravity   # or -Target claude
```
