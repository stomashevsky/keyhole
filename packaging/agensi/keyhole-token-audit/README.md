# keyhole-token-audit

Find out where your Claude Code and Codex tokens go. keyhole-token-audit reads the local
session journals of Claude Code and Codex CLI and tells you, per tool and per command, how
much text each one poured into the conversation, what the host recorded as usage, and
which calls returned unbounded output. Then it opens any session as an offline HTML
timeline so you can see exactly what the agent was shown.

## What you get

- **A per-tool report.** Calls, estimated text tokens and images for every tool in your
  largest sessions, side by side with the usage the host recorded.
- **Unbounded calls, counted.** Whole-file reads of long files, grep with no limit,
  screenshots with no scale named: the calls that fill a context window fastest.
- **A session timeline.** Every prompt, thinking block, tool call and result in order,
  with a text filter, per-kind toggles and a session picker.
- **Both hosts.** Claude Code and Codex sessions of the same repository in one report,
  with each host's usage fields kept in their own meaning.

Ask your agent "where did the context go in this repo?" or "show me my last session".

## Requirements

- python3. Standard library only: nothing to install, no network requests.
- Claude Code or Codex CLI sessions on the same machine (`~/.claude/projects/` and
  `~/.codex/sessions/`). Other agents' transcripts are not read.

## Install

Unzip so that the `keyhole-token-audit` folder sits in your agent's skills folder:

- Claude Code: `~/.claude/skills/keyhole-token-audit/` (or `.claude/skills/` in a repository)
- Codex CLI: `~/.codex/skills/keyhole-token-audit/`

Start a new session for the agent to pick it up.

## Run it yourself

~~~bash
python3 ~/.claude/skills/keyhole-token-audit/tools/report.py --project . --agent both
python3 ~/.claude/skills/keyhole-token-audit/tools/view.py --project . --largest -n 1 --open
~~~

## Honest numbers

Text sizes are estimates (characters / 4), not billed tokens, and images are counted, not
priced. Unbounded-call counts are not a savings figure: a narrowed call is followed by a
narrower one, which costs something too. The report says so in its own output.

## Privacy

Everything stays on your machine. Reports hold sizes and tool names, not transcript text.
The timeline holds the full text of the session, including any secret that appeared in
tool output, so treat it like the transcript itself. `--serve` starts a read-only server
bound to 127.0.0.1. The skill installs no hook: `hooks/guard.py` is imported by the report
to replay its limits.

By the author of [keyhole](https://github.com/stomashevsky/keyhole). MIT licensed.
