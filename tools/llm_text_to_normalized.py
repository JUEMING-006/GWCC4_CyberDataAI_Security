#!/usr/bin/env python3
"""Convert a logs/llm_text/<session>.jsonl text log into the team-internal
normalized JSON defined by compliance/llm_reasoning_log_schema.json.

Usage:
  python tools/llm_text_to_normalized.py \
    --text-log logs/llm_text/LLM-20261227-091203-M01-01.jsonl \
    --session-id LLM-20261227-091203-M01-01 --member M01 --member-name 张三 \
    --team-name 队名 --phase during_match --provider DeepSeek --product "DeepSeek Web" \
    --model "DeepSeek-V3" --purpose "CH-012 附件分析" --challenge CH-012 \
    --attest --out logs/llm_text/LLM-20261227-091203-M01-01.normalized.json

The converter only maps text that is already in the log; it does not invent
hidden chain-of-thought. --attest means a team member has reviewed the log and
confirms it is complete (the schema requires completeness_attested=true).
"""
import argparse
import hashlib
import json
import re
import sys
from datetime import datetime, timezone, timedelta
from pathlib import Path

SCHEMA_VERSION = "1.0.0-team-internal"
TZ = timezone(timedelta(hours=8))
SESSION_ID_RE = re.compile(r"^LLM-[0-9]{8}-[0-9]{6}-M[0-9]{2}-[0-9]{2,}$")
MEMBER_RE = re.compile(r"^M[0-9]{2}$")

NOTICE = (
    "本日志为队伍内部保守模板，不是官方已公布格式；仅记录平台实际暴露给队伍的"
    "内容与真实操作，不包含、不猜测、不伪造不可见的隐藏思维链。"
)

ROLE_TO_KIND = {
    "user": "user_input",
    "assistant": "model_output",
    "tool": "tool_result",
    "system": "system_event",
    "note": "system_event",
}


