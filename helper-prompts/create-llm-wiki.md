# Prompt: Set up an LLM-maintained wiki (second brain)

**How to use this file.** Copy this entire document into a fresh LLM coding agent (Claude Code, OpenAI Codex, OpenCode / Pi, Gemini CLI, etc.), pointed at an empty directory where you want your second brain to live. It has two parts:

- **Part 1 — The pattern.** Andrej Karpathy's *LLM Wiki* idea file, verbatim. This is the *why*. Read it first so you understand the philosophy you're instantiating.
- **Part 2 — The build.** Concrete instructions to scaffold *this exact directory structure* and its conventions. This is the *what*. Execute it.

Your job as the agent: read Part 1 to absorb the pattern, then build the structure in Part 2 exactly, then stop and walk me through it so we can co-evolve the schema together. Don't fill in my personal content — scaffold the skeleton with stubs and placeholders, then hand back to me.

---

# Part 1 — The pattern (Andrej Karpathy's "LLM Wiki")

> The following is reproduced verbatim. It describes the *idea*, not a specific implementation. Part 2 is one concrete instantiation of it.

> # LLM Wiki
>
> A pattern for building personal knowledge bases using LLMs.
>
> This is an idea file, it is designed to be copy pasted to your own LLM Agent (e.g. OpenAI Codex, Claude Code, OpenCode / Pi, or etc.). Its goal is to communicate the high level idea, but your agent will build out the specifics in collaboration with you.
>
> ## The core idea
>
> Most people's experience with LLMs and documents looks like RAG: you upload a collection of files, the LLM retrieves relevant chunks at query time, and generates an answer. This works, but the LLM is rediscovering knowledge from scratch on every question. There's no accumulation. Ask a subtle question that requires synthesizing five documents, and the LLM has to find and piece together the relevant fragments every time. Nothing is built up. NotebookLM, ChatGPT file uploads, and most RAG systems work this way.
>
> The idea here is different. Instead of just retrieving from raw documents at query time, the LLM **incrementally builds and maintains a persistent wiki** — a structured, interlinked collection of markdown files that sits between you and the raw sources. When you add a new source, the LLM doesn't just index it for later retrieval. It reads it, extracts the key information, and integrates it into the existing wiki — updating entity pages, revising topic summaries, noting where new data contradicts old claims, strengthening or challenging the evolving synthesis. The knowledge is compiled once and then *kept current*, not re-derived on every query.
>
> This is the key difference: **the wiki is a persistent, compounding artifact.** The cross-references are already there. The contradictions have already been flagged. The synthesis already reflects everything you've read. The wiki keeps getting richer with every source you add and every question you ask.
>
> You never (or rarely) write the wiki yourself — the LLM writes and maintains all of it. You're in charge of sourcing, exploration, and asking the right questions. The LLM does all the grunt work — the summarizing, cross-referencing, filing, and bookkeeping that makes a knowledge base actually useful over time. In practice, I have the LLM agent open on one side and Obsidian open on the other. The LLM makes edits based on our conversation, and I browse the results in real time — following links, checking the graph view, reading the updated pages. Obsidian is the IDE; the LLM is the programmer; the wiki is the codebase.
>
> This can apply to a lot of different contexts. A few examples:
>
> - **Personal**: tracking your own goals, health, psychology, self-improvement — filing journal entries, articles, podcast notes, and building up a structured picture of yourself over time.
> - **Research**: going deep on a topic over weeks or months — reading papers, articles, reports, and incrementally building a comprehensive wiki with an evolving thesis.
> - **Reading a book**: filing each chapter as you go, building out pages for characters, themes, plot threads, and how they connect. By the end you have a rich companion wiki. Think of fan wikis like [Tolkien Gateway](https://tolkiengateway.net/wiki/Main_Page) — thousands of interlinked pages covering characters, places, events, languages, built by a community of volunteers over years. You could build something like that personally as you read, with the LLM doing all the cross-referencing and maintenance.
> - **Business/team**: an internal wiki maintained by LLMs, fed by Slack threads, meeting transcripts, project documents, customer calls. Possibly with humans in the loop reviewing updates. The wiki stays current because the LLM does the maintenance that no one on the team wants to do.
> - **Competitive analysis, due diligence, trip planning, course notes, hobby deep-dives** — anything where you're accumulating knowledge over time and want it organized rather than scattered.
>
> ## Architecture
>
> There are three layers:
>
> **Raw sources** — your curated collection of source documents. Articles, papers, images, data files. These are immutable — the LLM reads from them but never modifies them. This is your source of truth.
>
> **The wiki** — a directory of LLM-generated markdown files. Summaries, entity pages, concept pages, comparisons, an overview, a synthesis. The LLM owns this layer entirely. It creates pages, updates them when new sources arrive, maintains cross-references, and keeps everything consistent. You read it; the LLM writes it.
>
> **The schema** — a document (e.g. CLAUDE.md for Claude Code or AGENTS.md for Codex) that tells the LLM how the wiki is structured, what the conventions are, and what workflows to follow when ingesting sources, answering questions, or maintaining the wiki. This is the key configuration file — it's what makes the LLM a disciplined wiki maintainer rather than a generic chatbot. You and the LLM co-evolve this over time as you figure out what works for your domain.
>
> ## Operations
>
> **Ingest.** You drop a new source into the raw collection and tell the LLM to process it. An example flow: the LLM reads the source, discusses key takeaways with you, writes a summary page in the wiki, updates the index, updates relevant entity and concept pages across the wiki, and appends an entry to the log. A single source might touch 10-15 wiki pages. Personally I prefer to ingest sources one at a time and stay involved — I read the summaries, check the updates, and guide the LLM on what to emphasize. But you could also batch-ingest many sources at once with less supervision. It's up to you to develop the workflow that fits your style and document it in the schema for future sessions.
>
> **Query.** You ask questions against the wiki. The LLM searches for relevant pages, reads them, and synthesizes an answer with citations. Answers can take different forms depending on the question — a markdown page, a comparison table, a slide deck (Marp), a chart (matplotlib), a canvas. The important insight: **good answers can be filed back into the wiki as new pages.** A comparison you asked for, an analysis, a connection you discovered — these are valuable and shouldn't disappear into chat history. This way your explorations compound in the knowledge base just like ingested sources do.
>
> **Lint.** Periodically, ask the LLM to health-check the wiki. Look for: contradictions between pages, stale claims that newer sources have superseded, orphan pages with no inbound links, important concepts mentioned but lacking their own page, missing cross-references, data gaps that could be filled with a web search. The LLM is good at suggesting new questions to investigate and new sources to look for. This keeps the wiki healthy as it grows.
>
> ## Indexing and logging
>
> Two special files help the LLM (and you) navigate the wiki as it grows. They serve different purposes:
>
> **index.md** is content-oriented. It's a catalog of everything in the wiki — each page listed with a link, a one-line summary, and optionally metadata like date or source count. Organized by category (entities, concepts, sources, etc.). The LLM updates it on every ingest. When answering a query, the LLM reads the index first to find relevant pages, then drills into them. This works surprisingly well at moderate scale (~100 sources, ~hundreds of pages) and avoids the need for embedding-based RAG infrastructure.
>
> **log.md** is chronological. It's an append-only record of what happened and when — ingests, queries, lint passes. A useful tip: if each entry starts with a consistent prefix (e.g. `## [2026-04-02] ingest | Article Title`), the log becomes parseable with simple unix tools — `grep "^## \[" log.md | tail -5` gives you the last 5 entries. The log gives you a timeline of the wiki's evolution and helps the LLM understand what's been done recently.
>
> ## Optional: CLI tools
>
> At some point you may want to build small tools that help the LLM operate on the wiki more efficiently. A search engine over the wiki pages is the most obvious one — at small scale the index file is enough, but as the wiki grows you want proper search. [qmd](https://github.com/tobi/qmd) is a good option: it's a local search engine for markdown files with hybrid BM25/vector search and LLM re-ranking, all on-device. It has both a CLI (so the LLM can shell out to it) and an MCP server (so the LLM can use it as a native tool). You could also build something simpler yourself — the LLM can help you vibe-code a naive search script as the need arises.
>
> ## Tips and tricks
>
> - **Obsidian Web Clipper** is a browser extension that converts web articles to markdown. Very useful for quickly getting sources into your raw collection.
> - **Download images locally.** In Obsidian Settings → Files and links, set "Attachment folder path" to a fixed directory (e.g. `raw/assets/`). Then in Settings → Hotkeys, search for "Download" to find "Download attachments for current file" and bind it to a hotkey (e.g. Ctrl+Shift+D). After clipping an article, hit the hotkey and all images get downloaded to local disk. This is optional but useful — it lets the LLM view and reference images directly instead of relying on URLs that may break. Note that LLMs can't natively read markdown with inline images in one pass — the workaround is to have the LLM read the text first, then view some or all of the referenced images separately to gain additional context. It's a bit clunky but works well enough.
> - **Obsidian's graph view** is the best way to see the shape of your wiki — what's connected to what, which pages are hubs, which are orphans.
> - **Marp** is a markdown-based slide deck format. Obsidian has a plugin for it. Useful for generating presentations directly from wiki content.
> - **Dataview** is an Obsidian plugin that runs queries over page frontmatter. If your LLM adds YAML frontmatter to wiki pages (tags, dates, source counts), Dataview can generate dynamic tables and lists.
> - The wiki is just a git repo of markdown files. You get version history, branching, and collaboration for free.
>
> ## Why this works
>
> The tedious part of maintaining a knowledge base is not the reading or the thinking — it's the bookkeeping. Updating cross-references, keeping summaries current, noting when new data contradicts old claims, maintaining consistency across dozens of pages. Humans abandon wikis because the maintenance burden grows faster than the value. LLMs don't get bored, don't forget to update a cross-reference, and can touch 15 files in one pass. The wiki stays maintained because the cost of maintenance is near zero.
>
> The human's job is to curate sources, direct the analysis, ask good questions, and think about what it all means. The LLM's job is everything else.
>
> The idea is related in spirit to Vannevar Bush's Memex (1945) — a personal, curated knowledge store with associative trails between documents. Bush's vision was closer to this than to what the web became: private, actively curated, with the connections between documents as valuable as the documents themselves. The part he couldn't solve was who does the maintenance. The LLM handles that.
>
> ## Note
>
> This document is intentionally abstract. It describes the idea, not a specific implementation. The exact directory structure, the schema conventions, the page formats, the tooling — all of that will depend on your domain, your preferences, and your LLM of choice. Everything mentioned above is optional and modular — pick what's useful, ignore what isn't. For example: your sources might be text-only, so you don't need image handling at all. Your wiki might be small enough that the index file is all you need, no search engine required. You might not care about slide decks and just want markdown pages. You might want a completely different set of output formats. The right way to use this is to share it with your LLM agent and work together to instantiate a version that fits your needs. The document's only job is to communicate the pattern. Your LLM can figure out the rest.

---

# Part 2 — Build this exact structure

You are instantiating the pattern above as a **personal / executive-assistant second brain**. The three layers map like this:

- **Raw sources** → `knowledge-base/daily-intake/` (braindumps) plus any URLs / transcripts / files I paste into a session.
- **The wiki** → `knowledge-base/wiki/` — the LLM-owned knowledge layer.
- **The schema** → `knowledge-base/CLAUDE.md` (the wiki schema) and the top-level `claude.md` (operating instructions). On Codex / other agents, mirror these into `AGENTS.md`.

Create the directories and stub files below **exactly**. Use placeholders for my personal content — do not invent facts about me.

## 2.1 Root layout

```
.
├── claude.md          ← operating instructions the agent reads first every session
├── me.md              ← who I am, how I work, what I want from the assistant
├── team.md            ← people I work with (roster only; deep context lives in the wiki)
├── work.md            ← scope of my role
├── priorities.md      ← active priorities (auto-refreshed by the daily-intake agent)
├── projects.md        ← all active initiatives at a glance
├── README.md          ← what this repo is + first-run steps
├── .gitignore         ← ignores .env, secrets, .DS_Store, etc.
├── .claude/           ← agent config: agents/, commands/, skills/, scripts/
└── knowledge-base/    ← the Obsidian vault (the wiki — see its CLAUDE.md for the schema)
```

The five primer files (`me`, `team`, `work`, `priorities`, `projects`) are the **fast cache** for context. The `knowledge-base/` vault is the **deep store**. When the primers and the vault disagree, the vault wins — reconcile by updating the primer.

## 2.2 Vault layout

```
knowledge-base/
├── CLAUDE.md             ← the schema (operating rules for the wiki)
├── HOME.md               ← human-facing dashboard
├── daily-intake/         ← raw braindumps; processed by the intake agent
└── wiki/                 ← LLM-owned knowledge layer
    ├── index.md          ← catalog of every page (maintain on every change)
    ├── log.md            ← chronological op log (append-only, newest on top)
    ├── hotcache.md       ← 5–8 most recently touched pages (sliding window)
    ├── projects/         ← initiative pages
    ├── people/           ← person & org pages (CRM-shaped)
    ├── knowledge/        ← concept & research pages
    │   ├── Courses/      ← per-course notes
    │   ├── Reading/      ← read/watch list + per-source notes
    │   └── Research/     ← topic deep-dives
    ├── events/           ← per-event notes
    ├── ideas/            ← automation & product ideas backlog
    ├── synthesis/        ← cross-cutting LLM-generated pages
    └── digest/           ← daily intake digests + end-of-day recaps
```

Put a `.gitkeep` in every otherwise-empty folder so the structure survives in git.

## 2.3 What to put in each scaffolded file

Create these with real, usable skeletons (not just empty files):

- **`claude.md`** (root) — operating instructions. State: read this first every session; the 5 primers are the fast cache and the vault is the deep store; routine internal wiki edits are OK without asking, but always draft-and-ask before anything external (Slack / email / posts), anything that creates a commitment with another human, or anything that costs money; lead a morning session with a short "morning pulse" (today's commitments, aging priorities, unprocessed intake, top 3 moves); adapt voice to the channel when drafting. Keep it tight.
- **`me.md`** — sections: *Who I am*, *Background*, *How I like to work*, *What I'm focused on right now*. All placeholders in `*[italics]*` for me to fill.
- **`team.md`** — roster only, grouped by function. Each person one line with a `[[Firstname]]` wikilink. Note deep context lives at `knowledge-base/wiki/people/<Firstname>.md`.
- **`work.md`** — my role broken into 2–4 dimensions, each a placeholder paragraph. Close with: "If a request doesn't fit a dimension, flag it."
- **`priorities.md`** — a *Highest-priority right now* synthesis block (1-line prose), then one section per project category with **urgent items only**. Note it's auto-refreshed by the intake agent and mirrors `wiki/projects/`.
- **`projects.md`** — a table: Project · Category · Status · Next action · Owner · Risk. One placeholder row using a `[[Example-Project]]` wikilink.
- **`README.md`** — what this repo is, the root layout, and first-run steps (fill in primers, open in your agent, read the wiki schema, pick project categories). Plus a "secrets go in `.env` / a gitignored secret store, never in tracked files" note.
- **`.gitignore`** — ignore `.env`, `.DS_Store`, and any `*secrets*` / webhook-config files.
- **`knowledge-base/CLAUDE.md`** — the full wiki schema (§2.4–§2.7 below codify what it must contain).
- **`knowledge-base/HOME.md`** — a human-facing dashboard with an *Active projects* table and a *People in motion* table, each wrapped in `<!-- vault:active-projects -->` / `<!-- vault:key-contacts -->` HTML-comment marker pairs so an agent can auto-update inside them, plus a free-form "things I pinned myself" section outside the markers.
- **`knowledge-base/wiki/index.md`** — the catalog, with one `##` section per wiki subfolder (Projects, People, Knowledge → Courses / Reading / Research, Events, Ideas, Synthesis, Digests), each empty under a one-line description.
- **`knowledge-base/wiki/log.md`** — append-only op log; seed it with one entry recording this scaffolding.
- **`knowledge-base/wiki/hotcache.md`** — empty sliding-window stub with a one-line explanation of the format.
- **`Template.md`** files in `wiki/projects/`, `wiki/people/`, and `wiki/events/` matching the per-type templates in §2.6.

## 2.4 Frontmatter schema

Every wiki page opens with these **seven mandatory fields** (they mirror Obsidian's Property panel):

```yaml
---
title: Human-readable title (usually matches the H1).
source: Primary source URL if the page is anchored to one; empty for pure entity/concept pages.
author: <user>                # override only for genuinely external authorship
published: 2026-05-06         # ISO date for things with a pub date; empty otherwise
created: 2026-05-08           # ISO date the page was added to the wiki
description: One-line summary (matches the wiki/index.md entry).
tags: [<1-5 short kebab-case tags>]
---
```

Append below the seven defaults as needed:

```yaml
type: project | person | concept | course | event | idea | reading | synthesis
status: active | paused | planning | idea | done | archived    # projects / ideas
updated: 2026-05-08
```

Per-type extras: **person** pages add `org` and `relationship` (`internal-team` | `partner` | `community` | `event-contact` | `other`); **event** pages add `event_date` and `role` (`attendee` | `speaker` | `judge` | `host` | `sponsor`).

**YAML quoting gotcha:** wrap any string containing `: ` (colon-space) in double quotes, or rephrase to drop the colon (use ` — ` or `. `) — otherwise Obsidian parses it as a nested mapping and marks the page Invalid.

## 2.5 Naming & linking conventions

- **People:** `Firstname Lastname.md`, or `Firstname.md` for unambiguous teammates; promote to full name on a collision.
- **Other pages:** `Title-Case-With-Hyphens.md`.
- **Sources:** short descriptive name — `Anthropic-Managed-Agents.md`, `GEPA-Paper.md`.
- **Wikilinks:** bare filenames — `[[Project-Name]]`. Use the path form only on collisions. Cross-link aggressively.

## 2.6 Page templates per type

Bake these into the schema (and the `Template.md` files where noted):

- **Project** (`projects/Template.md`): `## Goal` · `## Status` · `## Action items` (sub-buckets `### Urgent` / `### Do` / `### Do eventually`) · `## Completed` · `## Plans for automation` (omit if none) · `## Additional notes` (with `### Decisions` for timestamped entries, `### Open questions`) · `## Related resources`. Bucket rule: **Urgent** = on the priorities urgent list / deadline this week / explicitly urgent; **Do** = scheduled next 2–4 weeks; **Do eventually** = backlog. Default to Do when unclear.
- **Person** (`people/Template.md`): one-line who-they-are · frontmatter (role / org / relationship) · Working Together On · Recent Touchpoints (timestamped) · Follow-ups · Notes · Related · Sources.
- **Concept / Research:** Definition · Key Claims (each cited) · Open Questions · Related Concepts · Related People · Sources.
- **Course:** Name & link · Status · Key Concepts · Notes by module · Quotes · Related People · Related · Sources.
- **Event** (`events/Template.md`): TL;DR · People to Follow Up With (with priority) · Notable Talks / Projects / Conversations · Post Angle · Related · Sources.
- **Reading (per-source):** Source URL · `type: reading` · TL;DR (3 sentences) · Key Claims · Quotes · Implications · Related · Sources.
- **Synthesis:** Question / thesis · Argument · Evidence (`[[linked]]`) · Counter-evidence · Open Questions · Related.

Every page opens with *What is this* (1–2 sentences) and *Why it matters / current state*, and closes with **Related** (`[[wikilinks]]`) and **Sources**.

## 2.7 Operations to encode in the schema

- **Ingest.** Read the source carefully (fetch URLs, view images) → discuss takeaways before writing, propose where it lands → substantive sources become `wiki/knowledge/Reading/<source>.md` (trivially short clippings can be inline citations) → update the 5–15 entity / concept pages it touches, adding new pages for new people / concepts / ideas → **flag contradictions** (note both with dates + citations; never silently overwrite) → update `index.md` and append to `log.md`.
- **Query.** Five-step retrieval, stop early: (1) `hotcache.md`, (2) `index.md`, (3) the relevant `index.md` section / `wiki/<folder>/`, (4) grep the wiki (specific phrasing first — always grep, never invent), (5) cap at 8 pages, then ask a crisp question or say plainly the wiki doesn't have it. After answering: cite with `[[wikilinks]]`, offer to file multi-source answers into `synthesis/`, update the hot cache, append a `query` log entry if substantive.
- **Lint.** On request or after ~10 ingests. Hunt: contradictions, stale claims, orphan pages (no inbound links), oversized pages (>~600 lines), recurring concepts lacking their own page, missing frontmatter, data gaps fillable by a quick web search. Surface as a numbered list → confirm → apply → log.
- **Hot cache** (`hotcache.md`): sliding window of the 5–8 most recently touched pages, ≤500 chars. Format `- [[Page-Name]] — short reason (op + date).` Prepend on write, trim the bottom; don't let it grow into a log.
- **Log** (`log.md`): append-only, newest on top, grep-parseable header `## [YYYY-MM-DD] op | Title` where `op ∈ ingest | query | synthesis | lint | restructure | decision`. Body: one-line summary · `Pages touched:` · `Notable:`.
- **Index** (`index.md`): catalog by category (matching the `wiki/` subfolders); one entry per page `- [[Page-Name]] — one-line summary.`; update on every ingest, page creation, and lint.

**Bias toward:** more pages, smaller pages; aggressive cross-linking; keeping the index current; logging every op; asking before destructive changes (renames, deletes, big rewrites); surfacing contradictions; filing good answers back as `synthesis/` so they don't vanish into chat. **Don't:** invent facts, reorganize folders without proposing first, delete pages silently (archive / annotate instead), or write the wiki without keeping `index.md` and `log.md` in sync.

## 2.8 Build checklist (do these in order)

1. Create the root layout (§2.1) and the vault layout (§2.2), with `.gitkeep` in empty folders.
2. Write the scaffolded files (§2.3) with usable skeletons + `*[placeholders]*` — no invented personal content.
3. Write `knowledge-base/CLAUDE.md` so it fully codifies §2.4–§2.7 (frontmatter, naming, templates, operations, biases, don'ts). This file is what turns you into a disciplined wiki maintainer rather than a generic chatbot.
4. Seed `index.md` (empty categories), `log.md` (one entry recording this scaffold), and `hotcache.md` (empty stub).
5. `git init` if not already a repo — the wiki is a git repo of markdown files; version history comes free.
6. **Stop and report.** Print the tree you created and a short "here's what each piece does." Then ask me to (a) fill in the primers, and (b) tell you my project categories and domain vocabulary so you can complete the "domain notes" section of the schema (the part that makes the wiki *mine* rather than generic).

---

# Part 3 — After scaffolding: co-evolve with me

Once the skeleton exists, we work the loop together: I curate sources and ask questions; you do all the reading, summarizing, cross-referencing, filing, and bookkeeping. As we discover what works for my domain, **update the schema (`knowledge-base/CLAUDE.md`) first**, then mirror any operating-mode changes into the root `claude.md`. The schema is a living config file — that's the whole point. The wiki keeps getting richer with every source I add and every question I ask, and you keep it maintained because the cost of maintenance, for you, is near zero.
