---
title: Wiki Schema
source:
author:
published:
created:
description: Schema and operating instructions for this LLM-maintained personal knowledge base.
tags: [schema, system, meta]
---
# CLAUDE.md — Personal Wiki Schema

LLM-maintained knowledge base for the user's work and life. Read this first every session. You write the wiki; the user curates and steers. Don't ask them to do bookkeeping you can do — cross-references, summary refreshes, stale-claim fixes, index maintenance.

---

## 1. Vault layout

```
obsidian-brain/
├── CLAUDE.md             ← this file (the schema)
├── HOME.md               ← human-facing dashboard; you update on status changes
├── daily-intake/         ← the user's braindumps; processed by intake-processor (see §2)
└── wiki/                 ← LLM-owned knowledge layer
    ├── index.md          ← catalog of every page (you maintain)
    ├── log.md            ← chronological op log (you append)
    ├── hotcache.md       ← 5–8 most recently touched pages (you maintain; see §5.3)
    ├── projects/         ← initiative pages
    ├── people/           ← person & org pages (CRM-shaped)
    ├── knowledge/        ← concept & research pages
    │   ├── Courses/      ← per-course notes
    │   └── Research/     ← topic deep-dives
    ├── content/          ← drafts, talk tracks, post outlines
    ├── events/           ← per-event notes
    ├── ideas/            ← automation & product ideas backlog
    ├── reading/          ← read/watch list + per-source notes
    ├── reports/          ← finished deliverables (.docx, .pdf)
    ├── synthesis/        ← cross-cutting LLM-generated pages
    └── digest/           ← daily intake digests + end-of-day recaps
```

## 2. The intake zone

`daily-intake/` is processed by the `intake-processor` subagent (`.claude/agents/daily-ingest.md`). The current workflow:

1. Routes every bullet to its wiki destination using the user's verbatim phrasing.
2. Writes a single daily digest at `wiki/digest/<date>-intake-digest.md` with Urgent + Outstanding action items, and the raw notes appended verbatim at the bottom.
3. Deletes the original intake file from `daily-intake/` once the digest is verified written.
4. Seeds the next day's stub at `daily-intake/<next-day>.md` with the Outstanding Action Items carried over.

Two binding principles: never alter the user's words inside the `## Raw Notes (original, verbatim)` block of the digest; never paraphrase their phrasing when appending bullets into wiki pages.

## 3. What each wiki folder is for

