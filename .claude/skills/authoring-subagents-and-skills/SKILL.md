---
name: authoring-subagents-and-skills
description: Use when creating, drafting, scaffolding, or refining a subagent or skill for this second brain — triggered by phrases like "make an agent that...", "I want a skill that...", "let's create a subagent for...", or work inside .claude/agents/ or .claude/skills/.
---

# Authoring Subagents and Skills

Helps the user author subagents (`.claude/agents/<name>.md`) and skills (`.claude/skills/<name>/SKILL.md`) for their second brain. The frontmatter `description` is the lever Claude uses to decide when to delegate (subagents) or load (skills) — most authoring failures live there. This skill enforces the rules and walks through a short interview.

## When invoked

Run this interview using `AskUserQuestion`, one question per call:

1. **Kind** — subagent or skill?
2. **Purpose** — one sentence: what does it do?
3. **Triggers** — when should this fire? Concrete situations, symptoms, or user phrases. (Seeds the description.)
4. **Tools** (subagent only) — Read-only · Full toolkit · Specific tools
5. **Model + effort** (subagent only) — Haiku · Sonnet · Opus · low/medium/high
6. **Persistent memory** (subagent only) — None · project · user
7. **Voice** — does it draft user-facing content (email, Slack, post)?

Then draft the full file in-message. Get explicit approval before writing.

## Required output frontmatter

**Subagent** — always include `name`, `description`, `tools`, `model`:

```yaml
---
name: kebab-case-name
description: Use proactively when... (specific triggers + symptoms)
tools: ["Read", "Grep", "Glob", "Bash"]
model: sonnet
---
```

If Q4 = "Full toolkit," omit `tools:` and note in the draft that this inherits everything. Default `model: sonnet` unless Q5 specifies otherwise. Add `memory: project` (or `user`) if Q6 enabled. Add `effort:` if Q5 specifies non-default.

**Skill** — only `name` and `description`. No `tools`, no `model` (not in the skill spec).

```yaml
---
name: kebab-case-name
description: Use when... (triggering conditions only — never summarize the workflow)
---
```

## Description rules

**Subagent descriptions** are read by Claude to decide *whether to delegate*. Lead with task signal. Include "Use proactively" if you want auto-invocation. Skip implementation detail.

**Skill descriptions** are read to decide *whether to load*. "Use when..." + triggers ONLY. Third person. Never summarize the workflow — that creates a shortcut Claude takes instead of reading the body.

### Subagent — good vs. bad

| Bad | Good |
|---|---|
| `Recaps events.` (too short, no triggers) | `Use proactively after the user attends an event, conference, or meeting — summarizes who they met, key takeaways, and follow-ups owed.` |
| `I help draft outreach messages.` (first person, vague) | `Use when drafting external outreach for the user — email follow-ups, Slack DMs, LinkedIn/X posts — to warm or cold contacts.` |

### Skill — good vs. bad

| Bad | Good |
|---|---|
| `Processes intake forms by reading and routing to projects, ideas, and people.` (summarizes workflow) | `Use when a new daily intake file lands in knowledge-base/daily-intake/ and needs routing.` |
| `Drafts outreach in the user's voice.` (describes what it does) | `Use when drafting external outreach for the user — email, Slack, LinkedIn, X.` |

## Aware body

When drafting the system prompt body, fold in only what's relevant to the agent's purpose:

- **Action rule** — auto-OK for internal/wiki edits; always draft + ask before external messages, scheduling, or anything touching sensitive stakeholders (as defined in `me.md`).
- **Daily intake** — if the agent processes intake forms, reference the routing rules in the existing `daily-ingest` agent and never modify the source form.
- **Voice** — if drafting content, reference the channel-adaptive voice section in `claude.md`. Preserve raw thoughts verbatim.
- **Logging** — if the agent makes state changes, append `[YYYY-MM-DD] op | summary` to `knowledge-base/wiki/log.md`.

## Write to disk

After explicit approval:
- Subagent → `.claude/agents/<name>.md`
- Skill → `.claude/skills/<name>/SKILL.md` (create the directory)

Never write without "yes, write it" or equivalent.

## Reference

Full subagent frontmatter schema: https://code.claude.com/docs/en/sub-agents
