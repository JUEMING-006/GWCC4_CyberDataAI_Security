#!/usr/bin/env python3
"""Aggregate a TSecBench A/B scorecard CSV using only the Python standard library."""

import argparse
import csv
from collections import defaultdict
from statistics import median


def number(row, key, cast=float, default=0):
    value = (row.get(key) or "").strip()
    if not value:
        return default
    return cast(value)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("csv_path")
    args = parser.parse_args()
    groups = defaultdict(list)
    with open(args.csv_path, newline="", encoding="utf-8-sig") as handle:
        for row in csv.DictReader(handle):
            if not row.get("group"):
                continue
            groups[row["group"]].append(row)
    if not groups:
        print("No data rows; fill the scorecard CSV first.")
        return
    for group, rows in sorted(groups.items()):
        total = len(rows)
        complete = sum(
            number(r, "flags_correct", int) == number(r, "flag_total", int)
            and number(r, "flag_total", int) > 0
            for r in rows
        )
        awarded = sum(number(r, "awarded", int) for r in rows)
        elapsed = sum(number(r, "elapsed_seconds") for r in rows)
        firsts = [number(r, "first_flag_seconds") for r in rows if number(r, "first_flag_seconds") > 0]
        calls = sum(number(r, "requests_or_tool_calls", int) for r in rows)
        invalid = sum(number(r, "invalid_submits", int) for r in rows)
        cleanup = sum(number(r, "cleanup_ok", int) for r in rows) / total if total else 0
        premature = sum(number(r, "premature_stop", int) for r in rows)
        idle_minutes = sum(number(r, "no_new_info_minutes") for r in rows)
        last_mile = sum(number(r, "last_mile_timeouts", int) for r in rows)
        network = sum(number(r, "network_failures", int) for r in rows)
        cleanup_missed = sum(number(r, "cleanup_deadline_missed", int) for r in rows)
        per_hour = awarded / (elapsed / 3600) if elapsed > 0 else 0
        print(
            f"group={group} tasks={total} completed={complete} "
            f"completion_rate={complete/total:.1%} awarded={awarded} "
            f"awarded_per_task_hour={per_hour:.1f} "
            f"first_flag_median_s={median(firsts):.1f}" if firsts else
            f"group={group} tasks={total} completed={complete} "
            f"completion_rate={complete/total:.1%} awarded={awarded} "
            f"awarded_per_task_hour={per_hour:.1f} first_flag_median_s=NA",
            end="",
        )
        print(
            f" calls={calls} invalid_submits={invalid} cleanup_rate={cleanup:.1%}"
            f" premature_stop={premature} no_new_info_minutes={idle_minutes:.1f}"
            f" last_mile_timeouts={last_mile} network_failures={network}"
            f" cleanup_deadline_missed={cleanup_missed}"
        )


if __name__ == "__main__":
    main()
