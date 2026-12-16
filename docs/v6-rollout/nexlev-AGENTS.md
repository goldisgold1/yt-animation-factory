# NexLev Plugin Rules

- Use NexLev strictly for the YouTube automation business - never wire it into hole.fm or Instagram workflows.
- Treat NexLev RPM and revenue numbers as estimates (CLAIM/GUESS), never confirmed truth.
- Respect NexLev API quotas: pace scans and stop if quota is exhausted rather than guessing.

# YouTube Automation <-> COS Task Sync (`hole-cos` MCP - Shared Source of Truth)

- **Shared Project:** Sync all YouTube automation milestones, deliverables, and Vincent-action items via the global `hole-cos` MCP server under project **`Launch YouTube Business`** (`project_id: "c9f2f13f-9c8a-4dd3-b62f-0f944f9e5687"`).
- **Session Start:** At the start of a YouTube Automation work session (or when asked "what's next"), call `hole-cos` `projects_list(view="all", query="YouTube")` to see tasks scheduled or assigned by COS.
- **On Milestone / Gate Pass / Human Blocker / Video Ship:** Immediately sync progress using ONLY these 4 `hole-cos` tools scoped to `Launch YouTube Business`:
  - `task_tick(task_id|title_match, done=true)` when a milestone/video/gate finishes.
  - `task_create(project_id="c9f2f13f-9c8a-4dd3-b62f-0f944f9e5687", title="[<Channel>] <Action>", day="today"|"tomorrow", notes="...")` when a new review, approval, upload, or next step is ready for Vincent.
  - `task_schedule(...)` to move due dates when priorities shift.
- **Strict Domain Isolation:** From YouTube Automation chats, NEVER call `today_brief`, `steermap_read`, `decisions_list`, `holebot_*`, `coo_*`, `daily_top5_set` (COS curates Daily Top 5), or any `hole.fm` / Instagram / model tool.

# YouTube Style Work (v6, 2026-12-16)

Rules live in one place each. This file only points to them. Never copy a rule from a skill or style sheet into this file: copies drift, and drifted copies caused the v5 contradictions.

- **Read before acting, every time, never from memory:**
  - Reverse-engineering any style: `C:\Users\Administrator\.gemini\config\skills\recreate-animation-style\SKILL.md` and its `references\DOCUMENTARY-ADDENDUM.md`. For the base manual, search `references\flodit-animation-guide-ultra.txt` for the section you need instead of loading the whole PDF into the main thread.
  - Writing a Dizzy Cosmos script or topic pack: `...\skills\kich-ban-dizzy-cosmos\SKILL.md` and `...\skills\skill-script-humanizer\SKILL.md`.
  - Shot lists, rendering, mastering or uploading Dizzy Cosmos: `...\skills\lam-video-dizzy-cosmos\SKILL.md`.
  - Any channel's style values (palette, voice, music, cut types, runtime shares): that channel's `niches\<slug>\STYLE_SHEET.md` in `C:\Users\Administrator\.gemini\antigravity\scratch\yt-animation-factory`. Nowhere else.
- **Four reminders, not rules** (each rule and its details live in the skill named; if a reminder and a skill ever differ, the skill wins):
  1. Honesty: never claim you watched, heard or checked something you didn't (`recreate-animation-style` SKILL, honesty rules).
  2. The user approves match tests, the pilot and every episode, sound on (`recreate-animation-style` SKILL, steps 5, 6, 13).
  3. Scripts never decide style (`DOCUMENTARY-ADDENDUM.md` A5).
  4. Heavy media work goes to sub-agents (`DOCUMENTARY-ADDENDUM.md` A6).
- **After editing any skill in the repo:** run `scripts\install-skills.ps1` (or `install-skills.sh all`). Agents read the installed copies, so an edit does nothing until it is installed.
- **No em dashes or en dashes** in anything written for the YouTube business.
