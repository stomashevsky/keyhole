# keyhole-session-viewer

See exactly what your coding agent did. keyhole-session-viewer turns a finished Claude
Code or Codex CLI session into one offline HTML page: every prompt, thinking block, tool
call and tool result, in order, with a text filter and per-kind toggles.

Useful when a long session went sideways and the terminal scrollback is gone, when you
want to know what a tool really returned to the model, or when you review work an agent
did while you were away.

## Requirements

- python3. Standard library only: nothing to install, no network requests.
- Claude Code or Codex CLI sessions on the same machine (their local JSONL journals:
  `~/.claude/projects/` and `~/.codex/sessions/`). Other agents' transcripts are not read.

## Install

Unzip so that the `keyhole-session-viewer` folder sits in your agent's skills folder:

- Claude Code: `~/.claude/skills/keyhole-session-viewer/` (or `.claude/skills/` in a repository)
- Codex CLI: `~/.codex/skills/keyhole-session-viewer/`

Start a new session, then ask: "show me my last session", or "list my recent sessions
in this repo".

## Run it yourself

~~~bash
python3 ~/.claude/skills/keyhole-session-viewer/tools/view.py --project . --list
python3 ~/.claude/skills/keyhole-session-viewer/tools/view.py --project . -n 1 --open
python3 ~/.claude/skills/keyhole-session-viewer/tools/view.py --serve --project .   # picker in the browser
~~~

## Privacy

Everything stays on your machine. The page holds the full text of the session, including
any secret that appeared in tool output, so treat it like the transcript itself: do not
upload or commit it. `--serve` starts a read-only server bound to 127.0.0.1.

## Need the numbers too

keyhole-token-audit, also on Agensi, adds a per-tool report: how much text each tool and
command put into the context, the usage the host recorded, and the calls that returned
unbounded output. It includes this viewer.

## Part of keyhole

This skill is the session reader from [keyhole](https://github.com/stomashevsky/keyhole),
an open-source Claude Code and Codex plugin that also narrows oversized tool output
before it enters the context and measures where a session's tokens went. Install the
plugin for the hooks; this skill is the part that works on its own.

MIT licensed. See LICENSE.
