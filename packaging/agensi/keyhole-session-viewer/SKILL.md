---
name: keyhole-session-viewer
description: "View a finished Claude Code or Codex CLI session as a local HTML timeline: prompts, thinking, tool calls and their output, searchable and offline. Use when reviewing session history, debugging what an agent actually did, or checking what it was actually shown."
license: MIT
compatibility: "Needs python3 (standard library only, no network). Reads Claude Code and Codex CLI session journals on the same machine."
version: 0.6.3
summary: "Session history viewer for Claude Code and Codex: any past session as a searchable, offline HTML timeline of prompts, tool calls and results."
tags: [claude-code, codex, session-viewer, session-history, transcripts, debugging]
keywords: [session viewer, session history, transcript viewer, conversation history, chat history, jsonl viewer, agent debugging, tool calls]
use_cases:
  - "Browse your Claude Code and Codex session history in the browser"
  - "Find where a long session went wrong by reading every prompt, tool call and result in order"
  - "Check what a tool actually returned to the model, not what the terminal showed"
  - "Review an overnight or delegated session without scrolling a terminal"
docs_url: https://github.com/stomashevsky/keyhole
---

# Read a session

Run [view.py](tools/view.py) from this skill's folder: the directory that holds this
SKILL.md. Resolve it from this file's real location, not from a guessed environment
variable. It needs only python3: no packages, no network requests.

~~~bash
python3 "<skill-dir>/tools/view.py" --serve --project "<repository>"   # picker, stays running
python3 "<skill-dir>/tools/view.py" --project "<repository>" --list
python3 "<skill-dir>/tools/view.py" --project "<repository>" --agent both
python3 "<skill-dir>/tools/view.py" "<session.jsonl>" --max-chars 0
python3 "<skill-dir>/tools/view.py" --project "<repository>" -n 1 --open
~~~

`--serve` is for the person, not for you: start it in the background, hand over the
printed URL, and say it stops with Ctrl-C. It listens on 127.0.0.1 only and blocks until
stopped, so never run it in the foreground of a turn. The file modes are what you use when
you need a page on disk.

Use the actual project path. Discovery selects the three newest sessions per agent;
`-n` changes how many, `--largest` ranks by size, and explicit JSONL files are useful
for exported or older transcripts. The page goes to the system temporary directory
unless `--output` says otherwise, and the command prints where it landed.

Pass `--open` when the person is at this machine and asked to see a session: the page
opens in their browser and they have nothing to copy. Leave it off when you are only
preparing a file for later.

When the person has not named a session, run `--list` first and show them the candidates
with their date, size and opening line, rather than guessing which one they meant. A
session is named by the first thing they typed in it, or by the slash command they ran.

The page carries the full text of everything the agent read and wrote, including
secrets that reached tool output. Keep it local: do not upload it, attach it to an
issue, or commit it. Hand the path to the person and let them open it, rather than
reading the page back into a session.

Keep these distinctions in the answer:
- Every journal record is either an event on the page or counted in the closing
  "records not shown" line: duplicates, host mirrors, empty or malformed records,
  and record types the reader does not model.
- `--max-chars` clips each event, 4000 characters by default, and a clipped body
  says how much was dropped. `0` keeps every character and can produce a file too
  large to open comfortably.
- Images are a marker, never base64. Claude hook output, MCP status and compaction
  notices are shown; Codex `event_msg` records are skipped because they mirror
  response items already on the page.
- This is the local journal, not the wire. The system prompt, tool definitions and
  cache points are not recorded in these files, so do not describe them from the page.