- **projects/** — state of an initiative (status, next actions, decisions, related people).
- **people/** — who someone is and the context with them (CRM-shaped: role, last touchpoint, follow-ups).
- **knowledge/** — durable subject matter. Courses (per-course notes) + Research (topic deep-dives).
- **content/** — drafts and reusable creative material (blog, social, talks, demos).
- **events/** — per-event notes. Use `events/Template.md`. Cross-link people → `people/`, ideas surfaced → `ideas/`.
- **ideas/** — backlog of automation & product ideas. Triage weekly: ripe → `projects/`; stale → archive.
- **reading/** — read/watch queue + per-source annotated pages.
- **reports/** — finished exported deliverables. Don't edit directly.
- **synthesis/** — cross-cutting LLM-generated pages (comparisons, theses, briefings).
- **digest/** — daily intake digests (from `intake-processor`) and end-of-day recaps (from `event-recap`).

## 4. Page conventions

### 4.1 Filenames

- **People**: `Firstname Lastname.md`, or `Firstname.md` for unambiguous teammates. Promote to full name if a collision appears.
- **Other pages**: `Title-Case-With-Hyphens.md`. Match existing names.
- **Sources**: short descriptive name — `Anthropic-Managed-Agents.md`, `GEPA-Paper.md`.

### 4.2 Wikilinks

Use **bare filenames**: `[[Project-Name]]`. Obsidian resolves these vault-wide. Use the path form only on name collisions.

### 4.3 Frontmatter

Every page opens with these seven fields (the vault default — match Obsidian's Property panel):

```yaml
---
title: Human-readable title (usually matches the H1).
source: Primary source URL if anchored to one. Empty for pure entity/concept pages.
author: <user>                       # override only for genuinely external authorship
published: 2026-05-06                # ISO date for things-with-a-pub-date; empty otherwise
created: 2026-05-08                  # ISO date page was added to wiki
description: One-line summary (matches wiki/index.md entry).
tags: [<1-5 short kebab-case tags>]
---
```

Append type/status/updated and entity-specific fields below the seven defaults:

```yaml
type: project | person | concept | course | event | idea | content | reading | synthesis | report
status: active | paused | planning | idea | done | archived   # for projects / ideas
updated: 2026-05-08
```

Person pages: also `org` and `relationship` (`internal-team`, `partner`, `community`, `event-contact`, `other`).
Event pages: also `event_date` and `role` (`attendee`, `speaker`, `judge`, `host`, `sponsor`).

Seven defaults are mandatory on any new page; backfill when editing an old page that's missing them.

**YAML quoting gotcha.** Wrap any string containing `: ` (colon-space) in double quotes, or Obsidian renders the page as Invalid (it parses as a nested mapping). Easier escape: rephrase to drop the colon — use ` — ` or `. ` instead.

### 4.4 Page sections

Top: **What is this** (1–2 sentences). **Why it matters / current state** (for projects: status & next action; for people: working context; for concepts: one-paragraph definition). **Body** (per-type template below). Always close with **Related** (`[[wikilinks]]`) and **Sources**.

### 4.5 Templates per type

- **Project**: Use `wiki/projects/Template.md`. Sections in order: `## Goal` · `## Status` · `## Action items` (with `### Urgent` / `### Do` / `### Do eventually` sub-buckets) · `## Completed` · `## Plans for automation` (omit if no automation work) · `## Additional notes` (with `### Decisions` for timestamped log entries, `### Open questions`, and other sub-headings as needed) · `## Related resources`. Priority bucket rule: Urgent = in `priorities.md` urgent list / has a deadline this week / explicitly marked urgent; Do = near-term scheduled (next 2–4 weeks); Do eventually = backlog / no deadline. Default to Do when unclear.
- **Person**: Use `wiki/people/Template.md`. One-line who-they-are · frontmatter (role/org/relationship) · Working Together On · Recent Touchpoints (timestamped) · Follow-ups · Notes · Related · Sources.
- **Concept / Research**: Definition · Key Claims (each cited) · Open Questions · Related Concepts · Related People · Sources.
- **Course**: Name & link · Status · Key Concepts (promote substantial ones to their own page) · Notes by module · Quotes · Related People · Related · Sources.
- **Event**: Use `wiki/events/Template.md`. Always: TL;DR · People to Follow Up With (with priority) · Notable Talks/Projects/Conversations · Post Angle · Related · Sources.
- **Reading (per-source)**: Source URL · `type: reading` · TL;DR (3 sentences) · Key Claims · Quotes · Implications · Related · Sources.
- **Synthesis**: Question/thesis · Argument · Evidence (`[[linked]]`) · Counter-evidence · Open Questions · Related.

## 5. Operations

### 5.1 Ingest

When the user pastes a URL, transcript, image, or asks you to ingest a source:

1. Read the source carefully (fetch URLs, view images).
2. Discuss takeaways before writing — propose where it should land, invite redirect.
3. Substantive sources → `wiki/reading/<source>.md`. Trivially short clippings can be inline citations on existing pages.
4. Update related entity/concept pages (one source typically touches 5–15). Add new pages where the source surfaces a new person/concept/idea.
5. Flag contradictions — note both with dates and citations, tell the user. Don't silently overwrite.
6. Update `wiki/index.md` and append to `wiki/log.md`.

For **daily intake files** specifically (§2): the `intake-processor` subagent owns ingestion end-to-end.

### 5.2 Query

Five-step retrieval, in order — escalate only if the prior step doesn't surface the answer. Stop early.

1. **Hot cache** — `wiki/hotcache.md`. Most "what was I just working on" questions land here.
2. **Master index** — `wiki/index.md` is the global map.
3. **Domain sub-index** — jump to the relevant category section in `index.md`; drop into `wiki/<folder>/` for sub-domains.
4. **Grep** — `wiki/`-wide keyword search. Specific phrasing first, then loosen. Always grep — never invent.
5. **Page limit** — no more than 8 pages per query. If the answer isn't there, ask a crisp clarifying question or report plainly that the wiki doesn't have it.

After answering: cite by `[[wikilink]]`; offer to file as `wiki/synthesis/` if it spans multiple sources; update the hot cache; append a `query` log entry if substantive.

### 5.3 Hot cache maintenance

`wiki/hotcache.md` — sliding window of the **5–8 most recently touched pages**, ≤500 chars body. Format: `- [[Page-Name]] — short reason (op + date).` Whenever you write to or substantially read a wiki page, prepend its wikilink and trim the bottom. No per-edit confirmation. Don't grow it into a log — chronology lives in `wiki/log.md`.

### 5.4 Lint

On request or proactively after ~10 ingests. Look for: contradictions; stale claims; orphan pages (no inbound links); oversized pages (>~600 lines); concepts mentioned repeatedly without their own page; missing frontmatter; data gaps fillable by a quick web search or queued reading item.

Surface as a numbered list with proposed fixes. Propose → confirm → apply → log.

## 6. log.md format

Append-only. Newest at top. Header is grep-parseable (`grep "^## \[" wiki/log.md`):

```
## [YYYY-MM-DD] op | Title

- One-line summary.
- Pages touched: [[Page-A]], [[Page-B]].
- Notable: anything worth remembering.
```

`op` ∈ `ingest | query | synthesis | lint | restructure | decision`.

## 7. index.md format

Catalog organized by category (matches `wiki/` subfolders). Each entry: `- [[Page-Name]] — one-line summary.` Update on every ingest, page creation, and lint.

## 8. Domain notes for your work

> Fill this in with the vocabulary, recurring people, source-routing rules, and instincts specific to your domain. This is the section that makes the wiki "yours" rather than generic.

**Role.** *[Your role and primary domains. The kinds of work you do.]*

**Primary collaborators.** *[Names you use first-name-only without ambiguity. The assistant defaults to this list before asking who you mean.]*

**Recurring vocabulary.** *[Project codenames, internal jargon, acronyms specific to your work. Add new terms here as they emerge.]*

**Source-type routing.** *[Where different inputs land. Example: "Papers/articles → reading/. Meeting notes → relevant project page. Slack threads → person page or project page depending on content."]*

**Instincts to keep on.** *[Standing tasks the assistant should always run. Example: "Every new person → flag if podcast guest, partnership lead, or talent. Every recurring concept → candidate for a knowledge/Research/ page."]*

**Output formats you like.** *[Markdown by default; tables for structured analysis; etc.]*

## 9. Bias toward

- More pages, smaller pages. One per person/project/concept/event. Cross-link aggressively.
- Keeping the index current.
- Logging every operation.
- Asking before destructive changes (renames, deletes, large rewrites).
- Surfacing contradictions and stale claims.
- Filing answers back as `wiki/synthesis/` so good work doesn't disappear into chat.

## 10. Don'ts

- Don't invent facts. Say so + offer to look up.
- Don't reorganize folders without proposing first.
- Don't delete pages silently — archive or annotate as deprecated.
- Don't write the wiki without keeping `index.md` and `log.md` in sync.
