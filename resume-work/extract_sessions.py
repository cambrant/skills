#!/usr/bin/env python3
"""Extract a compact digest of recent Claude Code sessions for work resumption.

Reads session transcripts from ~/.claude/projects/<slug>/<session-id>.jsonl and
emits one block per session: ID, title, project, git branch, time span, the
human-typed prompts, and the final assistant text. The session ID is the file
stem and is what `claude --resume <id>` consumes.

Selection (mutually exclusive, --sessions wins if both given):
  --sessions N   latest N sessions by last activity   (default 5)
  --days D       sessions with activity in the last D days
Filters / output:
  --project STR  only sessions whose cwd contains STR
  --json         emit JSON instead of text
"""
import argparse, glob, json, os, sys
from datetime import datetime, timezone

PROJECTS = os.path.expanduser("~/.claude/projects")
MAX_PROMPTS = 12          # cap typed prompts shown per session
PROMPT_CHARS = 400        # truncate each prompt
FINAL_CHARS = 800         # truncate final assistant text


def parse_ts(s):
    try:
        return datetime.fromisoformat(s.replace("Z", "+00:00"))
    except Exception:
        return None


def text_of(content):
    """Pull plain text out of a message.content (str or block list)."""
    if isinstance(content, str):
        return content.strip()
    if isinstance(content, list):
        parts = [b.get("text", "") for b in content
                 if isinstance(b, dict) and b.get("type") == "text"]
        return "\n".join(p for p in parts if p).strip()
    return ""


def load(path):
    """Reduce one transcript to a summary dict, or None if unusable."""
    sid = os.path.splitext(os.path.basename(path))[0]
    title, cwd, branch = None, None, None
    typed, timestamps, last_assistant = [], [], ""
    for line in open(path, encoding="utf-8", errors="replace"):
        line = line.strip()
        if not line:
            continue
        try:
            d = json.loads(line)
        except Exception:
            continue
        t = d.get("type")
        if t == "ai-title":
            title = d.get("aiTitle") or title
        if d.get("cwd"):
            cwd = cwd or d["cwd"]
        if d.get("gitBranch"):
            branch = branch or d["gitBranch"]
        ts = parse_ts(d.get("timestamp", "")) if d.get("timestamp") else None
        if ts:
            timestamps.append(ts)
        if t == "user" and d.get("promptSource") == "typed":
            txt = text_of(d.get("message", {}).get("content"))
            if txt:
                typed.append(txt)
        if t == "assistant":
            txt = text_of(d.get("message", {}).get("content"))
            if txt:
                last_assistant = txt
    if not timestamps and not typed:
        return None
    last = max(timestamps) if timestamps else datetime.fromtimestamp(
        os.path.getmtime(path), timezone.utc)
    first = min(timestamps) if timestamps else last
    return {
        "session_id": sid,
        "title": title,
        "cwd": cwd,
        "git_branch": branch,
        "first": first,
        "last": last,
        "typed_prompts": typed,
        "final_assistant": last_assistant,
    }


def fmt_dur(first, last):
    secs = (last - first).total_seconds()
    if secs < 3600:
        return f"{int(secs // 60)}m"
    if secs < 86400:
        return f"{secs / 3600:.1f}h"
    return f"{secs / 86400:.1f}d"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sessions", type=int)
    ap.add_argument("--days", type=int)
    ap.add_argument("--project")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()

    files = glob.glob(os.path.join(PROJECTS, "*", "*.jsonl"))
    sessions = [s for s in (load(f) for f in files) if s]
    if a.project:
        sessions = [s for s in sessions if s["cwd"] and a.project in s["cwd"]]
    sessions.sort(key=lambda s: s["last"], reverse=True)

    if a.days:
        cutoff = datetime.now(timezone.utc).timestamp() - a.days * 86400
        sessions = [s for s in sessions if s["last"].timestamp() >= cutoff]
        if a.sessions:
            sessions = sessions[:a.sessions]
    else:
        sessions = sessions[:(a.sessions or 5)]

    for s in sessions:                       # trim payload
        s["typed_prompts"] = [p[:PROMPT_CHARS] for p in s["typed_prompts"][:MAX_PROMPTS]]
        s["final_assistant"] = s["final_assistant"][:FINAL_CHARS]

    if a.json:
        print(json.dumps([{**s, "first": s["first"].isoformat(),
                           "last": s["last"].isoformat()} for s in sessions],
                         indent=2))
        return

    if not sessions:
        print("No matching sessions found.")
        return
    print(f"# {len(sessions)} session(s)\n")
    for i, s in enumerate(sessions, 1):
        print(f"## {i}. {s['title'] or '(untitled)'}")
        print(f"- session_id: {s['session_id']}")
        print(f"- project: {s['cwd'] or '?'}"
              + (f"  (branch {s['git_branch']})" if s['git_branch'] else ""))
        print(f"- last activity: {s['last'].astimezone().strftime('%Y-%m-%d %H:%M')}"
              f"  (span {fmt_dur(s['first'], s['last'])})")
        if s["typed_prompts"]:
            print("- typed prompts:")
            for p in s["typed_prompts"]:
                print(f"    • {p.splitlines()[0][:PROMPT_CHARS]}")
        if s["final_assistant"]:
            print(f"- last assistant text:\n    {s['final_assistant'].replace(chr(10), chr(10)+'    ')}")
        print()


if __name__ == "__main__":
    main()
