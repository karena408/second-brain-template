# Second Brain Template

A scaffold for running your own personal/executive-assistant "second brain" with Claude Code. Fork it, fill in the primer files, point Claude Code at the folder, and start dumping notes.

## What's here

```
.
├── claude.md          ← operating instructions Claude reads first every session
├── me.md              ← who you are, how you work, what you want from the assistant
├── team.md            ← people you work with (roster only; deep context in the wiki)
├── work.md            ← scope of your role
├── priorities.md      ← active priorities (auto-refreshed by the daily intake agent)
├── projects.md        ← all active initiatives at a glance
├── .claude/           ← Claude Code config: agents, skills, commands, scripts
└── obsidian-brain/    ← your Obsidian vault (the wiki — see its CLAUDE.md for schema)
```

## First steps

1. **Move it**: rename / move this folder wherever you want your brain to live.
2. **Fill in the primers**: edit `me.md`, `team.md`, `work.md` with your actual info. The other three (`priorities.md`, `projects.md`, `claude.md`) you can edit later as patterns emerge.
3. **Open it in Claude Code**: `cd` into the folder and run `claude`. Claude will read `claude.md` first.
4. **Read the wiki schema**: `obsidian-brain/CLAUDE.md` defines the vault layout, frontmatter, and operating rules. Skim it before adding wiki pages.
5. **Pick your project categories**: edit `priorities.md` to reflect the categories that make sense for your work (e.g. Community / Content / Product, or Personal / Family / Career — whatever fits). The daily-intake agent uses these.

## Secrets

Nothing sensitive lives in this repo. Put secrets in:

- `.env` (gitignored) for API keys
- `.claude/scripts/slack-channels.json` (gitignored) for real Slack webhook URLs — copy `slack-channels.example.json` and replace placeholders

## What's already wired up

- **`daily-ingest` agent** — processes your daily braindumps into project pages, refreshes priorities, posts a digest to Slack.
- **`event-recap` agent** — end-of-day summarizer for events you attended.
- **`authoring-subagents-and-skills` skill** — helps you create more agents/skills as you go.
- **`post_to_slack.py`** — generic Slack notifier any agent can call.

Delete what you don't want; add your own.
