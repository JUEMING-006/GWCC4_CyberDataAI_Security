#!/usr/bin/env python3
"""Extract a Codex CLI/desktop rollout JSONL (session transcript) into the
team's plain-text LLM log format (Markdown + JSONL) that
tools/llm_text_to_normalized.py consumes.

Only visible conversation content is extracted:
  - message (user / assistant / developer / system)
  - function_call / function_call_output
  - custom_tool_call / custom_tool_call_output

Internal `reasoning` items are excluded by default. Pass
--include-reasoning-summary to include the platform-stored summary text
(it is marked with role "note" and prefixed "[reasoning_summary]"; this is
only what the session file stores, not a claim of hidden chain-of-thought).

Usage:
  python tools/codex_session_to_textlog.py \
    --session-file "%USERPROFILE%\\.codex\\sessions\\YYYY\\MM\\DD\\rollout-*.jsonl" \
    --session-id LLM-20261226-114107-M01-01 --member M01 --out-dir logs/llm_text
"""
import argparse
import json
import sys
from datetime import datetime, timezone, timedelta
from pathlib import Path

TZ = timezone(timedelta(hours=8))
ROLE_MAP = {"user": "user", "assistant": "assistant", "developer": "system", "system": "system"}


def to_local_iso(ts: str) -> str:
    # Codex timestamps look like 2026-12-26T03:41:15.938Z
    t = ts.replace("Z", "+00:00")
    dt = datetime.fromisoformat(t).astimezone(TZ)
    return dt.strftime("%Y-%m-%dT%H:%M:%S+08:00")


def msg_text(payload: dict) -> str:
    parts = []
    for item in payload.get("content") or []:
        if isinstance(item, dict):
            t = item.get("text")
            if t:
                parts.append(t)
    return "\n".join(parts)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--session-file", required=True)
    ap.add_argument("--session-id", required=True)
    ap.add_argument("--member", default="M01")
    ap.add_argument("--out-dir", default="logs/llm_text")
    ap.add_argument("--model", default="")
    ap.add_argument("--task", default="")
    ap.add_argument("--include-developer", action="store_true",
                    help="include developer/system messages (default: skip)")
    ap.add_argument("--include-reasoning-summary", action="store_true",
                    help="include stored reasoning summaries as note events")
    args = ap.parse_args()

    src = Path(args.session_file)
    if not src.is_file():
        sys.exit("session file not found: %s" % src)
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    sid = args.session_id
    md_path = out_dir / (sid + ".md")
    jsonl_path = out_dir / (sid + ".jsonl")

    entries = []
    skipped_reasoning = 0
    with src.open(encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            try:
                o = json.loads(line)
            except Exception:
                continue
            if o.get("type") != "response_item":
                continue
            pl = o.get("payload") or {}
            rt = pl.get("type")
            ts = to_local_iso(o.get("timestamp") or "")
            if rt == "message":
                role = pl.get("role")
                if role in ("developer", "system") and not args.include_developer:
                    continue
                text = msg_text(pl)
                if not text.strip():
                    continue
                entries.append((ts, ROLE_MAP.get(role, "system"), text))
            elif rt == "function_call":
                name = pl.get("name", "")
                arguments = pl.get("arguments", "")
                entries.append((ts, "tool", "[function_call %s]\n%s" % (name, arguments)))
            elif rt == "custom_tool_call":
                name = pl.get("name", "")
                inp = pl.get("input", "")
                entries.append((ts, "tool", "[custom_tool_call %s]\n%s" % (name, inp)))
            elif rt in ("function_call_output", "custom_tool_call_output"):
                out = pl.get("output", "")
                if not isinstance(out, str):
                    out = json.dumps(out, ensure_ascii=False)
                entries.append((ts, "tool", "[tool_result %s]\n%s" % (pl.get("call_id", ""), out)))
            elif rt == "reasoning":
                if args.include_reasoning_summary:
                    parts = []
                    for s in pl.get("summary") or []:
                        if isinstance(s, dict) and s.get("text"):
                            parts.append(s["text"])
                    if parts:
                        entries.append((ts, "note", "[reasoning_summary] " + "\n".join(parts)))
                else:
                    skipped_reasoning += 1
            else:
                continue

    if not entries:
        sys.exit("no visible entries extracted")

    with md_path.open("w", encoding="utf-8", newline="\n") as md, jsonl_path.open("w", encoding="utf-8", newline="\n") as jl:
        md.write("# LLM Text Log - %s\n\n" % sid)
        md.write("- Member: %s\n" % args.member)
        md.write("- Model: %s\n" % args.model)
        md.write("- Task: %s\n" % args.task)
        md.write("- Source: Codex rollout (visible items only; reasoning summary included=%s)\n" % args.include_reasoning_summary)
        md.write("- Started: %s\n\n" % entries[0][0])
        for ts, role, text in entries:
            hhmmss = ts[11:19]
            md.write("### [%s] %s\n\n%s\n\n" % (hhmmss, role, text.rstrip()))
            rec = {"ts": ts, "session_id": sid, "role": role, "member": args.member,
                   "model": args.model, "task": args.task, "text": text}
            jl.write(json.dumps(rec, ensure_ascii=False) + "\n")

    print("WROTE %s (%d entries)" % (md_path, len(entries)))
    print("WROTE %s" % jsonl_path)
    print("skipped_reasoning_items=%d include_developer=%s" % (skipped_reasoning, args.include_developer))


if __name__ == "__main__":
    main()
