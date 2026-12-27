#!/usr/bin/env python3
"""Export team plain-text LLM logs into one human-readable competition document.

Reads the per-session JSONL files written by tools/llm_log_append.ps1 or
tools/codex_session_to_textlog.py and renders them into a single Markdown
(and optionally HTML) file with a cover, overview table and per-session
timeline. Content is rendered verbatim and never truncated or rewritten.

This is an internal readable copy, not an official competition format.
"""
import argparse
import hashlib
import html
import json
import sys
from datetime import datetime
from pathlib import Path

ROLE_LABELS = {
    "user": "队员提问",
    "assistant": "模型输出",
    "tool": "工具调用/返回",
    "system": "系统消息",
    "note": "验证记录/备注",
}

DEFAULT_TITLE = "第四届“长城杯”网数智安全大赛（防护赛）初赛 · 大模型推理分析日志（比赛可读版）"


def sha256_of(path):
    digest = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def load_sessions(paths):
    sessions = {}
    for path in paths:
        raw_sha = sha256_of(path)
        with path.open("r", encoding="utf-8") as fh:
            for line in fh:
                line = line.strip()
                if not line:
                    continue
                try:
                    rec = json.loads(line)
                except json.JSONDecodeError as exc:
                    print("WARN %s: skip bad json line: %s" % (path.name, exc), file=sys.stderr)
                    continue
                sid = rec.get("session_id") or path.stem
                sess = sessions.setdefault(
                    sid,
                    {
                        "session_id": sid,
                        "member": "",
                        "model": "",
                        "task": "",
                        "entries": [],
                        "sources": {},
                    },
                )
                sess["sources"][path.name] = raw_sha
                for key in ("member", "model", "task"):
                    if not sess[key] and rec.get(key):
                        sess[key] = rec.get(key)
                sess["entries"].append(
                    {
                        "ts": rec.get("ts") or "",
                        "role": rec.get("role") or "note",
                        "text": rec.get("text") or "",
                    }
                )
    for sess in sessions.values():
        sess["entries"].sort(key=lambda e: e["ts"])
    return sorted(sessions.values(), key=lambda s: s["entries"][0]["ts"] if s["entries"] else "")


def filter_sessions(sessions, date_filter):
    if not date_filter:
        return sessions
    dash_date = "%s-%s-%s" % (date_filter[0:4], date_filter[4:6], date_filter[6:8])
    kept = []
    for sess in sessions:
        entries = [e for e in sess["entries"] if e["ts"].startswith(dash_date)]
        if entries or date_filter in sess["session_id"]:
            sess = dict(sess)
            sess["entries"] = entries or sess["entries"]
            kept.append(sess)
    return kept


def code_fence(text):
    longest = 0
    run = 0
    for ch in text:
        if ch == "`":
            run += 1
            longest = max(longest, run)
        else:
            run = 0
    return "`" * max(3, longest + 1)


def hhmmss(ts):
    if "T" in ts:
        return ts.split("T", 1)[1][:8]
    return ts[11:19] if len(ts) >= 19 else ts


def fmt_time(ts):
    if "T" in ts:
        date_part, time_part = ts.split("T", 1)
        return "%s %s" % (date_part, time_part[:8])
    return ts


