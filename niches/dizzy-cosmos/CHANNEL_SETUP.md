# Channel setup: Dizzy Cosmos

Copied from `YOUTUBE_OS.md` section 3 on 2026-12-19. Boxes ticked only where a proof file exists in the repo; infrastructure boxes wait for the owner to confirm. Subsystem 2 points to the style lock `LOCKED_WORK_ORDER_v7.md` (new v7 look).

## Subsystem 0: Infrastructure (can run in parallel with subsystem 1; reread `skill-brand-armor` section 0)
- [ ] Aged or clean channel, US location and residence, English (US), all 3 verification levels (phone and ID for custom thumbnails and Test & Compare). (O) Proof:
- [ ] Brand Account; editors never touch the owner's Gmail. (O) Proof:
- [ ] AdSense: 1 person or LLC = 1 AdSense; at most 2 channels per AdSense entity; separate browser and IP per pod. (O) Proof:
- [ ] 3 to 7 days of warming: watch and comment on US niche competitors. (O) Proof:
- [ ] Budget cap before monetisation written down (playbook: about $3 to $5 per episode). (O) Proof:

## Subsystem 1: Niche (reread `skill-niche-validator`, `NICHE-TEARDOWN.md`)
- [ ] Newcomer scan and competitor count (NexLev, minScore 0.73, limit 100), the 8 hard criteria and 6 gates. (M) Proof: `niches/<slug>/dna.json`
- [x] 14-part teardown in the skill's order (stop if parts 1, 2, 4 or 5 fail). (M, then O) Proof: niches/dizzy-cosmos/NICHE_TEARDOWN_STATUS.md (check every part is ticked there)
- [ ] One-sentence niche definition, branch made with `scripts/new-niche.ps1`. (O) Proof:

## Subsystem 1b: Market set (reread MARKET-GATES "The market set")
- [ ] 3+ winning channels, 2 videos each of the same topic type, outliers preferred, never only the benchmark; transcripts via yt-dlp outside git. (M) Proof:

## Subsystem 2: Look and sound (reread the Flodit PDF pages 3 to 7, addendum A1 to A3)
- [ ] Style lock made from the template in `niches/<slug>/`; its stages 1 to 4 done (study, style sheet, match tests, owner's yes on every match test). (O) Proof: style lock status line "stage 5"
- [ ] Pilot 60 to 90 s on our own topic, sound on, beside the closest reference moment. (O) Proof:
- [ ] Narrator chosen in the hook sound match test, written only in the channel's style sheet. (O) Proof:

## Subsystem 3: Script and hook model (reread `skill-script-humanizer`, MARKET-GATES gate 0)
- [x] Winners study: transcripts of 8 to 10 big videos across several channels (hook pattern, pace, structure, humour). (M) Proof: niches/dizzy-cosmos/NICHE_WINNERS_STUDY.md
- [ ] Humour profile from 10+ benchmark transcripts, written into the style sheet. (M) Proof:
- [ ] Channel script skill (`kich-ban-<slug>`) and video skill (`lam-video-<slug>`) made from the Dizzy Cosmos ones, with channel values only in the style sheet. Proof:

## Subsystem 4 to 10: per-episode set-up
- [x] `TOPIC_QUEUE.md` with the first 10 topics from the 4 sources (outliers, neighbouring niches, comments, double-downs). (M) Proof: niches/dizzy-cosmos/TOPIC_QUEUE.md
- [x] Licence manifest started (`06-LICENSE-MANIFEST.json`). Proof: niches/dizzy-cosmos/06-LICENSE-MANIFEST.json
- [ ] Channel doctor timers set (48 h, 7 days, weekly, every 4 to 5 videos). Proof:

