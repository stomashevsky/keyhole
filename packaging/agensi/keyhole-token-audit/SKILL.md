---
name: keyhole-token-audit
description: "Audit token usage in Claude Code and Codex CLI sessions: estimated tokens per tool and command, recorded usage, calls that returned oversized output, and a local HTML timeline of any session. Use when a session got expensive or slow, the context window fills up too fast, the person wants to reduce token usage, or to see what an agent actually did or was shown."
license: MIT
compatibility: "Needs python3 (standard library only, no network). Reads Claude Code and Codex CLI session journals on the same machine."
version: 0.6.3
summary: "Find out why Claude Code or Codex burns through tokens: usage per tool and command, oversized outputs, and any session as an offline timeline."
tags: [claude-code, codex, token-usage, token-optimization, context-window, cost, debugging]
keywords: [token usage, reduce tokens, save tokens, context window, claude code cost, claude code usage, codex usage, tool output, session viewer]
use_cases:
  - "Find out why Claude Code or Codex burns through tokens in long sessions"
  - "See which tools and commands fill the context window, and by how much"
  - "Catch whole-file reads, grep dumps and unscaled screenshots that waste context"
  - "Compare token usage of Claude Code and Codex sessions in one repository"
  - "Open the costliest session as a timeline to see exactly what the agent was shown"
docs_url: https://github.com/stomashevsky/keyhole
---

# Audit context use

This skill's folder is the directory that holds this SKILL.md. Resolve it from this file's
real location, not from a guessed environment variable. Two scripts live there:
[report.py](tools/report.py) measures and [view.py](tools/view.py) reads. Both need only
python3: no packages, no network requests. Nothing here installs a hook: the report imports
hooks/guard.py only to replay its limits against past calls.

## Measure

~~~bash
python3 "<skill-dir>/tools/report.py" --project "<repository>" --agent both
python3 "<skill-dir>/tools/report.py" --project "<repository>" --agent codex -n 5
python3 "<skill-dir>/tools/report.py" "<session.jsonl>" --json --output /tmp/keyhole-report.json
~~~

Use the actual project path. Default discovery selects the largest five sessions per
agent. Reports stay local; do not upload session transcripts or report artifacts.

Keep these distinctions in the answer:
- Tool text sizes are chars/4 estimates; images are separate counts, never priced.
- Recorded usage includes repeated context. Cached input is not additional Codex input;
  retain each host's field meanings rather than combining them.
- The narrow column counts calls that the bundled limits would have refused as unbounded:
  a file read over 500 lines without offset or limit, grep or rg with no output limiter,
  cat-style commands over 500 lines, screenshots without an explicit scale or several in
  one batch. The limits are in keyhole.default.json, and a project can override them in
  .claude/keyhole.json or .agents/keyhole.json. The cut column counts results the host
  itself truncated.
- Would-narrow counts replay the limits against current files. They are not avoided
  tokens or a savings percentage: a narrowed call is followed by a narrower one.
- Code-mode results belong to the outer wrapper. Do not attribute them to guessed inner
  tools. Report malformed records, missing pairs or unsupported formats.

When suggesting changes, compare comparable completed tasks. Point at the tools and
commands that dominate, and at concrete habits that shrink them: read with a line range,
pipe long command output through head, tail or grep, take one screenshot at a time.

## Read a session

~~~bash
python3 "<skill-dir>/tools/view.py" --project "<repository>" --list
python3 "<skill-dir>/tools/view.py" --project "<repository>" -n 1 --open
python3 "<skill-dir>/tools/view.py" "<session.jsonl>" --max-chars 0
python3 "<skill-dir>/tools/view.py" --serve --project "<repository>"   # picker, stays running
~~~

When the person has not named a session, run `--list` first and show them the candidates
with their date, size and opening line, rather than guessing. `--largest` ranks by size the
way the report does, so a session the report flagged is easy to open. Pass `--open` when
the person is at this machine; leave it off when you are only preparing a file.

`--serve` is for the person, not for you: start it in the background, hand over the printed
URL, and say it stops with Ctrl-C. It listens on 127.0.0.1 only and blocks until stopped,
so never run it in the foreground of a turn.

The page carries the full text of everything the agent read and wrote, including secrets
that reached tool output. Keep it local: do not upload it, attach it to an issue, or commit
it. Hand the path to the person rather than reading the page back into a session.

- Every journal record is either an event on the page or counted in the closing "records
  not shown" line. `--max-chars` clips each event, 4000 characters by default; `0` keeps
  every character.
- Images are a marker, never base64. Codex `event_msg` records are skipped because they
  mirror response items already on the page.
- This is the local journal, not the wire. The system prompt, tool definitions and cache
  points are not recorded in these files, so do not describe them from the page.