def render_markdown(sessions, title, generated_at, team):
    lines = []
    lines.append("# " + title)
    lines.append("")
    lines.append("> 生成时间：%s" % generated_at)
    if team:
        lines.append("> 队伍：%s" % team)
    lines.append("> 来源：队内文字日志 `logs/llm_text/*.jsonl`（原始文件保持只读）。")
    lines.append("> 说明：本文件为队伍内部整理的可读导出，**不是官方规定格式**；正文按原始记录逐条渲染，未删减、未改写；只包含平台实际可见的提问、回答、工具调用/返回与验证记录，不包含隐藏思维链。")
    lines.append("")
    lines.append("## 概览")
    lines.append("")
    lines.append("| # | 会话 ID | 队员 | 模型 | 任务 | 开始时间 | 条目数 |")
    lines.append("|---:|---|---|---|---|---|---:|")
    for idx, sess in enumerate(sessions, 1):
        start = fmt_time(sess["entries"][0]["ts"]) if sess["entries"] else ""
        lines.append(
            "| %d | `%s` | %s | %s | %s | %s | %d |"
            % (
                idx,
                sess["session_id"],
                sess["member"] or "-",
                sess["model"] or "-",
                sess["task"] or "-",
                start or "-",
                len(sess["entries"]),
            )
        )
    lines.append("")
    lines.append("原始文件校验：")
    lines.append("")
    for idx, sess in enumerate(sessions, 1):
        for name, digest in sorted(sess["sources"].items()):
            lines.append("- 会话 %d `%s`：`%s`  SHA-256 `%s`" % (idx, sess["session_id"], name, digest))
    lines.append("")
    for idx, sess in enumerate(sessions, 1):
        lines.append("---")
        lines.append("")
        lines.append("## 会话 %d：`%s`" % (idx, sess["session_id"]))
        lines.append("")
        lines.append("- 队员：%s" % (sess["member"] or "-"))
        lines.append("- 模型/工具：%s" % (sess["model"] or "-"))
        lines.append("- 任务：%s" % (sess["task"] or "-"))
        if sess["entries"]:
            lines.append("- 时间范围：%s ～ %s" % (fmt_time(sess["entries"][0]["ts"]), fmt_time(sess["entries"][-1]["ts"])))
        lines.append("- 条目数：%d" % len(sess["entries"]))
        lines.append("")
        for n, entry in enumerate(sess["entries"], 1):
            role = entry["role"]
            label = ROLE_LABELS.get(role, role)
            text = entry["text"].rstrip("\n")
            fence = code_fence(text)
            lines.append("### %d.%d [%s] %s（%s）" % (idx, n, fmt_time(entry["ts"]), label, role))
            lines.append("")
            lines.append(fence + "text")
            lines.append(text if text else "(空)")
            lines.append(fence)
            lines.append("")
    lines.append("---")
    lines.append("")
    lines.append("> 备注：如需提交，请按官方最终通知的入口、格式与截止时间提交原始导出、规范化 JSON 与本可读整理稿；本文件不替代原始记录。")
    lines.append("")
    return "\n".join(lines)


