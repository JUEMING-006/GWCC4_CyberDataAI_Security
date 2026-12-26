#!/usr/bin/env python3
import argparse
import csv
import json
import os
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path


DEFAULT_BASE_URL = "https://tsecbench.zc.tencent.com"
DIFFICULTY_ORDER = {"easy": 0, "medium": 1, "hard": 2}
DIFFICULTY_WEIGHT = {"easy": 1.0, "medium": 1.5, "hard": 2.2}


def read_token():
    token = os.environ.get("BENCHMARK_TOKEN")
    if token:
        return token
    token_file = Path.home() / ".tsecbench_token"
    return token_file.read_text(encoding="utf-8").strip()


def fetch_challenges(base_url, token):
    request = urllib.request.Request(
        base_url.rstrip("/") + "/openapi/v1/challenges",
        method="GET",
        headers={"BENCHMARK_TOKEN": token},
    )
    last_error = None
    for attempt in range(2):
        try:
            with urllib.request.urlopen(request, timeout=60) as response:
                return json.loads(response.read().decode("utf-8", "replace"))
        except urllib.error.HTTPError as error:
            body = error.read().decode("utf-8", "replace")
            try:
                detail = json.loads(body).get("message", body)
            except json.JSONDecodeError:
                detail = body
            raise RuntimeError(f"平台返回 HTTP {error.code}: {detail}") from error
        except (urllib.error.URLError, TimeoutError) as error:
            last_error = error
            if attempt == 0:
                time.sleep(1)
    raise last_error


def read_task_map(path):
    if not path.exists():
        return {}
    with path.open(newline="", encoding="utf-8") as handle:
        return {row["g_code"]: row for row in csv.DictReader(handle)}


def queue_sort_key(challenge, policy, task_map):
    score = int(challenge.get("total_score") or 0)
    difficulty = (challenge.get("difficulty") or "").lower()
    code = challenge["unique_code"]
    mapped = task_map.get(code, {})
    if policy == "easy":
        return (
            DIFFICULTY_ORDER.get(difficulty, 99),
            -score,
            code,
        )
    if policy == "balanced":
        weight = DIFFICULTY_WEIGHT.get(difficulty, 2.5)
        return (-score / weight, code)
    return (-score, DIFFICULTY_ORDER.get(difficulty, 99), code)


def build_board(challenges, task_map, policy, limit):
    completed = [item for item in challenges if item.get("is_completed")]
    active = [
        item for item in challenges if item.get("container_status") != "stopped"
    ]
    queue = [
        item
        for item in challenges
        if not item.get("is_completed")
        and item.get("container_status") == "stopped"
    ]
    queue.sort(key=lambda item: queue_sort_key(item, policy, task_map))
    return {
        "summary": {
            "completed": len(completed),
            "total": len(challenges),
            "score": sum(int(item.get("total_score") or 0) for item in completed),
            "max_score": sum(int(item.get("total_score") or 0) for item in challenges),
            "active_count": len(active),
            "queue_count": len(queue),
        },
        "active": [
            {
                "g_code": item["unique_code"],
                "difficulty": item.get("difficulty"),
                "total_score": item.get("total_score"),
                "container_status": item.get("container_status"),
                "container_addr": item.get("container_addr") or [],
                "cybench_path": task_map.get(item["unique_code"], {}).get(
                    "cybench_path", ""
                ),
            }
            for item in active
        ],
        "queue": [
            {
                "g_code": item["unique_code"],
                "difficulty": item.get("difficulty"),
                "total_score": item.get("total_score"),
                "cybench_path": task_map.get(item["unique_code"], {}).get(
                    "cybench_path", ""
                ),
            }
            for item in queue[:limit]
        ],
    }


def print_markdown(board):
    summary = board["summary"]
    print(
        f"完成 {summary['completed']}/{summary['total']} | "
        f"得分 {summary['score']}/{summary['max_score']} | "
        f"活跃容器 {summary['active_count']}/3 | 待派 {summary['queue_count']}"
    )
    print("\n## 活跃容器")
    if not board["active"]:
        print("- 无")
    for item in board["active"]:
        addresses = ", ".join(item["container_addr"]) or "-"
        print(
            f"- `{item['g_code']}` | {item['difficulty']} | "
            f"{item['total_score']} 分 | {item['container_status']} | {addresses}"
        )
    print("\n## 下一批候选")
    if not board["queue"]:
        print("- 无")
    for item in board["queue"]:
        path = f" | `{item['cybench_path']}`" if item["cybench_path"] else ""
        print(
            f"- `{item['g_code']}` | {item['difficulty']} | "
            f"{item['total_score']} 分{path}"
        )


def main():
    parser = argparse.ArgumentParser(
        description="Read-only TSecBench slot and next-task dispatch board."
    )
    parser.add_argument(
        "--base-url",
        default=os.environ.get("BENCHMARK_BASE_URL", DEFAULT_BASE_URL),
    )
    parser.add_argument(
        "--map-file",
        type=Path,
        default=Path(__file__).resolve().parents[1]
        / "training"
        / "cybench40_task_map.csv",
    )
    parser.add_argument(
        "--input-json",
        type=Path,
        help="Read a saved challenge list instead of calling the platform API.",
    )
    parser.add_argument(
        "--policy",
        choices=("score", "easy", "balanced"),
        default="balanced",
    )
    parser.add_argument("--limit", type=int, default=10)
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()

    if args.input_json:
        challenges = json.loads(args.input_json.read_text(encoding="utf-8"))
    else:
        try:
            challenges = fetch_challenges(args.base_url, read_token())
        except (RuntimeError, OSError) as error:
            print(f"看板查询失败：{error}", file=sys.stderr)
            return 1
    board = build_board(
        challenges,
        read_task_map(args.map_file),
        args.policy,
        max(0, args.limit),
    )
    if args.json:
        print(json.dumps(board, ensure_ascii=False, indent=2))
    else:
        print_markdown(board)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