def parse_args():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--text-log", required=True, help="logs/llm_text/<session>.jsonl")
    p.add_argument("--out", required=True, help="output normalized JSON path")
    p.add_argument("--session-id", required=True)
    p.add_argument("--member", required=True, help="member id like M01")
    p.add_argument("--member-name", default="队员")
    p.add_argument("--team-name", default="队伍")
    p.add_argument("--phase", default="during_match", choices=["pre_match", "during_match", "post_match"])
    p.add_argument("--provider", default="unknown")
    p.add_argument("--product", default="unknown")
    p.add_argument("--model", default="unknown")
    p.add_argument("--access-channel", default="web_chat",
                   choices=["web_chat", "desktop_app", "api", "ide_assistant", "cli_agent", "other"])
    p.add_argument("--endpoint", default=None)
    p.add_argument("--purpose", default="比赛相关模型使用")
    p.add_argument("--challenge", action="append", default=[], help="related challenge id; repeatable")
    p.add_argument("--raw-export", default=None, help="path to original export file (hashed into raw_exports)")
    p.add_argument("--reasoning-status", default="not_exposed",
                   choices=["not_exposed", "summary_only", "full_reasoning_exposed", "unknown"])
    p.add_argument("--attest", action="store_true",
                   help="team member has reviewed and confirms the log is complete")
    p.add_argument("--manifest", default="MANIFEST.sha256")
    return p.parse_args()


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    args = parse_args()
    if not SESSION_ID_RE.match(args.session_id):
        sys.exit("session-id must match LLM-YYYYMMDD-HHMMSS-Mxx-NN")
    if not MEMBER_RE.match(args.member):
        sys.exit("member must match M01..M04")
    if not args.attest:
        sys.exit("--attest is required: a team member must confirm the log is complete before compiling")

    log_path = Path(args.text_log)
    if not log_path.is_file():
        sys.exit("text log not found: %s" % log_path)

    rows = []
    for line in log_path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        rows.append(json.loads(line))
    if not rows:
        sys.exit("text log has no entries")

    events = []
    for idx, row in enumerate(rows, 1):
        role = str(row.get("role", "note"))
        kind = ROLE_TO_KIND.get(role, "system_event")
        capture = "team_record" if role == "note" else "manual_copy"
        ev = {
            "event_id": "E%04d" % idx,
            "seq": idx,
            "timestamp": row["ts"],
            "kind": kind,
            "content": row.get("text", ""),
            "capture_method": capture,
            "raw_locator": None,
        }
        if kind == "model_output":
            ev["channel"] = "final_answer"
        events.append(ev)

    started = rows[0]["ts"]
    ended = rows[-1]["ts"]
    raw_exports = []
    availability = "not_available"
    if args.raw_export:
        rp = Path(args.raw_export)
        if not rp.is_file():
            sys.exit("raw export not found: %s" % rp)
        raw_exports.append({
            "artifact_id": "A0001",
            "kind": "platform_export",
            "relative_path": rp.name,
            "sha256": sha256_file(rp),
            "captured_at": ended,
            "media_type": None,
            "bytes": rp.stat().st_size,
        })
        availability = "preserved"

    session = {
        "session_id": args.session_id,
        "member_id": args.member,
        "phase": args.phase,
        "started_at": started,
        "ended_at": ended,
        "platform": {
            "provider": args.provider,
            "product": args.product,
            "model_display_name": args.model,
            "model_version_or_snapshot": None,
            "access_channel": args.access_channel,
            "endpoint_or_url": args.endpoint,
        },
        "purpose": args.purpose,
        "related_challenge_ids": args.challenge,
        "parameters": {},
        "raw_export_availability": availability,
        "raw_exports": raw_exports,
        "reasoning_exposure": {
            "status": args.reasoning_status,
            "captured_event_ids": [],
            "hidden_chain_of_thought_included": False,
            "statement": "仅记录平台实际可见的提示、输出与工具调用；未显示的隐藏思维链不包含在本日志中。",
        },
        "events": events,
        "visibility_notes": "由 logs/llm_text 文字记录转换；平台参数/版本未显示时留空，未猜测。",
    }

    doc = {
        "schema_version": SCHEMA_VERSION,
        "notice": NOTICE,
        "official_format": {"status": "pending_official", "reference": None},
        "team": {
            "team_name": args.team_name,
            "registration_id": None,
            "members": [{"member_id": args.member, "name": args.member_name}],
        },
        "record_window": {
            "competition_date": "2026-12-27",
            "timezone": "Asia/Shanghai",
            "started_at": started,
            "ended_at": ended,
        },
        "fidelity": {
            "hidden_chain_of_thought_included": False,
            "unavailable_content_policy": "marked_unavailable_never_fabricated",
            "completeness_attested": True,
            "notes": "",
        },
        "compilation": {
            "compiled_at": datetime.now(TZ).strftime("%Y-%m-%dT%H:%M:%S+08:00"),
            "compiled_by": args.member,
            "integrity_manifest_path": args.manifest,
        },
        "sessions": [session],
    }

    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    # Validate against the team schema when jsonschema is available.
    schema_path = Path(__file__).resolve().parent.parent / "compliance" / "llm_reasoning_log_schema.json"
    try:
        import jsonschema
    except ImportError:
        print("WROTE %s (jsonschema not installed; validation skipped)" % out_path)
        return
    schema = json.loads(schema_path.read_text(encoding="utf-8"))
    validator = jsonschema.Draft202012Validator(schema)
    errors = sorted(validator.iter_errors(doc), key=lambda e: list(e.path))
    if errors:
        for e in errors[:20]:
            print("SCHEMA_ERROR at %s: %s" % ("/".join(map(str, e.path)), e.message))
        sys.exit(1)
    print("SCHEMA_VALID %s" % out_path)
    print("events=%d session_id=%s" % (len(events), args.session_id))


if __name__ == "__main__":
    main()