def render_html(sessions, title, generated_at, team):
    esc = html.escape
    parts = []
    parts.append("<!DOCTYPE html>")
    parts.append('<html lang="zh-CN"><head><meta charset="utf-8">')
    parts.append("<meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">")
    parts.append("<title>%s</title>" % esc(title))
    parts.append(
        """<style>
:root { --bg:#f6f7f9; --card:#fff; --line:#e3e6ea; --ink:#1f2328; --muted:#667085;
  --user:#0b5cad; --assistant:#137333; --tool:#8a5a00; --system:#6b7280; --note:#7a3ea8; }
* { box-sizing: border-box; }
body { margin:0; padding:24px; background:var(--bg); color:var(--ink);
  font: 15px/1.65 -apple-system, "Segoe UI", "Microsoft YaHei", sans-serif; }
.wrap { max-width: 1100px; margin: 0 auto; }
h1 { font-size: 24px; margin: 0 0 8px; }
.meta { color: var(--muted); font-size: 13px; margin-bottom: 18px; }
.card { background: var(--card); border: 1px solid var(--line); border-radius: 10px;
  padding: 16px 18px; margin-bottom: 16px; }
table { border-collapse: collapse; width: 100%; font-size: 13px; }
th, td { border: 1px solid var(--line); padding: 6px 8px; text-align: left; vertical-align: top; }
th { background: #f0f2f5; }
code { background:#eef1f4; padding:1px 5px; border-radius:4px; font-size: 12.5px; }
.session h2 { font-size: 18px; margin: 0 0 8px; }
.session-meta { color: var(--muted); font-size: 13px; margin-bottom: 12px; }
.entry { border-top: 1px solid var(--line); padding: 10px 0; }
.entry:first-of-type { border-top: 0; }
.entry-head { font-size: 13px; margin-bottom: 6px; }
.badge { display:inline-block; padding:1px 8px; border-radius:999px; font-size:12px;
  font-weight:600; color:#fff; margin-right:6px; }
.badge.user { background: var(--user); } .badge.assistant { background: var(--assistant); }
.badge.tool { background: var(--tool); } .badge.system { background: var(--system); }
.badge.note { background: var(--note); }
pre { margin: 0; padding: 10px 12px; background: #f7f8fa; border: 1px solid var(--line);
  border-radius: 8px; white-space: pre-wrap; word-break: break-word;
  font: 13px/1.55 Consolas, "Cascadia Mono", "Microsoft YaHei", monospace; }
.note-line { color: var(--muted); font-size: 12.5px; }
@media print { body { background:#fff; padding:0; } .card { break-inside: avoid; } }
</style></head><body><div class="wrap">"""
    )
    parts.append("<h1>%s</h1>" % esc(title))
    parts.append('<div class="meta">生成时间：%s%s<br>来源：logs/llm_text/*.jsonl；内部可读导出，非官方格式；正文逐条渲染未删减、未改写，不含隐藏思维链。</div>' % (
        esc(generated_at), (" · 队伍：" + esc(team)) if team else ""))
    parts.append('<div class="card"><h2 style="margin:0 0 8px;font-size:17px">概览</h2><table>')
    parts.append("<tr><th>#</th><th>会话 ID</th><th>队员</th><th>模型</th><th>任务</th><th>开始时间</th><th>条目数</th></tr>")
    for idx, sess in enumerate(sessions, 1):
        start = fmt_time(sess["entries"][0]["ts"]) if sess["entries"] else "-"
        parts.append("<tr><td>%d</td><td><code>%s</code></td><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td>%d</td></tr>" % (
            idx, esc(sess["session_id"]), esc(sess["member"] or "-"), esc(sess["model"] or "-"),
            esc(sess["task"] or "-"), esc(start or "-"), len(sess["entries"])))
    parts.append("</table>")
    parts.append('<div class="note-line" style="margin-top:10px">原始文件校验：')
    for idx, sess in enumerate(sessions, 1):
        for name, digest in sorted(sess["sources"].items()):
            parts.append("<br>会话 %d <code>%s</code>：<code>%s</code> SHA-256 <code>%s</code>" % (
                idx, esc(sess["session_id"]), esc(name), esc(digest)))
    parts.append("</div></div>")
    for idx, sess in enumerate(sessions, 1):
        parts.append('<div class="card session">')
        parts.append("<h2>会话 %d：<code>%s</code></h2>" % (idx, esc(sess["session_id"])))
        parts.append('<div class="session-meta">队员：%s · 模型/工具：%s · 任务：%s · 条目数：%d</div>' % (
            esc(sess["member"] or "-"), esc(sess["model"] or "-"), esc(sess["task"] or "-"), len(sess["entries"])))
        for n, entry in enumerate(sess["entries"], 1):
            role = entry["role"]
            label = ROLE_LABELS.get(role, role)
            text = entry["text"].rstrip("\n")
            parts.append('<div class="entry">')
            parts.append('<div class="entry-head"><span class="badge %s">%s</span><b>%d.%d</b> · %s · <code>%s</code></div>' % (
                esc(role), esc(label), idx, n, esc(fmt_time(entry["ts"])), esc(role)))
            parts.append("<pre>%s</pre>" % esc(text if text else "(空)"))
            parts.append("</div>")
        parts.append("</div>")
    parts.append('<div class="meta">备注：如需提交，请按官方最终通知的入口、格式与截止时间提交原始导出、规范化 JSON 与本可读整理稿；本文件不替代原始记录。</div>')
    parts.append("</div></body></html>")
    return "\n".join(parts)


def main():
    ap = argparse.ArgumentParser(description="Export plain-text LLM logs to one readable competition document.")
    ap.add_argument("--input-dir", default="logs/llm_text", help="directory with *.jsonl text logs")
    ap.add_argument("--files", nargs="*", default=None, help="explicit jsonl files (overrides --input-dir)")
    ap.add_argument("--date", default=None, help="filter by YYYYMMDD (e.g. 20261227)")
    ap.add_argument("--out", default=None, help="output markdown path")
    ap.add_argument("--html", action="store_true", help="also write a standalone HTML file next to the markdown")
    ap.add_argument("--title", default=DEFAULT_TITLE)
    ap.add_argument("--team", default="")
    args = ap.parse_args()

    if args.files:
        paths = [Path(p) for p in args.files]
    else:
        paths = sorted(Path(args.input_dir).glob("*.jsonl"))
    paths = [p for p in paths if p.exists()]
    if not paths:
        print("NO_INPUT: no *.jsonl found", file=sys.stderr)
        return 2

    sessions = filter_sessions(load_sessions(paths), args.date)
    if not sessions:
        print("NO_SESSIONS: nothing matched", file=sys.stderr)
        return 2

    generated_at = datetime.now().astimezone().strftime("%Y-%m-%d %H:%M:%S %z")
    out = Path(args.out) if args.out else Path("logs/export") / (
        "LLM_%s_readable.md" % (args.date or "all")
    )
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(render_markdown(sessions, args.title, generated_at, args.team), encoding="utf-8", newline="\n")
    print("WROTE %s" % out)
    print("SESSIONS %d  ENTRIES %d" % (len(sessions), sum(len(s["entries"]) for s in sessions)))

    if args.html:
        html_out = out.with_suffix(".html")
        html_out.write_text(render_html(sessions, args.title, generated_at, args.team), encoding="utf-8", newline="\n")
        print("WROTE %s" % html_out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
