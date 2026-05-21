---
description: Example slash command. Replace with your own.
---

# /example

This is a minimal slash-command template. Slash commands live in `.claude/commands/<name>.md` and become invokable as `/<name>` in Claude Code.

The frontmatter `description` is what shows up in the command picker. The body is the prompt Claude runs when you invoke the command. You can reference files, ask for arguments, or chain tool calls — same as any other prompt.

## What this command would do

*[Replace this section with the actual instructions for your command. Example: "Read today's date, then summarize the most recent file in obsidian-brain/wiki/digest/ and post it to my Slack DM."]*

## Arguments (optional)

Claude Code passes any text after the command name as `$ARGUMENTS`. You can reference it like:

> Process the file `$ARGUMENTS` and report the count of action items found.

Delete this file once you've written your own commands.
