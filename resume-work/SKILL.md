---
name: resume-work
description: Summarize recent Claude Code sessions on this computer so you can pick work back up (e.g. after a reboot). Reports each session's title, project, what was asked, where it ended, and the exact `claude --resume <id>` command. Triggers on "what was I working on", "resume my work", "summarize my recent sessions", "what did I do before the reboot", "pick up where I left off".
---

# resume-work

Reconstruct recent work from Claude Code session history so the user can resume after a reboot or context loss.

## How session history is stored

- One transcript per session: `~/.claude/projects/<project-slug>/<session-id>.jsonl`.
- The **filename stem is the session ID** — that's what `claude --resume <id>` takes.
- Resume is **project-scoped**: you must `cd` into the session's original project dir (its `cwd`) before `claude --resume <id>`, otherwise that session isn't in the resume list.

## Steps

1. Run the extractor. Pick selection mode from the user's request:

   ```bash
   # latest N sessions (default 5)
   python3 ~/.claude/skills/resume-work/extract_sessions.py --sessions 5

   # everything active in the last D days
   python3 ~/.claude/skills/resume-work/extract_sessions.py --days 3

   # narrow to one project (cwd substring)
   python3 ~/.claude/skills/resume-work/extract_sessions.py --days 7 --project myapp
   ```

   No mode given → default to `--sessions 5`. If the user named both a count and a window ("last 3 sessions from this week"), pass both — `--sessions` then caps the day-filtered list.

2. Read the output. Each block already has session_id, title, project + git branch, last-activity time + span, the human-typed prompts, and the final assistant text (where it left off).

3. Write a summary for the user. For **each** session include:
   - A one-line title of what it was about.
   - 1–2 lines on state: what was done / what's unfinished — infer from the typed prompts and the final assistant text.
   - The resume command, ready to paste:
     ```
     cd <project-cwd> && claude --resume <session-id>
     ```

   Order newest-first. Group by project if several sessions share one. Call out anything that looks unfinished (final text mid-task, open questions) so the user knows where to restart.

## Notes

- The script reads only `~/.claude/projects/`; it never opens user code. Read-only.
- Long prompts and final text are truncated by the script — if a session needs more detail, read its `.jsonl` directly.
- Sessions with no typed prompt (SDK/subagent/automated runs) may show "(untitled)" with no prompts; mention them only if relevant.
