# resume-work

A [Claude Code](https://claude.com/claude-code) skill that summarizes recent Claude Code sessions on this computer so you can pick work back up — e.g. after a reboot or context loss.

For each recent session it reports the title, project + git branch, what was asked, where it left off, and the exact command to resume:

```
cd <project-cwd> && claude --resume <session-id>
```

## How it works

Reads transcripts from `~/.claude/projects/<project-slug>/<session-id>.jsonl` (read-only — never opens your code). `extract_sessions.py` pulls each session's metadata, typed prompts, and final assistant text; Claude turns that into a newest-first summary, flagging anything unfinished.

## Usage

Triggers on requests like "what was I working on", "resume my work", "summarize my recent sessions", or "pick up where I left off".

Selection modes:

```bash
# latest N sessions (default 5)
python3 extract_sessions.py --sessions 5

# everything active in the last D days
python3 extract_sessions.py --days 3

# narrow to one project (cwd substring)
python3 extract_sessions.py --days 7 --project myapp
```

Resume is project-scoped: `cd` into the session's original project dir before running `claude --resume <id>`, or it won't appear in the resume list.
