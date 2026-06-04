---
description: Run the end-of-day judgment pass — route the day's captured notes into the wiki and write the EOD events recap. Run this in a normal session (the cron evening job only does the deterministic granola + calendar steps).
---

Run the end-of-day pass. Do exactly these two things, in order, then stop.

1. Dispatch the **intake-processor** subagent to process today's daily intake: route the day's notes into the wiki knowledge base, refresh `priorities.md`, write the intake digest, seed the next day's intake stub, and **post the seeded stub to Slack (its Step 6)**. The judgment pass owns the to-do post now — the morning `morning.sh` job no longer sends it (at 7am the stub doesn't exist yet). Note the **intake date** intake-processor just processed (parsed from the dated `daily-intake/<Month Day>.md` file, e.g. `June 1` → `2026-06-01`) — you'll hand it to event-recap in step 2.

2. Dispatch the **event-recap** subagent for the end-of-day pass: scan `knowledge-base/wiki/events/` for new or modified pages since its last run, write the EOD digest, and queue tomorrow's action items. **Tell it to name its EOD digest and queue heading for the intake date from step 1** (the day this pass is closing out), so the EOD digest and the intake-digest for the same session share one date in `wiki/digest/`.

Both subagents have `memory: project`, so their state (`last-run.txt`, `processed.txt`, `MEMORY.md`) is auto-managed under `.claude/agent-memory/` — that's exactly why this pass runs in a normal session rather than the headless cron job (Claude Code's `dontAsk` mode protects `.claude/` from writes).

Report a one-line status for each subagent when done.
